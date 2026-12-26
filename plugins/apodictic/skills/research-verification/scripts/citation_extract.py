"""Offline citation-surface extraction from supplied Unicode text.

The producer recognizes a deliberately finite grammar and records the
citation-like surfaces it could not read, so that a caller can show them as
unchecked. It does not read files, resolve locators, verify quotations, or
infer that a text without records has no citations.
All offsets are half-open Python character offsets in the caller's exact string.
"""

from bisect import bisect_left, bisect_right
import re
import unicodedata
from urllib.parse import urlsplit


class CitationExtractionError(ValueError):
    """The supplied text crosses the local extraction boundary."""


GRAMMAR = "m1-local-v2"

_DOI = re.compile(
    r"(?:doi:)?(10\.[0-9]{4,9}/[A-Za-z0-9][A-Za-z0-9._;/:+()\-]{0,255})",
    re.IGNORECASE | re.ASCII,
)
_BARE_START = re.compile(r"doi:\s?(?=10\.)|10\.[0-9]{4,9}/|https?://(?=[^\s/])",
                         re.IGNORECASE | re.ASCII)
_BARE_STOP = set('<>"\'\x60\\\u201c\u201d')
_TRAILING_PUNCTUATION = set(".,;:!?*")
_CLUSTER_GAP = set(" \t,;")
_ESCAPED_MARK = re.compile(r"\\[_*~#&%.()\[\]{}$+=|-]")
_FOOTNOTE = re.compile(r"\[\^([A-Za-z0-9_-]{1,32})\]")
_CITEKEY = re.compile(
    r"\[[^\[\]\n]{0,200}?(?<![\w])@[\w][^\[\]\n]{0,300}\]"
    r"|(?<![\w@.])@[A-Za-z][\w:-]{0,60}[0-9]{4}[a-z]{0,20}"
    r"|\\[A-Za-z]{0,12}cite[A-Za-z]{0,12}\*?(?:\[[^\]\n]{0,100}\]){0,2}\{[^}\n]{1,300}\}")
_BRACKET = re.compile(r"\[[^\[\]\n]{0,300}\]")

_YEAR = r"[12][0-9]{3}[a-rt-z]?"  # `2020s` is a decade
_UNDATED = r"n\.\s?d\.|in press|forthcoming"
_YEAR_TOKEN = re.compile(
    rf"(?<![\w.\-\u2013/])(?:(?P<first>{_YEAR})(?:/(?P<second>{_YEAR}))?(?!\w)"
    rf"|(?P<undated>{_UNDATED}))")
_SCAN_TOKEN = re.compile(rf"[()\[\]]|\n[ \t]*(?=\n)|{_YEAR_TOKEN.pattern}")
_WORD_CHARS = r"[^\W\d_][\w\u0300-\u036f]*"
_TOKEN = re.compile(rf"{_WORD_CHARS}(?:['\u2019.\u2010\u2011-]{_WORD_CHARS})*['\u2019]?|\S")
_INITIAL = re.compile(r"[^\W\d_](?:[.\u2010\u2011-][^\W\d_])*")
_PARTICLES = frozenset("van von der den de del della di da dos du la le el al bin ibn "
                       "ter ten zu zur af".split())
_AND = frozenset("und et y e och og en".split())
_JOINERS = frozenset("of for the on in".split())
_NOT_NAMES = frozenset("""
the a an in on at by since from until before after during between as but and or if while when
where although though however thus hence see also both unlike like following according to for
with per cf table figure fig section chapter volume part page copyright published accessed
updated retrieved version around circa about early mid late spring summer autumn fall winter
january february march april may june july august september october november december
jan feb mar apr jun jul aug sep sept oct nov dec
because yet did does do is was were are has have had can could should would perhaps maybe not
only indeed moreover furthermore later earlier then so finally instead nonetheless nevertheless
still meanwhile unless whereas whether why how what who that this these those here there
recently previously similarly surprisingly accordingly consequently additionally finally lastly
clearly notably importantly interestingly originally subsequently conversely ultimately
specifically historically especially certainly professor prof dr judge justice president senator
""".split())
_SIGNAL = re.compile(
    r"\s*(?:(?:but see|see also|see|also|cf\.?|e\.g\.|i\.e\.|for example|compare|contra"
    r"|as cited in|quoted in|cited in)\s*,?\s*)*", re.IGNORECASE)
_SAME_AUTHOR = re.compile(  # between two years: `2018, 2020`, `2018, 4; 2020`, `2018, p. 4, and 2020`
    r"\s*(?:[,;&]|,?\s*and\s)\s*|\s*[,:][^()\[\];]{0,80};\s*"
    r"|\s*[,:][^()\[\];A-Z]{0,80}(?:,|\band\s|&)\s*")
_DATE_WORDS = _NOT_NAMES | frozenset(
    "b d c ca born died ad ce bc bce st nd rd th or fl est founded revised reprinted".split())
_AFTER_YEAR = re.compile(r"\s*(?:[,:][^()\[\];]{0,120})?")

_SECTION_NAME = re.compile(
    r"(?:(?P<level>#{1,6})\s+)?(?:\*\*|__)?(?:[0-9]{1,2}\.?\s+)?"
    r"(?:references|reference list|references cited|works cited|literature cited"
    r"|bibliography|sources cited)(?:\*\*|__)?:?\s*#*\s*", re.IGNORECASE)
_HEADING = re.compile(r"(#{1,6})\s")
_SECTION_END = re.compile(
    r"(?:Appendix|Appendices|Acknowledge?ments?|Notes|Supplementary|About the [Aa]uthors?"
    r"|APPENDIX|APPENDICES|ACKNOWLEDGE?MENTS?|NOTES|SUPPLEMENTARY)\b[^.]{0,60}")
_ALPHA_KEY = r"[A-Z][A-Za-z+]{1,11}[0-9]{2}[a-z]?"  # `[RWC+19]`, the BibTeX alpha style
_ENTRY_LABEL = re.compile(
    rf"\s*(?:\[([0-9]{{1,3}}|{_ALPHA_KEY})\]|\(([0-9]{{1,3}})\)|([0-9]{{1,3}})[.)])\s+")
_NUMERIC = re.compile(
    r"\[(?:[0-9]{1,3}(?:\s?[,;\u2013-]\s?[0-9]{1,3}){0,40}"
    rf"|{_ALPHA_KEY}(?:[,;]\s?{_ALPHA_KEY}){{0,40}})\]")
_NUMERIC_DETAIL = re.compile(  # `[4, p. 12]`, `[see 4]`
    r"\[(?:(?:see|cf\.?|e\.g\.),? )?[0-9]{1,3}(?:[,:;] [^\[\]\n]{1,80})?\]", re.IGNORECASE)
_LINK_TARGET = re.compile(r":[ \t]*(?:<|https?:|[/#]|[^\s]+[ \t]*(?:\n|$))", re.IGNORECASE)
_NUMERIC_PART = re.compile(rf"[0-9]{{1,3}}(?:\s?[\u2013-]\s?[0-9]{{1,3}})?|{_ALPHA_KEY}")
_BULLET = re.compile(r"\s*[-*+\u2022]\s+")
_ENTRY_DATE = re.compile(
    rf"\((?P<paren>{_YEAR}|{_UNDATED})(?:/{_YEAR})?(?:,[^()]{{1,40}})?\)[.,:]?"
    rf"|(?<=\. )(?P<plain>{_YEAR}|n\.d\.)[.](?=\s)")
_NAME = (r"(?:(?:[Vv]an|[Vv]on|[Dd]er|[Dd]en|[Dd]e|[Dd]el|[Dd]ella|[Dd]i|[Dd]a|[Dd]os|[Dd]u"
         r"|[Ll]a|[Ll]e|[Ee]l|[Aa]l|[Tt]er|[Tt]en|[Zz]u) ){0,3}"
         rf"{_WORD_CHARS}(?:['\u2019\u2010\u2011-]{_WORD_CHARS}){{0,4}}"
         rf"(?: {_WORD_CHARS}(?:['\u2019\u2010\u2011-]{_WORD_CHARS}){{0,4}}){{0,2}}")
_INVERTED = re.compile(
    rf"({_NAME}), (?:[^\W\d_]\.[ \u2010\u2011-]?){{1,5}}(?:,? (?:Jr|Sr|II|III|IV)\.?)?"
    r"(?: ?\(Eds?\.\))?")
_AUTHOR_GAP = re.compile(
    r"(?:,? ?(?:\. ?\. ?\.|\u2026) ?|,? ?& ?|,? and |, ?| (?=[^\W\d_]))")
_ET_AL = re.compile(r",? et al\.?$")
_SECOND_REFERENCE = re.compile(
    rf"(?<=[.;] ){_NAME}, (?:(?:[^\W\d_]\.[ -]?){{1,4}}[^().;]{{0,3}}"
    rf"(?:[^();]{{0,200}}[ .])?\((?:{_YEAR}|{_UNDATED})\)"
    rf"|{_WORD_CHARS}[^.;()]{{0,80}}\. {_YEAR}\. )"
    rf"|(?<=[.;] )(?=[^\W\d_a-z])[^.;()]{{2,80}}\. \((?:{_YEAR}|{_UNDATED})\)\.")
_ROLE = re.compile(r"\s*(?:\((?:Eds?|Trans)\.\)|, eds?\.?)", re.IGNORECASE)
_FIRST_INVERTED = re.compile(rf"({_NAME}), ({_WORD_CHARS}[^,]{{0,60}})")
_VANCOUVER = re.compile(
    rf"(?P<authors>{_NAME} [A-Z]{{1,3}}(?:, {_NAME} [A-Z]{{1,3}}){{0,60}}(?:,? et al)?)\. "
    rf"(?P<title>[^.]{{4,512}}[.?])\s.{{0,200}}?(?P<year>[12][0-9]{{3}})(?=[^.;]{{0,12}};)")
_GIVEN_FIRST = re.compile(  # `Ada B. Lovelace, C. Babbage, and Jan van Dyck`
    rf"(?:(?:[^\W\d_]\.[ \u2010\u2011-]?)+ ?|{_WORD_CHARS}(?:['\u2019-]{_WORD_CHARS})* )"
    rf"(?:[^\W\d_]\.? |{_WORD_CHARS}(?:['\u2019-]{_WORD_CHARS})*\.? ){{0,4}}"
    rf"{_WORD_CHARS}(?:['\u2019-]{_WORD_CHARS})*")
_QUOTED_TITLE = re.compile(
    "\u201c([^\u201c\u201d]{2,512})\u201d|\"([^\"]{2,512})\""
    "|(?<!\\w)\u2018(.{2,512}?)\u2019(?=[,.\\s])|(?<!\\w)'(.{2,512}?)'(?=[,.\\s])")
_ABBREVIATIONS = frozenset("v vs dr mr mrs ms st no vol etc al pp cf jr sr inc".split())
_MAY_END_A_TITLE = frozenset("inc etc al jr sr".split())
_PUBLISHER = re.compile(  # `New York: Basic Books, 1973`, `Oxford University Press, 1950`
    rf"(?:[A-Z][\w.]*,? ?){{1,5}}: (?:[A-Z&][\w.'\u2019-]* ?){{1,5}},? {_YEAR}"
    rf"|[A-Z][\w'\u2019&-]*(?: [A-Z][\w'\u2019&-]*)?, {_YEAR}"
    rf"|.{{0,80}}\b(?:Press|Books|Publish\w+|Verlag|Presses),? {_YEAR}")
_NOT_TITLE = re.compile(
    r"https?\s?:|www\.|\bdoi\b|\bISBN\b|\bISSN\b|^arxiv\b|^[0-9]+(?:st|nd|rd|th) ed\b"
    r"|^in (?:proceedings|proc\.|advances|international conference)\b", re.IGNORECASE)
_TITLE_TAIL = re.compile(
    r"\s*(?:,\s(?:[A-Z][a-z]+ )?[12][0-9]{3}|\[[^\[\]]{1,60}\]|\((?:[^()]{0,30}\b(?:ed|eds|rev|vols?|pp|no)\b\.?[^()]{0,40})\))$",
    re.IGNORECASE)


def _span(start, end):
    return {"start": start, "end": end}


def _empty_normalized():
    return {"doi": None, "url": None, "title": None, "author": None, "year": None}


def _escaped(text, index):
    count = 0
    index -= 1
    while index >= 0 and text[index] == "\\":
        count += 1
        index -= 1
    return bool(count % 2)


def _mark(mask, start, end):
    mask[start:end] = b"\x01" * (end - start)


def _doi(value):
    match = _DOI.fullmatch(value)
    if not match:
        return None
    suffix = match.group(1).split("/", 1)[1]
    depth = 0
    for ch in suffix:
        if ch == "(":
            depth += 1
            if depth > 2:
                return None
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return None
    return match.group(1).lower() if depth == 0 else None


def _locator(value):
    doi = _doi(value)
    if doi is not None:
        result = _empty_normalized()
        result["doi"] = doi
        return result
    if not value.lower().startswith(("http://", "https://")):
        return None
    if len(value) > 2048 or not value.isascii():
        return None
    if any(ord(ch) <= 32 or ord(ch) == 127 or ch in '\\\"\'\x60<>[]{}'
           for ch in value):
        return None
    try:
        parsed = urlsplit(value)
        if (parsed.scheme.lower() not in ("http", "https") or not parsed.hostname
                or parsed.username is not None or parsed.password is not None
                or parsed.netloc.endswith(":")):
            return None
        port = parsed.port
        if port is not None and not 0 <= port <= 65535:
            return None
    except ValueError:
        return None
    result = _empty_normalized()
    result["url"] = value
    if "(" in value or ")" in value:
        if (parsed.hostname.lower() not in ("doi.org", "dx.doi.org")
                or port is not None or parsed.query or parsed.fragment
                or not parsed.path.startswith("/")):
            return None
    if (parsed.hostname.lower() in ("doi.org", "dx.doi.org")
            and port is None and not parsed.query and not parsed.fragment
            and parsed.path.startswith("/")):
        result["doi"] = _doi(parsed.path[1:])
        if ("(" in value or ")" in value) and result["doi"] is None:
            return None
    return result


def _lines(text):
    lines = []
    pos = 0
    while pos < len(text):
        newline = text.find("\n", pos)
        end = len(text) if newline < 0 else newline
        full_end = end if newline < 0 else end + 1
        lines.append((pos, end, full_end))
        pos = full_end
    return lines


def _code_mask(text, lines):
    mask = bytearray(len(text))
    fence_char = None
    fence_length = 0
    for start, end, full_end in lines:
        line = text[start:end]
        indent = len(line) - len(line.lstrip(" "))
        marker = line[indent:indent + 1] if indent <= 3 else ""
        run_end = indent
        if marker in ("`", "~"):
            while run_end < len(line) and line[run_end] == marker:
                run_end += 1
        run_length = run_end - indent
        if fence_char is not None:
            _mark(mask, start, full_end)
            if (indent <= 3 and marker == fence_char
                    and run_length >= fence_length
                    and not line[run_end:].strip(" \t")):
                fence_char = None
            continue
        if indent <= 3 and marker in ("`", "~") and run_length >= 3:
            fence_char, fence_length = marker, run_length
            _mark(mask, start, full_end)
            continue
        closers = {}
        for run in re.finditer("`+", line):
            closers.setdefault(run.end() - run.start(), []).append(start + run.start())
        pos = start if closers else end
        while pos < end:
            if text[pos] != "`" or _escaped(text, pos):
                pos += 1
                continue
            run_end = pos + 1
            while run_end < end and text[run_end] == "`":
                run_end += 1
            width = run_end - pos
            same = closers.get(width, [])
            close = bisect_left(same, run_end)
            if close < len(same):
                _mark(mask, pos, same[close] + width)
                pos = same[close] + width
            else:
                pos = run_end  # an unclosed run is literal text, not code
    return mask


def _paragraphs(text, lines):
    starts = [start for start, _, _ in lines]
    by_line = [None] * len(lines)
    index = 0
    while index < len(lines):
        start, end, _ = lines[index]
        if not text[start:end].strip(" \t"):
            index += 1
            continue
        last = index
        while (last + 1 < len(lines)
               and text[lines[last + 1][0]:lines[last + 1][1]].strip(" \t")):
            last += 1
        corridor = _span(start, lines[last][1])
        for current in range(index, last + 1):
            by_line[current] = corridor
        index = last + 1
    return starts, by_line


def _new_record(text, kind, start, end, normalized=None, *,
                reason=None, definition=None, corridor=None):
    return {
        "kind": kind,
        "status": "ambiguous" if reason else "extracted",
        "reason": reason,
        "span": _span(start, end),
        "raw_citation_text": text[start:end],
        "normalized_citation": normalized if normalized is not None else _empty_normalized(),
        "definition_span": definition,
        "quote_span": None,
        "claim_corridor_span": corridor,
        "attachment_method": "paragraph" if corridor is not None else "none",
    }


def _trim_bare(token):
    end = len(token)
    counts = {ch: token.count(ch) for ch in "()[]{}"}
    while end:
        ch = token[end - 1]
        if ch in _TRAILING_PUNCTUATION:
            end -= 1
            continue
        if ch in ")]}":
            opening = {")": "(", "]": "[", "}": "{"}[ch]
            if counts[ch] > counts[opening]:
                counts[ch] -= 1
                end -= 1
                continue
        break
    return token[:end]


def _name_key(token):
    value = unicodedata.normalize("NFC", token).casefold().replace("\u2019", "'")
    value = value.replace("\u2010", "-").replace("\u2011", "-")
    if value.endswith("'s"):
        return value[:-2]
    return value.rstrip("'")


def _name_tokens(text, offset=0):
    """Tokens after the last sentence-like break: (key, original, start, end).

    Initials and commas-before-ampersands disappear, so `Smith, J., & Jones`,
    `Smith and Jones` and `J. Smith & Jones` compare equal.
    """
    raw = [(m.group(), m.start() + offset, m.end() + offset) for m in _TOKEN.finditer(text)]
    out = []
    index = 0
    while index < len(raw):
        token, start, end = raw[index]
        following = raw[index + 1][0] if index + 1 < len(raw) else ""
        folded = token.casefold()
        if (token in "([" and out and out[-1][0] not in (",", "&") and index + 2 < len(raw)
                and raw[index + 2][0] in ")]" and re.fullmatch(r"(?=.*[A-Z].*[A-Z])\w{2,12}", following)):
            index += 3  # `World Health Organization [WHO]`
            continue
        if following == "." and _INITIAL.fullmatch(token):
            index += 2
            continue
        if folded in ("et", "and") and following.casefold() in (
                ("al",) if folded == "et" else ("colleagues", "others")):
            stop = index + 1
            if stop + 1 < len(raw) and raw[stop + 1][0] == ".":
                stop += 1
            while out and out[-1][0] == ",":
                out.pop()
            out.append(("et al", token, start, raw[stop][2]))
            index = stop + 1
            continue
        # `Jones/Smith`, `Jones\u2013Smith` and `Jones und Smith` also name two authors.
        between = (token in "/+" or (token == "\u2013" and index and raw[index - 1][2] == start
                                     and index + 1 < len(raw) and raw[index + 1][1] == end)
                   or (token in _AND and out and out[-1][1][0].isupper()
                       and following[:1].isupper()))
        if token == "&" or folded == "and" or between:
            while out and out[-1][0] == ",":
                out.pop()
            out.append(("&", token, start, end))
        elif token == ",":
            if out and out[-1][0] not in (",", "&"):
                out.append((",", token, start, end))
        elif token in "*_":
            pass
        elif token[0].isalpha():
            out.append((_name_key(token), token, start, end))
        else:
            out = []
        index += 1
    while out and out[-1][0] == ",":
        out.pop()
    return out


def _key(tokens):
    return tuple(token[0] for token in tokens if token[0] != ",")


def _year_value(value):
    value = value.casefold() if value else None
    return value if value and value[0].isdigit() else None


def _bare_token(text, start, limit):
    end = start
    prefix = _BARE_START.match(text, start)
    if prefix and prefix.group().endswith((" ", "\t")):
        end = start = prefix.end()
    while (end < limit and not text[end].isspace() and not text.startswith("](", end)
           and (text[end] not in _BARE_STOP or _ESCAPED_MARK.match(text, end))):
        end += 1  # `10.1234/a\\_b` stays whole, so it is unread instead of cut to `10.1234/a`
    return start, _trim_bare(text[start:end]), end


def _entry_locators(text, breaks, *, note=False):
    """Return (single locator or None, count of distinct locators) for one entry.

    A locator that touches a line break inside the entry may be cut short, so it
    is not used: looking up half a DOI would report a real source as missing.
    """
    found, urls, cut = {}, {}, []
    pos = 0
    while True:
        match = _BARE_START.search(text, pos)
        if match is None:
            break
        start, token, end = _bare_token(text, match.start(), len(text))
        pos = max(end, match.end())
        normalized = _locator(token)
        if normalized is None:
            continue
        if end in breaks:
            cut.append(normalized)
            continue
        if normalized["doi"] is not None:
            if normalized["doi"] not in found or normalized["url"]:
                found[normalized["doi"]] = normalized
        else:
            urls[normalized["url"]] = normalized
    if note and found and urls:
        return None, 2  # a note may cite two sources; an entry often adds an archive link
    chosen = found or urls
    kind = "doi" if found else "url"
    if len(chosen) == 1 and any(
            part[kind] and not next(iter(chosen)).startswith(part[kind]) for part in cut):
        return None, 2
    return (next(iter(chosen.values())) if len(chosen) == 1 else None), len(chosen)


def _clean_title(value):
    value = value.replace("*", "").strip(" \t_")
    while True:
        shorter = _TITLE_TAIL.sub("", value).rstrip()
        if shorter == value:
            break
        value = shorter
    value = value.rstrip(".,").strip()
    if not value or len(value) > 512 or _NOT_TITLE.search(value) or any(
            unicodedata.category(ch) == "Cc" for ch in value):
        return None
    return value


def _sentence_title(rest, *, names=False):
    """The first sentence of a reference body, or None when its end is unclear.

    In `Uses of vitamin D. Journal of X` and `Life of E. B. White. Press` the same
    letter and stop do different jobs, so such a title is not guessed. Author lists
    (`names`) are full of initials and read past them.
    """
    question = None
    for match in re.finditer(r"[.?!](?=[*_]{0,2}(?:\s|$))", rest[:1200]):
        end = match.start()
        if match.group() != ".":
            if question is None:
                question = end + 1
            continue
        word = re.search(r"[^\W_]*$", rest[max(0, end - 30):end]).group()
        following = rest[end + 1:].lstrip("*_ \t")
        resumes = following[:1].islower() and not re.match(r"https?\s?:|doi|arxiv", following,
                                                           re.IGNORECASE)
        if resumes:
            continue
        if (len(word) == 1 and word.isalpha() and word != "v") or word.casefold() in _MAY_END_A_TITLE:
            if names:
                continue
            return None
        if word.casefold() in _ABBREVIATIONS:
            continue
        # `Who decides? Journal of X, 3(1), 1-9.` ends at the question mark.
        if question is not None and re.search(
                r",\s*(?:[*_]|[A-Z][a-z]+ )?[0-9]", rest[question:end]):
            return rest[:question]
        # `Why us? New York: Basic Books.` may or may not end there.
        if question is not None and (":" in rest[question:end]
                                     or len(rest[question:end].split()) < 3):
            return None
        return rest[:end]
    return rest[:question] if question is not None else None


def _balanced_quote(body, start):
    """The end of a curly-quoted run that may quote inside itself, or None."""
    depth = 0
    for pos in range(start, min(len(body), start + 600)):
        depth += {"\u201c": 1, "\u201d": -1}.get(body[pos], 0)
        if not depth:
            return pos + 1
    return None


def _quoted_title(body, *, leading):
    """(title or None, end) for a title in quotation marks; None when there is none.

    `"Ulysses" and "Dubliners" compared` only quotes words inside a title, so that
    is left to the sentence reader. A quoted run that may or may not be the whole
    title gives no title: reading on would run into the journal and pages.
    """
    match = _QUOTED_TITLE.match(body) if leading else _QUOTED_TITLE.search(body[:3000])
    start, end = match.span() if match else (len(body), None)
    first = body.find("\u201c", 0, 1 if leading else 3000)
    whole = _balanced_quote(body, first) if 0 <= first <= start else None
    if whole and whole - first > 3:  # `"How a "Man on the Street" Spread."`
        start, end, title = first, whole, body[first + 1:whole - 1]
    elif match:
        title = next(group for group in match.groups() if group)
    else:
        return None
    if re.search(r"\s['\u2018]\w*$", title):
        return None  # `'Tis a pity: the rock 'n' roll years`
    if not leading and body[:start].rstrip(" ")[-1:] not in (".", ",", ":", ")", ""):
        return None
    after = body[end:end + 200]
    if title.rstrip("'\u2019")[-1:] in (".", ",", "?", "!") or after[:1] in (".", ",", ";", ""):
        return (None if re.match(r"\s*(?:(?:and|or)\b|[\"\u201c])", after) else title), end
    if re.match(r"\s+(?!in [A-Z\"\u2018])(?:and|or|as|in|of|to|for|at|on|with|today)\b", after):
        return None
    single = body[start] in "'\u2018" and re.search(r"[^,.]*\w['\u2019](?=[\s.,])", after)
    return (title if len(title.split()) > 2 and not single else None), end


def _several_references(body, *, note):
    """Whether one entry or note holds more than one reference."""
    if note and len(re.findall(rf"\([^()]{{0,80}}{_YEAR}[^()]{{0,40}}\)", body)) > 1:
        return True
    first = _ENTRY_DATE.search(body)
    if first and _SECOND_REFERENCE.search(body, first.end()):
        return True
    parts = re.split(r";\s+(?=(?:(?:see|also|and|cf\.)\s+){0,3}[A-Z\"\u201c])", body)
    dated = [part for part in parts if re.search(r"(?<![\w-])(?:1[5-9]|20)[0-9]{2}(?!\w)", part)]
    quoted = sum(bool(_QUOTED_TITLE.search(part)) for part in parts)
    return (quoted > 1 or (note and len(dated) > 1)
            or len(re.findall(rf"(?<![\w-]){_YEAR}(?: [A-Z][a-z]{{2}}(?: [0-9]{{1,2}})?)?;", body)) > 1)


def _last_name(value):
    words = value.replace(".", ". ").split()
    index = len(words) - 1
    while index > 0 and words[index - 1].casefold() in _PARTICLES:
        index -= 1
    return " ".join(words[max(index, 0):])


def _given_first(value):
    """Surnames of a `Given Surname, Given Surname, and ...` list, or None."""
    names = []
    for part in re.split(r",\s*(?:and |& )?|\s(?:and|&)\s", value):
        part = part.strip()
        words = part.split()
        if (not _GIVEN_FIRST.fullmatch(part) or words[0].casefold() in _PARTICLES or any(
                not word[0].isupper() and word not in _PARTICLES for word in words)):
            return None
        names.append(_last_name(part))
    return names or None


def _authors(value):
    """Return (surname keys, display name of the first author, has-et-al) or None."""
    value = _ROLE.sub("", value).strip(" ,")
    if not value or len(value) > 3000:
        return None
    et_al = bool(_ET_AL.search(value))
    value = _ET_AL.sub("", value)
    surnames = []
    pos = 0
    while pos < len(value):
        match = _INVERTED.match(value, pos)
        if match is None:
            break
        surnames.append(match.group(1))
        pos = match.end()
        while pos < len(value) and value[pos - 1] == " ":
            pos -= 1  # an initial may have taken the space that starts the gap
        if pos == len(value):
            break
        gap = _AUTHOR_GAP.match(value, pos)
        if gap is None or gap.end() == pos:
            break
        pos = gap.end()
    if surnames and pos >= len(value):
        return surnames, surnames[0], et_al
    if re.search(r"[0-9\"\u201c\u201d]", value):
        return None  # a title or a journal, not an author list
    given_first = _given_first(value.rstrip("."))
    if given_first and len(given_first) > 1:
        return given_first, given_first[0], et_al
    first = _FIRST_INVERTED.match(value)
    if first and first.group(2).strip(" .").casefold() not in ("inc", "ltd", "llc", "et al"):
        names = [first.group(1)]
        given = first.group(2)
        lead = re.split(r"\s(?:and|&)\s", given, maxsplit=1)
        rest = value[first.end():]
        others = [lead[1]] if len(lead) > 1 else []
        others += [part for part in re.split(r",\s*(?:and |& )?|\s(?:and|&)\s", rest) if part.strip()]
        names += [_last_name(other) for other in others]
        return names, names[0], et_al
    if re.search(r"[^\W\d_]{2,}\. ", value) or len(value.split()) > 15:
        return None  # more than one sentence is not an organization's name
    return [value.rstrip(".")], value.rstrip("."), et_al


def _plain_lead(body):
    """Authors that open an undated entry, `Lovelace, Ada. Title...`, with their end.

    An initial just before the title hides where the authors stop, so such an entry
    stays unread rather than being looked up under its publisher's name.
    """
    lead = _sentence_title(body, names=True)
    if not lead or len(lead) > 3000 or re.search(
            r"[0-9\"\u201c]|[^\W\d_]{2}\.[^\W\d_]", lead):
        return None  # digits, a quoted title, or sentences a PDF ran together
    lead_names = re.sub(r",? (?:editors?|translators?|eds?\.?)$", "", lead)
    plain = _ET_AL.sub("", lead_names)
    et_al = plain != lead_names
    # `B. Klaus, Robot Vision.` puts the title where a second author would be, so a
    # list of names must close with "and", or be initialled throughout.
    parts = re.split(r",\s*|\s(?=(?:and|&)\s)", plain)
    inverted = _FIRST_INVERTED.match(plain)
    surname_first = inverted and not re.match(r"[^\W\d_]\.", plain)
    others = parts[2:] if surname_first else parts[1:]
    if surname_first and not others and re.match(r"(?:The|A|An|On|In|Of|How|Why|What) ",
                                                 inverted.group(2)):
        return None  # `Daniel Bell, The Coming Society`
    if not et_al and others and not re.match(r"(?:and|&)\s", others[-1]) and not all(
            re.match(r"[^\W\d_]\.", part) for part in parts):
        return None
    names = _given_first(plain)
    if names:
        # One name may be an organization, which has no surname.
        return names, names[0] if len(names) > 1 else plain, et_al, len(lead)
    given = inverted.group(2).split() if inverted else []
    if not given or not all(word[0].isupper() or word in _PARTICLES or word in ("and", "&")
                            for word in given) or any(
            len(word.rstrip(".")) == 1 for word in given[:-1]):
        return None
    authors = _authors(plain)
    return (*authors, len(lead)) if authors else None


def _citation_keys(names, et_al):
    """The in-text spellings that name this author list."""
    parts = [_key(_name_tokens(name)) for name in names]
    if not all(parts):
        return set()
    keys = set()
    if not et_al:
        joined = ()
        for index, part in enumerate(parts):
            if index and index == len(parts) - 1:
                joined += ("&",)
            joined += part
        keys.add(joined)
    if et_al or len(parts) > 1:
        keys.add(parts[0] + ("et al",))
    return keys


def _entry(text, breaks=(), *, note=False, several=False):
    """Parse one reference entry; `normalized` is None when nothing can be looked up.

    A note may be prose (`See Smith (2020), who ...`), so its author must look like
    a bibliography author before the note is read as one reference.
    """
    entry = {"label": None, "keys": set(), "author": None, "year": None,
             "year_key": None, "normalized": None, "structured": False,
             "group": False, "initial": None, "several": False}
    start = 0
    label = _ENTRY_LABEL.match(text)
    if label:
        entry["label"] = next(group for group in label.groups() if group).lstrip("0")
        start = label.end()
    else:
        bullet = _BULLET.match(text)
        if bullet:
            start = bullet.end()
    body = re.sub(r"\s", " ", re.sub(r"(?<=[^\W\d_])-\n(?=[a-z])", "", text[start:]))
    title = None
    doubtful = False
    entry["several"] = several or _several_references(body[:3000], note=note)
    date = _ENTRY_DATE.search(body[:3000])
    if date and date.start() > 0:
        lead = body[:date.start()].strip()
        listed = not note or (
            re.match(rf"{_NAME}, [^\W\d_a-z]", lead)
            and re.match(r"[ .,:]*[^\sa-z.,:]", body[date.end():]))
        authors = _authors(lead) if listed else None
        if authors and not _BARE_START.search(authors[1]) and len(authors[1]) <= 200:
            names, entry["author"], et_al = authors
            entry["year_key"] = (date.group("paren") or date.group("plain")).casefold().replace(" ", "")
            entry["year"] = _year_value(entry["year_key"])
            entry["keys"] = _citation_keys(names, et_al)
            entry["structured"] = True
            entry["group"] = "," not in lead
            given = re.match(rf"{_NAME}, ([^\W\d_])", lead)
            entry["initial"] = given.group(1).casefold() if given else None
            rest = body[date.end():].lstrip(" .,")
            quoted = _quoted_title(rest, leading=True)
            title = quoted[0] if quoted else _sentence_title(rest)
    if not entry["structured"]:
        vancouver = _VANCOUVER.match(body)
        if vancouver:
            entry["author"] = re.match(_NAME, body).group().rsplit(" ", 1)[0]
            entry["year"] = vancouver.group("year")
            title = vancouver.group("title")
            last = re.search(r"[^\W_]*\.$", title)
            if last and (len(last.group()) < 3 or last.group()[:-1].casefold() in
                         _ABBREVIATIONS | _MAY_END_A_TITLE):
                title = None  # `the E. coli genome`, `Brown v. Board`
            entry["structured"] = True
        else:
            quoted = _quoted_title(body, leading=False)
            if quoted:
                title = quoted[0]
                doubtful = title is None
                lead = (re.match(rf"({_NAME}), [^\W\d_]", body)
                        or re.match(rf"(?:[^\W\d_]\.[ -]?)+({_NAME})(?=,| and | et al)", body))
                entry["author"] = lead.group(1) if lead else None
                years = set(re.findall(r"(?<![\w-])[12][0-9]{3}(?![\w-])", body[quoted[1]:]))
                entry["year"] = years.pop() if len(years) == 1 else None
                entry["structured"] = lead is not None
    if not entry["structured"] and title is None and not doubtful and not note:
        # `Ada Lovelace and Jan van Dyck. A title. Venue, 2016.`
        lead = _plain_lead(body)
        years = re.findall(r"(?<![\w:/.-])[12][0-9]{3}(?![\w-])", body[lead[3]:]) if lead else []
        title = _sentence_title(body[lead[3] + 1:].lstrip()) if years else None
        if title and _PUBLISHER.fullmatch(title.strip()):
            title = None  # the real title was read as part of the names
        # More names here mean the lead stopped early at an abbreviated one.
        if title is not None and not (re.search(r",? and ", title) and _given_first(title)):
            names, entry["author"], et_al, _ = lead
            entry["year"] = entry["year_key"] = years[-1]
            entry["keys"] = _citation_keys(names, et_al)
            given = re.match(rf"{_NAME}, ([^\W\d_])|(?=([^\W\d_]))", body)
            entry["initial"] = (given.group(1) or given.group(2)).casefold() if given else None
            entry["structured"] = True
        else:
            title = None
    title = _clean_title(title) if title else None
    offset = start
    locator, count = _entry_locators(
        text[offset:], {pos - offset for pos in breaks}, note=note)
    if entry["several"] or count > 1 or (locator is None and not (title and entry["structured"])):
        return entry
    normalized = locator.copy() if locator else _empty_normalized()
    normalized.update(title=title, author=entry["author"], year=entry["year"])
    entry["normalized"] = normalized
    return entry


_DATED = re.compile(rf"(?<![\w/.:-])(?:1[5-9]|20)[0-9]{{2}}[a-z]?(?![\w-])|\((?:{_UNDATED})\)")
_SAME_AS_ABOVE = re.compile(r"[-\u2013\u2014_]{2,}[.,]|\u2014[.,]")
_CONTINUES = re.compile(r"\s(?:of|on|in|the|a|an|for|to|by|with|from|at|de|der|von)$")
_MAY_START_ENTRY = re.compile(
    r"(?!(?:Retrieved|Accessed|Available|Published|Proceedings|Conference|Journal|Advances"
    r"|International|Transactions|Annual|Press|University|In)\b)"
    rf"(?:(?=[^\W\d_a-z]){_NAME}(?:,(?! ?[0-9])|\.| \()|[0-9]{{1,3}}[A-Z]\w*[. ]|[\"\u201c])")


def _starts_entry(line):
    if _ENTRY_LABEL.match(line) or _BULLET.match(line) or _SAME_AS_ABOVE.match(line):
        return True
    date = _ENTRY_DATE.search(line[:600])
    if not line[0].isalpha():
        return False
    if re.match(rf"{_NAME}, {_WORD_CHARS}[^.]{{0,200}}\. ?[\"\u201c]", line):
        return True
    if re.match(rf"{_NAME} [A-Z]{{1,3}}(?:, {_NAME} [A-Z]|\. [A-Z])|[^\W\d_a-z]{{3,}}, [A-Z]", line):
        return True  # `Lee K, Kim J. ...` or `SMITH, JOHN. ...`
    if not date or not date.start():
        return False
    lead = line[:date.start()].strip()
    return bool(_INVERTED.match(lead) or _FIRST_INVERTED.match(lead)
                or (date.group("paren") and lead.endswith(".") and "," not in lead))


def _entry_blocks(text, lines, mask):
    """Group section lines into entries, joining wrapped lines conservatively.

    Joining too little yields a visible unread fragment. Joining too much would
    hide an entry, so a line joins only when the previous one looks unfinished, or
    when the list labels its entries and this line has no label.
    """
    labelled = sum(bool(_ENTRY_LABEL.match(text[start:end])) for start, end, _ in lines[:60]) > 1
    blocks = []
    previous = None
    for start, end, _ in lines:
        line = text[start:end]
        if (mask[start:start + 1] == b"\x01" or not line.strip()
                or re.fullmatch(r"\s*(?:[0-9]{1,4}|[=-]{3,})\s*", line)
                or _HEADING.match(line) or _SECTION_NAME.fullmatch(line.strip())):
            previous = None
            continue
        joins = doubtful = wrapped = False
        stripped = (previous or "").rstrip()
        if previous is None:
            pass
        elif labelled:
            joins = not _ENTRY_LABEL.match(line) and len(blocks[-1][2]) < 12
        elif stripped[-1] in ",&" or stripped.endswith(" and"):
            joins = True
        elif stripped[-1] == "-" and line[0].islower():
            joins = wrapped = True
        elif (stripped[-1] in ";:-/" or _CONTINUES.search(stripped)) and not _starts_entry(line):
            joins = True
        elif not _starts_entry(line):
            tail = stripped.split()[-1]
            unfinished = stripped[-1] not in ".)" and not _BARE_START.match(tail)
            cut_locator = (_BARE_START.match(tail) is not None and stripped[-1] != "."
                           and len(line.split()) == 1)
            joins = line[0] in " \t" or unfinished or cut_locator
            if (joins and line[0] not in " \t" and _MAY_START_ENTRY.match(line)
                    and _DATED.search(line) and stripped[-1] not in "\"\u201d"
                    and _DATED.search(text, blocks[-1][0], blocks[-1][1])):
                # Two dated lines that may be two entries in a list without final
                # stops. A line that ended in a number was complete.
                joins = not stripped[-1].isdigit()
                doubtful = joins
        if joins and not doubtful and not wrapped:
            # Joined, yet it opens like an entry of its own after a dated one: say so.
            doubtful = bool(line[0].isalpha() and _starts_entry(line)
                            and _DATED.search(text, blocks[-1][0], blocks[-1][1]))
        if joins:
            blocks[-1][2].append(end)
            blocks[-1][3].append(blocks[-1][1])
            blocks[-1][4] |= doubtful
            blocks[-1][1] = end
        else:
            blocks.append([start, end, [end], [], False])
        previous = line
    return [(start, end, breaks, doubtful) for start, end, _, breaks, doubtful in blocks]


def _reference_sections(text, lines, mask):
    """Yield (heading line, first line, stop line) for each reference section."""
    def section_end(index, level):
        stop = index + 1
        while stop < len(lines):
            line = text[lines[stop][0]:lines[stop][1]]
            other = _HEADING.match(line)
            if mask[lines[stop][0]:lines[stop][0] + 1] != b"\x01" and (
                    (other and (not level or len(other.group(1)) <= level))
                    or _SECTION_END.fullmatch(line.strip())):
                break
            stop += 1
        return stop

    sections, passed_over = [], None
    index = 0
    while index < len(lines):
        start, end, _ = lines[index]
        heading = None if mask[start:start + 1] == b"\x01" else _SECTION_NAME.fullmatch(
            text[start:end].strip())
        if heading is None:
            index += 1
            continue
        level = len(heading.group("level") or "")
        if not level:
            # A contents page also prints a bare "References" line; a real list
            # is followed by something dated or locatable.
            following = []
            for a, b, _ in lines[index + 1:index + 12]:
                line = text[a:b].strip()
                if _HEADING.match(line) or _SECTION_NAME.fullmatch(line) or len(following) == 4:
                    break
                if line:
                    following.append(line)
            dated = sum(bool(re.search(r"\b(?:1[5-9]|20)[0-9]{2}\b", line)) for line in following)
            if dated < 2 and not any(_starts_entry(line) or _BARE_START.search(line)
                                     for line in following):
                passed_over = index
                index += 1
                continue
        stop = section_end(index, level)
        sections.append((index, index + 1, stop))
        index = stop
    if not sections and passed_over is not None:
        # Nothing looked like an entry, so list the lines as unread, not as absent.
        sections.append((passed_over, passed_over + 1, section_end(passed_over, 0)))
    return sections


def _references(text, lines, mask):
    entries = []
    for heading, first, stop in _reference_sections(text, lines, mask):
        for start, end, breaks, doubtful in _entry_blocks(text, lines[first:stop], mask):
            entry = _entry(text[start:end], [pos - start for pos in breaks], several=doubtful)
            entry.update(span=(start, end), claimed=False)
            entries.append(entry)
        _mark(mask, lines[heading][0], lines[stop - 1][2])
    return entries


def _footnote_definitions(text, lines, mask):
    definitions = {}
    index = 0
    while index < len(lines):
        start, end, _ = lines[index]
        match = None if mask[start:start + 1] == b"\x01" else re.match(
            r" {0,3}\[\^([A-Za-z0-9_-]{1,32})\]:", text[start:end])
        if match is None:
            index += 1
            continue
        after = index + 1
        while after < len(lines) and text[lines[after][0]:lines[after][1]].startswith(("\t", "    ")):
            after += 1
        stop = lines[after - 1][1]
        body = start + match.end()
        breaks = [line[1] - body for line in lines[index:after - 1]]
        entry = _entry(text[body:stop], breaks, note=True)
        entry.update(span=(start, stop), claimed=False, whole=False, locator=None)
        # A note may be prose with citations of its own. Those stay readable;
        # a note that is one reference is consumed whole.
        _mark(mask, start, body)
        if entry["normalized"] is not None:
            if entry["structured"] or not re.search(r"\s", text[body:stop].strip()):
                _mark(mask, body, stop)
                entry["whole"] = True
            else:
                entry["locator"] = (body, stop)
        definitions.setdefault(match.group(1), []).append(entry)
        index = after
    return definitions


def _new_record(text, kind, start, end, normalized=None, *,
                reason=None, definition=None, corridor=None):
    return {
        "kind": kind,
        "status": "ambiguous" if reason else "extracted",
        "reason": reason,
        "span": _span(start, end),
        "raw_citation_text": text[start:end],
        "normalized_citation": normalized if normalized is not None else _empty_normalized(),
        "definition_span": definition,
        "quote_span": None,
        "claim_corridor_span": corridor,
        "attachment_method": "paragraph" if corridor is not None else "none",
    }


def _named(token):
    """Whether a token reads as a name; `WHO` does, although `Who` does not."""
    key, original = token[:2]
    return original[0].isupper() and (
        key not in _NOT_NAMES or (len(original) > 1 and original.isupper()))


class _Scan:
    """One extraction: the text, its masks and the surfaces found so far."""

    def __init__(self, text):
        self.text = text
        self.lines = _lines(text)
        self.used = _code_mask(text, self.lines)
        self.entries = _references(text, self.lines, self.used)
        self.footnotes = _footnote_definitions(text, self.lines, self.used)
        self.starts, self.by_line = _paragraphs(text, self.lines)
        self.surfaces = []
        self.by_name = {}
        self.by_label = {}
        for entry in self.entries:
            if entry["label"] is not None:
                self.by_label.setdefault(entry["label"], []).append(entry)
            for key in entry["keys"]:
                self.by_name.setdefault(entry["year_key"], {}).setdefault(key, []).append(entry)

    def corridor(self, pos):
        return self.by_line[bisect_right(self.starts, pos) - 1]

    def emit(self, start, end, record):
        _mark(self.used, start, end)
        self.surfaces.append((start, end, record))

    def unread(self, kind, start, end):
        self.emit(start, end, _new_record(self.text, kind, start, end,
                                          reason="unsupported_syntax"))

    def defined(self, kind, start, end, options, *, literal=None):
        """A record for a surface whose details come from a definition elsewhere."""
        reason = (None if len(options) == 1 and options[0]["normalized"] is not None
                  else "missing_definition" if not options
                  else "multiple_definitions" if len(options) > 1
                  else "unsupported_definition")
        if len(options) == 1:
            # An entry that holds a second reference stays listed for its sake.
            entry = options[0]
            entry["claimed"] = not entry["several"] and (entry["normalized"] is not None or len(
                re.findall(rf"[(,] ?{_YEAR}\s?\)", self.text[slice(*entry["span"])])) < 2)
        if reason:
            record = _new_record(self.text, kind, start, end, literal, reason=reason)
        else:
            record = _new_record(
                self.text, kind, start, end, options[0]["normalized"].copy(),
                definition=_span(*options[0]["span"]),
                corridor=None if kind == "footnote" else self.corridor(start))
        self.emit(start, end, record)

    # --- Brackets: footnotes, numbers, citation keys and links ---------------

    def brackets(self):
        text, used = self.text, self.used
        for match in _CITEKEY.finditer(text):
            if (1 not in used[match.start():match.end()]
                    and not (match.group()[0] == "[" and text.startswith("(", match.end()))):
                self.unread("citekey", match.start(), match.end())
        pos = text.find("[")
        while pos >= 0:
            if not used[pos] and not _escaped(text, pos):
                pos = self._bracket(pos)
            else:
                pos += 1
            pos = text.find("[", pos)
        for entry in (entry for options in self.footnotes.values() for entry in options):
            # The note's marker already carries its locator; do not list it twice.
            if entry["claimed"] and entry["locator"]:
                found = _BARE_START.search(text, *entry["locator"])
                while found:
                    end = max(_bare_token(text, found.start(), entry["locator"][1])[2], found.end())
                    _mark(used, found.start(), end)
                    found = _BARE_START.search(text, end, entry["locator"][1])

    def _bracket(self, pos):
        text = self.text
        note = _FOOTNOTE.match(text, pos)
        if note:
            self.defined("footnote", pos, note.end(), self.footnotes.get(note.group(1), []))
            return note.end()
        label = _BRACKET.match(text, pos)
        close = self._destination_end(label.end()) if label and text.startswith(
            "(", label.end()) else None
        destination = text[label.end() + 1:close].strip() if close is not None else ""
        destination = re.sub(r"\s+(?:\"[^\"]*\"|'[^']*')$", "", destination)
        if re.search(r"\s", destination) and destination[0] != "<":
            destination = ""  # `[4](Smith, 2020)` is two citations, not a link
        numeric = None if destination else _NUMERIC.match(text, pos)
        detail = None if destination else numeric or _NUMERIC_DETAIL.match(text, pos)
        if (detail and text.startswith(":", detail.end())
                and not text[text.rfind("\n", 0, pos) + 1:pos].strip()
                and _LINK_TARGET.match(text, detail.end())):
            return detail.end()  # `[4]: https://...` defines a link
        if detail and not numeric:
            self.unread("numeric", pos, detail.end())
            return detail.end()
        if numeric:
            parts = list(_NUMERIC_PART.finditer(text, pos + 1, numeric.end() - 1))
            for part in parts:
                start, end = ((pos, numeric.end()) if len(parts) == 1
                              else (part.start(), part.end()))
                if part.group().isalnum() or part.group()[0].isalpha():
                    self.defined("numeric", start, end,
                                 self.by_label.get(part.group().lstrip("0"), []))
                else:
                    self.unread("numeric", start, end)
            _mark(self.used, pos, numeric.end())
            return numeric.end()
        if label is None:
            return pos + 1
        if not destination:
            self.surfaces.append((pos, label.end(), None))  # blocks quote association only
            return pos + 1
        end = close + 1
        if pos and text[pos - 1] == "!" and not _escaped(text, pos - 1):
            self.emit(pos, end, None)
            return end
        if destination.startswith("<") and destination.endswith(">"):
            destination = destination[1:-1]
        normalized = _locator(destination)
        if normalized is not None and label.group()[1:-1].strip():
            self.emit(pos, end, _new_record(text, "markdown_link", pos, end, normalized,
                                            corridor=self.corridor(pos)))
        elif _BARE_START.match(destination):
            self.unread("markdown_link", pos, end)
        else:
            _mark(self.used, label.end(), end)  # a local link; its label is still prose
            self.surfaces.append((pos, end, None))
            return pos + 1
        return end

    def _destination_end(self, opener):
        depth = 0
        for pos in range(opener, min(len(self.text), opener + 2200)):
            ch = self.text[pos]
            if ch == "\n" or self.used[pos]:
                return None
            if ch == "(":
                depth += 1
                if depth > 4:
                    return None
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return pos
        return None

    # --- Bare DOIs and URLs --------------------------------------------------

    def locators(self):
        text, used = self.text, self.used
        pos = 0
        while True:
            match = _BARE_START.search(text, pos)
            if match is None:
                return
            pos = match.start()
            if used[pos]:
                pos += 1
                continue
            _, token, stop = _bare_token(text, pos, len(text))
            masked = used.find(1, pos, stop)
            token_start = stop if not token else text.index(token, pos)
            end = token_start + len(token)
            if masked >= 0:
                stop = max(masked, pos + 1)
                end = min(end, stop)
            kind = "url" if text[pos:pos + 4].lower() == "http" else "doi"
            # A PDF can glue a note number to a URL (`2https://...`) or break one
            # just before `doi.org/`; both still leave a whole locator.
            before = text[pos - 1:pos]
            boundary = not _escaped(text, pos) and (
                not before or (kind == "url" and before.isdigit())
                or text[max(0, pos - 8):pos].casefold() == "doi.org/"
                or not (before.isalnum() or before in "_/"))
            normalized = _locator(token) if boundary and masked < 0 else None
            if text[max(0, pos - 5):pos].casefold() in ('src="', "src='"):
                self.emit(pos, max(end, pos + 1), None)
            elif normalized is not None:
                self.emit(pos, end, _new_record(text, kind, pos, end, normalized,
                                                corridor=self.corridor(pos)))
            elif end > pos:
                self.unread(kind, pos, end)
            pos = max(stop, pos + 1)

    # --- Author-year citations -----------------------------------------------

    def author_years(self):
        text, used = self.text, self.used
        closers = {"(": ")", "[": "]"}
        pairs, stack = {}, []
        tokens = [m for m in _SCAN_TOKEN.finditer(text) if not used[m.start()]]
        for match in tokens:
            value = match.group()
            if value in closers:
                stack.append(match.start())
            elif value in ")]":
                if stack and closers[text[stack[-1]]] == value:
                    pairs[stack.pop()] = match.start()
            elif value[0] == "\n":
                stack = []
        stack, groups, self.bracketed = [], {}, []
        for match in tokens:
            value = match.group()
            if value in closers:
                if match.start() in pairs:
                    stack.append(match.start())
            elif value in ")]":
                if stack and pairs[stack[-1]] == match.start():
                    stack.pop()
            elif value[0] != "\n" and stack:
                self._year(match, stack, groups)
                self.bracketed.append((match.start(), match.end(), stack[-1], pairs[stack[-1]]))
        for opener, found in groups.items():
            self._emit_group(opener, pairs[opener], found)

    def _year(self, match, stack, groups):
        text = self.text
        opener = stack[-1]
        found = groups.setdefault(opener, [])
        start, end = match.span()
        if re.match(r"\s?[\u2013-]\s?[0-9]{2,4}(?![0-9])", text[end:end + 8]):
            return  # a span of years
        years = [value.casefold().replace(" ", "") for value in
                 (match.group("second"), match.group("first"), match.group("undated")) if value]
        inside = text[opener + 1:start]
        if found and _SAME_AUTHOR.fullmatch(text[found[-1]["end"]:start]):
            left_end, narrative = found[-1]["left_end"], found[-1]["narrative"]
            follows = True
        else:
            follows = False
            narrative = not inside.strip()
            left_end = opener if narrative else start
        if follows and not found[-1]["narrative"]:
            floor = opener + 1
        elif narrative:
            floor = stack[-2] + 1 if len(stack) > 1 else 0
        else:
            floor = opener + 1
        floor = max(floor, left_end - 250, self.corridor(left_end)["start"])
        blocked = self.used.rfind(1, floor, left_end)
        floor = max(floor, blocked + 1)
        while 0 < floor < left_end and text[floor - 1].isalnum() and text[floor].isalnum():
            floor += 1  # never start inside a word
        left = text[floor:left_end]
        if left.rstrip()[-1:] in (";", ":"):
            return
        tokens = _name_tokens(left, floor)
        name_start, options, author = self._match(tokens, years, narrative)
        if name_start is None:
            rest = text[end:end + 80].lstrip()[:1]
            if rest not in (",", ";", ":", ")", "]"):
                return
            name_start, author = self._looks_named(tokens, left, floor, narrative)
            if name_start is None:
                return
        found.append({"start": name_start, "end": end, "left_end": left_end,
                      "year_start": start, "narrative": narrative, "follows": follows,
                      "options": options, "author": author, "year": _year_value(years[-1])})

    def _match(self, tokens, years, narrative):
        """The longest run of names, ending at the year, that a reference uses."""
        for year in years:
            names = self.by_name.get(year)
            if not names:
                continue
            for index in range(max(0, len(tokens) - 40), len(tokens)):
                key = tokens[index][0]
                if key in (",", "&", "et al"):
                    continue
                options = names.get(_key(tokens[index:]))
                if not options or not self._certain(tokens, index, narrative, options):
                    continue
                return tokens[index][2], options, options[0]["author"]
        return None, [], None

    def _certain(self, tokens, index, narrative, options):
        """Whether what precedes the matched names leaves no doubt they are all of them.

        Anything not known to be harmless makes the citation unmatched: a writer then
        checks it by hand, where a wrong match would tell them it had been checked.
        """
        initials = {entry["initial"] for entry in options}
        start, end = tokens[index][2:]
        given = (re.search(r"([^\W\d_])\.\s*(?:[^\W\d_]\.[\s-]*){0,4}$", self.text[max(0, start - 30):start])
                 or re.match(r",\s*([^\W\d_])\.", self.text[end:end + 8]))
        if given and None not in initials and given.group(1).casefold() not in initials:
            return False
        if not index:
            return True
        group = any(entry["group"] for entry in options)
        key, original = tokens[index - 1][:2]
        before = tokens[index - 2] if index > 1 else None
        if key == "et al" or (key in _PARTICLES and original[0].islower()):
            return False
        if key == "&":
            return original.casefold() == "and" and narrative and (
                before is None or before[0][0].isalpha() and before[0] != "et al"
                and not _named(before))
        if key == ",":
            if not _named(before):
                return True
            # `In Paris, Smith (2019)` is safe; `Jones, Smith (2019)` is not.
            run = index - 2
            while run and _named(tokens[run - 1]):
                run -= 1
            joined = any(token[0] in ("&", "et al") for token in tokens[index:])
            return bool(narrative and not joined and run
                        and tokens[run - 1][0] in _NOT_NAMES)
        if key in _JOINERS and before and _named(before):
            # `(Ministry of Health, 2019)`, but `Critics of Smith (2019)` names Smith.
            return not group and (key not in ("of", "for") or (narrative and index == 2))
        if _named(tokens[index - 1]):
            # `Mary Smith (2019)` fits `Smith, M.`; `National Health` is not `Health`.
            run = index - 1
            while run and _named(tokens[run - 1]):
                run -= 1
            return not group and tokens[run][0][0] in initials
        return True

    @staticmethod
    def _looks_named(tokens, left, floor, narrative):
        """Start and literal name of a citation-like run, or (None, None)."""
        if not narrative and re.search(r"[\"\u201d*_]\s*,?\s*$", left):
            return floor, None  # cited by title
        if not tokens:
            return None, None
        index = len(tokens)
        listed = False
        while index:
            key, original, _, _ = tokens[index - 1]
            if key in ("&", "et al"):
                listed = True
            elif key == ",":
                if not listed:
                    break
            elif original[0].isupper():
                if not _named(tokens[index - 1]):
                    break
            elif not (index < len(tokens) and (key in _PARTICLES or (
                    key in _JOINERS and index > 1 and tokens[index - 2][1][0].isupper()))):
                break
            index -= 1
        run = tokens[index:]
        while run and (run[0][0] in (",", "&", "et al") or (
                run[0][0] in _JOINERS and run[0][0] not in _PARTICLES)):
            run = run[1:]
        if not any(token[1][0].isupper() for token in run):
            # `(hooks, 1994)`: an uncapitalized name counts only when it stands alone.
            whole = [token for token in tokens if token[0] != ","]
            if (narrative or len(whole) != 1 or whole[0][0] in _NOT_NAMES
                    or not left.rstrip().endswith(",")):
                return None, None
            run = whole
        name = []
        for token in run:
            if token[0] in (",", "&", "et al"):
                break
            name.append(re.sub("['\u2019]s?$", "", token[1]))
        start = run[0][2]
        while start > floor and left[start - floor - 1].isalnum():
            start -= 1  # `3M`
        name[:1] = [left[start - floor:run[0][2] - floor] + word for word in name[:1]]
        return start, " ".join(name)[:200]

    def _emit_group(self, opener, closer, found):
        text = self.text
        for index, item in enumerate(found):
            start = item["year_start"] if item["follows"] else item["start"]
            end = item["end"]
            if len(found) == 1:
                tail = text[end:closer]
                clean = (_AFTER_YEAR.fullmatch(tail) and not _BARE_START.search(tail)
                         and 1 not in self.used[end:closer + 1])
                if item["narrative"]:
                    if clean:
                        end = closer + 1
                elif clean and _SIGNAL.fullmatch(text[opener + 1:start]):
                    start, end = opener, closer + 1
            if 1 in self.used[start:end]:
                # Nested inside an outer citation that was already recorded.
                start = item["year_start"]
                if 1 in self.used[start:end]:
                    continue
            literal = _empty_normalized()
            literal["author"], literal["year"] = item["author"], item["year"]
            self.defined("author_year", start, end, item["options"], literal=literal)

    def leftovers(self):
        """The safety net: list every bracketed year that nothing above recorded.

        It does not parse names. Only a bracket that is plainly a date or a prose
        aside is let go, so a form the rules above miss is still shown as unread.
        """
        text, used = self.text, self.used
        for start, end, opener, closer in self.bracketed:
            if used[start] or self._plain_date(start, opener, closer):
                continue
            if 1 not in used[opener:closer + 1] and closer - opener < 300:
                start, end = opener, closer + 1
            elif 1 in used[start:end]:
                end = used.index(1, start, end)
            self.unread("author_year", start, end)

    def _plain_date(self, start, opener, closer):
        text = self.text
        first = max(text.rfind(";", opener, start), opener) + 1
        last = text.find(";", start, closer)
        part = text[first:last if last >= 0 else closer]
        words = re.findall(r"[^\W\d_]+", re.sub(_UNDATED, "", part))
        if not words:
            if re.fullmatch(r"\s*[12][0-9]{3}\s?[\u2013-]\s?[0-9]{2,4}\s*", part):
                return True  # `(1939-1945)`
            if first > opener + 1:
                return False
            before = re.search(r"([^\W\d_]+)[*_\"\u201d\u2019']{0,3}\s?$", text[max(0, opener - 40):opener])
            return before is None or before.group(1).casefold() in _DATE_WORDS
        if all(word.casefold() in _DATE_WORDS and (len(word) == 1 or not word.isupper()
                                                  or word in ("AD", "CE", "BC", "BCE"))
               for word in words):
            return True
        return (len(words) > 2 and not re.search("[\"\u201c*_]", part)
                and not any(word[0].isupper() and word.casefold() not in _DATE_WORDS
                            for word in words))

    # --- Entries no citation reached -----------------------------------------

    def unclaimed(self):
        notes = [entry for options in self.footnotes.values() for entry in options
                 if entry["whole"]]
        for entry in self.entries + notes:
            if entry["claimed"]:
                continue
            start, end = entry["span"]
            normalized = entry["normalized"]
            self.surfaces.append((start, end, _new_record(
                self.text, "reference", start, end,
                normalized.copy() if normalized else None,
                reason=None if normalized else "unsupported_definition")))


def _quotes(text, lines, used):
    """Paired quotation marks within one paragraph, as (start, end, close end)."""
    quotes = []
    opened = None
    for start, end, _ in lines:
        if not text[start:end].strip(" \t"):
            opened = None
            continue
        for match in re.finditer("[\"\u201c\u201d]", text[start:end]):
            pos = start + match.start()
            if used[pos] or _escaped(text, pos):
                continue
            ch = match.group()
            if ch == "\u201c" and (opened is None or text[opened] == ch):
                opened = pos
            elif opened is not None and ch == {'"': '"', "\u201c": "\u201d"}[text[opened]]:
                if pos > opened + 1:
                    quotes.append((opened + 1, pos, pos + 1))
                opened = None
            elif opened is None and ch == '"' and not (pos and text[pos - 1].isdigit()):
                opened = pos
    return quotes


def _associate_quotes(text, surfaces, quotes):
    surfaces.sort(key=lambda surface: (surface[0], surface[1]))
    quote_ends = [end for _, _, end in quotes]
    records = []
    group_start = 0
    for index, (start, end, record) in enumerate(surfaces):
        if index and any(ch not in _CLUSTER_GAP for ch in
                         text[surfaces[index - 1][1]:start]):
            group_start = index
        next_cluster = (index + 1 < len(surfaces)
                        and all(ch in _CLUSTER_GAP
                                for ch in text[end:surfaces[index + 1][0]]))
        if record is None:
            continue
        if (record["status"] == "extracted" and group_start == index
                and not next_cluster):
            quote_index = bisect_right(quote_ends, start) - 1
            if quote_index >= 0:
                quote_start, quote_end, close_end = quotes[quote_index]
                if all(ch in " \t" for ch in text[close_end:start]):
                    record["quote_span"] = _span(quote_start, quote_end)
        records.append(record)
    return records


def extract_citations(text: str, *, media_type: str = "text/markdown") -> dict:
    """Return recognized and unread citation surfaces with associated quote spans."""
    if not isinstance(text, str):
        raise TypeError("text must be str")
    if not isinstance(media_type, str):
        raise TypeError("media_type must be str")
    if len(text) > 1_000_000:
        raise CitationExtractionError("text exceeds extraction limit")
    if "\r" in text or any(0xD800 <= ord(ch) <= 0xDFFF for ch in text):
        raise CitationExtractionError("text must be LF-normalized Unicode scalar content")
    result = {"schema_version": 2, "grammar": GRAMMAR,
              "status": "no_matches", "coverage": "admitted_syntax_only",
              "citations": []}
    if media_type not in ("text/plain", "text/markdown"):
        result["status"] = "unsupported_format"
        return result
    if not text:
        return result
    scan = _Scan(text)
    quotes = _quotes(text, scan.lines, scan.used)
    scan.brackets()
    scan.locators()
    scan.author_years()
    scan.leftovers()
    scan.unclaimed()
    result["citations"] = _associate_quotes(text, scan.surfaces, quotes)
    if result["citations"]:
        result["status"] = "recognized_surfaces"
    return result
