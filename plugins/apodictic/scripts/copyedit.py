#!/usr/bin/env python3
"""copyedit — Voice-Aware Copyedit: style-sheet harvest, the item gate, picks and CriticMarkup export.

`validate.py copyedit <run_folder|queries_file> [--strict]` delegates here. The tool never edits the
manuscript. The pass writes `apodictic.copyedit_item.v1` items (queries, mechanical `suggest` fixes,
one-sentence `rewrite`s); the author's answers build a voice ledger (`apodictic.voice_ledger.v1`) and
style decisions (`apodictic.style_decision.v1`) in `[Project]_Style_Sheet.md`; the author's picks
(`apodictic.copyedit_picks.v1`) export to a CriticMarkup copy. See docs/voice-aware-copyediting.md.

  harvest     `copyedit.py harvest <snapshot> [--json]` inventories the competing forms a
              copyeditor would query: closed / hyphenated / open compounds (email, e-mail, e mail),
              mid-sentence capitalization variants (god, God), -ise/-ize and -our/-or pairs. Counts
              and paragraph loci only; it proposes nothing and changes nothing.
  export      `copyedit.py export <run_folder|queries_file>` writes
              `[Project]_Copyedit_Export_[runlabel].md`: the snapshot with each picked replacement
              marked in CriticMarkup. It refuses while the gate has an ERROR.

  E1 schema       a copyedit_item, voice_ledger, style_decision or copyedit_picks block fails its
                  schema; duplicate ids; an id whose P<paragraph> is not its first span's paragraph;
                  a disposition with the wrong shape (a query carries `instances` and no replacement
                  text at level 1-2; a suggest or rewrite carries `span`, `original`, `replacement`
                  at level 3-4); a query-only kind offered as a fix.
  E2 provenance   an `original` is not the snapshot's UTF-8 bytes at its offsets, the offsets split a
                  code point, or the span crosses a paragraph break.
  E3 ledger guard an item re-raises or changes a form under an enforceable author entry (book,
                  chapter, paragraph range, instance); or it touches an inferred or declared
                  (speaker/zone-scoped) entry or a marked quotation without the possible-voice label:
                  the entry's id in `ledger_refs`, or the zone in `zone`. A fix may keep a settled
                  form inside its span unchanged; a fix is judged by its paragraph, so a span that
                  cuts into an occurrence or merges text into one changes the form.
  E4 shape        a replacement equal to its original, holding a line break, or emptying its paragraph.
  E5 size cap     a `suggest` changes more than three tokens or touches more than one sentence; a
                  `rewrite` comes from a kind other than clarity / stepped_on_move, touches more
                  than one sentence (two only when it merges them into one), adds more than two content
                  words found nowhere in its paragraph, or grows past max(1.5x, +4) words; a
                  `reason` quotes more than three words that are not in the snapshot or the item's
                  own replacement or original. Quotations of every style, hard-wrapped ones too,
                  come from replacement_prose's shared finder and compare with whitespace collapsed.
  E6 style sheet  a consistency / style_sheet fix whose `style_ref` names no style decision, or whose
                  replacement is not the decision's choice; a proposed decision may carry only one
                  level-3 worked suggestion; a fix of any kind that removes a confirmed choice or
                  brings back one of its variants.
  E7 selection    a pick names an unknown item or a query, or the picks for a paragraph overlap,
                  empty it, or together change a form an enforceable author entry settled or go
                  against a confirmed style decision (each pick passing E3/E6 alone). Bulk rules take level-4 fixes only, and labelled (possible-voice) items
                  only when the rule opts in. Once picks bind the items, E3's ledger checks and E6
                  bind only the items the picks apply: a rejected or unpicked fix the author then
                  stetted does not block the accepted ones.
  E8 no mutation  the snapshot's or the Copyedit_Queries file's sha256 differs from the picks
                  binding, or the export is not the snapshot plus exactly the picked replacements in
                  CriticMarkup.
  W2 drafted prose  best-effort: a `reason` that scripts an event or offers replacement lines of two
                  or more words ("Try: '...'", "Have her ...") through the shared replacement_prose
                  lint (firewall audit D11). Replacement text goes in `replacement`; a phrase that
                  quotes the item's own replacement or original is exempt. ERROR under --strict.
  W1 never-flag   best-effort: an item whose reason names a never-flag rule (split infinitive,
                  sentence-final preposition, sentence-initial conjunction, singular they, fragment,
                  contraction). The real guard is the list in the pass prompt. ERROR under --strict.

Paragraphs are the snapshot's blank-line-separated blocks, numbered from 1; a block starting with
`# ` starts a chapter. Offsets are UTF-8 byte offsets over the snapshot.

  copyedit.py copyedit <run_folder|queries_file> [--strict]
  copyedit.py harvest <snapshot> [--json]
  copyedit.py export <run_folder|queries_file>
  copyedit.py --self-test

Exit: 0 clean / WARN-only, 1 ERROR (or WARN under --strict), 2 usage.
"""
import difflib
import glob
import hashlib
import json
import os
import re
import sys
import unicodedata

try:
    import apodictic_artifacts as art
except ImportError:
    art = None
try:
    from replacement_prose import scan_quoted as _rp_scan
except ImportError:
    _rp_scan = None
from replacement_prose import blockquote_lines, find_quotes, quote_norm as _quote_norm, soft_flat

_ITEM_SCHEMA = "apodictic.copyedit_item.v1"
_LEDGER_SCHEMA = "apodictic.voice_ledger.v1"
_DECISION_SCHEMA = "apodictic.style_decision.v1"
_PICKS_SCHEMA = "apodictic.copyedit_picks.v1"
_QUERIES_GLOB = "*_Copyedit_Queries_*.md"
_STYLE_GLOB = "*_Style_Sheet.md"
_ENFORCEABLE = re.compile(r"^(book|chapter:\d+|paragraphs:\d+-\d+|instance:P\d+\.\d+)$")
_MECHANICAL = {"spelling", "consistency", "punctuation_mechanics", "word_confusion", "style_sheet"}
_REWRITE_KINDS = {"clarity", "stepped_on_move"}
_SUGGEST_TOKENS = 3
# A rewrite reorders, tightens or disambiguates what is there; it does not add content (D2).
_REWRITE_NEW_WORDS = 2        # content words absent from the original's paragraph
_REWRITE_GROWTH = (1.5, 4)    # at most max(1.5 x the original's words, original + 4)
_REASON_QUOTE_WORDS = 3       # a quoted passage longer than this must come from the snapshot
_REASON_EMPHASIS = re.compile(r"\*([^*\n]+)\*")  # an emphasized passage; quotations: find_quotes()
_FUNCTION_WORDS = frozenset("""
a about above after again against all am an and any are as at be because been before being below
between both but by can could did do does doing down during each either else ever few for from
further had has have having he her here hers herself him himself his how i if in into is it its
itself just let me more most my myself neither no nor not now of off on once only or other ought
our ours ourselves out over own same shall she should so some such than that the their theirs them
themselves then there these they this those through to too under until up upon us very was we were
what when where which while who whom whose why will with would yet you your yours yourself
yourselves one ones also still even rather quite though although whether
""".split())
_CRITIC_SIGILS = ("{~~", "~>", "~~}", "{--", "--}", "{++", "++}", "{>>", "<<}", "{==", "==}")
_NEVER_FLAG = (
    ("split infinitive", r"split(?:ting)?\s+(?:an?\s+|the\s+)?infinitive"),
    ("sentence-final preposition", r"(?:end|ends|ending)\s+(?:a\s+sentence\s+|the\s+sentence\s+)?(?:with|in|on)\s+a\s+preposition"),
    ("sentence-initial conjunction", r"(?:begin|begins|beginning|start|starts|starting|open|opens|opening)\s+(?:a\s+sentence\s+|the\s+sentence\s+)?with\s+(?:a\s+)?(?:conjunction|['\"]?(?:and|but|or|so)\b)"),
    ("singular they", r"singular\s+['\"]?they"),
    ("fragment", r"\b(?:sentence\s+)?fragment\b"),
    ("contraction", r"\bcontractions?\b"),
)


# ------------------------------------------------------------------ snapshot geometry

def paragraphs(data):
    """[(start_byte, end_byte, chapter)] for each blank-line-separated block of `data` (bytes)."""
    out, chapter = [], 0
    start = end = None
    for m in re.finditer(rb"[^\n]*(?:\n|$)", data):
        line = m.group(0).rstrip(b"\r\n")
        if not line.strip():
            if start is not None:
                out.append((start, end, chapter))
                start = None
            continue
        if start is None:
            start = m.start()
            heading = line.removeprefix(b"\xef\xbb\xbf") if start == 0 else line
            if heading.startswith(b"# "):
                chapter += 1
        end = m.start() + len(line)
    if start is not None:
        out.append((start, end, chapter))
    return out


def paragraph_of(paras, start, end):
    """1-based paragraph number holding [start, end), or None if it crosses a block boundary."""
    for n, (a, b, _ch) in enumerate(paras, 1):
        if a <= start and end <= b:
            return n
    return None


# A character that attaches to the one before it changes the rendered form ("cafe" + U+0301 reads
# "café"): any combining mark (category M), the zero-width joiner and non-joiner, and the variation
# selectors. Classified by category, so marks in every script count.
_JOINERS = frozenset("\u200c\u200d")


def _attaches(ch):
    o = ord(ch)
    return (unicodedata.category(ch).startswith("M") or ch in _JOINERS
            or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF)


# Every character str.splitlines() breaks on: Word and other exports honour them as line breaks.
_LINE_BREAKS = "\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029"


def _form_spans(text, form):
    """(start, end) of each whole-word occurrence of `form`, in either Unicode normalization.

    An occurrence followed by an attaching character (`_attaches`), or preceded by a joiner,
    is a different rendered form and does not count.
    """
    alts = sorted({unicodedata.normalize(nf, form) for nf in ("NFC", "NFD")}, key=len, reverse=True)
    spans = []
    for m in re.finditer(r"(?<![\w\u200c\u200d])(?:%s)(?!\w)" % "|".join(map(re.escape, alts)), text):
        if m.end() < len(text) and _attaches(text[m.end()]):
            continue
        spans.append(m.span())
    return spans


def _blank(text):
    """True when `text` shows nothing: whitespace, format characters (ZWSP, BOM) or lone marks."""
    return all(ch.isspace() or unicodedata.category(ch) in ("Cc", "Cf", "Mn", "Me") for ch in text)


def _count(text, form):
    return len(_form_spans(text, form))


def _local(snapshot, para, s, e):
    """(paragraph text, start, end) for byte span [s, e) as character offsets into its paragraph."""
    a, b, _ = para
    return (snapshot[a:b].decode("utf-8"), len(snapshot[a:s].decode("utf-8")),
            len(snapshot[a:e].decode("utf-8")))


def _form_change(block, ls, le, repl, form):
    """(touches, changed) for replacing block[ls:le] with `repl` against `form`'s occurrences.

    `touches`: the span overlaps an occurrence, or the paragraph's count of the form moves.
    `changed`: the span cuts into an occurrence, or the count moves.
    """
    occ = _form_spans(block, form)
    overlap = [(x, y) for x, y in occ if x < le and ls < y]
    partial = any(not (ls <= x and y <= le) for x, y in overlap)
    moved = _count(block[:ls] + repl + block[le:], form) != len(occ)
    return bool(overlap) or moved, partial or moved


def _scope_covers(scope, para_no, chapter, item_id):
    if scope == "book":
        return True
    kind, _, arg = scope.partition(":")
    if kind == "chapter":
        return chapter == int(arg)
    if kind == "paragraphs":
        lo, hi = (int(x) for x in arg.split("-"))
        return lo <= para_no <= hi
    if kind == "instance":
        return item_id == arg
    return True  # speaker / zone: declared, cannot be narrowed mechanically


def _tokens(text):
    return re.findall(r"\w+(?:['’-]\w+)*|[^\w\s]", text)


def _changed_tokens(a, b):
    ops = difflib.SequenceMatcher(a=_tokens(a), b=_tokens(b), autojunk=False).get_opcodes()
    return sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in ops if op != "equal")


def _content_words(text):
    return {w for w in (t.lower().strip("'’") for t in _tokens(text))
            if w and w[0].isalnum() and w not in _FUNCTION_WORDS}


def _words(text):
    return [t for t in _tokens(text) if t[0].isalnum()]


_SENTENCE_FINAL = frozenset(".!?…。！？‼⁇⁈⁉．｡")
# Chinese and Japanese end a sentence with no space after it: these always break, and ‼⁇⁈⁉ break
# unspaced when CJK text precedes them.
_IDEOGRAPHIC_FINAL = frozenset("。！？．｡")
_CJK_FINAL = frozenset("‼⁇⁈⁉")


def _is_cjk(ch):
    o = ord(ch)
    return (0x3040 <= o <= 0x30FF or 0x3400 <= o <= 0x4DBF or 0x4E00 <= o <= 0x9FFF
            or 0xAC00 <= o <= 0xD7AF or 0xF900 <= o <= 0xFAFF or 0xFF66 <= o <= 0xFF9F
            or 0x20000 <= o <= 0x3FFFF)
# Opening quotes and brackets a sentence may begin with ("«", "„", "(").
_OPENERS = "([{\"'“‘„‚«‹「『（"


def _closes(ch):
    """True for a quote or bracket that may follow sentence-final punctuation before the break.

    By Unicode category (Pe close, Pf final quote, Pi initial quote), so », ›, 」, 』 and ） count
    with ” and ’; Pi is included because German „…“ and »…« close with an initial-quote character.
    Counting a doubtful closer adds a boundary, which makes E5 stricter, never looser.
    """
    return ch in "\"'" or unicodedata.category(ch) in ("Pe", "Pf", "Pi")


def _boundaries(text):
    """(start, closed, end) of each sentence break: start after the final punctuation, closed after any
    closing quotes or brackets, end after the space. An ideographic stop (。！？．) needs no space."""
    i, n = 0, len(text)
    while i < n:
        if text[i] in _SENTENCE_FINAL:
            j = i + 1
            while j < n and text[j] in _SENTENCE_FINAL:
                j += 1
            start = j
            while j < n and _closes(text[j]):
                j += 1
            k = j
            while k < n and text[k].isspace():
                k += 1
            run = text[i:start]
            unspaced = (any(c in _IDEOGRAPHIC_FINAL for c in run)
                        or (i > 0 and _is_cjk(text[i - 1]) and any(c in _CJK_FINAL for c in run)))
            if k > j or (unspaced and j < n):
                yield start, j, k
                i = k
                continue
            i = j
        else:
            i += 1
# Abbreviation periods that do not end a sentence. Matching is exact and case-sensitive, and a
# miss counts a boundary, so a doubtful period makes E5 stricter, never looser.
_TITLES = frozenset("Mr Mrs Ms Mx Dr St Prof Rev Fr Mt Gen Capt Lt Col Sgt Hon Messrs".split())
_NEVER_FINAL = frozenset("e.g i.e vs cf viz".split())
# These can also close a sentence, so they hold only before a lowercase word or a digit.
_MAYBE_FINAL = frozenset("etc al Jr Sr approx".split())
_INITIAL_RE = re.compile(r"[A-Z]\.")
_ACRONYM_RE = re.compile(r"(?:[A-Za-z]\.)+[A-Za-z]")


def _abbreviation_at(text, start, closed, end):
    """True when the break at [start, end) follows an abbreviation period rather than a sentence end.

    `closed` is where any closing quotes after the period stop; a closer means the sentence ended.
    """
    if text[start - 1] != "." or closed != start:
        return False
    token = text[:start].split()[-1].lstrip(_OPENERS + "—–-")
    word, nxt = token[:-1], text[end:end + 1]
    if word in _TITLES or word in _NEVER_FINAL:
        return True
    if len(word) == 1 and word.isupper():
        # A run of initials ("J. R. Smith"); a lone capital ("Plan B. Then") still ends a sentence.
        before, after = text[:start - 2].split(), text[end:].split()
        return bool(after and _INITIAL_RE.fullmatch(after[0])
                    or before and _INITIAL_RE.fullmatch(before[-1].lstrip(_OPENERS + "—–-")))
    if word in _MAYBE_FINAL or _ACRONYM_RE.fullmatch(word):
        return nxt.islower() or nxt.isdigit()
    return False


def _sentences(text):
    text = text.strip()
    count, start = 0, 0
    for brk, closed, end in _boundaries(text):
        if _abbreviation_at(text, brk, closed, end):
            continue
        count += bool(text[start:brk].strip())
        start = end
    return count + bool(text[start:].strip())


def _labelled(obj):
    return bool(obj.get("ledger_refs")) or obj.get("zone") != "narration"


# ------------------------------------------------------------------ parsing

def _blocks(text, btype, schema_id):
    out = []
    if art is None:
        return out
    schema = art.load_schema(schema_id)
    idx = 0
    for bt, obj, jerr in art.parse_blocks(text or ""):
        if bt != btype:
            continue
        idx += 1
        where = "%s #%d" % (btype, idx)
        if jerr:
            out.append((None, ["%s: invalid JSON — %s" % (where, jerr)]))
        else:
            out.append((obj, art.validate_obj(obj, schema, where)))
    return out


def _read(path, mode="r"):
    try:
        with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as fh:
            return fh.read()
    except OSError:
        return None


def _span_ok(iid, what, s, e, orig, snapshot, paras, errors):
    """Prove one span against the snapshot; return its paragraph number or None."""
    if not (isinstance(s, int) and isinstance(e, int) and isinstance(orig, str)
            and not isinstance(s, bool) and not isinstance(e, bool) and 0 <= s < e):
        errors.append("E1 %s: %s needs integer start_byte < end_byte and a string original" % (iid, what))
        return None
    if snapshot is None:
        return None
    if e > len(snapshot):
        errors.append("E2 %s: %s runs past the end of the snapshot" % (iid, what))
        return None
    try:
        text = snapshot[s:e].decode("utf-8")
    except UnicodeDecodeError:
        errors.append("E2 %s: %s splits a UTF-8 code point" % (iid, what))
        return None
    if text != orig:
        errors.append("E2 %s: %s original %r is not the snapshot text %r" % (iid, what, orig, text))
        return None
    p = paragraph_of(paras, s, e)
    if p is None:
        errors.append("E2 %s: %s crosses a paragraph break" % (iid, what))
    return p


def _marked_zone_ok(obj, snapshot, paras, p, s, e):
    """False when [s, e) overlaps a marked quotation the item's zone does not name."""
    a, b, _ = paras[p - 1]
    block = snapshot[a:b].decode("utf-8")
    local_start = len(snapshot[a:s].decode("utf-8"))
    local_end = len(snapshot[a:e].decode("utf-8"))
    marked = []
    # Quotations come from the shared finder, which reads a possessive (Tomas’ father) as inside a
    # single quotation. A block holds no blank line, so every line break in it is read as a space,
    # and an ambiguous span is read at its widest: over-protecting only asks for a label (PR #462).
    for left, right, _ in find_quotes(block, flat=block.replace("\n", " "), widest=True):
        marked.append((left, right, {"dialogue", "quotation"}))
    # A blockquote with its lazy continuation lines, which Markdown renders inside the quote.
    offset = 0
    for line, quoted in zip(block.split("\n"), blockquote_lines(block.split("\n"))):
        if quoted:
            marked.append((offset, offset + len(line), {"quotation"}))
        offset += len(line) + 1
    return not any(local_start < right and left < local_end and obj["zone"] not in zones
                   for left, right, zones in marked)


def _check_shape(obj, errors):
    """E1/E5 disposition shape. Returns True when the spans can be read."""
    iid, disp, kind, level = obj["id"], obj["disposition"], obj["kind"], obj["level"]
    ok = True
    if isinstance(level, bool):
        errors.append("E1 %s: level is an integer, not %r" % (iid, level))
        level = None
    if disp == "query":
        if "instances" not in obj:
            errors.append("E1 %s: a query lists its spans in `instances`" % iid)
            ok = False
        if obj.get("replacement") is not None:
            errors.append("E1 %s: a query carries no replacement text" % iid)
        if "span" in obj or "original" in obj:
            errors.append("E1 %s: a query carries `instances`, not `span`/`original`" % iid)
        if level not in (1, 2):
            errors.append("E1 %s: a query is level 1 or 2 (got %r)" % (iid, level))
        return ok
    for key in ("span", "original", "replacement"):
        if key not in obj:
            errors.append("E1 %s: a %s needs `%s`" % (iid, disp, key))
            ok = False
    if ok and not isinstance(obj["replacement"], str):
        errors.append("E1 %s: a %s replacement is a string" % (iid, disp))
        ok = False
    if ok and (not isinstance(obj["span"], dict) or set(obj["span"]) != {"start_byte", "end_byte"}):
        errors.append("E1 %s: `span` is exactly {start_byte, end_byte}" % iid)
        ok = False
    if level not in (3, 4):
        errors.append("E1 %s: a %s is level 3 or 4 (got %r)" % (iid, disp, level))
    if "instances" in obj and level != 3:
        errors.append("E1 %s: only a level-3 worked suggestion lists other `instances`" % iid)
    if disp == "suggest" and kind not in _MECHANICAL:
        errors.append("E1 %s: %s is not a mechanical kind; it cannot carry a suggest" % (iid, kind))
    if disp == "rewrite" and kind not in _REWRITE_KINDS:
        errors.append("E5 %s: only clarity and stepped_on_move may rewrite (got %s)" % (iid, kind))
    return ok


class _ItemLedgerError(str):
    """An error from judging one item against the style sheet (E3 ledger guard, E6 style sheet).

    During export these bind only the items the picks apply: an item the author rejected, then
    stetted in the style sheet as Phase 3 says to, must not block the fixes they accepted.
    """

    def __new__(cls, iids, msg):
        obj = super().__new__(cls, msg)
        obj.iids = tuple(iids)
        return obj


def check(items_text, snapshot, ledger_text, strict=False, picks_text=None, export=None, out=None):
    """Return (errors, warns) for an items file against its snapshot (bytes) and style sheet.

    `items_text` is the Copyedit_Queries file's bytes (or its text); the picks bind its sha256.
    `picks_text` and `export` (bytes) are the run's picks file and CriticMarkup export, if any;
    when `out` is a dict, the expected export bytes land in out["export"].
    """
    errors, warns = [], []
    if isinstance(items_text, bytes):
        items_sha = hashlib.sha256(items_text).hexdigest()
        items_text = items_text.decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n")
    else:
        items_sha = hashlib.sha256((items_text or "").encode("utf-8")).hexdigest()
    paras = paragraphs(snapshot) if snapshot is not None else []
    snap_norm = None  # the snapshot as quote_norm() reads it, built on first use
    if snapshot is None:
        errors.append("E2: no snapshot to prove spans against")

    ledger, seen_vl = [], set()
    for obj, errs in _blocks(ledger_text, "voice_ledger", _LEDGER_SCHEMA):
        errors.extend("E1 %s" % e for e in errs)
        if obj is None or errs:
            continue
        if obj["id"] in seen_vl:
            errors.append("E1: duplicate ledger id %s" % obj["id"])
        rng = re.fullmatch(r"paragraphs:(\d+)-(\d+)", obj["scope"])
        if rng and not 1 <= int(rng.group(1)) <= int(rng.group(2)):
            errors.append("E1: ledger entry %s scope %s is not a range a-b with 1 <= a <= b; it would cover "
                          "nothing" % (obj["id"], obj["scope"]))
        seen_vl.add(obj["id"])
        ledger.append(obj)

    decisions = {}
    for obj, errs in _blocks(ledger_text, "style_decision", _DECISION_SCHEMA):
        errors.extend("E1 %s" % e for e in errs)
        if obj is None or errs:
            continue
        if obj["id"] in decisions:
            errors.append("E1: duplicate style decision id %s" % obj["id"])
        decisions[obj["id"]] = obj

    items = {}  # id -> (obj, paragraph, chapter)
    proposed_uses = {}
    instance_schema = art.load_schema(_ITEM_SCHEMA)["properties"]["instances"]["items"] if art else None
    for obj, errs in _blocks(items_text, "copyedit_item", _ITEM_SCHEMA):
        errors.extend("E1 %s" % e for e in errs)
        if obj is None or errs:
            continue
        iid, disp = obj["id"], obj["disposition"]
        if iid in items:
            errors.append("E1: duplicate item id %s" % iid)
        if not _check_shape(obj, errors):
            continue
        located = []  # (original text, paragraph, chapter, start, end)
        spans = []
        if disp != "query":
            spans.append(("span", obj["span"].get("start_byte"), obj["span"].get("end_byte"), obj["original"]))
        for k, inst in enumerate(obj.get("instances") or []):
            instance_errors = art.validate_obj(inst, instance_schema, "%s instance %d" % (iid, k))
            if instance_errors:
                errors.extend("E1 %s" % err for err in instance_errors)
                continue
            spans.append(("instance %d" % k, inst.get("start_byte"), inst.get("end_byte"), inst.get("original")))
        for what, s, e, orig in spans:
            p = _span_ok(iid, what, s, e, orig, snapshot, paras, errors)
            if p is None:
                continue
            if not _marked_zone_ok(obj, snapshot, paras, p, s, e):
                errors.append("E3 %s: marked quotation/dialogue requires a possible-voice zone label" % iid)
            located.append((orig, p, paras[p - 1][2], s, e, what))
        if located and int(iid[1:].split(".")[0]) != located[0][1]:
            errors.append("E1 %s: id names paragraph %s but its first span is in paragraph %d"
                          % (iid, iid[1:].split(".")[0], located[0][1]))
        fix = disp != "query" and bool(located) and located[0][5] == "span"
        if fix:
            items[iid] = (obj, located[0][1], located[0][2])
        elif iid not in items:
            items[iid] = (obj, None, None)

        refs = set(obj.get("ledger_refs") or [])
        if fix:
            span_at = _local(snapshot, paras[located[0][1] - 1], located[0][3], located[0][4])
        for entry in ledger:
            # A span touches a form it contains or cuts into: a query on "-mail" re-asks "e-mail".
            touched = [t for t in located
                       if (_count(t[0], entry["form"])
                           or _form_change(*_local(snapshot, paras[t[1] - 1], t[3], t[4]), t[0], entry["form"])[0])
                       and _scope_covers(entry["scope"], t[1], t[2], iid)]
            changed = False
            if fix and _scope_covers(entry["scope"], located[0][1], located[0][2], iid):
                # Judge the fix by the paragraph it lands in: a span that cuts into an occurrence,
                # or merges text into one, changes the form without containing it.
                hit, changed = _form_change(*span_at, obj["replacement"], entry["form"])
                if hit and located[0] not in touched:
                    touched.insert(0, located[0])
            if not touched:
                continue
            if entry["origin"] == "author" and _ENFORCEABLE.match(entry["scope"]):
                # A fix may carry a settled form through unchanged; anything else re-asks it.
                kept = (fix and len(touched) == 1 and touched[0][5] == "span"
                        and not entry["scope"].startswith("instance:") and not changed)
                if not kept:
                    errors.append(_ItemLedgerError([iid], "E3 %s: touches %r, which the author settled in %s (%s)"
                                                   % (iid, entry["form"], entry["id"], entry["scope"])))
            elif entry["id"] not in refs and entry["scope"] != "zone:%s" % obj["zone"]:
                errors.append(_ItemLedgerError([iid], "E3 %s: touches %r (%s, %s %s) without naming it in ledger_refs"
                                               % (iid, entry["form"], entry["id"], entry["origin"], entry["scope"])))

        if fix:
            orig, repl = obj["original"], obj["replacement"]
            a, b, _ = paras[located[0][1] - 1]
            s, e = located[0][3], located[0][4]
            if unicodedata.normalize("NFC", repl) == unicodedata.normalize("NFC", orig):
                errors.append("E4 %s: the replacement is the original" % iid)
            if any(ch in _LINE_BREAKS for ch in repl):
                errors.append("E4 %s: the replacement holds a line break" % iid)
            if _blank((snapshot[a:s] + repl.encode("utf-8") + snapshot[e:b]).decode("utf-8", "replace")):
                errors.append("E4 %s: the replacement empties its paragraph" % iid)
            if disp == "suggest":
                n = _changed_tokens(orig, repl)
                ns = max(_sentences(orig), _sentences(repl))  # a suggest may not split a sentence either
                if n > _SUGGEST_TOKENS or ns > 1:
                    errors.append("E5 %s: a suggest changes at most %d tokens in one sentence (%d tokens, %d sentences); "
                                  "larger is a rewrite or a query" % (iid, _SUGGEST_TOKENS, n, ns))
            else:
                so, sr = _sentences(orig), _sentences(repl)
                # One sentence rewritten, cut, or split in two; or two merged into one. Nothing else.
                if (so, sr) not in {(1, 0), (1, 1), (1, 2), (2, 1)}:
                    errors.append("E5 %s: a rewrite rewrites, cuts or splits one sentence, or merges two into exactly one "
                                  "(%d -> %d)" % (iid, so, sr))
                # Content preservation: a rewrite may reorder, tighten or disambiguate, never add.
                new = sorted(_content_words(repl) - _content_words(span_at[0]))
                if len(new) > _REWRITE_NEW_WORDS:
                    errors.append("E5 %s: a rewrite adds %d content words found nowhere in its paragraph (%s); "
                                  "at most %d" % (iid, len(new), ", ".join(new[:8]), _REWRITE_NEW_WORDS))
                wo, wr = len(_words(orig)), len(_words(repl))
                cap = max(int(_REWRITE_GROWTH[0] * wo), wo + _REWRITE_GROWTH[1])
                if wr > cap:
                    errors.append("E5 %s: a rewrite grows %d words to %d (at most %d)" % (iid, wo, wr, cap))
            if obj["kind"] in ("consistency", "style_sheet"):
                ref = obj.get("style_ref")
                dec = decisions.get(ref) if isinstance(ref, str) else None
                if dec is None:
                    errors.append(_ItemLedgerError([iid], "E6 %s: style_ref %r names no style decision in the style sheet" % (iid, ref)))
                elif repl != dec["choice"]:
                    errors.append(_ItemLedgerError([iid], "E6 %s: replacement %r is not %s's choice %r" % (iid, repl, ref, dec["choice"])))
                elif dec["status"] == "proposed":
                    proposed_uses.setdefault(ref, []).append(iid)
                    if obj["level"] != 3:
                        errors.append(_ItemLedgerError([iid], "E6 %s: %s is still proposed; only a level-3 worked suggestion may use it" % (iid, ref)))
            # Whatever its kind, a fix may not undo a confirmed choice or bring a variant back. Judge it by
            # its paragraph too: a span that covers only part of a form (the hyphen of "e-mail") changes
            # the form without containing it.
            before = span_at[0]
            after = before[:span_at[1]] + repl + before[span_at[2]:]
            for did, dec in sorted(decisions.items()):
                choice = dec["choice"]
                variants = [v for v in dec["variants"] if v != choice]
                if dec["status"] != "confirmed" or repl == choice:
                    continue
                if (orig == choice or orig in variants or repl in variants
                        or _count(orig, choice) > _count(repl, choice)
                        or any(_count(repl, v) > _count(orig, v) for v in variants)
                        or _count(after, choice) < _count(before, choice)
                        or any(_count(after, v) > _count(before, v) for v in variants)):
                    errors.append(_ItemLedgerError([iid], "E6 %s: %r -> %r goes against confirmed style decision %s "
                                                   "(choice %r)" % (iid, orig, repl, did, choice)))

        reason = obj.get("reason", "")
        reason = reason if isinstance(reason, str) else ""
        # A quotation in the reason is the snapshot's text, the item's own text, or smuggled prose.
        # Quotations come from replacement_prose's shared finder (every quote style, soft line breaks
        # crossed) and compare with whitespace and quote style normalized, as W2's exemption does.
        mine = [_quote_norm(t) for t in [obj.get("replacement"), obj.get("original")] + [
            i.get("original") for i in obj.get("instances") or [] if isinstance(i, dict)] if isinstance(t, str)]
        if snap_norm is None:
            snap_norm = _quote_norm(snapshot.decode("utf-8", "replace") if snapshot is not None else "")
        flat = soft_flat(reason)
        quoted = [q for _, _, q in find_quotes(reason, flat)]
        quoted += [" ".join(m.group(1).split()) for m in _REASON_EMPHASIS.finditer(flat)]
        for q in quoted:
            qn = _quote_norm(q)
            if len(_words(q)) > _REASON_QUOTE_WORDS and qn not in snap_norm and not any(qn in t for t in mine):
                errors.append("E5 %s: the reason quotes %d words that are not in the snapshot; replacement "
                              "text goes in `replacement` (a fix) or nowhere (a query)" % (iid, len(_words(q))))
        hits = _rp_scan(reason, min_quote_words=2) if _rp_scan is not None else []
        # Like E5, a suggestion phrase may quote the item's own text ("Try: '<its replacement>'"): exempt
        # a quote-introduced hit whose quote lies inside this item's replacement or original.
        hits = [h for h in hits if not (h[3] is not None and _quote_norm(h[3])
                                        and any(_quote_norm(h[3]) in t for t in mine))]
        if hits:
            warns.append("W2 %s: reason drafts prose or scripts an event (%s); replacement text goes in "
                         "`replacement` (a fix) or nowhere (a query)" % (iid, ", ".join(sorted({h[0] for h in hits}))))
        for label, pat in _NEVER_FLAG:
            if re.search(pat, reason, re.I):
                warns.append("W1 %s: reason invokes a never-flag rule (%s)" % (iid, label))
    applied = None  # the item ids the picks apply, once the picks bind these items
    if art is None:
        errors.append("E1: apodictic_artifacts unavailable; cannot check schemas")
    elif picks_text is not None or export is not None:
        bound = {}
        expected = _check_picks(picks_text, export, snapshot, items, items_sha, errors, ledger, decisions, bound)
        applied = bound.get("chosen")
        if out is not None:
            out["export"] = expected
    if applied is not None:
        # The author has picked: the style sheet binds what the picks apply. A rejected or unpicked item
        # may re-raise a form the author settled after rejecting it; that settles it, it does not block.
        errors[:] = [err for err in errors
                     if not isinstance(err, _ItemLedgerError) or set(err.iids) & set(applied)]
        proposed_uses = {ref: [i for i in ids if i in applied] for ref, ids in proposed_uses.items()}
    for ref, ids in sorted(proposed_uses.items()):
        if len(ids) > 1:
            errors.append("E6: %s is still proposed but %d suggestions use it (%s); confirm it first"
                          % (ref, len(ids), ", ".join(ids)))
    return errors, warns


# ------------------------------------------------------------------ picks and export

def select(picks, items):
    """(selected item ids, errors) for a picks record over {id: (obj, paragraph, chapter)}."""
    errors, chosen = [], []
    reject = set(picks.get("reject") or [])
    for iid in list(picks.get("accept") or []) + sorted(reject):
        if iid not in items:
            errors.append("E7: pick %s names no item" % iid)
        elif items[iid][0]["disposition"] == "query":
            errors.append("E7: %s is a query; there is no replacement to accept or reject" % iid)
    for iid in picks.get("accept") or []:
        if iid in reject:
            errors.append("E7: %s is both accepted and rejected" % iid)
        elif iid in items and items[iid][1] is not None and iid not in chosen:
            chosen.append(iid)
    for k, rule in enumerate(picks.get("bulk") or []):
        if not (isinstance(rule, dict) and set(rule) == {"kind", "chapter", "include_labelled"}
                and isinstance(rule["kind"], str)
                and (rule["kind"] == "any" or rule["kind"] in _MECHANICAL | _REWRITE_KINDS)
                and (rule["chapter"] is None or (isinstance(rule["chapter"], int) and not isinstance(rule["chapter"], bool)))
                and isinstance(rule["include_labelled"], bool)):
            errors.append("E1: bulk rule %d is exactly {kind (a fix kind or \"any\"), chapter (int or null), "
                          "include_labelled (bool)}" % k)
            continue
        for iid, (obj, para, chapter) in sorted(items.items(), key=lambda kv: (kv[1][1] or 0, kv[0])):
            if (para is not None and obj["level"] == 4 and iid not in reject and iid not in chosen
                    and rule["kind"] in ("any", obj["kind"])
                    and rule["chapter"] in (None, chapter)
                    and (rule["include_labelled"] or not _labelled(obj))):
                chosen.append(iid)
    return chosen, errors


def render(snapshot, picked):
    """The snapshot with each picked [(start, end, original, replacement)] marked in CriticMarkup."""
    out, pos = [], 0
    for s, e, orig, repl in sorted(picked):
        out.append(snapshot[pos:s])
        mark = "{--%s--}" % orig if repl == "" else "{~~%s~>%s~~}" % (orig, repl)
        out.append(mark.encode("utf-8"))
        pos = e
    out.append(snapshot[pos:])
    return b"".join(out)


def _check_picks(picks_text, export, snapshot, items, items_sha, errors, ledger=(), decisions=None, bound=None):
    blocks = _blocks(picks_text or "", "copyedit_picks", _PICKS_SCHEMA)
    if picks_text is None or len(blocks) != 1:
        errors.append("E8: an export needs exactly one copyedit_picks block in the run's Copyedit_Picks file"
                      if picks_text is None else
                      "E1: the Copyedit_Picks file holds %d copyedit_picks blocks (need exactly one)" % len(blocks))
        return None
    picks, errs = blocks[0]
    errors.extend("E1 %s" % e for e in errs)
    if picks is None or errs or snapshot is None:
        return None
    if hashlib.sha256(snapshot).hexdigest() != picks["snapshot_sha256"]:
        errors.append("E8: the snapshot's sha256 no longer matches the picks binding; the snapshot changed")
        return None
    if items_sha != picks["items_sha256"]:
        errors.append("E8: the Copyedit_Queries file's sha256 no longer matches the picks binding; the items "
                      "changed after the author picked, so the picks may name fixes the author never saw")
        return None
    chosen, errs = select(picks, items)
    errors.extend(errs)
    if bound is not None and not errs:
        bound["chosen"] = list(chosen)
    by_para = {}
    for iid in chosen:
        obj, para, _ = items[iid]
        by_para.setdefault(para, []).append((obj["span"]["start_byte"], obj["span"]["end_byte"], iid))
    picked = []
    for para, spans in sorted(by_para.items()):
        spans.sort()
        for (s1, e1, a), (s2, e2, b) in zip(spans, spans[1:]):
            if s2 < e1:
                errors.append("E7: picks %s and %s overlap in paragraph %d; choose one" % (a, b, para))
        a, b, _ = paragraphs(snapshot)[para - 1]
        text, pos = b"", a
        for s, e, iid in spans:
            text += snapshot[pos:s] + items[iid][0]["replacement"].encode("utf-8")
            pos = max(pos, e)
        if _blank((text + snapshot[pos:b]).decode("utf-8", "replace")):
            errors.append("E7: the picks for paragraph %d leave it empty" % para)
        # Picks that each pass E3/E6 alone can still combine (two cuts in one word) into a settled form's
        # change or a rejected variant: judge the paragraph the picks produce together.
        before = snapshot[a:b].decode("utf-8", "replace")
        after = (text + snapshot[pos:b]).decode("utf-8", "replace")
        chapter = items[spans[0][2]][2]
        for entry in ledger:
            if (entry["origin"] == "author" and _ENFORCEABLE.match(entry["scope"])
                    and any(_scope_covers(entry["scope"], para, chapter, iid) for _, _, iid in spans)
                    and _count(after, entry["form"]) != _count(before, entry["form"])):
                errors.append("E7: the picks for paragraph %d together change %r, which the author settled in "
                              "%s (%s)" % (para, entry["form"], entry["id"], entry["scope"]))
        for did, dec in sorted((decisions or {}).items()):
            if dec["status"] != "confirmed":
                continue
            variants = [v for v in dec["variants"] if v != dec["choice"]]
            if (_count(after, dec["choice"]) < _count(before, dec["choice"])
                    or any(_count(after, v) > _count(before, v) for v in variants)):
                errors.append("E7: the picks for paragraph %d together go against confirmed style decision %s "
                              "(choice %r)" % (para, did, dec["choice"]))
        picked += [(s, e, items[iid][0]["original"], items[iid][0]["replacement"]) for s, e, iid in spans]
    if any(err.startswith("E7") for err in errors):
        return None
    texts = [snapshot.decode("utf-8", "replace")] + [r for _, _, _, r in picked]
    if any(sig in t for t in texts for sig in _CRITIC_SIGILS):
        errors.append("E8: the snapshot or a picked replacement holds a CriticMarkup sigil; the export "
                      "would not be reversible")
        return None
    expected = render(snapshot, picked)
    if export is not None and export != expected:
        errors.append("E8: the export is not the snapshot plus exactly the picked replacements "
                      "(regenerate it with `copyedit.py export`)")
    return expected


def _runlabel(path):
    m = re.search(r"_Copyedit_Queries_(.+)\.md$", os.path.basename(path))
    return m.group(1) if m else None


def _one(folder, pattern, label):
    found = glob.glob(os.path.join(folder, pattern % glob.escape(label or ""))) if label else []
    return found[0] if len(found) == 1 else None


def resolve(path):
    """{queries, snapshot, style, picks, export} paths for a run folder or a queries file."""
    if os.path.isdir(path):
        found = glob.glob(os.path.join(path, _QUERIES_GLOB))
        queries = max(found, key=os.path.getmtime) if found else None
    else:
        queries = path if os.path.isfile(path) else None
    if not queries:
        return None
    folder = os.path.dirname(os.path.abspath(queries))
    label = _runlabel(queries)
    styles = glob.glob(os.path.join(folder, _STYLE_GLOB)) or glob.glob(os.path.join(os.path.dirname(folder), _STYLE_GLOB))
    return {"queries": queries, "label": label,
            "snapshot": _one(folder, "*_Manuscript_Snapshot_%s.md", label),
            "style": styles[0] if len(styles) == 1 else None,
            "picks": _one(folder, "*_Copyedit_Picks_%s.md", label),
            "export": _one(folder, "*_Copyedit_Export_%s.md", label)}


def _gate(r, strict, out=None):
    snapshot = _read(r["snapshot"], "rb") if r["snapshot"] else None
    picks = _read(r["picks"]) if r["picks"] else None
    export = _read(r["export"], "rb") if r["export"] else None
    return check(_read(r["queries"], "rb"), snapshot, _read(r["style"]) if r["style"] else "", strict,
                 picks, export, out)


def run(path, strict=False):
    r = resolve(path)
    if not r:
        return 2, ["copyedit: no Copyedit_Queries file found (need *_Copyedit_Queries_<runlabel>.md)"]
    errors, warns = _gate(r, strict)
    name = lambda key: os.path.basename(r[key]) if r[key] else "none"
    lines = ["copyedit: %s (snapshot: %s; style sheet: %s; picks: %s; export: %s)" % (
        name("queries"), name("snapshot"), name("style"), name("picks"), name("export"))]
    lines += ["  ERROR: %s" % m for m in errors]
    lines += ["  %s: %s" % ("ERROR (--strict)" if strict else "WARN", m) for m in warns]
    bad = bool(errors) or (strict and bool(warns))
    lines.append("  %s" % ("FAIL" if bad else "OK"))
    return (1 if bad else 0), lines


def export_run(path):
    """Write the run's CriticMarkup export. Refuses while the gate has an ERROR."""
    r = resolve(path)
    if not r or not r["picks"] or not r["snapshot"]:
        return 2, ["copyedit export: need the run's Copyedit_Queries, Manuscript_Snapshot and Copyedit_Picks files"]
    out = {}
    errors, _ = _gate(dict(r, export=None), False, out)
    if errors or out.get("export") is None:
        return 1, ["copyedit export: refused; fix the gate first"] + ["  ERROR: %s" % m for m in errors]
    prefix = os.path.basename(r["queries"]).split("_Copyedit_Queries_")[0]
    target = os.path.join(os.path.dirname(os.path.abspath(r["queries"])),
                          "%s_Copyedit_Export_%s.md" % (prefix, r["label"]))
    with open(target, "wb") as fh:
        fh.write(out["export"])
    return 0, ["copyedit export: wrote %s" % os.path.basename(target)]


# ------------------------------------------------------------------ harvest

_ALIASES = {"allright": "alright"}  # spelled-out pairs whose letters differ
_WORD = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")


def harvest(data):
    """Competing-form groups: [{"class", "forms": {form: [paragraph, ...]}}]."""
    loci = {}  # form -> [paragraph numbers]
    caps = {}  # case-folded word -> exact spelling -> paragraph loci
    for n, (a, b, _ch) in enumerate(paragraphs(data), 1):
        block = data[a:b].decode("utf-8")
        if a == 0:
            block = block.removeprefix("\ufeff")
        if block.startswith("#"):
            continue
        words = list(_WORD.finditer(block))
        for i, m in enumerate(words):
            w = m.group(0)
            loci.setdefault(w.lower(), []).append(n)
            if i + 1 < len(words) and block[m.end():words[i + 1].start()] == " ":
                loci.setdefault((w + " " + words[i + 1].group(0)).lower(), []).append(n)
            before = block[:m.start()].rstrip()
            sentence_start = not before or before[-1] in ".!?:\"“'‘(—"
            if not sentence_start and w.isalpha():
                caps.setdefault(w.lower(), {}).setdefault(w, []).append(n)
    groups = []
    by_key = {}
    for form in loci:
        key = form.replace("-", "").replace(" ", "")
        by_key.setdefault(_ALIASES.get(key, key), set()).add(form)
    for key, forms in sorted(by_key.items()):
        if len(forms) > 1 and any(" " not in f for f in forms):
            groups.append({"class": "compound", "forms": {f: loci[f] for f in sorted(forms)}})
    for w, slot in sorted(caps.items()):
        if len(slot) > 1:
            groups.append({"class": "capitalization", "forms": slot})
    for w in sorted(loci):
        for a, b, cls in (("ise", "ize", "ise/ize"), ("our", "or", "our/or")):
            if w.isalpha() and a in w:
                other = w[::-1].replace(a[::-1], b[::-1], 1)[::-1]
                if other in loci and other != w:
                    groups.append({"class": cls, "forms": {w: loci[w], other: loci[other]}})
    return groups


def harvest_lines(groups):
    if not groups:
        return ["No competing forms found."]
    lines = ["Competing forms (counts, paragraphs). Ask the author which form the book uses; "
             "a form used one way throughout may be voice."]
    for g in groups:
        parts = ["%s ×%d (¶ %s)" % (f, len(ps), ", ".join(str(p) for p in ps[:8]) + (" …" if len(ps) > 8 else ""))
                 for f, ps in g["forms"].items()]
        lines.append("- %s: %s" % (g["class"], "; ".join(parts)))
    return lines


# ------------------------------------------------------------------ self-test

def run_self_test():
    fails = []

    def chk(name, cond):
        if not cond:
            fails.append(name)

    snap = ("# One\n\nIt was alright by him. She sent an e-mail.\n\n"
            "\"We was there,\" said Jim. The email came.\n\n"
            "# Two\n\nAll right, she said. Thank God; god help us. Café.\n").encode("utf-8")

    def at(s):
        i = snap.index(s.encode("utf-8"))
        return {"start_byte": i, "end_byte": i + len(s.encode("utf-8")), "original": s}

    def item(iid, *forms, **kw):
        obj = {"schema": _ITEM_SCHEMA, "id": iid, "instances": [at(f) for f in forms],
               "kind": "consistency", "disposition": "query", "level": 2, "zone": "narration",
               "ledger_refs": [], "style_ref": None, "reason": "Which form does the book use?"}
        obj.update(kw)
        return "<!-- apodictic:copyedit_item %s -->\n" % json.dumps(obj)

    def entry(eid, form, scope, origin="author"):
        return "<!-- apodictic:voice_ledger %s -->\n" % json.dumps(
            {"schema": _LEDGER_SCHEMA, "id": eid, "form": form, "scope": scope, "origin": origin,
             "evidence": ["¶2"], "run": "t1"})

    ok = item("P2.1", "e-mail", "email")
    e, w = check(ok, snap, "")
    chk("clean_query_passes", not e and not w)

    bad = dict(at("e-mail"))
    bad["original"] = "email"
    e, _ = check("<!-- apodictic:copyedit_item %s -->" % json.dumps(
        {"schema": _ITEM_SCHEMA, "id": "P2.1", "instances": [bad], "kind": "spelling",
         "disposition": "query", "level": 1, "zone": "narration", "ledger_refs": [],
         "style_ref": None, "reason": "?"}), snap, "")
    chk("e2_wrong_original", any(x.startswith("E2") for x in e))

    cafe = at("Café")
    split = dict(cafe, end_byte=cafe["end_byte"] - 1, original="Caf")
    e, _ = check(item("P5.1", "Café").replace(json.dumps(cafe), json.dumps(split)), snap, "")
    chk("e2_split_codepoint", any("code point" in x for x in e))

    cross = {"start_byte": snap.index(b"e-mail"), "end_byte": snap.index(b"The email") + 3,
             "original": snap[snap.index(b"e-mail"):snap.index(b"The email") + 3].decode()}
    e, _ = check(item("P2.1", "e-mail").replace(json.dumps(at("e-mail")), json.dumps(cross)), snap, "")
    chk("e2_crosses_paragraph", any("paragraph break" in x for x in e))

    e, _ = check(item("P3.1", "e-mail"), snap, "")
    chk("e1_id_paragraph_mismatch", any("names paragraph" in x for x in e))

    e, _ = check(ok + ok, snap, "")
    chk("e1_duplicate_id", any("duplicate item id" in x for x in e))

    e, _ = check(item("P2.1", "e-mail", disposition="suggest"), snap, "")
    chk("e1_suggest_needs_span", any(x.startswith("E1") for x in e))

    e, _ = check(item("P2.1", "e-mail", replacement="email"), snap, "")
    chk("e1_query_has_no_replacement", any("no replacement" in x for x in e))

    e, _ = check(ok, snap, entry("VL-01", "e-mail", "book"))
    chk("e3_author_stet_blocks_requery", any(x.startswith("E3") and "settled" in x for x in e))

    e, _ = check(ok, snap, entry("VL-01", "e-mail", "chapter:2"))
    chk("e3_scope_outside_chapter_is_free", not e)

    e, _ = check(item("P5.1", "god"), snap, entry("VL-02", "god", "speaker:Jim"))
    chk("e3_declared_scope_needs_label", any("without naming" in x for x in e))
    e, _ = check(item("P5.1", "god", ledger_refs=["VL-02"]), snap, entry("VL-02", "god", "speaker:Jim"))
    chk("e3_declared_scope_labelled_passes", not e)

    e, _ = check(item("P5.1", "god", zone="dialogue"), snap, entry("VL-04", "god", "zone:dialogue"))
    chk("e3_zone_entry_labelled_by_zone", not e)

    e, _ = check(item("P5.1", "god"), snap, entry("VL-03", "god", "book", "inferred"))
    chk("e3_inferred_needs_label", any("without naming" in x for x in e))

    e, _ = check(ok, snap, entry("VL-01", "e-mail", "book") + entry("VL-01", "x", "book"))
    chk("e1_duplicate_ledger_id", any("duplicate ledger id" in x for x in e))

    e, w = check(item("P2.1", "e-mail", reason="This sentence fragment should be completed."), snap, "")
    chk("w1_never_flag_fragment", any("fragment" in x for x in w) and not e)
    e, w = check(item("P2.1", "e-mail", reason="Avoid ending a sentence with a preposition."), snap, "")
    chk("w1_never_flag_preposition", bool(w))

    groups = harvest(snap)
    classes = {(g["class"], tuple(sorted(g["forms"]))) for g in groups}
    chk("harvest_compound", ("compound", ("e-mail", "email")) in classes)
    chk("harvest_alright", ("compound", ("all right", "alright")) in classes)
    chk("harvest_capitalization", ("capitalization", ("God", "god")) in classes)

    # Behavioral regressions: raw UTF-8 offsets survive real Windows file I/O.
    import tempfile
    from pathlib import Path
    base_snap = snap
    for label, snap in (
            ("lf", base_snap),
            ("crlf", base_snap.replace(b"\n", b"\r\n")),
            ("bom", b"\xef\xbb\xbf" + base_snap),
            ("whitespace_blank", base_snap.replace(b"\n\n", b"\n \t\n"))):
        e, _ = check(item("P5.1", "god"), snap, "")
        chk(label + "_paragraph_id", not e)
        e, _ = check(item("P5.1", "god"), snap, entry("VL-01", "god", "chapter:2"))
        chk(label + "_chapter_stet", any(x.startswith("E3") for x in e))
        start, end = snap.index(b"e-mail"), snap.index(b"The email") + 3
        cross = {"start_byte": start, "end_byte": end,
                 "original": snap[start:end].decode("utf-8")}
        query = item("P2.1", "e-mail").replace(json.dumps(at("e-mail")), json.dumps(cross))
        e, _ = check(query, snap, "")
        chk(label + "_cross_paragraph", any("paragraph break" in x for x in e))
        chk(label + "_harvest_loci", harvest(snap) == harvest(base_snap))
        # A multibyte character precedes god: character indexes are not byte offsets.
        snap = snap.replace(b"Thank God; god", "Caf\u00e9. Thank God; god".encode("utf-8"))
        with tempfile.TemporaryDirectory(prefix="copyedit-") as td:
            root = Path(td)
            (root / "T_Manuscript_Snapshot_t1.md").write_bytes(snap)
            (root / "T_Copyedit_Queries_t1.md").write_bytes(item("P5.1", "god").encode("utf-8-sig"))
            code, _ = run(td)
            chk(label + "_raw_byte_file_roundtrip", code == 0)
            obj = json.loads(item("P5.1", "god").split("copyedit_item ", 1)[1].split(" -->", 1)[0])
            decoded = (root / "T_Manuscript_Snapshot_t1.md").read_text(encoding="utf-8-sig")
            char_start = decoded.index("god")
            obj["instances"][0].update(start_byte=char_start, end_byte=char_start + len("god"))
            e, _ = check("<!-- apodictic:copyedit_item %s -->" % json.dumps(obj), snap, "")
            chk(label + "_translated_offsets_rejected", any(x.startswith("E2") for x in e))
    snap = base_snap

    plain = b"Email arrived. We need email."
    chk("bom_harvest_sentence_start", harvest(b"\xef\xbb\xbf" + plain) == harvest(plain))

    groups = harvest(b"We need Email, EMAIL, and email today.")
    chk("harvest_exact_case_counts", any(g == {"class": "capitalization", "forms":
        {"Email": [1], "EMAIL": [1], "email": [1]}} for g in groups))

    nested = dict(at("e-mail"), replacement="email")
    e, _ = check(item("P2.1", "e-mail").replace(json.dumps(at("e-mail")), json.dumps(nested)), snap, "")
    chk("e1_nested_replacement_rejected", any(x.startswith("E1") for x in e))

    for snap, form in ((b'"We was there," said Jim.', "We was"),
                       ('\u201cWe was there,\u201d said Jim.'.encode("utf-8"), "We was"),
                       (b"> We was there.", "We was")):
        e, _ = check(item("P1.1", form), snap, "")
        chk("e3_marked_zone_requires_label", any(x.startswith("E3") for x in e))
        e, _ = check(item("P1.1", form, zone="quotation"), snap, "")
        chk("e3_marked_zone_label_passes", not e)
    snap = base_snap

    # Increment 2: suggestions, rewrites, picks and export.
    def fix(iid, text, repl, kind="spelling", disposition="suggest", level=4, **kw):
        span = at(text)
        obj = {"schema": _ITEM_SCHEMA, "id": iid, "span": {"start_byte": span["start_byte"], "end_byte": span["end_byte"]},
               "original": text, "replacement": repl, "kind": kind, "disposition": disposition, "level": level,
               "zone": "narration", "ledger_refs": [], "style_ref": None, "reason": "Accept?"}
        obj.update(kw)
        return "<!-- apodictic:copyedit_item %s -->\n" % json.dumps(obj)

    def decision(did, choice, status):
        return "<!-- apodictic:style_decision %s -->\n" % json.dumps(
            {"schema": _DECISION_SCHEMA, "id": did, "choice": choice, "variants": ["e-mail"],
             "status": status, "run": "t1"})

    def picks(accept=(), bulk=(), reject=(), sha=None, items=""):
        return "<!-- apodictic:copyedit_picks %s -->\n" % json.dumps(
            {"schema": _PICKS_SCHEMA, "run": "t1", "snapshot_sha256": sha or hashlib.sha256(snap).hexdigest(),
             "items_sha256": hashlib.sha256(items.encode("utf-8")).hexdigest(),
             "accept": list(accept), "bulk": list(bulk), "reject": list(reject)})

    e, w = check(fix("P2.1", "e-mail", "email"), snap, "")
    chk("suggest_clean_passes", not e and not w)

    # PR #462 review: a hard-wrapped quotation stays marked past its first line. A blockquote's lazy
    # continuation lines render inside the quote, and a soft line break does not end dialogue.
    for name, snap in (("blockquote_lazy", b"> We wait\nby the dore.\n\nOutside."),
                       ("blockquote_lazy_two", b"> We wait\nand wait\nby the dore.\n\nOutside."),
                       ("dialogue_wrapped", b"\"We wait\nby the dore,\" she said.\n\nOutside."),
                       ("curly_wrapped", "“We wait\nby the dore,” she said.\n\nOutside.".encode("utf-8"))):
        e, _ = check(fix("P1.1", "dore", "door"), snap, "")
        chk("e3_%s_requires_label" % name, any(x.startswith("E3") for x in e))
        e, _ = check(fix("P1.1", "dore", "door", zone="quotation"), snap, "")
        chk("e3_%s_label_passes" % name, not e)
    # PR #462 review: a possessive does not close a single quotation early, so the fix to `dore`
    # inside it still needs a label (curly and straight forms).
    for name, snap in (("possessive_curly", "‘Tomas’ father waits at the dore.’ Outside.".encode("utf-8")),
                       ("possessive_straight", b"'Tomas' father waits at the dore.' Outside."),
                       ("possessive_curly_wrapped",
                        "‘Tomas’ father waits\nat the dore.’ Outside.".encode("utf-8"))):
        e, _ = check(fix("P1.1", "dore", "door"), snap, "")
        chk("e3_%s_requires_label" % name, any(x.startswith("E3") for x in e))
        e, _ = check(fix("P1.1", "dore", "door", zone="dialogue"), snap, "")
        chk("e3_%s_label_passes" % name, not e)
    # Controls: a quotation that closes before the narration, and a quoted word with no later close.
    for name, snap in (("closed_quote", "‘Go,’ she said. Tomas’ father waits at the dore.".encode("utf-8")),
                       ("quoted_word", b"'Tomas' father waits at the dore. Outside.")):
        e, _ = check(fix("P1.1", "dore", "door"), snap, "")
        chk("e3_%s_narration_passes" % name, not e)
    # Controls: a blank line ends the quote, and a block start (list item, heading, fence, thematic
    # break) is not a lazy continuation line.
    for name, snap, iid in (("blank_line", b"> We wait.\n\nBy the dore.\n\nOutside.", "P2.1"),
                            ("list_item", b"> We wait.\n- by the dore.\n\nOutside.", "P1.1"),
                            ("heading", b"> We wait.\n## The dore\n\nOutside.", "P1.1"),
                            ("fence", b"> We wait.\n```\nthe dore\n```\n\nOutside.", "P1.1"),
                            ("thematic_break", b"> We wait.\n***\nThe dore.\n\nOutside.", "P1.1")):
        e, _ = check(fix(iid, "dore", "door"), snap, "")
        chk("e3_quote_ends_at_%s" % name, not e)
    snap = base_snap
    e, _ = check(fix("P2.1", "e-mail", "email", kind="voice_check"), snap, "")
    chk("e1_query_only_kind_cannot_fix", any(x.startswith("E1") for x in e))
    e, _ = check(fix("P2.1", "e-mail", "e-mail"), snap, "")
    chk("e4_unchanged_replacement", any(x.startswith("E4") for x in e))
    e, _ = check(fix("P2.1", "It was alright by him.", "It was fine with him, all told."), snap, "")
    chk("e5_suggest_over_cap", any(x.startswith("E5") for x in e))
    e, _ = check(fix("P2.1", "e-mail", "email", disposition="rewrite"), snap, "")
    chk("e5_rewrite_needs_rewrite_kind", any(x.startswith("E5") for x in e))
    e, _ = check(fix("P3.1", " The email came.", "", kind="stepped_on_move", disposition="rewrite"), snap, "")
    chk("rewrite_cut_stepping_sentence_passes", not e)
    e, _ = check(fix("P2.1", "It was alright by him. She sent an e-mail.", "It was fine. She wrote.",
                     kind="clarity", disposition="rewrite"), snap, "")
    chk("e5_rewrite_two_sentences", any(x.startswith("E5") for x in e))
    # PR #462 review: the two-sentence exception merges or splits; it does not delete both sentences.
    snap = b"He waited. She slept. The rain fell.\n"
    e, _ = check(fix("P1.1", " The rain fell.", "", kind="stepped_on_move", disposition="rewrite", level=4),
                 snap, "")
    chk("rewrite_delete_one_sentence_passes", not e)
    e, _ = check(fix("P1.1", "He waited. She slept.", "", kind="stepped_on_move", disposition="rewrite", level=4),
                 snap, "")
    chk("e5_rewrite_cannot_delete_two_sentences", any(x.startswith("E5") for x in e))
    snap = base_snap
    e, _ = check(fix("P2.1", "It was alright by him. She sent an e-mail.", "It was alright; she sent an e-mail.",
                     kind="clarity", disposition="rewrite"), snap, "")
    chk("rewrite_merge_two_sentences_passes", not e)
    stet = entry("VL-01", "e-mail", "book")
    e, _ = check(fix("P2.1", "e-mail", "email"), snap, stet)
    chk("e3_fix_cannot_change_settled_form", any(x.startswith("E3") for x in e))
    e, _ = check(fix("P2.1", "She sent an e-mail.", "She sent the e-mail.", kind="clarity",
                     disposition="rewrite"), snap, stet)
    chk("e3_rewrite_may_carry_settled_form", not e)
    ok_sd = fix("P2.1", "e-mail", "email", kind="consistency", style_ref="SD-01")
    e, _ = check(ok_sd, snap, decision("SD-01", "email", "confirmed"))
    chk("e6_confirmed_choice_passes", not e)
    e, _ = check(ok_sd, snap, decision("SD-01", "e mail", "confirmed"))
    chk("e6_replacement_must_be_choice", any(x.startswith("E6") for x in e))
    e, _ = check(ok_sd, snap, decision("SD-01", "email", "proposed"))
    chk("e6_proposed_only_level3", any(x.startswith("E6") for x in e))

    two = fix("P2.1", "e-mail", "email") + fix("P5.1", "god", "God", ledger_refs=["VL-03"])
    inferred = entry("VL-03", "god", "book", "inferred")
    spell = {"kind": "spelling", "chapter": None, "include_labelled": False}
    out = {}
    e, _ = check(two, snap, inferred, picks_text=picks(bulk=[spell], items=two), out=out)
    chk("bulk_skips_labelled", not e and out["export"] == snap.replace(b"e-mail", b"{~~e-mail~>email~~}"))
    e, _ = check(two, snap, inferred, picks_text=picks(bulk=[dict(spell, include_labelled=True)], items=two), out=out)
    chk("bulk_opt_in_takes_labelled", not e and b"{~~god~>God~~}" in out["export"])
    e, _ = check(two, snap, inferred, picks_text=picks(items=two), export=snap.replace(b"e-mail", b"email"))
    chk("e8_export_must_mark_only_picks", any(x.startswith("E8") for x in e))
    e, _ = check(two, snap, inferred, picks_text=picks(sha="0" * 64, items=two))
    chk("e8_snapshot_binding", any(x.startswith("E8") for x in e))
    l3 = fix("P2.1", "e-mail", "email", level=3)
    e, _ = check(l3, snap, "", picks_text=picks(bulk=[spell], items=l3), out=out)
    chk("bulk_takes_level4_only", not e and out["export"] == snap)
    lap = fix("P2.1", "e-mail", "email") + fix("P2.2", "an e-mail", "a message", kind="word_confusion")
    e, _ = check(lap, snap, "", picks_text=picks(accept=["P2.1", "P2.2"], items=lap))
    chk("e7_overlapping_picks", any(x.startswith("E7") and "overlap" in x for x in e))
    e, _ = check(ok, snap, "", picks_text=picks(accept=["P2.1"], items=ok))
    chk("e7_query_cannot_be_accepted", any(x.startswith("E7") for x in e))

    # Review 6208358898 and firewall audit D12/D13 regressions.
    one = fix("P2.1", "e-mail", "email")
    e, _ = check(one, snap, "", picks_text=picks(accept=["P2.1"], items=one), out=out)
    chk("picks_bound_to_items_pass", not e and b"{~~e-mail~>email~~}" in out["export"])
    edited = fix("P2.1", "an e-mail", "a letter", kind="word_confusion")
    e, _ = check(edited, snap, "", picks_text=picks(accept=["P2.1"], items=one))
    chk("e8_items_edited_after_picking", any(x.startswith("E8") and "Copyedit_Queries" in x for x in e))
    e, _ = check(one, snap, "", picks_text=picks(bulk=[spell], items=one + "\n"))
    chk("e8_bulk_bound_to_items", any(x.startswith("E8") for x in e))

    dash = at("e-mail")["start_byte"] + 1
    part = "<!-- apodictic:copyedit_item %s -->\n" % json.dumps(
        {"schema": _ITEM_SCHEMA, "id": "P2.1", "span": {"start_byte": dash, "end_byte": dash + 1},
         "original": "-", "replacement": "", "kind": "spelling", "disposition": "suggest", "level": 4,
         "zone": "narration", "ledger_refs": [], "style_ref": None, "reason": "Close it up?"})
    e, _ = check(part, snap, stet)
    chk("e3_partial_span_cannot_change_settled_form", any(x.startswith("E3") for x in e))
    stop = snap.index(b"e-mail.") + len(b"e-mail")
    merge = "<!-- apodictic:copyedit_item %s -->\n" % json.dumps(
        {"schema": _ITEM_SCHEMA, "id": "P2.1", "span": {"start_byte": stop, "end_byte": stop + 1},
         "original": ".", "replacement": "s.", "kind": "spelling", "disposition": "suggest", "level": 4,
         "zone": "narration", "ledger_refs": [], "style_ref": None, "reason": "Plural?"})
    e, _ = check(merge, snap, stet)
    chk("e3_fix_cannot_merge_into_settled_form", any(x.startswith("E3") for x in e))
    e, _ = check(part, snap, entry("VL-03", "e-mail", "book", "inferred"))
    chk("e3_partial_span_needs_label", any("without naming" in x for x in e))

    confirmed = decision("SD-01", "e-mail", "confirmed")
    e, _ = check(fix("P2.1", "e-mail", "email"), snap, confirmed)
    chk("e6_spelling_cannot_undo_confirmed_choice", any(x.startswith("E6") for x in e))
    e, _ = check(fix("P3.1", "email", "e-mail", kind="word_confusion"), snap, decision("SD-01", "email", "confirmed"))
    chk("e6_any_kind_cannot_restore_variant", any(x.startswith("E6") for x in e))
    e, _ = check(fix("P3.1", "email", "e-mail", kind="word_confusion"), snap, decision("SD-01", "email", "proposed"))
    chk("e6_proposed_decision_not_binding_on_other_kinds", not e)
    # PR #462 review: a partial span (the hyphen alone) still undoes a confirmed choice.
    hyphen_choice = "<!-- apodictic:style_decision %s -->\n" % json.dumps(
        {"schema": _DECISION_SCHEMA, "id": "SD-01", "choice": "e-mail", "variants": ["email"],
         "status": "confirmed", "run": "t1"})
    e, _ = check(part, snap, hyphen_choice)
    chk("e6_partial_span_cannot_undo_confirmed_choice", any(x.startswith("E6") for x in e))
    # PR #462 review: a suggest may not add sentence boundaries.
    e, _ = check(fix("P2.1", "It was alright by him.", "It. was alright. by him."), snap, "")
    chk("e5_suggest_cannot_split_sentences", any(x.startswith("E5") for x in e))

    # PR #462 review: picks that each pass E6 may together restore a variant (two cuts in one word).
    snap = base_snap.replace(b"Caf\xc3\xa9.", b"The colouur faded.")
    first = snap.index(b"colouur") + 4
    cuts = "".join("<!-- apodictic:copyedit_item %s -->\n" % json.dumps(
        {"schema": _ITEM_SCHEMA, "id": "P5.%d" % (k + 1), "span": {"start_byte": i, "end_byte": i + 1},
         "original": "u", "replacement": "", "kind": "spelling", "disposition": "suggest", "level": 4,
         "zone": "narration", "ledger_refs": [], "style_ref": None, "reason": "Typo?"})
        for k, i in enumerate((first, first + 1)))
    colour = "<!-- apodictic:style_decision %s -->\n" % json.dumps(
        {"schema": _DECISION_SCHEMA, "id": "SD-02", "choice": "colour", "variants": ["color"],
         "status": "confirmed", "run": "t1"})
    e, _ = check(cuts, snap, colour)
    chk("e6_each_cut_alone_passes", not e)
    e, _ = check(cuts, snap, colour, picks_text=picks(accept=["P5.2"], sha=hashlib.sha256(snap).hexdigest(),
                                                       items=cuts))
    chk("one_cut_exports", not e)
    e, _ = check(cuts, snap, colour, picks_text=picks(accept=["P5.1", "P5.2"],
                                                       sha=hashlib.sha256(snap).hexdigest(), items=cuts))
    chk("e7_combined_picks_cannot_restore_variant", any(x.startswith("E7") and "SD-02" in x for x in e))
    settled = entry("VL-04", "color", "book")
    e, _ = check(cuts, snap, settled)
    chk("e3_each_cut_alone_keeps_settled_form", not e)
    e, _ = check(cuts, snap, settled, picks_text=picks(accept=["P5.1", "P5.2"],
                                                        sha=hashlib.sha256(snap).hexdigest(), items=cuts))
    chk("e7_combined_picks_cannot_change_settled_form", any(x.startswith("E7") and "VL-04" in x for x in e))

    # PR #462 review: Phase 3 records a rejected fix as an author stet. The export then judges only
    # what the picks apply against the updated ledger: the rejected (or unpicked) item does not block
    # the accepted fixes, and accepting the fix the stet now forbids still refuses.
    snap = b"The colour faded. We wait at the dore.\n"
    two = fix("P1.1", "colour", "color") + fix("P1.2", "dore", "door")
    stet = entry("VL-05", "colour", "book")
    for name, accept, reject, bulk, ok in (
            ("rejected_stet_exports", ["P1.2"], ["P1.1"], [], True),
            ("unpicked_stet_exports", ["P1.2"], [], [], True),
            ("bulk_skips_rejected_stet", [], ["P1.1"], [{"kind": "any", "chapter": None,
                                                         "include_labelled": False}], True),
            ("e3_accepted_against_stet_refuses", ["P1.1", "P1.2"], [], [], False),
            ("e3_bulk_against_stet_refuses", [], [], [{"kind": "spelling", "chapter": None,
                                                       "include_labelled": False}], False)):
        with tempfile.TemporaryDirectory(prefix="copyedit-") as td:
            root = Path(td)
            (root / "T_Manuscript_Snapshot_t1.md").write_bytes(snap)
            (root / "T_Copyedit_Queries_t1.md").write_bytes(two.encode("utf-8"))
            (root / "T_Style_Sheet.md").write_text(stet, encoding="utf-8")
            (root / "T_Copyedit_Picks_t1.md").write_text(
                picks(accept=accept, reject=reject, bulk=bulk, sha=hashlib.sha256(snap).hexdigest(), items=two),
                encoding="utf-8")
            code, lines = export_run(td)
            exported = root / "T_Copyedit_Export_t1.md"
            if ok:
                chk(name, code == 0 and exported.read_bytes()
                    == b"The colour faded. We wait at the {~~dore~>door~~}.\n" and run(td)[0] == 0)
            else:
                chk(name, code == 1 and not exported.exists()
                    and any("E3 P1.1" in x for x in lines))
    snap = base_snap

    hostile = {"kind": ["x"], "chapter": None, "include_labelled": False}
    try:
        e, _ = check(one, snap, "", picks_text=picks(bulk=[hostile], items=one))
        chk("e1_hostile_bulk_kind", any(x.startswith("E1") for x in e))
    except TypeError:
        chk("e1_hostile_bulk_kind", False)

    para = ("# One\n\nIt was alright by him. She sent an e-mail.\n\n"
            "She paused at the door. The room was dark.\n\nHe sat.\n")
    snap = para.encode("utf-8")
    e, _ = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                     disposition="rewrite", level=3), snap, "", strict=True)
    chk("rewrite_word_swap_passes", not e)
    e, _ = check(fix("P3.1", "She paused at the door.", "At the door, she paused; the room was dark.",
                     kind="clarity", disposition="rewrite", level=3), snap, "", strict=True)
    chk("rewrite_may_use_paragraph_words", not e)
    for name, orig, repl in (
            ("invented_event", "She paused at the door.", "She paused at the door, remembering the night her "
             "brother burned the ledger and fled to the coast with the money."),
            ("semicolon_chain", "She paused at the door.", "She paused at the door; the stranger behind her "
             "had a knife; she knew his name."),
            ("growth", "He sat.", "He sat down there, and he sat, and then he sat again.")):
        e, _ = check(fix("P%d.1" % (4 if orig == "He sat." else 3), orig, repl, kind="clarity",
                         disposition="rewrite", level=3), snap, "", strict=True)
        chk("e5_rewrite_content_" + name, any(x.startswith("E5") for x in e))
    smuggled = fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                   disposition="rewrite", level=3, reason="Clearer? Also consider for the next line: "
                   "\u201cThe room was dark and smelled of the sea where her father drowned.\u201d")
    e, _ = check(smuggled, snap, "", strict=True)
    chk("e5_reason_cannot_carry_prose", any(x.startswith("E5") and "reason" in x for x in e))
    # PR #462 review (Codex 4816540977): a hard-wrapped quotation is one quotation. The same smuggled
    # line wrapped across a soft break fails E5 and warns W2, as it does on one line; a wrapped quote
    # of the item's own replacement stays exempt, and a reason of apostrophes alone stays clean.
    for name, sep in (("one_line", " "), ("wrapped", "\n")):
        e, w = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                         disposition="rewrite", level=3, reason="Clearer? Also consider for the next line: "
                         "“The room was dark%sand smelled of the sea where her father drowned.”" % sep),
                     snap, "", strict=True)
        chk("e5_reason_quote_" + name, any(x.startswith("E5") and "reason" in x for x in e))
        chk("w2_reason_quote_" + name, any(x.startswith("W2") for x in w))
    for name, reason in (("wrapped_own_replacement", "Perhaps: “She stopped\nat the door.”"),
                         ("wrapped_own_replacement_guillemets", "Clearer as « She stopped\nat the door »?"),
                         ("apostrophes_only", "Ana's pause isn't clear; don't cut it.\nShe's sure the room's "
                          "dark, and the '90s frame holds.")):
        e, w = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                         disposition="rewrite", level=3, reason=reason), snap, "", strict=True)
        chk("reason_clean_" + name, not e and not any(x.startswith("W2") for x in w))
    # Every quote style carries a smuggled line: a wrapped one still fails E5.
    for name, (o, c) in (("straight", ('"', '"')), ("single", ("'", "'")), ("curly_single", ("‘", "’")),
                         ("guillemets", ("«", "»")), ("corner", ("「", "」")),
                         ("low_high", ("„", "“"))):
        e, _ = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                         disposition="rewrite", level=3, reason="Clearer? %sAna's room was dark\nand smelled "
                         "of the sea.%s" % (o, c)), snap, "", strict=True)
        chk("e5_reason_wrapped_" + name, any(x.startswith("E5") and "reason" in x for x in e))
    # A quote of the snapshot hard-wrapped differently from the snapshot is still the snapshot's text.
    e, _ = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                     disposition="rewrite", level=3, reason="Does “She paused at\nthe door. The room "
                     "was dark.” need the change?"), snap, "", strict=True)
    chk("e5_reason_wrapped_snapshot_quote_clean", not e)
    e, _ = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                     disposition="rewrite", level=3, reason="Does \u201cThe room was dark.\u201d land "
                     "harder after \u2018She stopped at the door\u2019?"), snap, "", strict=True)
    chk("reason_may_quote_snapshot_and_own_replacement", not e)
    # Firewall audit D11: a short drafted line in a query's reason warns; a one-word offer does not.
    q = "<!-- apodictic:copyedit_item %s -->\n" % json.dumps(
        {"schema": _ITEM_SCHEMA, "id": "P3.1", "instances": [at("She paused at the door.")], "kind": "clarity",
         "disposition": "query", "level": 2, "zone": "narration", "ledger_refs": [], "style_ref": None,
         "reason": "Unclear. Try: \u201cShe stopped.\u201d"})
    e, w = check(q, snap, "")
    chk("w2_reason_drafted_line_warns", any(x.startswith("W2") for x in w))
    e, w = check(q.replace("Unclear. Try: \\u201cShe stopped.\\u201d", "Maybe \\u201cstopped\\u201d here?"), snap, "")
    chk("w2_reason_one_word_offer_clean", not any(x.startswith("W2") for x in w))
    # PR #462 review: straight single quotes carry a drafted line too; an apostrophe does not.
    e, w = check(q.replace("Unclear. Try: \\u201cShe stopped.\\u201d", "Unclear. Try: 'She ran.'"), snap, "",
                 strict=True)
    chk("w2_reason_ascii_quoted_line_warns", any(x.startswith("W2") for x in w))
    e, w = check(q.replace("Unclear. Try: \\u201cShe stopped.\\u201d", "Ana's pause isn't clear; don't cut it."),
                 snap, "", strict=True)
    chk("w2_reason_apostrophes_clean", not any(x.startswith("W2") for x in w))
    e, _ = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                     disposition="rewrite", level=3, reason="Clearer? Also: 'Ana's room was dark and smelled "
                     "of the sea.'"), snap, "", strict=True)
    chk("e5_reason_ascii_quote_with_apostrophe", any(x.startswith("E5") and "reason" in x for x in e))
    # PR #462 review: a suggestion phrase that quotes the item's own replacement is not drafted prose;
    # a quote of anything else still is.
    for name, quote, warned in (("own_replacement", "She stopped at the door.", False),
                                ("own_replacement_part", "\u2018stopped at the door\u2019", False),
                                ("other_text", "She stopped and wept.", True)):
        quote = quote if quote.startswith("\u2018") else "\u201c%s\u201d" % quote
        e, w = check(fix("P3.1", "She paused at the door.", "She stopped at the door.", kind="clarity",
                         disposition="rewrite", level=3, reason="Try: %s" % quote), snap, "", strict=True)
        chk("w2_quote_of_" + name + ("_warns" if warned else "_clean"),
            any(x.startswith("W2") for x in w) == warned)

    # PR #462 review: an abbreviation period is not a sentence boundary, and E5 still sees real ones.
    snap = ("# One\n\nDr. Smith waited at the door. J. R. Hale and Mrs. Vane came in, e.g. late.\n\n"
            "They brought apples, pears, etc. Then they left by Plan B. Then rain.\n").encode("utf-8")
    e, _ = check(fix("P2.1", "Dr. Smith waited at the door.", "Dr. Smith paused at the door.", kind="clarity",
                     disposition="rewrite", level=3), snap, "", strict=True)
    chk("e5_honorific_is_one_sentence", not e)
    e, _ = check(fix("P2.1", "J. R. Hale and Mrs. Vane came in, e.g. late.",
                     "J. R. Hale and Mrs. Vane came in late.", kind="clarity", disposition="rewrite", level=3),
                 snap, "", strict=True)
    chk("e5_initials_and_eg_are_one_sentence", not e)
    e, _ = check(fix("P2.1", "Dr. Smith waited at the door.", "Dr. Smith waited. At the door."), snap, "")
    chk("e5_suggest_split_after_honorific_fails", any(x.startswith("E5") for x in e))
    e, _ = check(fix("P2.1", "Dr. Smith waited at the door. J. R. Hale and Mrs. Vane came in, e.g. late.",
                     "Dr. Smith waited. J. R. Hale and Mrs. Vane came in.", kind="clarity",
                     disposition="rewrite", level=3), snap, "", strict=True)
    chk("e5_two_sentences_with_abbreviations_fail", any(x.startswith("E5") for x in e))
    for name, orig, repl in (("etc", "pears, etc. Then they", "pears, etc. So they"),
                             ("lone_initial", "Plan B. Then rain.", "Plan B. So rain.")):
        e, _ = check(fix("P3.1", orig, repl), snap, "")
        chk("e5_" + name + "_before_capital_still_ends_sentence", any(x.startswith("E5") for x in e))
    snap = base_snap

    # PR #462 adversarial pass: hostile cases against the documented limits.
    snap = "# One\n\nHe waited. She slept.\n\nGone.\n\nThe cafe\u0301 shut. The cafe opened.\n".encode("utf-8")
    e, _ = check(fix("P2.1", " ", " He left. ", kind="clarity", disposition="rewrite"), snap, "")
    chk("e5_rewrite_cannot_insert_a_sentence_into_whitespace", any(x.startswith("E5") for x in e))
    for ch in ("\u2028", "\u2029", "\x85", "\x0b", "\x0c"):
        e, _ = check(fix("P2.1", "waited", "wai%sted" % ch), snap, "")
        chk("e4_replacement_holds_line_separator_%04x" % ord(ch), any(x.startswith("E4") for x in e))
    for ch in ("\u00a0", "\u200b", "\ufeff"):
        e, _ = check(fix("P3.1", "Gone.", ch, kind="stepped_on_move", disposition="rewrite"), snap, "")
        chk("e4_invisible_replacement_empties_paragraph_%04x" % ord(ch), any(x.startswith("E4") for x in e))
        blank = fix("P3.1", "Gone.", ch, kind="stepped_on_move", disposition="rewrite")
        e, _ = check(blank, snap, "", picks_text=picks(accept=["P3.1"], sha=hashlib.sha256(snap).hexdigest(),
                                                         items=blank))
        chk("e7_invisible_picks_empty_paragraph_%04x" % ord(ch), any(x.startswith("E7") for x in e))
    e, _ = check(fix("P4.1", "cafe\u0301", "caf\u00e9"), snap, "")
    chk("e4_canonically_equal_replacement_is_the_original", any(x.startswith("E4") for x in e))
    e, _ = check(fix("P4.1", "cafe\u0301", "cafe"), snap, entry("VL-01", "caf\u00e9", "book"))
    chk("e3_settled_form_matches_across_normalization", any(x.startswith("E3") for x in e))
    e, _ = check(fix("P4.1", "cafe opened", "cafe\u0301 opened"), snap, entry("VL-01", "cafe", "book"))
    chk("e3_combining_mark_changes_settled_form", any(x.startswith("E3") for x in e))
    e, _ = check(item("P2.1", "aited"), snap, entry("VL-01", "waited", "book"))
    chk("e3_query_partial_span_cannot_reraise_settled_form", any(x.startswith("E3") for x in e))
    e, _ = check(fix("P2.1", "waited", "paused"), snap, entry("VL-01", "waited", "paragraphs:9-1"))
    chk("e1_reversed_paragraph_range", any(x.startswith("E1") for x in e))
    e, _ = check(item("P2.1", "waited", level=True), snap, "")
    chk("e1_boolean_level", any(x.startswith("E1") for x in e))
    for quoted in ("\u2018I don\u2019t know, we was there,\u2019 said Jim.", "\u00abWe was there,\u00bb said Jim.",
                   "\u201eWe was there,\u201c said Jim."):
        snap = ("# One\n\n%s\n" % quoted).encode("utf-8")
        e, _ = check(fix("P2.1", "was", "were", kind="word_confusion"), snap, "")
        chk("e3_marked_zone_%04x_requires_label" % ord(quoted[0]), any(x.startswith("E3") for x in e))
    snap = base_snap

    # PR #462 review: any closing quote or bracket after sentence-final punctuation ends the sentence.
    for name, text, cut in (("guillemet", "\u00abGo!\u00bb Wait. Rain fell.", "\u00abGo!\u00bb Wait."),
                            ("single_guillemet", "\u2039Go!\u203a Wait. Rain fell.", "\u2039Go!\u203a Wait."),
                            ("corner_bracket", "\u300c\u884c\u3051\uff01\u300d Wait. Rain fell.",
                             "\u300c\u884c\u3051\uff01\u300d Wait."),
                            ("german_low_high", "\u201eGo!\u201c Wait. Rain fell.", "\u201eGo!\u201c Wait."),
                            ("fullwidth_paren", "(Go!\uff09 Wait. Rain fell.", "(Go!\uff09 Wait.")):
        snap = ("# One\n\n%s\n" % text).encode("utf-8")
        cut_item = fix("P2.1", cut, "", kind="stepped_on_move", disposition="rewrite", zone="dialogue")
        e, _ = check(cut_item, snap, "", picks_text=picks(accept=["P2.1"], items=cut_item))
        chk("e5_rewrite_cannot_delete_two_sentences_" + name, any(x.startswith("E5") for x in e))
    # PR #462 review: ideographic sentence enders need no following space.
    for name, text, cut in (("chinese", "\u4ed6\u8d70\u4e86\u3002\u5979\u7761\u4e86\u3002\u96e8\u843d\u4e86\u3002",
                             "\u4ed6\u8d70\u4e86\u3002\u5979\u7761\u4e86\u3002"),
                            ("japanese", "\u5f7c\u306f\u884c\u3063\u305f\u3002\u5f7c\u5973\u306f\u5bdd\u305f\u3002"
                             "\u96e8\u304c\u964d\u3063\u305f\u3002",
                             "\u5f7c\u306f\u884c\u3063\u305f\u3002\u5f7c\u5973\u306f\u5bdd\u305f\u3002"),
                            ("japanese_bracket", "\u300c\u884c\u3051\uff01\u300d\u5f7c\u306f\u8d70\u3063\u305f\u3002"
                             "\u96e8\u304c\u964d\u3063\u305f\u3002",
                             "\u300c\u884c\u3051\uff01\u300d\u5f7c\u306f\u8d70\u3063\u305f\u3002"),
                            ("fullwidth_stop", "\u4ed6\u8d70\u4e86\uff0e\u5979\u7761\u4e86\uff0e\u96e8\u843d\u4e86\uff0e",
                             "\u4ed6\u8d70\u4e86\uff0e\u5979\u7761\u4e86\uff0e"),
                            ("double_bang_after_cjk", "\u4ed6\u8d70\u4e86\u203c\u5979\u7761\u4e86\u3002\u96e8\u843d\u4e86\u3002",
                             "\u4ed6\u8d70\u4e86\u203c\u5979\u7761\u4e86\u3002")):
        snap = ("# One\n\n%s\n" % text).encode("utf-8")
        cut_item = fix("P2.1", cut, "", kind="stepped_on_move", disposition="rewrite")
        e, _ = check(cut_item, snap, "", picks_text=picks(accept=["P2.1"], items=cut_item))
        chk("e5_rewrite_cannot_delete_two_sentences_" + name, any(x.startswith("E5") for x in e))
    snap = "# One\n\n\u4ed6\u8d70\u4e86\u3002\u5979\u7761\u4e86\u3002\u96e8\u843d\u4e86\u3002\n".encode("utf-8")
    one_cut = fix("P2.1", "\u4ed6\u8d70\u4e86\u3002", "", kind="stepped_on_move", disposition="rewrite")
    e, _ = check(one_cut, snap, "")
    chk("e5_rewrite_may_delete_one_chinese_sentence", not e)
    snap = "# One\n\n\u00abGo!\u00bb Wait. Rain fell.\n".encode("utf-8")
    e, _ = check(fix("P2.1", "\u00abGo!\u00bb Wait.", "\u00abGo,\u00bb wait.", kind="clarity",
                     disposition="rewrite", level=3, zone="dialogue"), snap, "")
    chk("e5_guillemet_two_sentences_may_merge_into_one", not e)
    snap = base_snap

    # PR #462 review: any combining mark, joiner or variation selector after a form changes it.
    for name, base, marked in (("hebrew_shin_dot", "\u05e9", "\u05e9\u05c1"),
                               ("arabic_fatha", "\u0643\u062a\u0628", "\u0643\u062a\u0628\u064e"),
                               ("emoji_variation_selector", "\u2764", "\u2764\ufe0f"),
                               ("zero_width_joiner", "\U0001f469", "\U0001f469\u200d")):
        snap = ("# One\n\nSaid %s once.\n" % base).encode("utf-8")
        settled = entry("VL-01", base, "book")
        e, _ = check(fix("P2.1", base, marked), snap, settled)
        chk("e3_%s_changes_settled_form" % name, any(x.startswith("E3") for x in e))
        one_fix = fix("P2.1", base, marked, ledger_refs=["VL-01"])
        e, _ = check(one_fix, snap, settled, picks_text=picks(accept=["P2.1"], items=one_fix))
        chk("e7_%s_changes_settled_form" % name, any(x.startswith("E7") for x in e))
    snap = base_snap

    if fails:
        print("copyedit self-test FAILED: %s" % ", ".join(fails))
        return 1
    print("copyedit self-test: all checks passed")
    return 0


def _usage():
    print("Usage: copyedit.py copyedit <run_folder|queries_file> [--strict] | harvest <snapshot> [--json] "
          "| export <run_folder|queries_file> | --self-test")
    return 2


def main(argv):
    if "--self-test" in argv:
        return run_self_test()
    args = argv[1:]
    if not args:
        return _usage()
    cmd, rest = args[0], args[1:]
    flags = [a for a in rest if a.startswith("--")]
    pos = [a for a in rest if not a.startswith("--")]
    if cmd == "copyedit" and len(pos) == 1 and set(flags) <= {"--strict"}:
        code, lines = run(pos[0], strict="--strict" in flags)
    elif cmd == "export" and len(pos) == 1 and not flags:
        code, lines = export_run(pos[0])
    elif cmd == "harvest" and len(pos) == 1 and set(flags) <= {"--json"}:
        data = _read(pos[0], "rb")
        if data is None:
            print("copyedit harvest: cannot read %s" % pos[0])
            return 2
        groups = harvest(data)
        if "--json" in flags:
            print(json.dumps(groups, ensure_ascii=False, indent=1))
            return 0
        code, lines = 0, harvest_lines(groups)
    else:
        return _usage()
    for ln in lines:
        print(ln)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
