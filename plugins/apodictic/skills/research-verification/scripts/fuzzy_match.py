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
# Punctuation that only separates words. Any other symbol tells titles apart.
_TITLE_WORD = re.compile(r"(?:(?<![\w.])\.)?\w+(?:'\w+)*[+#*]*|[^\w\s.,;:!?'\"()\[\]{}/\u2026\u00ab\u00bb\u201c-\u201f\u2010-\u2015-]")
_NAME_ENDS = frozenset(("jr", "sr", "ii", "iii", "iv", "al", "et"))
_PARTICLES = frozenset(("van", "von", "de", "del", "der", "den", "di", "da", "la", "le", "el"))
_LETTERS = str.maketrans({"\u00f8": "o", "\u0142": "l", "\u0111": "d", "\u00e6": "ae", "\u0153": "oe"})
_SUBTITLE = re.compile(r"\s*(?::(?!\d)|\?|\u2014|\s[\u2013-]\s)\s*")


def _plain(text: str) -> str:
    """Undo HTML entities (also doubled ones), markup, case, Latin accents and `U.S.` stops."""
    for _ in range(3):
        text = html.unescape(text)
    text = unicodedata.normalize("NFD", _MARKUP.sub("", text).casefold().translate(_LETTERS))
    text = re.sub(r"(?<=[a-z])[\u0300-\u036f]+", "", text)
    text = unicodedata.normalize("NFC", text).replace("\u2019", "'").replace("\u2018", "'")
    return _ABBREVIATION.sub(lambda m: m.group().replace(".", ""), text)


def _title_words(plain: str) -> tuple[str, ...]:
    return tuple(_TITLE_WORD.findall(plain.strip(" *_").replace("&", " and ")))


def _family_words(name: str) -> list[str]:
    """Words of a name that ends in the family name; `Smith, J.` and `Smith JA` become `smith`."""
    parts = name.split(",")[0].split()
    while len(parts) > 1 and (len(parts[-1].strip(".")) == 1 or parts[-1].casefold().strip(".") in _NAME_ENDS
                              or re.fullmatch(r"(?:[A-Z]\.?-?){2,3}", parts[-1]) and not parts[0].isupper()):
        parts.pop()
    return re.findall(r"[^\W\d_]+", _plain(" ".join(parts)))


def _same_family_name(cited: str, candidates: list[str]) -> bool:
    if not cited:
        return True  # No author constraint
    wanted = _family_words(cited)
    if "," in cited:
        while len(wanted) > 1 and wanted[0] in _PARTICLES:
            wanted.pop(0)
    elif wanted:
        # Without a comma only the last word is surely family name; `Smith-Jones` stays whole.
        last = re.findall(r"[\w'\u2019\u2010-]+", cited.split(",")[0])
        whole = [_family_words(word) for word in last]
        wanted = next((parts for parts in reversed(whole) if parts and parts[-1] == wanted[-1]), wanted[-1:])
    return bool(wanted) and any(_family_words(name)[-len(wanted):] == wanted for name in candidates)


def match_core(title: str, author: str, year: str, hits: list[dict]) -> dict | None:
    """Return the CORE result that is the cited work, or None.

    The titles must hold the same words in the same order. When one side lacks the
    subtitle, the main title is enough only if every result it fits has one and the same title.
    The author's family name must agree. The year may differ by one or be missing.
    """
    cited = _plain(title)
    words, main = _title_words(cited), _title_words(_SUBTITLE.split(cited, maxsplit=1)[0])
    if not words:
        return None
    shortened = {}
    for hit in hits:
        found = _plain(hit.get("title") or "")
        names = [a.get("name") or "" for a in hit.get("authors") or []]
        if not (_same_family_name(author, names) and _year_match(year, hit.get("yearPublished"))):
            continue
        found_words = _title_words(found)
        if found_words == words:
            return hit
        if found_words and (found_words == main or
                            _title_words(_SUBTITLE.split(found, maxsplit=1)[0]) == words):
            shortened.setdefault(found_words, hit)
    return next(iter(shortened.values())) if len(shortened) == 1 else None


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
