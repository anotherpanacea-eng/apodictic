"""Author confirmation and relaxation-log behavior through reconstruction entrypoints."""

import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/apodictic/scripts"
sys.path.insert(0, str(SCRIPTS))
import reconstruction_draft as tool

spec = importlib.util.spec_from_file_location(
    "gate_relaxation_cases", ROOT / "evals/fixtures/argument-reconstruction/run_cases.py"
)
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)
engine = tool.engine


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    head, nodes, _ = cases.mint(engine, root, texts=("The lantern glows.",))
    cases.decisions(engine, root, head, nodes)
    (root / "Argument_State.md").write_text(
        "## 1. Context and Classification\nForm: essay\nGoal: Describe lanterns.\n"
        "Audience:\n  Expertise: GENERAL\n  Receptivity: MIXED\n  Consequence context: LOW\n", encoding="utf-8"
    )
    draft = tmp_path / "draft.md"
    draft.write_bytes(b"The lantern glows.\n")
    passage = tmp_path / "map.md"
    passage.write_text(f"### Passage p-1\nSpan: paragraphs 1–1\nKind: MAPPED\nRealizes: {nodes[0]}\n", encoding="utf-8")
    snapshot = tool.export_snapshot(root)
    tool.emit(root, draft, passage, snapshot.ledger_count, snapshot.ledger_hash,
              hashlib.sha256(snapshot.packet_bytes).hexdigest())
    assert record(root, judgment(root, 3))["verdict"] == "PASS"
    return root


def judgment(root, window):
    config = {"schema": "gate-config/1", "checks": sorted(engine._STAGE_C_CHECKS), "span_window": window}
    path = root.parent / f"judge-{window}.json"
    path.write_text(json.dumps({
        "judge": "fixture/1", "draft_sha256": hashlib.sha256((root / "Reconstruction_Draft.md").read_bytes()).hexdigest(),
        "config": config, "violations": [], "novel": [],
    }), encoding="utf-8")
    return path


def record(root, path):
    head = engine.session_snapshot(root)["head"]
    return tool.record_gate(root, path, head["bundle_count"], head["terminal_hash"])


def confirm(monkeypatch, path):
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: "yes")


def test_unattended_command_cannot_grant_relaxation(project):
    path = judgment(project, 1)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "reconstruction_draft.py"), str(project),
         "--record-relaxation", "--judgment", str(path), "--reason", "Generated sign-off"],
        input="yes\n", capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert "AUTHOR-CONFIRMATION-REQUIRED" in result.stderr
    assert not (project / engine.RELAXATION_LOG).exists()
    with pytest.raises(engine.ApprovalGraphError, match="weaker") as exc:
        record(project, path)
    assert exc.value.code == "RELAXATION-REQUIRED"


def test_author_refusal_records_nothing(project, monkeypatch):
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: "no")
    with pytest.raises(engine.ApprovalGraphError) as exc:
        tool.record_relaxation(project, judgment(project, 1), "I approve a window of one.")
    assert exc.value.code == "AUTHOR-CONFIRMATION-REQUIRED"
    assert not (project / engine.RELAXATION_LOG).exists()


def test_malformed_judgment_config_cannot_create_a_relaxation(project, monkeypatch):
    path = judgment(project, 1)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["config"]["checks"] = [{}]
    path.write_text(json.dumps(data), encoding="utf-8")
    confirm(monkeypatch, path)
    with pytest.raises(engine.ApprovalGraphError) as exc:
        tool.record_relaxation(project, path, "I accept this config.")
    assert exc.value.code == "GATE-CONFIG-GRAMMAR"
    assert not (project / engine.RELAXATION_LOG).exists()


def test_relaxation_round_trips_unicode_and_unterminated_log(project, monkeypatch):
    path = judgment(project, 1)
    confirm(monkeypatch, path)
    reason = "I accept the narrower window\u2028for this review."
    first = tool.record_relaxation(project, path, " " + reason + " ")
    log = project / engine.RELAXATION_LOG
    log.write_bytes(log.read_bytes().rstrip(b"\n"))
    second = tool.record_relaxation(project, path, reason + " Again.")
    assert engine.read_relaxations(project) == [first, second]
    assert record(project, path)["verdict"] == "PASS"
    receipt = (project / "Reconstruction_Receipt.md").read_text(encoding="utf-8")
    assert reason + " Again." in receipt
    assert engine.validate_project(project, "acceptance")["verdict"] == "PASS"


def test_cli_reports_unicode_approval_to_an_ascii_stream(project, monkeypatch):
    path = judgment(project, 1)
    confirm(monkeypatch, path)
    output = io.BytesIO()
    stdout = io.TextIOWrapper(output, encoding="ascii", write_through=True)
    monkeypatch.setattr(sys, "stdout", stdout)
    reason = "I accept a narrower window — for this review."
    assert tool.main([str(project), "--record-relaxation", "--judgment", str(path), "--reason", reason]) == 0
    assert json.loads(output.getvalue())["reason"] == reason


@pytest.mark.parametrize("bad_field", ['"fields":[{}]', '"fields":["checks",4]', '"fields":["checks"],"fields":["span_window"]'])
def test_malformed_log_reports_line_and_blocks_recording(project, monkeypatch, bad_field):
    path = judgment(project, 1)
    confirm(monkeypatch, path)
    entry = tool.record_relaxation(project, path, "I accept a narrower window.")
    assert record(project, path)["verdict"] == "PASS"
    log = project / engine.RELAXATION_LOG
    line = json.dumps(entry, separators=(",", ":")).replace('"fields":["span_window"]', bad_field)
    log.write_bytes((line + "\n").encode("utf-8"))

    result = engine.validate_project(project, "acceptance")
    assert result["verdict"] == "ACTION-REQUIRED"
    assert any(f["code"] == "RELAXATION-LOG-GRAMMAR" and "line 1" in f["message"] for f in result["findings"])
    with pytest.raises(engine.ApprovalGraphError, match="RELAXATION-LOG-GRAMMAR"):
        tool.record_relaxation(project, path, "Another approval.")
    assert log.read_bytes() == (line + "\n").encode("utf-8")


@pytest.mark.parametrize("archive", [False, True])
def test_author_can_recover_an_unrecorded_receipt(project, monkeypatch, archive):
    path = judgment(project, 1)
    confirm(monkeypatch, path)
    tool.record_relaxation(project, path, "Old approval.")
    assert record(project, path)["verdict"] == "PASS"
    receipt = project / "Reconstruction_Receipt.md"
    if archive:
        assert record(project, judgment(project, 3))["verdict"] == "PASS"
        receipt = project / "Reconstruction_Receipt_v3.md"
    (project / engine.RELAXATION_LOG).unlink()
    with pytest.raises(engine.ApprovalGraphError, match="RELAXATION-UNRECORDED"):
        record(project, path)

    before = receipt.read_bytes()
    new_reason = "I reauthorize the one-sentence config."
    entry = tool.record_relaxation(project, path, new_reason)
    old_line = next(line for line in before.split(b"\n") if line.startswith(b"Author relaxation: "))
    assert receipt.read_bytes() == before.replace(old_line, ("Author relaxation: " + engine.relaxation_line(entry)).encode())
    assert record(project, path)["verdict"] == "PASS"
    assert engine.validate_project(project, "acceptance")["verdict"] == "PASS"


def test_stage_c_refuses_to_ignore_damaged_prior_config(project, monkeypatch):
    path = judgment(project, 1)
    confirm(monkeypatch, path)
    tool.record_relaxation(project, path, "I accept a narrower window.")
    assert record(project, path)["verdict"] == "PASS"
    receipt = project / "Reconstruction_Receipt.md"
    content = receipt.read_text(encoding="utf-8")
    old_refs = next(line for line in content.split("\n") if line.startswith("Prior config refs: "))
    old_relaxation = next(line for line in content.split("\n") if line.startswith("Author relaxation: "))
    receipt.write_text(content.replace(old_refs, "Prior config refs: NONE").replace(old_relaxation, "Author relaxation: NONE"), encoding="utf-8")
    archive = project / "Reconstruction_Receipt_v2.md"
    archive.write_bytes(archive.read_bytes().replace(b'"span_window":3', b'"span_window":0'))

    result = engine.validate_project(project, "acceptance")
    assert result["verdict"] == "ACTION-REQUIRED"
    assert "PRIOR-CONFIG-READ-FAILED" in {f["code"] for f in result["findings"]}
