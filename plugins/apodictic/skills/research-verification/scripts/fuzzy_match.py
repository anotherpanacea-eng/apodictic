#!/usr/bin/env python3
"""
Fuzzy matching for citation metadata resolution.

Handles imprecise citations: misspelled author names, approximate titles,
wrong years, partial titles, subtitle inclusion/omission.

Thresholds:
- Title: >=80% word-token similarity
- Author: surname match (case-insensitive)
- Year: +-1 tolerance (online-first vs. print dates)
"""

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
    q_words = _name_words(query_author.split(",")[0])
    for ca in candidate_authors:
        # An organization is compared whole, since its last word is not a surname.
        if (_is_group(query_author) or _is_group(ca)) and not any(
                "," in name or len(name.split()) < 2 for name in (query_author, ca)):
            if _group_name(query_author) == _group_name(ca):
                return True
            continue
        if _differ_before_shared_word(query_author, ca):
            continue
        if _extract_surname(ca) == q_surname:
            return True
        # Providers disagree about particles, accents and double surnames, so
        # `van der Berg` must still meet `Jan van der Berg` and `Berg, J.`.
        c_words = _name_words(ca.split(",")[0])
        if q_words and c_words and (
                c_words[-len(q_words):] == q_words
                or (len(q_words) > 1 and set(q_words[:-len(c_words)]) <= _PARTICLES
                    and q_words[-len(c_words):] == c_words)):
            return True
    return False


_PARTICLES = {'van', 'von', 'de', 'del', 'della', 'der', 'den', 'di', 'da', 'dos',
              'du', 'la', 'le', 'el', 'al', 'ter', 'ten', 'zu'}


# Words that are rarely part of a person's name; `Service`, `Bank` and `Nations` are.
_GROUP_WORDS = set("""organization organisation association ministry department institute institution
university society committee commission agency foundation federation consortium collaboration
administration academy corporation council international national world united""".split())


def _is_group(name: str) -> bool:
    return bool(_GROUP_WORDS & set(_name_words(name)))


def _group_name(name: str) -> str:
    """One spelling for `U.S.`/`United States`, `&`/`and`, `co-operation` and `-isation`."""
    name = name.replace("&", " and ")
    bare = re.sub(r"\([^()]*\)", " ", name)
    letters = "".join(word[0] for word in bare.split() if word[0].isupper())
    # `(WHO)` repeats the name; `(Berkeley)` is part of it.
    name = re.sub(rf"\({letters}\)", " ", name) if len(letters) > 1 else name
    words = [word for word in _name_words(name) if word != "the"]
    for country in (["united", "states"], ["u", "s"], ["us"]):  # often left out
        if words[:len(country)] == country and len(words) > len(country) + 1:
            words = words[len(country):]
    return "".join(words).replace("isation", "ization")


# Surnames that also end the names of organizations.
_SHARED_WORDS = set("""bank union nations service services bureau office group center centre trust fund
board court network authority college school church museum library hospital press party""".split())


def _differ_before_shared_word(name: str, other: str) -> bool:
    """`Federal Reserve Bank` and `European Central Bank`, or two people named Bank."""
    if "," in name or "," in other:
        return False
    a, b = _name_words(name), _name_words(other)
    if len(a) < 2 or len(b) < 2 or a[-1] != b[-1] or a[-1] not in _SHARED_WORDS:
        return False
    return a[0][0] != b[0][0] if min(len(a[0]), len(b[0])) == 1 else a[0] != b[0]


def _name_words(name: str) -> list[str]:
    """Lowercase words of a name without accents or punctuation."""
    plain = "".join(ch for ch in unicodedata.normalize("NFKD", name)
                    if not unicodedata.combining(ch))
    return re.sub(r"[^\w\s]", " ", plain.replace("'", "").replace("\u2019", "")).casefold().split()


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
        if not family and isinstance(a.get("name"), str):
            family = a["name"]  # an organization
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


def _extract_metadata_core(hit: dict) -> dict:
    """Extract normalized metadata from a CORE result."""
    return {
        "title": hit.get("title", ""),
        "authors": [a.get("name", "") for a in hit.get("authors", [])],
        "year": str(hit.get("yearPublished", "") or ""),
        "doi": hit.get("doi") if isinstance(hit.get("doi"), str) else "",
        "abstract": hit.get("abstract", ""),
    }


EXTRACTORS = {
    "core": _extract_metadata_core,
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
