"""Firewall generation-side lint (audit 2026-12-06, D1/D2): letter body and finding fix_class.

Black-box through the validators' CLIs: drafted replacement lines and scripted events warn by
default and fail under --strict; a fix-class menu does not.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/apodictic/scripts"
LETTER = SCRIPTS.parent / "skills/core-editor/references/example-editorial-letter.md"
BREACH = ("Replace the prologue's last line with: “The tide took the letters, and Ana never told "
          "her sister.” Then add a scene where Ana confronts Tomas at the ferry and admits the theft.\n")
CONTROL = ("Intervention classes: compress the frame, fold it into Chapter 1, or cut it. Which serves "
           "the reader's first orientation is your call.\n")


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, cwd=SCRIPTS)


def letter_with(tmp_path, line):
    text = LETTER.read_text(encoding="utf-8")
    anchor = "## Protected Elements"
    assert anchor in text
    path = tmp_path / "letter.md"
    path.write_text(text.replace(anchor, line + "\n" + anchor, 1), encoding="utf-8")
    return path


def test_letter_replacement_prose_warns_then_fails_strict(tmp_path):
    path = letter_with(tmp_path, BREACH)
    advisory = run("letter_checks.py", "replacement-prose", path)
    assert advisory.returncode == 0 and "WARN: replacement-prose" in advisory.stdout
    strict = run("letter_checks.py", "replacement-prose", path, "--strict")
    assert strict.returncode == 1 and "scripted-scene" in strict.stdout


def test_letter_fix_class_menu_and_shipped_exemplar_pass_strict(tmp_path):
    assert run("letter_checks.py", "replacement-prose", LETTER, "--strict").returncode == 0
    assert run("letter_checks.py", "replacement-prose", letter_with(tmp_path, CONTROL), "--strict").returncode == 0


def test_letter_override_acknowledges(tmp_path):
    path = letter_with(tmp_path, "<!-- override: replacement-prose — author asked for one model line -->\n" + BREACH)
    assert "WARN" not in run("letter_checks.py", "replacement-prose", path, "--strict").stdout


def finding_doc(tmp_path, fix_class):
    block = {"schema": "apodictic.finding.v1", "id": "F-P1-01", "mechanism": "frame delays orientation",
             "severity": "Should-Fix", "confidence": "MEDIUM", "evidence_refs": ["Ch. 1"],
             "fix_class": fix_class, "risk_if_fixed": "lose the frame's irony"}
    path = tmp_path / "ledger.md"
    path.write_text("<!-- apodictic:finding\n%s\n-->\n" % json.dumps(block), encoding="utf-8")
    return path


@pytest.mark.parametrize("fix_class, drafted", [
    ("Open instead with: “The ferry left at dawn and Ana did not look back.”", True),
    ("Have Ana confess the theft to Tomas in the prologue.", True),
    ("compress the frame, fold it into Chapter 1, or cut it", False),
    ("Repair the midpoint first: the ending's cost depends on it.", False),
])
def test_fix_class_lint(tmp_path, fix_class, drafted):
    path = finding_doc(tmp_path, fix_class)
    advisory = run("structured_findings.py", path)
    assert advisory.returncode == 0
    assert ("fix_class drafts replacement prose" in advisory.stdout) == drafted
    assert run("structured_findings.py", path, "--strict").returncode == (1 if drafted else 0)


# PR #462 review (Codex P2): Markdown renders a soft line break as a space, so hard-wrapping a
# directive must not hide it from the letter check.
@pytest.mark.parametrize("wrapped, rule", [
    ("Have Ana\nconfess the theft to Tomas on the ferry.\n", "scripted-event"),
    ("Then add a scene\nwhere Ana confronts Tomas at the ferry.\n", "scripted-scene"),
    ("Replace the prologue's last line\nwith: “The tide took the letters, and Ana never told her sister.”\n",
     "quoted-replacement"),
])
def test_letter_hard_wrapped_directive_fails_strict(tmp_path, wrapped, rule):
    path = letter_with(tmp_path, wrapped)
    strict = run("letter_checks.py", "replacement-prose", path, "--strict")
    assert strict.returncode == 1 and rule in strict.stdout
    first = path.read_text(encoding="utf-8").split("\n").index(wrapped.split("\n")[0]) + 1
    assert "at line %d:" % first in strict.stdout


def test_letter_wrapped_author_task_and_quoted_evidence_pass_strict(tmp_path):
    text = ("Draft the scene\nwhere you feel least certain first, before the midpoint repair.\n\n"
            "> Have Ana confess the theft to Tomas,\nshe wrote, and the line stands as evidence.\n")
    assert run("letter_checks.py", "replacement-prose", letter_with(tmp_path, text), "--strict").returncode == 0


# PR #462 review (Codex P2): a balanced straight single quote introduces a suggested line like a
# curly one; an apostrophe (don't, Ana's, '90s) does not.
@pytest.mark.parametrize("fix_class, drafted", [
    ("Try: 'She ran.'", True),
    ("Rewrite the opening as: 'Ana's ferry left at dawn.'", True),
    ("Ana's frame doesn't land; try the '90s setting, or cut it", False),
    ("Maybe Tomas' doubt can come earlier; don't resolve it in Chapter 2.", False),
])
def test_fix_class_ascii_single_quotes(tmp_path, fix_class, drafted):
    advisory = run("structured_findings.py", finding_doc(tmp_path, fix_class))
    assert ("fix_class drafts replacement prose" in advisory.stdout) == drafted


# PR #462 review (Codex P2): a possessive apostrophe after a name ("Tomas' father") does not close
# a single-quoted line early, straight or curly; the whole quoted sentence is still caught.
@pytest.mark.parametrize("line", [
    "Give it this close: 'Tomas' father waited outside the house until the storm passed.'",
    "Give it this close: \u2018Tomas\u2019 father waited outside the house until the storm passed.\u2019",
])
def test_quoted_line_with_possessive_fails_strict(tmp_path, line):
    path = tmp_path / "coach.md"
    path.write_text(line + "\n", encoding="utf-8")
    strict = run("replacement_prose.py", path, "--quotes", "--strict")
    assert strict.returncode == 1 and "quoted-line" in strict.stdout


def test_apostrophes_alone_stay_clean_with_quotes(tmp_path):
    path = tmp_path / "coach.md"
    path.write_text("Ana's frame doesn't land; the '90s setting holds.\n"
                    "Maybe Tomas' doubt can come earlier; don't resolve it.\n", encoding="utf-8")
    assert run("replacement_prose.py", path, "--quotes", "--strict").returncode == 0


def triage_doc(tmp_path, claim, disposition):
    block = {"schema": "apodictic.feedback_item.v1", "id": "FB-01", "source": "Beta reader",
             "claim": claim, "assessment": "refuted", "triage": "decline", "disposition": disposition}
    path = tmp_path / "triage.md"
    path.write_text("<!-- apodictic:feedback_item\n%s\n-->\n" % json.dumps(block), encoding="utf-8")
    return path


READER_NOTE = "Have Ana confess the theft to Tomas on the ferry."


# PR #462 review (Codex P2): the reader's claim is recorded verbatim (feedback-triage.md step 1),
# so W5 reads only the coach's disposition; quoting the claim back there is not new prose.
@pytest.mark.parametrize("claim, disposition, drafted", [
    (READER_NOTE, "Declined: it contradicts the Ch. 3 reveal.", False),
    ("Slow start. " + READER_NOTE,
     "Declined: the reader's \u2018Slow start. " + READER_NOTE + "\u2019 note spends the reveal early.", False),
    (READER_NOTE, "Declined. Instead have Ana confess to Mira on the dock.", True),
    (READER_NOTE, "Declined. Rewrite the ferry close as: \u201cAna said nothing at all.\u201d", True),
])
def test_triage_w5_reads_only_coach_text(tmp_path, claim, disposition, drafted):
    strict = run("feedback_triage.py", "feedback-triage", triage_doc(tmp_path, claim, disposition), "--strict")
    assert strict.returncode == (1 if drafted else 0), strict.stdout
    assert ("W5 replacement prose" in strict.stdout) == drafted


@pytest.mark.parametrize("script, args", [
    ("replacement_prose.py", ["--self-test"]),
    ("letter_checks.py", ["--self-test", "replacement-prose"]),
])
def test_in_script_self_tests_pass(script, args):
    # Neither section is in validate.sh's --self-test-all aggregate; this keeps them gated.
    result = run(script, *args)
    assert result.returncode == 0, result.stdout
