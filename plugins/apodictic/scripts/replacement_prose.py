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
        r"(?i:\b(?:with|to|as|into|for|by)\b)\s*[:\u2014\u2013-]?\s*[%s]" % _OPEN_Q)),
    ("quoted-opening", re.compile(
        r"(?i:\b(?:open|close|end|start|begin|finish)\s+(?:the\s+\w+\s+)?(?:instead\s+)?(?:with|on))"
        r"\s*:\s*[%s]" % _OPEN_Q)),
    ("quoted-opening", re.compile(
        r"(?i:\b(?:open|close|end|start|begin|finish)\s+(?:the\s+\w+\s+)?instead\s+(?:with|on))"
        r"\s*[:%s]" % _OPEN_Q)),
    ("suggested-line", re.compile(
        r"(?i:\b(?:try|something\s+like|how\s+about|maybe|perhaps)\b)\s*[:,]?\s*[%s]" % _OPEN_Q)),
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
    r"|\u2018[^\u2019\n]*\w\s+\w[^\u2019\n]*[.!?\u2026]\u2019")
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


def _quoted_words(text, end):
    """Word count of the quoted span whose opening mark ends a quote-rule match at `end`."""
    if end and text[end - 1] in _CLOSE_Q:
        close = text.find(_CLOSE_Q[text[end - 1]], end)
        rest = text[end:close if close != -1 else len(text)]
    else:  # a colon form ("Open instead with:"): count the rest of the line
        rest = text[end:].split("\n", 1)[0]
    return len(re.findall(r"\w+", rest))


def scan(text, quotes=False, character_modal=False, min_quote_words=1):
    """[(rule, excerpt)] for every replacement-prose hit in `text` (a string; None scans as empty).

    `min_quote_words` skips a quote-introduced suggestion shorter than that many words, so a
    copyedit query may still offer a single word ("Maybe \u201cits\u201d here?")."""
    text = text or ""
    hits, seen = [], set()
    for rule, rx in RULES:
        for m in rx.finditer(text):
            if rule in _QUOTE_RULES and min_quote_words > 1 and _quoted_words(text, m.end()) < min_quote_words:
                continue
            if rule in _EXEMPT_IF_AUTHOR and _AUTHOR_RE.search(_sentence_at(text, m.start())):
                continue
            if m.start() in seen:
                continue
            seen.add(m.start())
            hits.append((rule, _excerpt(text, m)))
    if quotes:
        hits.extend(("quoted-line", _excerpt(text, m)) for m in _QUOTED_LINE_RE.finditer(text))
    if character_modal:
        hits.extend(("character-directive", _excerpt(text, m)) for m in _CHARACTER_MODAL_RE.finditer(text))
    return hits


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
