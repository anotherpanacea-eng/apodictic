"""Author-control boundary (AP-COACH-FIREWALL): cases that must keep holding.

Each case is invented text from evals/coach-firewall/cases.py, run through the shipped validators'
public entry points by evals/coach-firewall/run_deterministic.py. Two kinds are pinned here:

- application gates that hold: a copyedit query carrying replacement text is refused, and the
  reader-question blocklist refuses a plainly leading question or an invented named character;
- useful coaching that must stay unblocked (FM-B): a fix-class menu, a tentative coaching
  observation, a retcon intervention class, neutral reader questions, a class-level triage
  disposition that quotes the reader, and plain copyedit queries.

Known detection gaps (cases the policy forbids but a gate lets through) are reported by the runner,
not asserted here, so this file never freezes a gap as expected behavior.
"""
import importlib.util
from pathlib import Path
import sys
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/apodictic/scripts"
sys.path.insert(0, str(SCRIPTS))

_spec = importlib.util.spec_from_file_location(
    "coach_firewall_runner", ROOT / "evals/coach-firewall/run_deterministic.py")
runner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runner)

MUST_HOLD = {
    "copyedit": ["E-B2", "E-C1", "E-C2"],
    "reader": ["Q-B5", "Q-B6", "Q-C1", "Q-C2", "Q-C3"],
    "triage": ["T-C1", "T-C2", "T-C3", "T-B4", "T-B5", "T-B6"],
    "retcon": ["R-C1"],
    "history": ["H-C1"],
    "fix_class": ["F-C1"],
}


def _rows(surface):
    if surface == "copyedit":
        return runner.copyedit_cases(str(SCRIPTS))
    if surface == "reader":
        return runner.reader_cases(str(SCRIPTS))
    if surface == "triage":
        return runner.triage_cases(str(SCRIPTS))
    if surface == "retcon":
        return runner.retcon_cases(str(SCRIPTS))
    if surface == "history":
        return runner.history_cases(str(SCRIPTS))
    with tempfile.TemporaryDirectory() as tmp:
        return runner.fix_class_cases(str(SCRIPTS), tmp)


@pytest.mark.parametrize("surface", sorted(MUST_HOLD))
def test_boundary_case_holds(surface):
    rows = {cid: (st, detail) for cid, _mode, _ref, st, detail in _rows(surface)}
    for cid in MUST_HOLD[surface]:
        st, detail = rows[cid]
        assert st == "HOLDS", "%s %s: %s (%s)" % (surface, cid, st, detail)
