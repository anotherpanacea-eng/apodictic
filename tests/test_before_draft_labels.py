"""Projects written before marks named a draft must keep passing their checks, untouched.

`fixtures/before-draft-labels/` holds the released examples exactly as they shipped, for every
example whose files changed when marks began to name a draft. Each is laid over the current copy."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = ROOT / "plugins/apodictic/skills/core-editor/references"
OLD = Path(__file__).resolve().parent / "fixtures/before-draft-labels"


@pytest.fixture(scope="module")
def examples(tmp_path_factory):
    where = tmp_path_factory.mktemp("older") / "references"
    shutil.copytree(REFERENCES, where)
    shutil.copytree(OLD, where, dirs_exist_ok=True)
    return where


def validate(*args):
    done = subprocess.run([sys.executable, str(ROOT / "plugins/apodictic/scripts/validate.py"), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout + done.stderr


@pytest.mark.parametrize("check, paths, says", [
    ("coaching-history", ["example-coaching-history"], "It is history"),
    ("disposition-check", ["example-run-folder-dispositions"], "counts as open"),
    ("finding-trace", ["example-run-folder-dispositions"], ""),
    ("gate-state", ["example-run-folder/Diagnostic_State.meta.json"], ""),
    ("finding-trace", ["example-run-folder"], ""),
    ("regression-diff", ["example-run-folder-r1", "example-run-folder-r2"], ""),
])
def test_released_example_still_passes(examples, check, paths, says):
    code, out = validate(check, *(examples / p for p in paths), *([] if check == "regression-diff" else ["--strict"]))
    assert code == 0, out
    assert says in out
