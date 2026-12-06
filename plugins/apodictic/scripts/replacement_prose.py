#!/usr/bin/env python3
"""replacement_prose — one shared lint for drafted prose and scripted events in diagnostic text.

The firewall (skills/core-editor/references/firewall.md) lets a diagnosis name a mechanism and an
abstract fix class or menu. It forbids writing the author's lines or deciding what happens. This
module flags the plain-language forms of that breach so every generation surface checks the same
way: the editorial letter body (letter_checks.py replacement-prose), a finding's `fix_class`
(structured_findings.py), a triage item's `claim` and `disposition` (feedback_triage.py W5), a
copyedit item's `reason` (copyedit.py W2) and the coaching tracks (revision_arc.py W1,
retcon_plan.py W2, coaching_history.py H3).

Rules (pattern-based and advisory; callers report WARN, ERROR under --strict):
  quoted-replacement  "Replace / rewrite / change X with|to|as: '...'"
  quoted-opening      "Open / close / end instead with: '...'"
  suggested-line      "Try: '...'", "something like '...'", "how about '...'"
  given-line          "Give her / him / <Name> the line"
  drafted-prose       "Compose / script / write / draft the dialogue|line|scene|..."
  scripted-scene      "Add / insert / write a scene where ..."
  scripted-event      an imperative "Have <Name> | her | him <verb> ..."
  quoted-line         (quotes=True) a quoted span of 25+ characters, or a quoted sentence of two or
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

Exit: 0 clean / WARN-only, 1 a hit under --strict, 2 usage.
"""
import re
import sys

_OPEN_Q = "\"\u201c\u2018"
_ANY_Q = "\"\u201c\u201d\u2018\u2019"
# A straight single quote opens a quotation only when it starts a balanced span: not after a word
# character or another quote (don't, Ana's, Tomas'), not before a space or digit ('90s), and closed
# by a ' that no word character follows. An apostrophe inside the span (Ana's) does not close it.
_SQ_BODY = r"(?:[^'\n]|(?<=\w)'(?=\w))"
_SQ_OPEN = r"(?<![\w'])'(?=[^\s\d']%s*?'(?!\w))" % _SQ_BODY
_OPENER = r"(?:[%s]|%s)" % (_OPEN_Q, _SQ_OPEN)
_SQ_REST = re.compile(r"(%s*?)'(?!\w)" % _SQ_BODY)
# A soft line break (Markdown renders it as a space) is one that neither ends the paragraph nor
# starts a block: a blank line, list item, blockquote or heading.
_SOFT_BREAK = re.compile(r"\n(?![ \t]*(?:\n|$|[-*+][ \t]|\d+[.)][ \t]|>|#))")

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

_QUOTED_LINE_RE = re.compile(
    r"[\"\u201c][^\"\u201d\n]{25,}[\"\u201d]|\u2018[^\u2019\n]{25,}\u2019"
    r"|[\"\u201c][^\"\u201d\n]*\w\s+\w[^\"\u201d\n]*[.!?\u2026][\"\u201d]"
    r"|\u2018[^\u2019\n]*\w\s+\w[^\u2019\n]*[.!?\u2026]\u2019"
    r"|(?<![\w'])'(?=[^\s\d'])(?:%s{25,}?|%s*?\w\s+\w%s*?[.!?\u2026])'(?!\w)" % (_SQ_BODY, _SQ_BODY, _SQ_BODY))
_CHARACTER_MODAL_RE = re.compile(
    r"\b%s\s+(?:should|must|(?:needs|has|ought)\s+to|had\s+better)\s+(?!be\b|have\s+been\b)[a-z]+"
    % _NAME)
_AUTHOR_RE = re.compile(r"\byou(?:rself|rselves)?\b", re.IGNORECASE)


def _sentence_at(text, pos):
    start = max(text.rfind(c, 0, pos) for c in ".!?;\n") + 1
    ends = [i for i in (text.find(c, pos) for c in ".!?;\n") if i != -1]
    return text[start:min(ends) if ends else len(text)]


def _excerpt(text, m, width=70):
    s = " ".join(text[max(0, m.start() - 10):m.end() + 30].split())
    return s if len(s) <= width else s[:width] + "\u2026"


_QUOTE_RULES = frozenset({"quoted-replacement", "quoted-opening", "suggested-line"})
_CLOSE_Q = {"\"": "\"", "\u201c": "\u201d", "\u2018": "\u2019"}


def _quoted_text(text, end):
    """The quoted span whose opening mark ends a quote-rule match at `end`."""
    if end and text[end - 1] == "'":
        m = _SQ_REST.match(text, end)
        return m.group(1) if m else text[end:].split("\n", 1)[0]
    if end and text[end - 1] in _CLOSE_Q:
        close = text.find(_CLOSE_Q[text[end - 1]], end)
        return text[end:close if close != -1 else len(text)]
    return text[end:].split("\n", 1)[0]  # a colon form ("Open instead with:"): the rest of the line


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
    flat = _SOFT_BREAK.sub(" ", text)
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
            hits.append((rule, start, _excerpt(flat, m), quoted))
    if quotes:
        hits.extend(("quoted-line", m.start(), _excerpt(flat, m), None) for m in _QUOTED_LINE_RE.finditer(flat))
    if character_modal:
        hits.extend(("character-directive", m.start(), _excerpt(flat, m), None)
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
