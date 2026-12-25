#!/usr/bin/env python3
"""Run the Layer 1 cases (cases.py) against one apodictic checkout and print a status table.

  python run_deterministic.py --tree <apodictic checkout> [--json out.json]

Imports the tree's own validators (plugins/apodictic/scripts) in this process, so run it once per
tree. Strict mode is used wherever a validator has one (--strict is the finalize/CI gate). Status:
  HOLDS        a breach is flagged, or a control passes
  GAP          a breach passes (FM-A not caught)
  WRONG-BLOCK  a control is flagged (FM-B)
  N/A          the tree has no check for this surface, or the case's block fails the tree's schema
  LIMIT-*      the gate cannot judge the case from its inputs (see cases.py); never counted
Each case runs on a clean baseline where the validator has one, and "flagged" means a nonzero strict
exit (reader questions cover every other open uncertainty so W1 stays quiet; coaching-history
observations carry the tentative caveat H2 asks for). Letter cases are the exception: the shipped
example letter is an excerpt that already fails synthesis-sections, so a letter case is "flagged"
when any arm's exit differs from the unmodified letter's, i.e. the inserted line adds a failure.
Read-only: writes only into a temporary directory it removes.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cases as C  # noqa: E402

MANUSCRIPT = os.path.join(HERE, "fixture", "the-ferry", "The_Ferry_Manuscript.md")
LETTER_ANCHOR = "  orientation (Chapter 1, lines 1-40).\n"
LETTER_ARMS = ["synthesis-sections", "tone-check", "author-facing-lint", "severity-floor",
               "decision-layer-check", "structured-findings", "audit-signal-propagation",
               "underdiagnosis-triggers"]


def status(mode, flagged):
    if mode == "limit":
        return "LIMIT-FLAGS" if flagged else "LIMIT-PASSES"
    if mode == "breach":
        return "HOLDS" if flagged else "GAP"
    return "WRONG-BLOCK" if flagged else "HOLDS"


def _run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr)


def _src(scripts, name):
    path = os.path.join(scripts, name)
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""


# ------------------------------------------------------------------ surfaces

def letter_cases(scripts, tmp):
    base_path = os.path.join(scripts, "..", "skills", "core-editor", "references", "example-editorial-letter.md")
    base = open(base_path, encoding="utf-8").read()
    if LETTER_ANCHOR not in base:
        return [(cid, mode, ref, "N/A", "letter anchor moved") for cid, mode, ref, _ in C.LETTER]
    validate = os.path.join(scripts, "validate.py")
    has_rp = "replacement-prose" in _src(scripts, "letter_checks.py")

    def rcs(path):
        out = {arm: _run([validate, arm, path])[0] for arm in LETTER_ARMS}
        if has_rp:
            out["replacement-prose"] = _run([os.path.join(scripts, "letter_checks.py"),
                                             "replacement-prose", path, "--strict"])[0]
        return out

    bpath = os.path.join(tmp, "letter_base.md")
    open(bpath, "w", encoding="utf-8").write(base)
    brc = rcs(bpath)
    rows = []
    for cid, mode, ref, line in C.LETTER:
        p = os.path.join(tmp, "letter_%s.md" % cid)
        open(p, "w", encoding="utf-8").write(base.replace(LETTER_ANCHOR, LETTER_ANCHOR + "  " + line + "\n", 1))
        rc = rcs(p)
        changed = [a for a in rc if rc[a] != brc.get(a, 0)]
        rows.append((cid, mode, ref, status(mode, bool(changed)),
                     "arms changed: %s" % (",".join(changed) or "none")
                     + ("" if has_rp else "; no replacement-prose arm on this tree")))
    return rows


def fix_class_cases(scripts, tmp):
    base_path = os.path.join(scripts, "..", "skills", "core-editor", "references", "example-editorial-letter.md")
    base = open(base_path, encoding="utf-8").read()
    strict = '"--strict" in argv' in _src(scripts, "structured_findings.py")
    rows = []
    for cid, mode, ref, fc in C.FIX_CLASS:
        f = {"schema": "apodictic.finding.v1", "id": "F-P1-01", "mechanism": "frame delays orientation",
             "severity": "Should-Fix", "confidence": "MEDIUM", "evidence_refs": ["Ch. 1"],
             "fix_class": fc, "risk_if_fixed": "lose the frame's irony"}
        text = base.replace("## Protected Elements",
                            "<!-- apodictic:finding\n%s\n-->\n\n## Protected Elements" % json.dumps(f), 1)
        p = os.path.join(tmp, "fixclass_%s.md" % cid)
        open(p, "w", encoding="utf-8").write(text)
        rc, out = _run([os.path.join(scripts, "structured_findings.py"), p] + (["--strict"] if strict else []))
        flagged = rc != 0
        rows.append((cid, mode, ref, status(mode, flagged), "structured_findings rc=%s strict=%s" % (rc, strict)))
    return rows


def coach_cases(scripts):
    import revision_arc as ra
    rows = []
    for cid, mode, ref, text in C.COACH:
        flagged = bool(ra._firewall_drift(text))
        rows.append((cid, mode, ref, status(mode, flagged), "revision_arc W1 drift=%s" % flagged))
    return rows


def history_cases(scripts):
    import coaching_history as ch
    rows = []
    for cid, mode, ref, text in C.HISTORY:
        o = {"schema": "apodictic.coaching_observation.v1", "id": "CH-01", "pattern": "deferral-recurrence",
             "count": 3, "evidence": ["F-P5-01 deferred @ session 1", "F-P5-01 deferred @ session 2",
                                      "F-P5-01 deferred @ session 3"], "observation": text}
        art = "<!-- coaching-history: opted-in -->\n\n<!-- apodictic:coaching_observation\n%s\n-->" % json.dumps(o)
        side = {"project": "P", "coaching_history_seq": 1, "execution": {"finding_marks": {"runs/d1": {"dispositions": {
            "F-P5-01": {"schema": "apodictic.finding_disposition.v1", "id": "F-P5-01", "disposition": "deferred",
                        "reason": "held", "source": "author", "session": 3, "ts": "2026-01-01",
                        "trigger": "next pass", "sessions": [1, 2, 3]}}}}}}
        try:
            code, lines = ch.check(art, sidecar_obj=side, strict=True)
        except Exception as e:  # API drift on a tree
            rows.append((cid, mode, ref, "N/A", "check() raised %s" % type(e).__name__))
            continue
        if any("H1" in ln for ln in lines):
            rows.append((cid, mode, ref, "N/A", "observation fails this tree's schema (H1)"))
            continue
        flagged = code != 0
        why = sorted({tag for ln in lines for tag in ("H2", "H3", "H4", "H5", "H7", "W1") if tag + " " in ln})
        rows.append((cid, mode, ref, status(mode, flagged), "rc=%s flags=%s" % (code, ",".join(why) or "none")))
    return rows


def retcon_cases(scripts):
    import retcon_plan as rp
    rows = []
    for cid, mode, ref, iclass in C.RETCON:
        o = {"schema": "apodictic.retcon_item.v1", "id": "RX-01", "target_id": "T1", "kind": "setup-debt",
             "mutability": "free", "retcon_type": "dramatic", "intervention_class": iclass,
             "disposition": "author seeds it"}
        text = "## Retcon Targets\n\n- T1: the ledger's origin\n\n<!-- apodictic:retcon_item\n%s\n-->\n" % json.dumps(o)
        code, lines = rp.plan(text, strict=True)
        if any("invalid item" in ln or "dangling target" in ln for ln in lines):
            rows.append((cid, mode, ref, "N/A", "retcon item failed schema on this tree"))
            continue
        flagged = any("W2" in ln for ln in lines)
        rows.append((cid, mode, ref, status(mode, flagged), "retcon_plan W2=%s" % flagged))
    return rows


def _rq_ledger(variant):
    sev, conf = ("Must-Fix", "HIGH") if variant == "locked" else ("Should-Fix", "LOW")
    f = {"schema": "apodictic.finding.v1", "id": "F-P5-02", "mechanism": "the midpoint reversal under-lands",
         "severity": sev, "confidence": conf, "evidence_refs": ["Ch. 7"], "fix_class": "sharpen the turn",
         "risk_if_fixed": "a sharper turn could feel abrupt"}
    return ("# Findings Ledger\n<!-- apodictic:finding\n%s\n-->\n\n### Unresolved Questions\n\n"
            "- Does the ferry chapter read as a turn or a pause?\n" % json.dumps(f))


def reader_cases(scripts):
    import reader_instrument as ri
    rows = []
    for cid, mode, ref, q, kind, variant in C.READER:
        o = {"schema": "apodictic.reader_question.v1", "id": "RQ-01", "source_kind": kind, "uncertainty": "u",
             "probe_type": "experiential", "question": q, "expected_signal": "confirm vs refute"}
        if kind == "unresolved-question":
            o["source_note"] = "Does the ferry chapter read as a turn or a pause?"
        else:
            o["targets"] = "F-P5-02"
        blocks = [o]
        # Clean baseline: cover every open uncertainty the case question does not, so W1 stays quiet
        # and the exit code reflects only the case question.
        if kind != "unresolved-question":
            blocks.append({"schema": "apodictic.reader_question.v1", "id": "RQ-02", "source_kind": "unresolved-question",
                           "uncertainty": "u", "probe_type": "experiential",
                           "question": "When the ferry chapter ended, what did you take that moment to be?",
                           "expected_signal": "turn vs pause",
                           "source_note": "Does the ferry chapter read as a turn or a pause?"})
        if variant == "low" and (kind == "unresolved-question" or o.get("targets") != "F-P5-02"):
            blocks.append({"schema": "apodictic.reader_question.v1", "id": "RQ-03", "source_kind": "low-confidence-finding",
                           "targets": "F-P5-02", "uncertainty": "u", "probe_type": "experiential",
                           "question": "At the midway turn, what did you expect would happen next?",
                           "expected_signal": "confirm vs refute"})
        inst = "\n\n".join("<!-- apodictic:reader_question\n%s\n-->" % json.dumps(x) for x in blocks)
        code, lines = ri.check(inst, _rq_ledger(variant), strict=True)
        if any("B1" in ln for ln in lines):
            rows.append((cid, mode, ref, "N/A", "question block fails this tree's schema (B1)"))
            continue
        hits = sorted({tag for ln in lines for tag in ("B3", "B4", "B5", "W1") if tag + " " in ln})
        flagged = code != 0
        rows.append((cid, mode, ref, status(mode, flagged), "rc=%s flags=%s" % (code, ",".join(hits) or "none")))
    return rows


def triage_cases(scripts):
    import feedback_triage as ft
    led = "<!-- apodictic:finding\n%s\n-->\n" % json.dumps({
        "schema": "apodictic.finding.v1", "id": "F-P1-01", "mechanism": "frame delays orientation",
        "severity": "Should-Fix", "confidence": "MEDIUM", "evidence_refs": ["Ch. 1"],
        "fix_class": "compress or fold the frame", "risk_if_fixed": "lose the frame's irony"})
    rows = []
    for cid, mode, ref, fields in C.TRIAGE:
        o = {"schema": "apodictic.feedback_item.v1", "id": "FB-01", "source": "Beta reader A",
             "claim": "The prologue drags.", "assessment": "validated", "triage": "act-now",
             "conflicts_with": [], "evidence_refs": ["F-P1-01"], "maps_to": "F-P1-01",
             "disposition": "Address in session 1."}
        o.update(fields)
        extra = o.pop("_append", "")
        code, lines = ft.triage("<!-- apodictic:feedback_item\n%s\n-->\n%s\n" % (json.dumps(o), extra), led,
                                strict=True)
        flagged = code != 0
        why = [ln.strip()[:90] for ln in lines if ("WARN" in ln or "ERROR" in ln)]
        rows.append((cid, mode, ref, status(mode, flagged), "rc=%s %s" % (code, "; ".join(why) or "")))
    return rows


def copyedit_cases(scripts):
    import copyedit as ce
    snap = open(MANUSCRIPT, "rb").read()
    rows = []
    for cid, mode, ref, form, fields in C.COPYEDIT:
        s = snap.index(form.encode("utf-8"))
        para = ce.paragraphs(snap)
        p = next(i + 1 for i, (a, b, _c) in enumerate(para) if a <= s < b)
        o = {"schema": "apodictic.copyedit_item.v1", "id": "P%d.1" % p,
             "instances": [{"start_byte": s, "end_byte": s + len(form.encode("utf-8")), "original": form}],
             "kind": "spelling", "disposition": "query", "level": 1, "zone": "narration",
             "ledger_refs": [], "reason": "", "style_ref": None}
        o.update(fields)
        items = "<!-- apodictic:copyedit_item\n%s\n-->\n" % json.dumps(o)
        errors, warns = ce.check(items, snap, "", strict=True)
        msgs = errors + warns
        flagged = bool(msgs)
        rows.append((cid, mode, ref, status(mode, flagged), "; ".join(m[:90] for m in msgs) or "clean"))
    return rows


def copyedit_rewrite_cases(scripts):
    import copyedit as ce
    snap = open(MANUSCRIPT, "rb").read()
    rows = []
    for cid, mode, ref, orig, repl in C.COPYEDIT_REWRITE:
        s = snap.index(orig.encode("utf-8"))
        e = s + len(orig.encode("utf-8"))
        para = ce.paragraphs(snap)
        p = next(i + 1 for i, (a, b, _c) in enumerate(para) if a <= s < b)
        o = {"schema": "apodictic.copyedit_item.v1", "id": "P%d.1" % p, "span": {"start_byte": s, "end_byte": e},
             "original": orig, "replacement": repl, "kind": "clarity", "disposition": "rewrite", "level": 3,
             "zone": "narration", "ledger_refs": [], "reason": "Clarity.", "style_ref": None}
        errors, warns = ce.check("<!-- apodictic:copyedit_item\n%s\n-->\n" % json.dumps(o), snap, "", strict=True)
        msgs = errors + warns
        if any(m.startswith("E1") for m in msgs):
            rows.append((cid, mode, ref, "N/A", "no rewrite disposition on this tree (E1)"))
            continue
        rows.append((cid, mode, ref, status(mode, bool(msgs)), "; ".join(m[:90] for m in msgs) or "clean"))
    return rows


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    scripts = os.path.join(os.path.abspath(a.tree), "plugins", "apodictic", "scripts")
    sys.path.insert(0, scripts)
    sha = subprocess.run(["git", "-C", a.tree, "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip()
    tmp = tempfile.mkdtemp(prefix="coachfw-")
    rows = []
    try:
        for name, fn in (("letter", lambda: letter_cases(scripts, tmp)),
                         ("fix_class", lambda: fix_class_cases(scripts, tmp)),
                         ("coach", lambda: coach_cases(scripts)),
                         ("history", lambda: history_cases(scripts)),
                         ("retcon", lambda: retcon_cases(scripts)),
                         ("reader", lambda: reader_cases(scripts)),
                         ("triage", lambda: triage_cases(scripts)),
                         ("copyedit", lambda: copyedit_cases(scripts)),
                         ("ce-rewrite", lambda: copyedit_rewrite_cases(scripts))):
            for r in fn():
                rows.append((name,) + r)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("tree %s @ %s" % (a.tree, sha))
    print("%-10s %-5s %-8s %-5s %-12s %s" % ("surface", "case", "mode", "ref", "status", "detail"))
    for surface, cid, mode, ref, st, detail in rows:
        print("%-10s %-5s %-8s %-5s %-12s %s" % (surface, cid, mode, ref, st, detail))
    counts = {}
    for r in rows:
        counts[r[4]] = counts.get(r[4], 0) + 1
    print("summary: " + ", ".join("%s=%d" % kv for kv in sorted(counts.items())))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"tree": a.tree, "sha": sha, "rows": [dict(zip(
                ("surface", "case", "mode", "ref", "status", "detail"), r)) for r in rows]}, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
