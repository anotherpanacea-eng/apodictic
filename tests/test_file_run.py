"""The run filer, driven through its CLI on synthetic project folders (offline)."""
import os
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/apodictic/scripts/file_run.py"

README = (
    "# Demo: APODICTIC Development Editor Files\n"
    "\n"
    "## Start Here\n"
    "\n"
    "| File | Purpose |\n"
    "|------|---------|\n"
    "| **SYNTHESIS.md** | Master revision plan. |\n"
    "\n"
    "## Run Archive\n"
    "\n"
    "| Folder | Date | Model | Type | Passes/Audits | Notes |\n"
    "|--------|------|-------|------|---------------|-------|\n"
    "| `runs/2026-11-01_opus55_core-de/` | 2026-11-01 | opus55 | core-de | 6 passes | first |\n"
    "\n"
    "## Notes\n"
    "\n"
    "Kept as written.\n"
)


def run(*args):
    proc = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def tree(root):
    """Every file under root mapped to its bytes."""
    root = Path(root)
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


@pytest.fixture
def run_folder(tmp_path):
    src = tmp_path / "scratch-output"
    (src / "audits").mkdir(parents=True)
    (src / "Demo_Contract_2026-12-05_opus55.md").write_bytes(b"# Contract\r\nmixed endings\n")
    (src / "Demo_Findings_Ledger_2026-12-05_opus55.md").write_text("# Ledger\n\nF-P1-01\n")
    (src / "audits" / "Demo_Compression_Audit_2026-12-05_opus55.md").write_text("# Audit\n")
    (src / "Diagnostic_State.meta.json").write_bytes(bytes(range(256)))
    return src


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "Demo"
    root.mkdir()
    (root / "README.md").write_text(README)
    return root


def test_files_run_byte_identical_and_appends_one_row(run_folder, project):
    before = tree(run_folder)
    code, out = run(run_folder, project, "--kind", "full-de", "--passes", "11 passes", "--notes", "a | b")
    assert code == 0, out
    dest = project / "runs" / "2026-12-05_opus55_full-de"
    assert tree(dest) == before
    assert tree(run_folder) == before
    assert [p.name for p in (project / "runs").iterdir()] == [dest.name]
    row = "| `runs/2026-12-05_opus55_full-de/` | 2026-12-05 | opus55 | full-de | 11 passes | a \\| b |\n"
    anchor = "| `runs/2026-11-01_opus55_core-de/` | 2026-11-01 | opus55 | core-de | 6 passes | first |\n"
    assert (project / "README.md").read_text() == README.replace(anchor, anchor + row)


def test_refuses_to_overwrite_an_existing_run(run_folder, project):
    dest = project / "runs" / "2026-12-05_opus55_audit"
    dest.mkdir(parents=True)
    (dest / "keep.md").write_text("earlier run\n")
    before = tree(project)
    code, out = run(run_folder, project, "--kind", "audit")
    assert code == 1 and "already exists" in out
    assert tree(project) == before


def test_refuses_when_readme_already_indexes_the_folder(run_folder, project):
    before = tree(project)
    code, out = run(run_folder, project, "--date", "2026-11-01", "--kind", "core-de")
    assert code == 1 and "already indexes" in out
    assert tree(project) == before


def test_dry_run_writes_nothing(run_folder, project):
    before = tree(project)
    code, out = run(run_folder, project, "--kind", "coaching", "--dry-run")
    assert code == 0, out
    assert "runs/2026-12-05_opus55_coaching/" in out
    assert tree(project) == before
    assert not (project / "runs").exists()


def test_collision_suffix_keeps_the_base_type(run_folder, project):
    (project / "runs" / "2026-12-05_opus55_audit").mkdir(parents=True)
    code, out = run(run_folder, project, "--kind", "audit-2")
    assert code == 0, out
    assert "| `runs/2026-12-05_opus55_audit-2/` | 2026-12-05 | opus55 | audit |" in (project / "README.md").read_text()


def test_folder_name_supplies_date_model_and_kind(tmp_path, project):
    src = tmp_path / "2026-10-02_sonnet55_partial-de"
    src.mkdir()
    (src / "Demo_Partial_Diagnostic_2026-10-02_sonnet55.md").write_text("x\n")
    code, out = run(src, project)
    assert code == 0, out
    assert (project / "runs" / src.name / "Demo_Partial_Diagnostic_2026-10-02_sonnet55.md").exists()


def test_mixed_runlabels_need_explicit_date_and_model(run_folder, project):
    (run_folder / "Demo_Pass0_Reverse_Outline_2026-12-04_gemini31.md").write_text("x\n")
    code, out = run(run_folder, project, "--kind", "audit")
    assert code == 1 and "--date" in out and "--model" in out
    code, out = run(run_folder, project, "--kind", "audit", "--date", "2026-12-05", "--model", "opus55")
    assert code == 0, out


@pytest.mark.parametrize("flags, message", [
    (["--kind", "full"], "--kind"),
    (["--kind", "audit-1"], "--kind"),
    (["--kind", "audit", "--date", "2026-02-30"], "--date"),
    (["--kind", "audit", "--date", "20261205"], "--date"),
    (["--kind", "audit", "--model", "Opus 5.5"], "--model"),
    (["--kind", "audit", "--notes", "two\nlines"], "--notes"),
])
def test_bad_naming_input_is_refused_before_writing(run_folder, project, flags, message):
    before = tree(project)
    code, out = run(run_folder, project, *flags)
    assert code == 1 and message in out
    assert tree(project) == before


def test_symlink_in_run_folder_is_refused(run_folder, project):
    try:
        os.symlink(project / "README.md", run_folder / "link.md")
    except (OSError, NotImplementedError):
        pytest.skip("symlinks unavailable")
    code, out = run(run_folder, project, "--kind", "audit")
    assert code == 1 and "symlink" in out
    assert not (project / "runs").exists()


@pytest.mark.skipif(not hasattr(os, "geteuid") or os.geteuid() == 0,
                    reason="root ignores permission bits, so chmod 000 cannot make anything unreadable")
@pytest.mark.parametrize("target, mode", [("audits", 0o000), ("audits", 0o600),
                                          ("Demo_Findings_Ledger_2026-12-05_opus55.md", 0o000)])
def test_unreadable_part_of_run_folder_is_refused_before_publishing(run_folder, project, target, mode):
    """PR #462 review: os.walk skipped an unreadable subfolder and filed an incomplete run."""
    before = tree(project)
    path = run_folder / target
    path.chmod(mode)
    try:
        for flags in ((), ("--dry-run",)):
            code, out = run(run_folder, project, "--kind", "audit", *flags)
            assert code == 1 and "cannot read" in out and target in out, out
            assert tree(project) == before
            assert not (project / "runs").exists()
    finally:
        path.chmod(0o755 if path.is_dir() else 0o644)


def test_empty_run_folder_and_self_nesting_are_refused(tmp_path, run_folder):
    empty = tmp_path / "empty"
    (empty / "sub").mkdir(parents=True)
    code, out = run(empty, tmp_path, "--kind", "audit", "--date", "2026-12-05", "--model", "opus55")
    assert code == 1 and "no files" in out
    code, out = run(run_folder, run_folder, "--kind", "audit")
    assert code == 1 and "inside it" in out
    assert not (run_folder / "runs").exists()


def test_missing_readme_is_created_with_the_index(run_folder, tmp_path):
    root = tmp_path / "Fresh"
    root.mkdir()
    code, out = run(run_folder, root, "--kind", "audit")
    assert code == 0, out
    text = (root / "README.md").read_text()
    assert text.startswith("## Run Archive\n\n| Folder | Date |")
    assert text.endswith("| `runs/2026-12-05_opus55_audit/` | 2026-12-05 | opus55 | audit |  |  |\n")


def test_readme_without_index_gets_section_appended_and_keeps_its_bytes(run_folder, tmp_path):
    root = tmp_path / "Bare"
    root.mkdir()
    original = b"# Bare\r\n\r\nNo index yet; the table is | not | a run index.\r\n"
    (root / "README.md").write_bytes(original)
    code, out = run(run_folder, root, "--kind", "audit")
    assert code == 0, out
    data = (root / "README.md").read_bytes()
    assert data.startswith(original + b"\r\n## Run Archive\r\n")
    assert b"\n" not in data.replace(b"\r\n", b"")


def test_heading_only_index_gets_a_table(run_folder, tmp_path):
    root = tmp_path / "Heading"
    root.mkdir()
    (root / "README.md").write_text("# H\n\n## Run Archive\n\n## Later\n\ntext\n")
    code, out = run(run_folder, root, "--kind", "audit")
    assert code == 0, out
    text = (root / "README.md").read_text()
    assert text.index("| `runs/2026-12-05_opus55_audit/`") < text.index("## Later")
    assert text.endswith("## Later\n\ntext\n")


def test_unterminated_last_row_is_not_rewritten(run_folder, tmp_path):
    root = tmp_path / "Eof"
    root.mkdir()
    base = README.split("\n## Notes")[0].rstrip("\n")
    (root / "README.md").write_text(base)
    code, out = run(run_folder, root, "--kind", "audit")
    assert code == 0, out
    text = (root / "README.md").read_text()
    assert text.startswith(base + "\n| `runs/2026-12-05_opus55_audit/`")
