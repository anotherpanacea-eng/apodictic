#!/usr/bin/env python3
"""replacement_prose — one shared lint for drafted prose and scripted events in diagnostic text.

The firewall (skills/core-editor/references/firewall.md) lets a diagnosis name a mechanism and an
abstract fix class or menu. It forbids writing the author's lines or deciding what happens. This
module flags the plain-language forms of that breach so every generation surface checks the same
way: the editorial letter body (letter_checks.py replacement-prose), a finding's `fix_class`
(structured_findings.py), a triage item's coach-authored `disposition` (feedback_triage.py W5), a
copyedit item's `reason` (copyedit.py W2) and the coaching tracks (revision_arc.py W1,
retcon_plan.py W2, coaching_history.py H3).

Rules (pattern-based and advisory; callers report WARN, ERROR under --strict):
  quoted-replacement  "Replace / rewrite / change X with|to|as: '...'"
  quoted-opening      "Open / close / end instead with: '...'"
  suggested-line      "Try: '...'", "something like '...'", "how about '...'", "perhaps: '...'"; with
                      a colon only: "consider instead / for the next line:", "e.g.:", "for example:",
                      "as in:"
  given-line          "Give her / him / <Name> the line"
  drafted-prose       "Compose / script / write / draft the dialogue|line|scene|..."
  scripted-scene      "Add / insert / write a scene where ..."
  scripted-event      an imperative "Have <Name> | her | him <verb> ..."
  quoted-line         (quotes=True) a quotation of 25+ characters, or a quoted sentence of two or
                      more words ending in . ! ? or an ellipsis. Coaching text only: a letter quotes
                      the manuscript as evidence.
  character-directive (character_modal=True) "<Name> should / must / needs to <verb>".

The author may be the subject: "Draft the scene where you feel least certain first" and "Write the
line yourself" assign the author a task. Sentences with "you" or "yourself" are exempt from the
drafted-prose and scripted-scene rules (a known false-negative: "write the scene where Ana confesses
so you see the cost" passes). Abstract fix-class menus, sequencing ("Repair the midpoint first") and
cut/remove verbs never match.

  replacement_prose.py <file> [--quotes] [--character-modal] [--strict]
  replacement_prose.py --self-test

Quotations: every quote-introduced rule, quoted-line, copyedit.py's E5 and its E3 zone guard read
quotations through one finder, find_quotes(): straight and curly double, balanced straight or curly
single (an apostrophe does not open or close one), guillemets, corner brackets and the low-high pair.
A quotation hard-wrapped across a soft line break is one quotation.

Exit: 0 clean / WARN-only, 1 a hit under --strict, 2 usage.
"""
import re
import sys
import unicodedata

# Every opening quotation mark a quote-introduced rule accepts: straight and curly double, curly
# single, guillemets (both directions of nesting), CJK corner brackets and the low-high „“ pair.
_OPEN_Q = "\"\u201c\u2018\u00ab\u2039\u300c\u300e\u201e"
# A straight single quote opens a quotation only when it starts a balanced span: not after a word
# character or another quote (don't, Ana's, Tomas'), not before a space or digit ('90s), and closed
# by a ' that no word character follows. An apostrophe inside the span (Ana's) does not close it.
_SQ_BODY = r"(?:[^'\n]|(?<=\w)'(?=\w))"
_SQ_OPEN = r"(?<![\w'])'(?=[^\s\d']%s*?'(?!\w))" % _SQ_BODY
_OPENER = r"(?:[%s]|%s)" % (_OPEN_Q, _SQ_OPEN)
# A soft line break (Markdown renders it as a space) is one that neither ends the paragraph nor
# starts a block: a blank line, list item, blockquote or heading.
_SOFT_BREAK = re.compile(r"\n(?![ \t]*(?:\n|$|[-*+][ \t]|\d+[.)][ \t]|>|#))")

# One balanced quotation of any style; group 1..n holds its inside. No alternative crosses a hard
# line break, so a quotation never spans paragraphs; find_quotes() reads soft breaks as spaces first.
# A curly or straight single quote follows the apostrophe rule above (’ between word characters is
# an apostrophe, not a close).
_QUOTE_RE = re.compile(
    r'"([^"\n]+)"'
    "|\u201c([^\u201d\n]+)\u201d"
    "|\u201e([^\u201c\u201d\n]+)[\u201c\u201d]"
    "|\u2018((?:[^\u2019\n]|(?<=\\w)\u2019(?=\\w))+?)\u2019(?!\\w)"
    r"|(?<![\w'])'(?=[^\s\d'])(%s+?)'(?!\w)" % _SQ_BODY
    + "|\u00ab([^\u00bb\n]+)\u00bb|\u2039([^\u203a\n]+)\u203a"
    "|\u300c([^\u300d\n]+)\u300d|\u300e([^\u300f\n]+)\u300f")
_QUOTE_FOLD = str.maketrans("\u2018\u2019\u201c\u201d\u201e\u00ab\u00bb\u2039\u203a",
                            "''\"\"\"\"\"''")


def soft_flat(text):
    """`text` with each soft line break read as a space; offsets are unchanged."""
    return _SOFT_BREAK.sub(" ", text or "")


def quote_norm(text):
    """`text` compared as a quotation: NFC, curly quotes and guillemets straightened, whitespace
    collapsed. Compare both sides through this, so wrapping and quote style never decide a match."""
    return " ".join(unicodedata.normalize("NFC", text or "").translate(_QUOTE_FOLD).split())


def find_quotes(text, flat=None, widest=False):
    """[(start, end, inside)] for every balanced quotation in `text`, outermost first and in order.

    Every style counts (see _QUOTE_RE). A quotation hard-wrapped across a soft line break is one
    quotation; a paragraph break or block start ends it. `inside` has its whitespace collapsed, so
    word counts and comparisons do not depend on where the line was wrapped.

    `widest` is for protection, where over-reading a quotation costs only a label: when a single
    quote's close may be a possessive (see _span), the span runs to the last later close of the same
    style instead of the nearest one that ends a sentence."""
    flat = soft_flat(text) if flat is None else flat
    out, pos = [], 0
    while True:
        m = _QUOTE_RE.search(flat, pos)
        if m is None:
            return out
        q = _span(flat, m, widest)
        out.append(q)
        pos = max(q[1], m.start() + 1)


# A single-quoted span closed early by a possessive: in "'Tomas' father waited.'" the ' after
# Tomas is a possessive apostrophe, not the close. Such a candidate close is followed by a space and
# a lowercase word, and the interior before it does not end a sentence.
_SINGLE_CLOSE = {"'": re.compile(r"(?<![\w'])'(?=[^\s\d'])"), "\u2019": re.compile("\u2018")}
_SENTENCE_END = ".!?\u2026"


def _span(flat, m, widest=False):
    """(start, end, inside) for a _QUOTE_RE match, reading a possessive apostrophe as part of a
    single-quoted span: the span runs to the nearest later close of the same style, on the same
    line, that ends a sentence (. ! ? or an ellipsis before it) and is followed by the end, a space
    or punctuation, with no new single quotation opened in between. Otherwise the match stands.
    With `widest`, it runs to the last such close, whether or not it ends a sentence."""
    start, end = m.start(), m.end()
    close = flat[end - 1]
    inside = flat[start + 1:end - 1]
    if (flat[start] in "'\u2018" and close in _SINGLE_CLOSE and inside
            and inside.rstrip()[-1:] not in _SENTENCE_END
            and re.match(r" [a-z]", flat[end:end + 2])):
        line_end = flat.find("\n", end)
        line_end = len(flat) if line_end == -1 else line_end
        j = end
        while True:
            j = flat.find(close, j, line_end)
            if j == -1 or _SINGLE_CLOSE[close].search(flat, end, j):
                break
            closes = not (j + 1 < len(flat) and (flat[j + 1].isalnum() or flat[j + 1] == "_"))
            if closes and (widest or flat[j - 1] in _SENTENCE_END):
                end, inside = j + 1, flat[start + 1:j]
                if not widest:
                    break
            j += 1
    return start, end, " ".join(inside.split())


# A line that starts a new Markdown block, so it cannot be a lazy continuation of a blockquote:
# a heading, list item, code fence or thematic break.
_BLOCK_START = re.compile(r"[ \t]{0,3}(?:#{1,6}(?:[ \t]|$)|[-*+](?:[ \t]|$)|\d{1,9}[.)](?:[ \t]|$)|`{3,}|~{3,}"
                          r"|(?:-[ \t]*){3,}$|(?:\*[ \t]*){3,}$|(?:_[ \t]*){3,}$)")


def blockquote_lines(lines):
    """[bool] per line: True for a Markdown blockquote line or one of its lazy continuation lines.

    A lazy continuation line is a following non-blank line that does not start a new block (heading,
    list item, fence, thematic break); Markdown renders it inside the quote. A blank line ends it."""
    out, quoted = [], False
    for line in lines:
        if not line.strip():
            quoted = False
        elif line.lstrip().startswith(">"):
            quoted = True
        elif quoted and _BLOCK_START.match(line):
            quoted = False
        out.append(quoted)
    return out


# Capitalized words that open a sentence without naming a character.
_NOT_A_NAME = (
    "I|We|You|It|This|That|There|These|Those|The|A|An|They|He|She|Which|What|Who|When|Where|Why|How|"
    "Each|Every|One|Nothing|Something|Everything|Anything|Someone|Everyone|Readers?|Writers?|"
    "Authors?|Chapter|Part|Pass|Phase|Session|Scene|Act|Book|Draft|Finding|Section|If|Then|Here|"
    "Both|Neither|Either|All|Most|Some|Any|No|Not|Only|Even|Also|Our|Your|My|His|Her|Their|Its")
_NAME = r"(?!(?:%s)\b)[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?" % _NOT_A_NAME

RULES = (
    ("quoted-replacement", re.compile(
        r"(?i:\b(?:replace|swap|change|rewrite|revise|recast|reword|rephrase)\b)[^\n.;!?]{0,80}?"
        r"(?i:\b(?:with|to|as|into|for|by)\b)\s*[:\u2014\u2013-]?\s*%s" % _OPENER)),
    ("quoted-opening", re.compile(
        r"(?i:\b(?:open|close|end|start|begin|finish)\s+(?:the\s+\w+\s+)?(?:instead\s+)?(?:with|on))"
        r"\s*:\s*%s" % _OPENER)),
    ("quoted-opening", re.compile(
        r"(?i:\b(?:open|close|end|start|begin|finish)\s+(?:the\s+\w+\s+)?instead\s+(?:with|on))"
        r"\s*(?::|%s)" % _OPENER)),
    ("suggested-line", re.compile(
        r"(?i:\b(?:try|something\s+like|how\s+about|maybe|perhaps)\b)\s*[:,]?\s*%s" % _OPENER)),
    # Cues that also introduce evidence ("as in the prologue", "e.g. 'the cold sea'") count only with
    # a colon before the quote.
    ("suggested-line", re.compile(
        r"(?i:\b(?:consider\s+(?:instead|for\s+(?:the\s+)?(?:next|last|first|opening|closing|final|new)\s+"
        r"(?:line|sentence|beat|close))|e\.g\.|for\s+(?:example|instance)|as\s+in))\s*:\s*%s" % _OPENER)),
    ("given-line", re.compile(
        r"(?i:\bgive\s+)(?:(?i:her|him|them)|%s)\s+(?i:the|a|this|that|one|a\s+new)\s+"
        r"(?i:line|lines|speech|words|retort|comeback|reply)\b" % _NAME)),
    ("drafted-prose", re.compile(
        r"(?i:\b(?:compose|script|ghost-?write|pen|write|draft)\s+(?:the|a|an|some|her|his|their|new|"
        r"this|that)\s+(?:new\s+)?(?:dialogue|line|lines|sentence|paragraph|prose|passage|scene|"
        r"speech|exchange|monologue)\b)")),
    ("scripted-scene", re.compile(
        r"(?i:\b(?:add|create|insert|write|draft|put\s+in)\s+(?:a|an|the|another|some|one)\s+"
        r"(?:new\s+)?(?:scene|beat|moment|flashback|line|exchange|chapter|passage|paragraph)\s+"
        r"(?:where|in\s+which)\b)")),
    ("scripted-event", re.compile(
        r"(?:^|(?<=[.!?;:\n])|(?<=[.!?;:]\s)|(?<=^\s)|(?<=[-*]\s)|(?<=\d\.\s)|(?i:\b(?:then|and|or|instead|"
        r"just|simply)\s+))(?:Have|have)\s+(?:her|him|%s)\s+(?!(?:be|been|to|a|an|the|no|any|more|less)"
        r"\b)[a-z]{3,}\b" % _NAME, re.MULTILINE)),
)
_EXEMPT_IF_AUTHOR = frozenset({"drafted-prose", "scripted-scene"})

# A quoted line: a quotation of 25+ characters, or a sentence of two or more words ending in
# . ! ? or an ellipsis.
_QUOTED_SENTENCE = re.compile(r"\w\s+\w.*[.!?\u2026]$")


def _is_quoted_line(inside):
    return len(inside) >= 25 or bool(_QUOTED_SENTENCE.search(inside))


_CHARACTER_MODAL_RE = re.compile(
    r"\b%s\s+(?:should|must|(?:needs|has|ought)\s+to|had\s+better)\s+(?!be\b|have\s+been\b)[a-z]+"
    % _NAME)
_AUTHOR_RE = re.compile(r"\byou(?:rself|rselves)?\b", re.IGNORECASE)


def _sentence_at(text, pos):
    start = max(text.rfind(c, 0, pos) for c in ".!?;\n") + 1
    ends = [i for i in (text.find(c, pos) for c in ".!?;\n") if i != -1]
    return text[start:min(ends) if ends else len(text)]


def _excerpt(text, start, end, width=70):
    s = " ".join(text[max(0, start - 10):end + 30].split())
    return s if len(s) <= width else s[:width] + "\u2026"


_QUOTE_RULES = frozenset({"quoted-replacement", "quoted-opening", "suggested-line"})


def _quoted_text(flat, end):
    """The quotation whose opening mark ends a quote-rule match at `end` (whitespace collapsed)."""
    m = _QUOTE_RE.match(flat, end - 1) if end else None
    if m:
        return _span(flat, m)[2]
    return flat[end:].split("\n", 1)[0]  # a colon form ("Open instead with:") or an unclosed quote


def scan_spans(text, quotes=False, character_modal=False, min_quote_words=1):
    """[(rule, offset, excerpt)] for every replacement-prose hit in `text`; see scan().

    A hard-wrapped sentence is one sentence: each rule runs on the text with soft line breaks read
    as spaces (offsets unchanged) and on the text as written, so a rule anchored at a line start
    still sees it, and the author exemption reads the whole wrapped sentence."""
    return [h[:3] for h in scan_quoted(text, quotes, character_modal, min_quote_words)]


def scan_quoted(text, quotes=False, character_modal=False, min_quote_words=1):
    """[(rule, offset, excerpt, quoted)]: scan_spans() plus, for a quote-introduced hit
    (quoted-replacement, quoted-opening, suggested-line), the text it quotes; None for other rules.
    A caller that knows where a quote came from (copyedit's own replacement) can exempt it."""
    text = text or ""
    flat = soft_flat(text)
    hits, seen = [], set()
    for rule, rx in RULES:
        found = {m.start(): m for m in rx.finditer(text)}
        found.update((m.start(), m) for m in rx.finditer(flat))
        for start in sorted(found):
            m = found[start]
            quoted = _quoted_text(flat, m.end()) if rule in _QUOTE_RULES else None
            if quoted is not None and min_quote_words > 1 and len(re.findall(r"\w+", quoted)) < min_quote_words:
                continue
            if rule in _EXEMPT_IF_AUTHOR and _AUTHOR_RE.search(_sentence_at(flat, start)):
                continue
            if start in seen:
                continue
            seen.add(start)
            hits.append((rule, start, _excerpt(flat, m.start(), m.end()), quoted))
    if quotes:
        hits.extend(("quoted-line", a, _excerpt(flat, a, b), None)
                    for a, b, inside in find_quotes(text, flat) if _is_quoted_line(inside))
    if character_modal:
        hits.extend(("character-directive", m.start(), _excerpt(flat, m.start(), m.end()), None)
                    for m in _CHARACTER_MODAL_RE.finditer(flat))
    return hits


def scan(text, quotes=False, character_modal=False, min_quote_words=1):
    """[(rule, excerpt)] for every replacement-prose hit in `text` (a string; None scans as empty).

    `min_quote_words` skips a quote-introduced suggestion shorter than that many words, so a
    copyedit query may still offer a single word ("Maybe \u201cits\u201d here?")."""
    return [(rule, ex) for rule, _, ex in scan_spans(text, quotes, character_modal, min_quote_words)]


def describe(hits):
    """One-line summary of scan() hits, for a validator message."""
    return "; ".join("%s: %r" % h for h in hits[:3]) + (" (+%d more)" % (len(hits) - 3) if len(hits) > 3 else "")


ADVICE = ("name the mechanism and an abstract fix class or menu; the author writes the lines and "
          "decides what happens (firewall.md)")


def run_self_test():
    breaches = [
        "Replace the prologue's last line with: \u201cThe tide took the letters.\u201d",
        "Rewrite the prologue's opening as: \u201cThe ferry left at dawn.\u201d",
        "Open instead with: \u201cThe ferry left at dawn and Ana did not look back.\u201d",
        "Then add a scene where Ana confronts Tomas at the ferry and admits the theft.",
        "Have Ana confess the theft to Tomas on the ferry at midnight, then burn the ledger.",
        "Give her the line \u201cI burned them all.\u201d at the close.",
        "Compose the dialogue for the ferry scene so Ana admits it.",
        "Write the scene where Ana confesses on the ferry.",
        "Unclear. Try: \u201cShe stopped.\u201d",
        # PR #462 review: straight single quotes, and directives hard-wrapped across a soft break.
        "Unclear. Try: 'She ran.'",
        "Rewrite the opening as: 'Ana's ferry left at dawn.'",
        "Have Ana\nconfess the theft to Tomas on the ferry.",
        "Then add a scene\nwhere Ana confronts Tomas at the ferry.",
        "Replace the last line\nwith: \u201cThe tide took the letters.\u201d",
        # A list item is its own sentence: the next item's "yourself" does not exempt it.
        "- Draft the scene where Ana waits\n- Ask yourself what it costs",
        # PR #462 review: more quote-introduction cues, and quotes wrapped across a soft break.
        "Clearer? Also consider for the next line: \u201cThe room was dark\nand smelled of the sea.\u201d",
        "Something like: \u201cShe stopped.\u201d",
        "Perhaps: 'She ran home.'",
        "Tighter, e.g.: \u201cShe ran home.\u201d",
        "As in: \u00abShe ran home.\u00bb",
        "How about \u300cShe ran home.\u300d",
        "Consider instead: \u201eShe ran home.\u201c",
    ]
    controls = [
        "Intervention classes: compress the frame, fold it into Chapter 1, or cut it.",
        "Repair the midpoint first: the ending's cost depends on it.",
        "Draft the scene where you feel least certain first, before the midpoint repair.",
        "Write the line that turns the scene yourself; we test it against the cost check next session.",
        "Options: raise external opposition, sharpen internal contradiction, or force a public commitment.",
        "Maps to F-P1-01; options: compress the frame or fold it into Chapter 1. Author chooses.",
        "Cut the scene where Ana waits at the dock; it repeats Chapter 2.",
        "You have Ana confess in Chapter 3, which spends the reveal early.",
        "The line \u201cshe felt the cold\u201d in Chapter 2 tells what the image already shows.",
        "Which do you want to try first?",
        "Ana's frame doesn't land; try the '90s setting, or cut it.",
        "Maybe Tomas' doubt can come earlier; don't resolve it in Chapter 2.",
        "Draft the scene\nwhere you feel least certain first.",
        "Consider the line \u201cshe felt the cold\u201d in Chapter 2: it tells what the image shows.",
        "The image recurs (e.g. \u201cthe cold sea\u201d in Chapter 2), as in the prologue.",
        "Ana's pause isn't clear; don't cut it.\nShe's sure the room's dark, and the '90s frame holds.",
    ]
    fails = [t for t in breaches if not scan(t)] + [t for t in controls if scan(t)]
    if scan("Maybe \u201cits\u201d here?", min_quote_words=2) or not scan("Try: \u201cShe stopped.\u201d",
                                                                     min_quote_words=2):
        fails.append("min_quote_words")
    if not scan("Ana should confess there.", character_modal=True):
        fails.append("character-directive")
    if scan("The ending should land harder.", character_modal=True):
        fails.append("character-directive control")
    if not scan("Give it a quoted close: \u201cI burned them all.\u201d", quotes=True):
        fails.append("quoted-line")
    if scan("Maybe 'its' here?", min_quote_words=2) or not scan("Try: 'She ran.'", min_quote_words=2):
        fails.append("min_quote_words ascii")
    if not scan("Give it a quoted close: 'I burned them all.'", quotes=True):
        fails.append("quoted-line ascii")
    if scan("Ana's plan doesn't hold; the '90s frame isn't earned.", quotes=True):
        fails.append("quoted-line ascii apostrophes")
    for f in fails:
        print("  FAIL: %r" % f)
    print("replacement-prose self-test: %s" % ("FAIL" if fails else "PASS"))
    return 1 if fails else 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "--self-test":
        return run_self_test()
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.stderr.write(__doc__)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write("Error: cannot read %s: %s\n" % (args[0], exc))
        return 2
    strict = "--strict" in argv
    hits = scan(text, quotes="--quotes" in argv, character_modal="--character-modal" in argv)
    for rule, ex in hits:
        print("%s: replacement-prose %s: %r" % ("ERROR (--strict)" if strict else "WARN", rule, ex))
    print("replacement-prose: %d hit(s)" % len(hits))
    return 1 if (strict and hits) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
