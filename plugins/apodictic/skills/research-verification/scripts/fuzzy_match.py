#!/usr/bin/env python3
"""
Fuzzy matching for citation metadata resolution.

Handles imprecise citations: misspelled author names, approximate titles,
wrong years, partial titles, subtitle inclusion/omission.

Thresholds:
- Title: >=80% word-token similarity
- Author: surname match (case-insensitive)
- Year: +-1 tolerance (online-first vs. print dates)

CORE is stricter: `match_core` compares whole words, because its search ranks loosely and
character similarity takes `cats eat mice` for `rats eat rice`.
"""

import html
import re
import unicodedata
from difflib import SequenceMatcher


def _normalize_title(title: str) -> str:
    """Normalize a title for comparison: lowercase, strip punctuation, collapse whitespace."""
    t = title.lower()
    t = re.sub(r'[^\w\s]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def _title_similarity(t1: str, t2: str) -> float:
    """Word-token similarity between two titles."""
    n1 = _normalize_title(t1)
    n2 = _normalize_title(t2)
    if not n1 or not n2:
        return 0.0
    return SequenceMatcher(None, n1, n2).ratio()


def _extract_surname(name: str) -> str:
    """Extract surname from various name formats."""
    name = name.strip()
    if ',' in name:
        return name.split(',')[0].strip().lower()
    parts = name.split()
    if parts:
        # Handle prefixes: van, von, de, etc.
        prefixes = {'van', 'von', 'de', 'del', 'der', 'di', 'la', 'le', 'el'}
        if len(parts) >= 2 and parts[-2].lower() in prefixes:
            return f"{parts[-2]} {parts[-1]}".lower()
        return parts[-1].lower()
    return name.lower()


def _author_match(query_author: str, candidate_authors: list[str]) -> bool:
    """Check if any candidate author surname matches the query author surname."""
    if not query_author:
        return True  # No author constraint
    q_surname = _extract_surname(query_author)
    for ca in candidate_authors:
        if _extract_surname(ca) == q_surname:
            return True
    return False


def _year_match(query_year: str, candidate_year: str, tolerance: int = 1) -> bool:
    """Check if years match within tolerance."""
    if not query_year or not candidate_year:
        return True  # No year constraint
    try:
        qy = int(str(query_year)[:4])
        cy = int(str(candidate_year)[:4])
        return abs(qy - cy) <= tolerance
    except (ValueError, TypeError):
        return True


def _extract_metadata_crossref(item: dict) -> dict:
    """Extract normalized metadata from a CrossRef result item."""
    title_list = item.get("title", [])
    title = title_list[0] if isinstance(title_list, list) and title_list else str(title_list) if title_list else ""

    authors = []
    for a in item.get("author", []):
        family = a.get("family", "")
        given = a.get("given", "")
        authors.append(f"{family}, {given}" if given else family)

    # Year from various date fields
    year = ""
    for date_field in ["published-print", "published-online", "created"]:
        dp = item.get(date_field, {}).get("date-parts", [[]])
        if dp and dp[0] and dp[0][0]:
            year = str(dp[0][0])
            break

    container = item.get("container-title", [])
    venue = container[0] if isinstance(container, list) and container else str(container) if container else ""

    return {
        "title": title,
        "authors": authors,
        "year": year,
        "venue": venue,
        "doi": item.get("DOI", ""),
        "abstract": item.get("abstract", ""),
    }


def _extract_metadata_s2(paper: dict) -> dict:
    """Extract normalized metadata from a Semantic Scholar result."""
    authors = [a.get("name", "") for a in paper.get("authors", [])]
    ext_ids = paper.get("externalIds", {}) or {}

    return {
        "title": paper.get("title", ""),
        "authors": authors,
        "year": str(paper.get("year", "")),
        "venue": paper.get("venue", ""),
        "doi": ext_ids.get("DOI", ""),
        "abstract": paper.get("abstract", ""),
        "citation_count": paper.get("citationCount", 0),
        "s2_id": paper.get("paperId", ""),
    }


def _extract_metadata_openalex(work: dict) -> dict:
    """Extract normalized metadata from an OpenAlex result."""
    authors = []
    for authorship in work.get("authorships", []):
        author_obj = authorship.get("author", {})
        name = author_obj.get("display_name", "")
        if name:
            authors.append(name)

    return {
        "title": work.get("title", ""),
        "authors": authors,
        "year": str(work.get("publication_year", "")),
        "venue": work.get("primary_location", {}).get("source", {}).get("display_name", "") if work.get("primary_location") else "",
        "doi": (work.get("doi", "") or "").replace("https://doi.org/", ""),
        "abstract": "",  # OpenAlex abstracts require separate inverted-index reconstruction
        "citation_count": work.get("cited_by_count", 0),
        "openalex_id": work.get("id", ""),
    }


EXTRACTORS = {
    "crossref": _extract_metadata_crossref,
    "s2": _extract_metadata_s2,
    "openalex": _extract_metadata_openalex,
}


def best_match(
    query_title: str,
    query_author: str,
    query_year: str,
    candidates: list[dict],
    source: str = "crossref",
    threshold: float = 0.80,
) -> dict | None:
    """
    Find the best matching candidate for a citation query.

    Returns normalized metadata dict for the best match, or None if no match
    meets the threshold.
    """
    extractor = EXTRACTORS.get(source, lambda x: x)
    best = None
    best_score = 0.0

    for item in candidates:
        meta = extractor(item)
        title_score = _title_similarity(query_title, meta.get("title", ""))

        if title_score < threshold:
            continue

        if not _author_match(query_author, meta.get("authors", [])):
            continue

        if not _year_match(query_year, meta.get("year", "")):
            continue

        # Score: title similarity is primary, author and year are pass/fail
        if title_score > best_score:
            best_score = title_score
            best = meta
            best["_match_score"] = round(title_score, 3)
            best["_match_source"] = source

    return best


# ---------------------------------------------------------------------------
# CORE: same words, not similar spelling
# ---------------------------------------------------------------------------

_MARKUP = re.compile(
    r"</?(?:i|b|u|em|strong|sub|sup|sc|scp|span|p|br|title|jats:\w+|mml:\w+)(?:\s[^<>]*)?/?>",
    re.IGNORECASE)
_ABBREVIATION = re.compile(r"(?<!\w)(?:[^\W\d_]\.){2,}[^\W\d_]?(?!\w)|(?<!\w)[^\W\d_]\.[^\W\d_](?!\w)")
_EMPHASIS = re.compile(r"(?<!\w)([*_]{1,3})(?=[^\s*_])(.{1,300}?)(?<=[^\s*_])\1(?!\w)")  # `*Emma*`, never `A*`
_MINUS = re.compile(r"(?<![\w)])[-\u2013](?=\.?\d)")
_POWER = re.compile(r"(?<=\d)<sup>", re.IGNORECASE)
# Punctuation that only separates words. Any other symbol tells titles apart, and so does a
# mark between digits: `1.2`, `1/2`.
_TITLE_WORD = re.compile(r"(?<=\d)[.,:/](?=\d)|(?:(?<![\w.])\.)?\w+(?:'\w+)*[+#*]*|[^\w\s.,;:!?'\"()\[\]{}/\u2026\u00ab\u00bb\u201c-\u201f\u2010-\u2015-]")
_NAME_ENDS = frozenset(("jr", "sr", "ii", "iii", "iv", "al", "et"))
_INITIALS = re.compile(r"[^\W\d_](?:[.\u2010-\u2015-]+[^\W\d_])*\.?")
_LETTERS = str.maketrans({"\u00f8": "o", "\u0142": "l", "\u0111": "d", "\u00e6": "ae", "\u0153": "oe"})
_SUBTITLE = re.compile(r"\s*(?::(?!\d)|\?|\u2014|\s[\u2013-]\s)\s*")


def _plain(text: str) -> str:
    """Undo HTML entities (also doubled ones), markup, case, Latin accents and `U.S.` stops."""
    for _ in range(3):
        text = html.unescape(text)
    text = _EMPHASIS.sub(r"\2", _MARKUP.sub("", _POWER.sub("^", text)))
    text = unicodedata.normalize("NFD", _MINUS.sub("\u2212", text).casefold().translate(_LETTERS))
    text = re.sub(r"(?<=[a-z])[\u0300-\u036f]+", "", text)
    text = unicodedata.normalize("NFC", text).replace("\u2019", "'").replace("\u2018", "'")
    return _ABBREVIATION.sub(lambda m: m.group().replace(".", ""), text)


def _title_words(plain: str) -> tuple[str, ...]:
    return tuple(_TITLE_WORD.findall(plain.replace("&", " and ")))


def _author_listed(cited: str, names: list[str]) -> bool:
    """Whether some result author's name contains the cited family name as whole words.

    The cited family name is the last word before any comma, leaving out initials and `Jr.`.
    Two or three capitals (`Smith JA`, `WEI LI`) may be initials or a name, so either will do.
    """
    if not cited:
        return True  # No author constraint
    parts = cited.split(",")[0].split()
    wanted = []
    for part in reversed(parts):
        if _INITIALS.fullmatch(part) or part.casefold().strip(".") in _NAME_ENDS:
            continue
        wanted.append(_name_words(part))
        if not re.fullmatch(r"[A-Z]{2,3}\.?", part):
            break
    wanted = [words for words in wanted if words] or [_name_words(part) for part in parts[:1]]
    listed = [_name_words(name) for name in names]
    return any(words and words <= name for words in wanted for name in listed)


def _name_words(name: str) -> set[str]:
    return set(re.findall(r"[^\W\d_]+", _plain(name)))


def match_core(title: str, author: str, year: str, hits: list[dict]) -> dict | None:
    """Return the first CORE result, in CORE's order, that passes every check, or None.

    The titles must hold the same words in the same order, except that one side may lack
    the subtitle. The author check is loose on purpose: working out which part of a printed
    name is the family name goes wrong too often, and CORE's own order is the better guide.
    The year may differ by one or be missing.
    """
    cited = _plain(title)
    words, main = _title_words(cited), _title_words(_SUBTITLE.split(cited, maxsplit=1)[0])
    if not words:
        return None
    for hit in hits:
        found = _plain(hit.get("title") or "")
        found_words = _title_words(found)
        if (found_words
                and (found_words in (words, main)
                     or _title_words(_SUBTITLE.split(found, maxsplit=1)[0]) == words)
                and _author_listed(author, [a.get("name") or "" for a in hit.get("authors") or []])
                and _year_match(year, hit.get("yearPublished"))):
            return hit
    return None


# ---------------------------------------------------------------------------
# CLI for testing
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python fuzzy_match.py 'title to match' 'author surname'")
        sys.exit(1)

    title = sys.argv[1]
    author = sys.argv[2] if len(sys.argv) > 2 else ""

    # Demo with fake candidates
    candidates = [
        {"title": [title.upper()], "author": [{"family": author, "given": "A."}], "DOI": "10.1234/test",
         "published-print": {"date-parts": [[2024]]}, "container-title": ["Test Journal"]}
    ]
    result = best_match(title, author, "", candidates, source="crossref")
    print(f"Match: {result}")
