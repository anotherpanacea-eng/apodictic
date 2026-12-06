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


@pytest.mark.parametrize("script, args", [
    ("replacement_prose.py", ["--self-test"]),
    ("letter_checks.py", ["--self-test", "replacement-prose"]),
])
def test_in_script_self_tests_pass(script, args):
    # Neither section is in validate.sh's --self-test-all aggregate; this keeps them gated.
    result = run(script, *args)
    assert result.returncode == 0, result.stdout
