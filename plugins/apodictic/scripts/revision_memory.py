#!/usr/bin/env python3
"""revision-memory: remember what the author decided about findings, across drafts (RVM-1).

Spec: docs/revision-memory-across-drafts.md (increment 1, plugin side). One project file,
`[Project]_Revision_Memory.jsonl`, holds apodictic.revision_decision.v1 events; the memory is
the fold of all lines in order. Run folders (`runs/<date>_<model>_<kind>/`, filed by file_run.py)
are read, never written, and so are the author's notes. `--record` leaves one receipt for each decision
in a file of its own, `[Project]_Revision_Receipts.md`.

Commands:
  revision_memory.py revision-memory <project_root> [--strict]    validate (below)
  revision_memory.py match <project_root> <run> [--write]         grade each entry against a run;
                                                                  prints match events, --write appends
  revision_memory.py render <project_root> <run>                  the letter's "Decided earlier" section
  revision_memory.py --record <project_root> <run>                author records decisions (terminal,
                                                                  typed yes; the only decide writer)
  revision_memory.py view <project_root>                          the writer's memory view
  revision_memory.py forget <project_root> (RM-NN | --all)        drop an entry, or all of memory
  revision_memory.py --self-test

Checks (M1 is always an ERROR; the rest WARN, ERROR under --strict):
  M1 schema, closed keys, per-event fields, unique decide per entry, event order.
  M2 author attestation: decided_by author, recorded_via set, decision_ref marker in its artifact.
  M3 rejected/deferred agree with the cited finding_disposition.v1 record.
  M4 fingerprint recomputes from the cited run's snapshot.
  M5 stored match events recompute byte for byte (checked, never trusted).
  W1 a stale or trigger-fired entry with no revisit offer in that run.
  W2 pressure language in a letter's "Decided earlier" section (backstop under the prose rule).

Exit: 0 clean / WARN-only, 1 ERROR (or WARN under --strict), 2 usage.
"""
import contextlib
import datetime
import fnmatch
import glob
import hashlib
import io
import json
import os
import re
import shutil
import stat
import sys
import tempfile
from unittest import mock

import apodictic_artifacts as art
import regression_diff as rd

SCHEMA_ID = "apodictic.revision_decision.v1"
MEMORY_GLOB = "*_Revision_Memory.jsonl"
RECEIPTS_GLOB = "*_Revision_Receipts.md"
AUTHOR_EVENTS = ("decide", "rebind", "reopen", "unbind")
# Per-event fields beyond schema/memory_id/event/ts: (required, optional). Extend here, with the
# schema enum, to add an event (AP-SCORE's `outcome`).
EVENT_FIELDS = {
    "decide": ({"decision", "decided_by", "recorded_via", "decision_ref", "finding", "fingerprint"},
               {"note", "trigger", "disposition_ref", "session"}),
    "match": ({"run", "matched_id", "grade", "state"}, set()),
    "rebind": ({"decided_by", "recorded_via", "decision_ref", "run", "finding", "fingerprint"}, {"session"}),
    "reopen": ({"decided_by", "recorded_via", "decision_ref", "run"}, {"session"}),
    "unbind": ({"decided_by", "recorded_via", "decision_ref", "run", "matched_id"}, {"session"}),
}
# M2 owns attestation, so these are not M1 failures when missing.
ATTEST_FIELDS = {"decided_by", "recorded_via", "decision_ref"}
REVISIT_STATES = ("evidence-edited", "evidence-gone", "finding-changed", "trigger-fired")
CONFIDENCE_RANK = {"UNCERTAIN": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3}
GRADE_RANK = {"exact": 0, "anchored": 1, "structural": 2}
DISPOSITION_OF = {"rejected": "declined", "deferred": "deferred"}
_DATE_RE = re.compile(r"^(\d{4}-\d{2}(?:-\d{2})?)$")
_RUN_DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_")
_RM_RE = re.compile(r"^RM-([0-9]{2,})$")
RECEIPTS_HEAD = ("<!-- Receipts for the decisions you recorded in APODICTIC's revision memory. They hold none of your "
                 "words. Please don't edit this file: the tool stops at a line it did not write. -->")
_RECEIPT_RE = re.compile(r"^- Revision memory: (RM-[0-9]{2,}) recorded by the author\. <!-- decision: \1 "
                         r"(?:accepted|modified|rejected|deferred|keep|reopen|unbind) author \S+ [0-9a-f]{16} -->$")
_DECIDED_HEAD_RE = re.compile(r"^#{1,6}\s+Decided earlier\s*$", re.IGNORECASE | re.MULTILINE)
_PRESSURE_RE = re.compile(
    r"\b(?:still|again|you keep|keeps? (?:on )?(?:choosing|declining|refusing)|as noted before|as we said|"
    r"(?:second|third|fourth|fifth|\d+(?:st|nd|rd|th)) (?:draft|time|round)s?(?: running| in a row)?|"
    r"other writers|most writers)\b", re.IGNORECASE)


# ---------------------------------------------------------------- reading

def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):
        return None


def _bytes(path):
    """The file's bytes, or None if there is no such file. A file that is there but cannot be read raises
    OSError: taken for a missing one, it would be deleted or numbered afresh."""
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def _decoded(path, data):
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise OSError("%s is not UTF-8 text" % os.path.basename(path)) from None


def _text(path):
    """The file's text with \\n line endings, or None if there is no such file; anything else raises OSError."""
    data = _bytes(path)
    return None if data is None else _decoded(path, data).replace("\r\n", "\n").replace("\r", "\n")


def _norm(text):
    t = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    return t if t.endswith("\n") else t + "\n"


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _inside(root, rel):
    """rel resolved under root, or None if it escapes or is not a string."""
    if not isinstance(rel, str) or not rel:
        return None
    base = os.path.realpath(root)
    path = os.path.realpath(os.path.join(base, rel))
    return path if path == base or path.startswith(base + os.sep) else None


def _glob(folder, *pattern):
    """Files matching pattern in folder, whose own name is taken literally (`Ferry [draft]` is no wildcard)."""
    return sorted(glob.glob(os.path.join(glob.escape(folder), *pattern)))


def _listed(folder, pattern):
    """Files matching pattern directly in folder. Unlike _glob, a folder that cannot be read raises OSError."""
    try:
        names = os.listdir(folder)
    except (FileNotFoundError, NotADirectoryError):
        return []
    return [os.path.join(folder, n) for n in sorted(names) if fnmatch.fnmatch(n, pattern) and not n.startswith(".")]


def memory_path(root):
    found = _listed(root, MEMORY_GLOB)
    return found[0] if found else None


def run_names(root):
    runs = os.path.join(root, "runs")
    return sorted(d for d in os.listdir(runs) if os.path.isdir(os.path.join(runs, d))) if os.path.isdir(runs) else []


def draft_runs(root):
    """Run folders that hold a manuscript snapshot, in date order: the drafts, numbered from 1."""
    return [n for n in run_names(root)
            if _listed(os.path.join(root, "runs", n), "*_Manuscript_Snapshot_*.md")]


def run_name(root, run):
    """A run argument (a folder name under runs/, or a path ending in one) -> its folder name, or None."""
    if not isinstance(run, str):
        return None
    name = os.path.basename(os.path.normpath(run))
    if name != run and os.path.realpath(run) != os.path.realpath(os.path.join(root, "runs", name)):
        return None
    return name if name in run_names(root) else None


def load_run(root, name, cache=None):
    if cache is not None and name in cache:
        return cache[name]
    folder = os.path.join(root, "runs", name)
    snaps = _listed(folder, "*_Manuscript_Snapshot_*.md")
    ledgers = _listed(folder, "*_Findings_Ledger_*.md")
    raw = _text(snaps[0]) if snaps else None
    data = {"snapshot": _norm(raw) if raw is not None else None,
            "findings": findings_of(_text(ledgers[0]) or "") if ledgers else []}
    if cache is not None:
        cache[name] = data
    return data


def findings_of(ledger_text):
    out = []
    for btype, obj, _err in art.parse_blocks(ledger_text):
        if btype != "finding" or not isinstance(obj, dict) or not isinstance(obj.get("id"), str):
            continue
        origin, nn = rd._origin_nn(obj["id"])
        quote = obj.get("evidence_quote")
        out.append({
            "id": obj["id"], "origin": origin, "nn": nn,
            "chapter": rd._chapter_of(obj.get("evidence_refs")),
            "mechanism": obj.get("mechanism") if isinstance(obj.get("mechanism"), str) else "",
            "severity": obj.get("severity"), "confidence": obj.get("confidence"),
            "evidence_quote": _norm(quote).rstrip("\n") if isinstance(quote, str) and quote else None,
        })
    return out


def finding_copy(run, f):
    """The finding as the author saw it (the schema's `finding` object)."""
    out = {"run": run, "id": f["id"], "origin": f["origin"], "chapter": f["chapter"],
           "mechanism": f["mechanism"], "severity": f["severity"], "confidence": f["confidence"]}
    if f.get("evidence_quote"):
        out["evidence_quote"] = f["evidence_quote"]
    return out


# ---------------------------------------------------------------- snapshot evidence

def paragraph_at(snapshot, offset):
    """The blank-line-delimited block of the snapshot that holds offset."""
    lines = snapshot.split("\n")
    pos, idx = 0, 0
    for i, line in enumerate(lines):
        if offset <= pos + len(line):
            idx = i
            break
        pos += len(line) + 1
    a = b = idx
    while a > 0 and lines[a - 1].strip():
        a -= 1
    while b + 1 < len(lines) and lines[b + 1].strip():
        b += 1
    return "\n".join(lines[a:b + 1])


def chapter_at(snapshot, offset):
    """The chapter token of the last chapter heading before offset, else 'unplaced'."""
    chapter = "unplaced"
    pos = 0
    for line in snapshot.split("\n"):
        if pos > offset:
            break
        if line.startswith("#"):
            tok = art.chapter_token(line)
            if tok:
                chapter = tok
        pos += len(line) + 1
    return chapter


def quote_state(snapshot, quote):
    """(count, chapter_of_quote_or_None, paragraph_sha_or_None) for a quote in a snapshot."""
    if not snapshot or not quote:
        return 0, None, None
    count = snapshot.count(quote)
    if count != 1:
        return count, None, None
    start = snapshot.find(quote)
    return 1, chapter_at(snapshot, start), _sha(paragraph_at(snapshot, start))


def anchored(snapshot, finding):
    """The finding with its quote only if the quote is unique in this snapshot (reanchor's refusal)."""
    out = dict(finding)
    if out.get("evidence_quote") and quote_state(snapshot, out["evidence_quote"])[0] != 1:
        del out["evidence_quote"]
    return out


def fingerprint(snapshot, finding):
    fp = {"snapshot_sha256": _sha(snapshot)}
    quote = finding.get("evidence_quote")
    if quote:
        _n, _c, para = quote_state(snapshot, quote)
        fp["anchor"] = "quote"
        if para:
            fp["paragraph_sha256"] = para
    else:
        fp["anchor"] = "chapter" if finding.get("chapter", "unplaced") != "unplaced" else "document"
    return fp


# ---------------------------------------------------------------- fold + match

def _rm_key(memory_id):
    m = _RM_RE.match(memory_id or "")
    return (int(m.group(1)) if m else 10 ** 9, memory_id or "")


def fold(events):
    """memory_id -> entry for events in order. Only author and decide events change an entry."""
    entries = {}
    for ev in events:
        mid, kind = ev.get("memory_id"), ev.get("event")
        if kind == "decide":
            entries[mid] = {"memory_id": mid, "active": True, "decision": ev.get("decision"),
                            "note": ev.get("note"), "trigger": ev.get("trigger"),
                            "finding": ev.get("finding") or {}, "fingerprint": ev.get("fingerprint") or {},
                            "decided_run": (ev.get("finding") or {}).get("run"), "unbound": {}, "kept_run": None, "kept": {},
                            "decided_id": (ev.get("finding") or {}).get("id")}
        elif mid in entries:
            entry = entries[mid]
            if kind == "rebind":
                entry["finding"] = ev.get("finding") or {}
                entry["fingerprint"] = ev.get("fingerprint") or {}
                entry["kept_run"] = ev.get("run")
                seen = ev.get("finding") or {}
                # a keep with nothing matched copies the old finding; it confirms no finding of this run
                if seen.get("run") == ev.get("run"):  # each draft keeps its own confirmed finding
                    entry["kept"][ev.get("run")] = seen.get("id")
            elif kind == "reopen":
                entry["active"] = False
            elif kind == "unbind":
                entry["unbound"].setdefault(ev.get("run"), set()).add(ev.get("matched_id"))
    return entries


def _run_date(run):
    m = _RUN_DATE_RE.match(run) if isinstance(run, str) else None
    return m.group(1) if m else None


def _trigger_due(entry, run):
    """An ISO-date trigger (YYYY-MM or YYYY-MM-DD, a real date) is due on this run's date, unless the
    author already kept the decision on a run dated on or after it. Other text is coach-judged."""
    trigger, date = entry.get("trigger"), _run_date(run)
    if not date or not isinstance(trigger, str) or not _DATE_RE.match(trigger.strip()):
        return False
    trigger = trigger.strip()
    try:
        datetime.date.fromisoformat(trigger if len(trigger) == 10 else trigger + "-01")
    except ValueError:
        return False
    kept = _run_date(entry.get("kept_run"))
    if kept and kept[:len(trigger)] >= trigger:
        return False
    return date[:len(trigger)] >= trigger


def _own(entry, run):
    """The finding id the author paired with this entry on this run (kept there, or decided there)."""
    return entry["kept"].get(run) or (entry["decided_id"] if entry["decided_run"] == run else None)


def _rose(old, new, rank):
    return rank.get(new, 0) > rank.get(old, 0)


def compute_matches(entries, run, data):
    """Deterministic, one-to-one, graded. -> [{memory_id, matched_id, grade, state}] in RM order."""
    snapshot, findings = data["snapshot"], data["findings"]
    consumed, out = set(), []
    # a finding the author confirmed for one entry on this run is that entry's alone
    # (as is a finding decided on this run for the entry that decided it)
    reserved = {_own(e, run): m for m, e in entries.items() if e["active"] and _own(e, run)}
    for mid in sorted((m for m, e in entries.items() if e["active"]), key=_rm_key):
        entry = entries[mid]
        old = entry["finding"]
        quote = old.get("evidence_quote")
        count, q_chapter, para = quote_state(snapshot, quote) if quote else (0, None, None)
        old_tokens = rd._mech_tokens(old.get("mechanism"))
        struct_chapter = q_chapter or old.get("chapter")
        best = None
        for f in findings:
            if f["id"] in consumed or f["origin"] != old.get("origin") or reserved.get(f["id"], mid) != mid:
                continue
            if entry["decided_run"] == run and f["id"] != entry["decided_id"]:
                continue
            if f["id"] in entry["unbound"].get(run, ()):
                continue
            shared = bool(old_tokens & rd._mech_tokens(f["mechanism"]))
            if quote and count == 1 and f.get("evidence_quote") == quote:
                grade = "exact"
            elif quote and count == 1 and q_chapter != "unplaced" and f["chapter"] == q_chapter and shared:
                grade = "anchored"
            elif f["chapter"] == struct_chapter and shared:
                grade = "structural"
            else:
                continue
            confirmed = _own(entry, run) == f["id"]
            key = (not confirmed, GRADE_RANK[grade], f["nn"], f["id"])  # the author's own pairing first
            if best is None or key < best[0]:
                best = (key, grade, f)
        grade, new = (best[1], best[2]) if best else ("none", None)
        if new is not None:
            consumed.add(new["id"])
        if entry["decision"] == "deferred" and _trigger_due(entry, run):
            state = "trigger-fired"
        elif new is None:
            state = "dormant"
        elif (_rose(old.get("severity"), new["severity"], art.SEVERITY_RANK)
              or _rose(old.get("confidence"), new["confidence"], CONFIDENCE_RANK)
              or not (old_tokens & rd._mech_tokens(new["mechanism"]))):
            state = "finding-changed"
        elif quote and count == 0:
            state = "evidence-gone"
        elif quote and count == 1 and para != entry["fingerprint"].get("paragraph_sha256"):
            state = "evidence-edited"
        else:
            state = "fresh"
        out.append({"memory_id": mid, "matched_id": new["id"] if new else "", "grade": grade, "state": state})
    return out


def match_events(entries, run, data):
    m = _RUN_DATE_RE.match(run)
    ts = m.group(1) if m else run
    return [{"schema": SCHEMA_ID, "memory_id": r["memory_id"], "event": "match", "run": run,
             "matched_id": r["matched_id"], "grade": r["grade"], "state": r["state"], "ts": ts}
            for r in compute_matches(entries, run, data)]


def usable(events, root=None, texts=None):
    """Event objects with no per-line M1 error. With root, also drop author events that fail M2 against the
    texts _evidence read: an unattested decision never changes what the writer is shown."""
    good = [ev for _n, ev, err in events if err is None and isinstance(ev, dict) and not _line_errors(ev, "")]
    if root is None:
        return good
    return [ev for ev in good if ev.get("event") not in AUTHOR_EVENTS or not _m2(root, ev, "", texts)]


def parse_events(text):
    """[(lineno, obj_or_None, error_or_None)] for each non-blank line."""
    out = []
    for n, line in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), 1):
        if not line.strip():
            continue
        try:
            out.append((n, json.loads(line), None))
        except json.JSONDecodeError as exc:
            out.append((n, None, str(exc)))
    return out


def _dumps(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


class Memory:
    """The project's memory and receipts, read once. A command works everything out from this copy, and
    _commit writes only over files that still hold it. Raises OSError for a file that is there but cannot
    be read, and for a receipts file with a line --record did not write."""

    def __init__(self, root):
        self.root = root
        self.path = memory_path(root)
        self.start = _bytes(self.path) if self.path else None
        if self.path and self.start is None:
            raise OSError("%s changed while it was being read" % os.path.basename(self.path))
        self.text = _decoded(self.path, self.start or b"") if self.path else ""
        self.events = parse_events(self.text)
        self.receipts = {}  # path -> bytes
        self.receipted = set()  # every id a receipt names, also one that was forgotten
        for path in _listed(root, RECEIPTS_GLOB):
            data = _bytes(path)
            if data is not None:
                self.receipts[path] = data
                self.receipted |= _receipt_ids(path, _decoded(path, data))

    def evidence(self):
        """{real path: text or None} for every file an author event cites, each read once."""
        texts = {os.path.realpath(p): _decoded(p, data) for p, data in self.receipts.items()}
        for _n, ev, _err in self.events:
            rel = _cited(ev)
            path = _inside(self.root, rel)
            if path is None:
                continue
            if path not in texts:
                texts[path] = _text(path)
            if _is_receipts(rel) and not _receipt_ids(path, texts[path] or ""):
                raise OSError("%s is %s, but the memory holds decisions recorded in it. Restore it, or forget them"
                              % (rel, "missing" if texts[path] is None else "empty"))
        return texts

    def require_receipts(self, texts):
        """Before a write: a decision whose receipt is gone would silently count as never made."""
        lost = sorted({ev["memory_id"] for ev in usable(self.events)
                       if ev["event"] in AUTHOR_EVENTS and _is_receipts(_cited(ev)) and _m2(self.root, ev, "", texts)})
        if lost:
            raise OSError("%s: no receipt matches. Restore the receipts file, or forget and record again"
                          % ", ".join(lost))


def _cited(ev):
    ref = ev.get("decision_ref") if isinstance(ev, dict) and ev.get("event") in AUTHOR_EVENTS else None
    rel = ref.get("artifact") if isinstance(ref, dict) else None
    return rel if isinstance(rel, str) else None


def _is_receipts(rel):
    return rel is not None and os.path.basename(rel).lower().endswith(RECEIPTS_GLOB[1:].lower())


def _digest(ev):
    """Ties a receipt to the one event the author confirmed: left without it, it vouches for no other."""
    return _sha(_dumps({k: v for k, v in ev.items() if k != "decision_ref"}))[:16]


def _receipt_ids(path, text):
    ids = set()
    for n, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        hit = _RECEIPT_RE.match(line)
        if hit:
            ids.add(hit.group(1))
        elif line.strip() and line != RECEIPTS_HEAD:
            raise OSError("line %d of %s is not a receipt. Repair it, or move the line elsewhere"
                          % (n, os.path.basename(path)))
    return ids


# ---------------------------------------------------------------- rendering

_DECISION_PHRASE = {
    "accepted": "you agreed with this note",
    "modified": "you chose your own route",
    "rejected": "you decided to keep it as written",
    "deferred": "you set this aside",
}
_REVISIT_REASON = {
    "evidence-edited": "The paragraph around this has changed since you decided.",
    "evidence-gone": "The quoted line is no longer in this draft, so your decision is not applied.",
    "trigger-fired": "The time you set for this has come",
}


def _locus(finding):
    chapter = finding.get("chapter") or "unplaced"
    where = "Whole manuscript" if chapter == "unplaced" else chapter
    quote = finding.get("evidence_quote")
    return "%s, \u201c%s\u201d" % (where, quote) if quote else where


def _phrase(entry):
    text = _DECISION_PHRASE.get(entry["decision"], "you decided")
    if entry["decision"] == "modified" and entry.get("note"):
        text += " (\u201c%s\u201d)" % entry["note"]
    if entry["decision"] == "deferred" and entry.get("trigger"):
        text += " until %s" % entry["trigger"]
    return text


def render(root, run):
    """The "Decided earlier" section for a run, or '' when no entry matched."""
    memory = Memory(root)
    if not memory.path:
        return ""
    entries = fold(usable(memory.events, root, memory.evidence()))
    names = draft_runs(root)
    draft = {name: i + 1 for i, name in enumerate(names)}
    lines, data = [], load_run(root, run)
    now = {f["id"]: f for f in data["findings"]}
    for row in compute_matches(entries, run, data):
        entry = entries[row["memory_id"]]
        if entry["decided_run"] == run:
            continue  # decided on this draft's own letter; nothing earlier to show
        made = "draft %s" % draft.get(entry["decided_run"], "?")
        seen = dict(entry["finding"])
        if row["matched_id"] in now:  # name the place where the finding sits in this draft
            seen["chapter"] = now[row["matched_id"]]["chapter"]
        locus = _locus(seen)
        if row["state"] in REVISIT_STATES:
            if row["state"] == "finding-changed":
                new, old = now.get(row["matched_id"], {}), entry["finding"]
                moved = ["%s from %s to %s" % (k, old.get(k), new.get(k)) for k in ("severity", "confidence")
                         if new and new.get(k) != old.get(k)]
                reason = ("The note on this has changed since you decided: %s." % "; ".join(moved) if moved
                          else "The note on this now describes a different problem than the one you decided.")
            elif row["state"] == "trigger-fired":
                reason = "%s (%s)." % (_REVISIT_REASON["trigger-fired"], entry.get("trigger"))
            else:
                reason = _REVISIT_REASON[row["state"]]
            lines.append("- %s: %s Reopen it, or keep your decision from %s? <!-- revisit-offered: %s -->"
                         % (locus, reason, made, row["memory_id"]))
        elif row["grade"] in ("exact", "anchored"):
            lines.append("- %s: %s (%s). Evidence unchanged. <!-- memory: %s %s -->"
                         % (locus, _phrase(entry), made, row["memory_id"], row["matched_id"]))
        elif row["grade"] == "structural" and _own(entry, run) == row["matched_id"]:
            # the author confirmed this very finding for this draft
            check = ", chapter-level; not checked against the text" if not entry["finding"].get("evidence_quote") else ""
            lines.append("- %s: %s (%s; you confirmed it for this draft%s). <!-- memory: %s %s -->"
                         % (locus, _phrase(entry), made, check, row["memory_id"], row["matched_id"]))
        elif row["grade"] == "structural":
            check = " (chapter-level; not checked against the text)" if not entry["finding"].get("evidence_quote") else ""
            lines.append("- %s: possibly the decision from %s: %s%s. Confirm it or set it aside. <!-- memory-possible: %s %s -->"
                         % (locus, made, _phrase(entry), check, row["memory_id"], row["matched_id"]))
    return "### Decided earlier\n\n" + "\n".join(lines) + "\n" if lines else ""


_VIEW_WORDS = {"exact": "same quote", "anchored": "quote moved", "structural": "possible", "none": "not found",
               "fresh": "unchanged", "evidence-edited": "paragraph changed", "evidence-gone": "quote gone",
               "finding-changed": "the note changed", "trigger-fired": "your date has come", "dormant": "-"}


def view(root):
    """The writer's memory view: every remembered decision and where it stands (no coach-only copy)."""
    memory = Memory(root)
    if not memory.path:
        return "No revision memory in this project.\n"
    events = usable(memory.events, root, memory.evidence())
    entries, last = fold(events), {}
    for ev in events:
        if ev.get("event") == "match":
            last[ev["memory_id"]] = ev
    draft = {name: i + 1 for i, name in enumerate(draft_runs(root))}
    lines = ["# Revision memory", "", "Forget one with `forget <project> RM-NN`, or all with `forget <project> --all`.", "",
             "| Entry | Where | Decision | Made on | Last checked | Match | Evidence |",
             "|---|---|---|---|---|---|---|"]
    for mid in sorted(entries, key=_rm_key):
        entry, ev = entries[mid], last.get(mid)
        decision = _phrase(entry) if entry["active"] else "reopened (was: %s)" % _phrase(entry)
        if entry["kept_run"]:
            decision += "; kept on draft %s" % draft.get(entry["kept_run"], "?")
        checked = (("draft %s" % draft.get(ev["run"], "?"), _VIEW_WORDS[ev["grade"]], _VIEW_WORDS[ev["state"]])
                   if ev else ("not yet", "-", "-"))
        cells = (mid, _locus(entry["finding"]), decision, "draft %s" % draft.get(entry["decided_run"], "?")) + checked
        lines.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- validation

def _nested_errors(obj, where):
    schema = art.load_schema(SCHEMA_ID)
    errs = [e for e in art.validate_obj(obj, schema, where)
            if not any(e.endswith("missing required field '%s'" % f) for f in ATTEST_FIELDS)]
    for key in ("decision_ref", "disposition_ref", "finding", "fingerprint"):
        if isinstance(obj.get(key), dict):
            errs += art.validate_obj(obj[key], schema["properties"][key], "%s.%s" % (where, key))
    if isinstance(obj.get("note"), str) and len(obj["note"]) > 280:
        errs.append("%s: note is longer than 280 characters" % where)
    return errs


def _line_errors(ev, where):
    """Shape errors one line carries on its own (schema, nested objects, per-event fields)."""
    errs = _nested_errors(ev, where)
    for key in ("decision_ref", "finding", "fingerprint", "disposition_ref"):
        if key in ev and not isinstance(ev[key], dict) and key != "decision_ref":
            errs.append("%s: '%s' must be an object" % (where, key))
    kind = ev.get("event")
    if not isinstance(kind, str) or kind not in EVENT_FIELDS:
        return errs
    required, optional = EVENT_FIELDS[kind]
    allowed = required | optional | {"schema", "memory_id", "event", "ts"}
    errs += ["%s: %s event needs '%s'" % (where, kind, f) for f in sorted(required - ATTEST_FIELDS) if f not in ev]
    errs += ["%s: '%s' does not belong on a %s event" % (where, f, kind) for f in sorted(ev) if f not in allowed]
    return errs


def _m1(events):
    errs, state = [], {}
    for n, ev, err in events:
        where = "line %d" % n
        if err is not None or not isinstance(ev, dict):
            errs.append("%s: not a JSON object (%s)" % (where, err or "wrong type"))
            continue
        line = _line_errors(ev, where)
        errs += line
        kind, mid = ev.get("event"), ev.get("memory_id")
        if line or kind not in EVENT_FIELDS:
            continue
        if kind == "decide":
            decision = ev.get("decision")
            if (decision == "deferred") != ("trigger" in ev):
                errs.append("%s: trigger is required iff the decision is deferred" % where)
            if (decision in DISPOSITION_OF) != ("disposition_ref" in ev):
                errs.append("%s: disposition_ref is required iff the decision is rejected or deferred" % where)
            if "note" in ev and decision != "modified":
                errs.append("%s: a note belongs only on a modified decision" % where)
            if state.get(mid) == "active":
                errs.append("%s: %s is decided again without a reopen" % (where, mid))
            state[mid] = "active"
        elif state.get(mid) is None:
            errs.append("%s: %s event for %s before its decide" % (where, kind, mid))
        elif kind == "reopen":
            state[mid] = "reopened"
        elif state[mid] != "active" and kind in ("rebind", "unbind"):
            errs.append("%s: %s on reopened %s" % (where, kind, mid))
    return errs


def _m2(root, ev, where, texts):
    errs = []
    if ev.get("decided_by") != "author":
        errs.append("M2 %s: decided_by is not author" % where)
    if ev.get("recorded_via") not in ("terminal", "desktop"):
        errs.append("M2 %s: no author action recorded the event (recorded_via)" % where)
    ref = ev.get("decision_ref")
    if not isinstance(ref, dict):
        return errs + ["M2 %s: no decision_ref" % where]
    path = _inside(root, ref.get("artifact"))
    text = texts.get(path)
    marker = ref.get("marker")
    if isinstance(marker, str) and _spans_comments(marker):
        return errs + ["M2 %s: marker %r is not the body of one comment" % (where, marker)]
    if text is None:
        errs.append("M2 %s: decision_ref artifact %r does not resolve" % (where, ref.get("artifact")))
    elif not isinstance(marker, str) or not _comment_re(marker).search(text):
        errs.append("M2 %s: marker %r not found in %s" % (where, marker, ref.get("artifact")))
    else:
        kind = ev.get("event")
        want = {"decide": ev.get("decision"), "rebind": "keep"}.get(kind, kind)
        run = (ev.get("finding") or {}).get("run") if kind == "decide" else ev.get("run")
        if marker.split()[1:3] != [ev.get("memory_id"), want] or ref.get("run") != run:
            errs.append("M2 %s: marker %r is not this %s %s on %s" % (where, marker, want, ev.get("memory_id"), run))
        elif marker.split()[5:] not in ([], [_digest(ev)]):  # a marker in an older project's notes has none
            errs.append("M2 %s: the receipt for %s is for a different event" % (where, ev.get("memory_id")))
    return errs


def _m3(root, ev, where):
    ref = ev.get("disposition_ref")
    if not isinstance(ref, dict):
        return []
    path = _inside(root, ref.get("file"))
    try:
        sidecar = json.loads(_read(path)) if path else None
    except (TypeError, json.JSONDecodeError):
        sidecar = None
    execution = sidecar.get("execution") if isinstance(sidecar, dict) else None
    table = execution.get("finding_dispositions") if isinstance(execution, dict) else None
    record = table.get(ref.get("id")) if isinstance(table, dict) else None
    if not isinstance(record, dict):
        return ["M3 %s: no disposition record %s in %r" % (where, ref.get("id"), ref.get("file"))]
    errs = []
    if record.get("source") != "author":
        errs.append("M3 %s: the disposition record for %s was not the author's" % (where, ref.get("id")))
    if ref.get("id") != (ev.get("finding") or {}).get("id"):
        errs.append("M3 %s: disposition_ref names %s, the finding is %s" % (where, ref.get("id"), (ev.get("finding") or {}).get("id")))
    if record.get("disposition") != DISPOSITION_OF.get(ev.get("decision")):
        errs.append("M3 %s: memory says %s, the disposition record says %s"
                    % (where, ev.get("decision"), record.get("disposition")))
    elif ev.get("decision") == "deferred" and record.get("trigger") != ev.get("trigger"):
        errs.append("M3 %s: deferral trigger %r disagrees with the record's %r" % (where, ev.get("trigger"), record.get("trigger")))
    return errs


def _m4(root, ev, where, cache):
    finding, fp = ev.get("finding") or {}, ev.get("fingerprint") or {}
    run = ev.get("run") if ev.get("event") == "rebind" else finding.get("run")
    name = run_name(root, run)
    snapshot = load_run(root, name, cache)["snapshot"] if name else None
    if snapshot is None:
        return ["M4 %s: no snapshot for run %r" % (where, run)]
    errs = []
    source = run_name(root, finding.get("run"))
    ledger = {f["id"]: f for f in load_run(root, source, cache)["findings"]} if source else {}
    saw = ledger.get(finding.get("id"))
    keys = ("id", "origin", "chapter", "mechanism", "severity", "confidence")
    if saw is None or any(finding.get(k) != saw.get(k) for k in keys):
        errs.append("M4 %s: the stored finding is not %s as runs/%s's ledger has it"
                    % (where, finding.get("id"), finding.get("run")))
    quote = finding.get("evidence_quote")
    if saw is not None and quote and saw.get("evidence_quote") and quote != saw["evidence_quote"]:
        errs.append("M4 %s: the stored quote is not the ledger's" % where)
    if quote and quote_state(snapshot, quote)[0] != 1:
        errs.append("M4 %s: quote occurs %d times in runs/%s" % (where, quote_state(snapshot, quote)[0], name))
    elif fp != fingerprint(snapshot, finding):
        errs.append("M4 %s: fingerprint does not recompute from runs/%s" % (where, name))
    return errs


def _w2(root):
    warns = []
    for path in _glob(root, "runs", "*", "*_Editorial_Letter_*.md"):
        text = _read(path) or ""
        head = _DECIDED_HEAD_RE.search(text)
        if not head:
            continue
        rest = text[head.end():]
        end = re.search(r"^#{1,6}\s", rest, re.MULTILINE)
        section = re.sub(r"<!--.*?-->", "", rest[:end.start()] if end else rest, flags=re.DOTALL)
        section = re.sub(r"\u201c[^\u201d\n]*\u201d", "", section)  # quoted manuscript text and notes are the author's
        for hit in sorted(set(m.group(0).lower() for m in _PRESSURE_RE.finditer(section))):
            warns.append("W2 %s: pressure language %r in Decided earlier" % (os.path.relpath(path, root), hit))
    return warns


def validate(root, strict=False):
    try:
        return _validate(root, strict)
    except OSError as exc:
        return 1, ["ERROR: %s" % exc, "revision-memory: FAIL (not checked)"]


def _validate(root, strict):
    memory = Memory(root)
    if not memory.path:
        return 0, ["revision-memory: PASS (no %s in %s)" % (MEMORY_GLOB, root)]
    events, texts = memory.events, memory.evidence()
    errs = ["M1 " + e for e in _m1(events)]
    warns = []
    good = [(n, ev) for n, ev, err in events
            if err is None and isinstance(ev, dict) and not _line_errors(ev, "")]
    cache, so_far, recomputed = {}, [], {}
    last_match, answered = {}, set()
    for n, ev in good:
        where, kind = "line %d" % n, ev.get("event")
        unattested = False
        if kind in AUTHOR_EVENTS:
            m2 = _m2(root, ev, where, texts)
            warns += m2
            unattested = bool(m2)
            answered.add((ev.get("memory_id"), ev.get("run")))
        if kind == "decide":
            warns += _m3(root, ev, where)
        if kind in ("decide", "rebind"):
            warns += _m4(root, ev, where, cache)
        if kind == "match":
            name = run_name(root, ev.get("run"))
            if name is None:
                warns.append("M5 %s: run %r is not under runs/" % (where, ev.get("run")))
            else:
                key = (name, len(so_far))
                if key not in recomputed:
                    rows = compute_matches(fold(so_far), name, load_run(root, name, cache))
                    recomputed[key] = {r["memory_id"]: r for r in rows}
                want = recomputed[key].get(ev.get("memory_id"))
                got = {k: ev.get(k) for k in ("matched_id", "grade", "state")}
                if want is None or got != {k: want[k] for k in got}:
                    warns.append("M5 %s: stored match %s for %s does not recompute (recomputed: %s)"
                                 % (where, _dumps(got), ev.get("memory_id"),
                                    _dumps({k: want[k] for k in got}) if want else "no active entry"))
                last_match[ev.get("memory_id")] = (ev.get("run"), ev.get("state"))
            continue
        if not unattested:  # the same effective memory match and render use
            so_far.append(ev)
    for mid, (run, state) in sorted(last_match.items()):
        if state not in REVISIT_STATES or (mid, run) in answered:
            continue
        offered = any(re.search(r"<!--\s*revisit-offered:\s*%s\s*-->" % re.escape(mid), _read(p) or "")
                      for p in _glob(os.path.join(root, "runs", run), "*.md"))
        if not offered:
            warns.append("W1 %s is %s in runs/%s and no revisit offer was made" % (mid, state, run))
    warns += _w2(root)
    lines = ["ERROR: " + e for e in errs] + [("ERROR: " if strict else "WARN: ") + w for w in warns]
    code = 1 if errs or (strict and warns) else 0
    lines.append("revision-memory: %s (%d entr%s, %d event(s), %d error(s), %d warning(s))" % (
        "FAIL" if code else "PASS", len(fold([ev for _n, ev in good])),
        "y" if len(fold([ev for _n, ev in good])) == 1 else "ies", len(events), len(errs), len(warns)))
    return code, lines


# ---------------------------------------------------------------- writers

def _check(path, read):
    """path's lstat, or None if there is no such file. Raises OSError if it no longer holds the bytes this
    command read, or cannot be written. A link is refused: writing it would change some other file."""
    try:
        now = os.lstat(path)
    except FileNotFoundError:
        now = None
    if now is not None:
        if stat.S_ISLNK(now.st_mode) or now.st_nlink > 1:
            raise OSError("%s is a link to another file" % os.path.basename(path))
        os.close(os.open(path, os.O_WRONLY))
    if _bytes(path) != read:
        raise OSError("%s changed after it was read" % os.path.basename(path))
    return now


def _replace(path, read, data):
    """Write one of the tool's own files whole or not at all: a full disk leaves the old file as it was."""
    old = _check(path, read)
    new = "%s.%d.new" % (path, os.getpid())
    # the copy of a private file is private from the start; a first file gets the usual permissions
    fd = os.open(new, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600 if old else 0o666)
    try:
        try:
            fh = os.fdopen(fd, "wb")
        except BaseException:
            with contextlib.suppress(OSError):
                os.close(fd)
            raise
        with fh:  # closed before the rename: Windows cannot rename an open file
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if old:
            os.chmod(new, stat.S_IMODE(old.st_mode))
        _check(path, read)
        os.replace(new, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(new)
        raise


def _commit(changes):
    """The only writer. changes is [(path, bytes as read, new bytes or None to delete)], in an order that is
    safe to stop after any of them. Every file is checked before the first is written."""
    for path, read, _new in changes:
        _check(path, read)
    for path, read, new in changes:
        if new is None:
            _check(path, read)
            os.remove(path)
        else:
            _replace(path, read, new)


def _added(prior, lines):
    """prior with whole lines appended. A last line without its newline would swallow the first of them."""
    prior = prior or b""
    return prior + (b"" if not prior or prior.endswith(b"\n") else b"\n") + "".join(
        line + "\n" for line in lines).encode("utf-8")


def _marker_line(mid, marker):
    return "- Revision memory: %s recorded by the author. <!-- %s -->" % (mid, marker)


def _spans_comments(marker):
    return "-->" in marker or "<!--" in marker


def _comment_re(marker):
    """The comment whose body is this marker, in a file with any line endings."""
    body = r"(?:\r\n|\r|\n)".join(re.escape(part) for part in marker.split("\n"))
    return re.compile(r"<!--\s*%s\s*-->" % body)


def _receipts_path(path):
    return path[:-len(MEMORY_GLOB) + 1] + RECEIPTS_GLOB[1:]


def forget(root, target):
    """Drop every event for one entry, or the whole memory. The memory goes first, in one write. One entry's
    receipt stays, so that its id is not used again; --all then clears the receipts too."""
    everything = target == "--all"
    try:
        memory = Memory(root)
        path = memory.path
        others = {_receipts_path(p) for p in _listed(root, MEMORY_GLOB) if p != path}
    except OSError as exc:
        return 1, ["forget: %s; nothing was changed" % exc]
    spare = [(p, data, None) for p, data in memory.receipts.items() if p not in others] if everything else []
    if not path and not spare:
        return 0, ["forget: no memory file; nothing to forget"]
    lines = re.findall(r"[^\n]*\n|[^\n]+", memory.text)  # each with its own line ending, so the rest stays byte for byte
    gone = [line for line in lines if everything or _forgets(line, target)]
    if not gone and not everything:
        return 1, ["forget: no %s here; nothing was changed" % target]
    if everything:
        change = [(path, memory.start, None)] if path else []
    else:
        runs = {_field(line, "run") for line in gone}
        # match events are recomputable; drop those runs' matches so the survivors re-match cleanly
        kept = [line for line in lines if not _forgets(line, target)
                and not (_field(line, "event") == "match" and _field(line, "run") in runs)]
        change = [(path, memory.start, "".join(kept).encode("utf-8"))]
    try:
        for p, data, _new in spare:
            _check(p, data)
        _commit(change)
    except OSError as exc:
        return 1, ["forget: %s. Nothing was changed; fix that and run forget again" % exc]
    said = ["forget: %s removed" % ("all of memory" if everything else target)]
    said += _left_in_notes(root, [ev for _n, ev, _err in parse_events("".join(gone))])
    try:
        _commit(spare)
    except OSError as exc:
        return 1, said + ["forget: the receipts could not be cleared (%s). They hold none of your words; "
                          "run forget --all again" % exc]
    kept_in = [os.path.basename(p) for p in memory.receipts if target in _receipt_ids(p, memory.receipts[p].decode("utf-8"))]
    return 0, said + ["forget: %s keeps its receipt (the number, the kind of decision, the date and a checksum), "
                      "so that %s is not used again" % (n, target) for n in kept_in]


def _left_in_notes(root, events):
    """Older versions put markers in the author's notes. The tool does not edit those; it says where they are."""
    notes = set()
    for ev in events:
        rel = _cited(ev)
        path, marker = _inside(root, rel), ev["decision_ref"].get("marker") if rel else None
        if path is None or _is_receipts(rel) or not isinstance(marker, str):
            continue
        try:
            if _comment_re(marker).search(_text(path) or ""):
                notes.add((rel, marker))
        except OSError:
            notes.add((rel, marker))
    return ["forget: this tool doesn't edit your notes. %s may still hold <!-- %s -->; it no longer does anything, "
            "and you can delete it by hand" % note for note in sorted(notes)]


def _field(line, key):
    try:
        value = json.loads(line).get(key)
    except (json.JSONDecodeError, AttributeError):
        return None
    return value if isinstance(value, str) else None


def _forgets(line, target):
    try:
        return json.loads(line).get("memory_id") == target
    except (json.JSONDecodeError, AttributeError):
        return False


def _disposition_for(root, run, fid):
    for rel in (os.path.join("runs", run, "Diagnostic_State.meta.json"), "Diagnostic_State.meta.json"):
        try:
            sidecar = json.loads(_text(os.path.join(root, rel)) or "")
        except json.JSONDecodeError:
            continue
        execution = sidecar.get("execution") if isinstance(sidecar, dict) else None
        table = execution.get("finding_dispositions") if isinstance(execution, dict) else None
        record = table.get(fid) if isinstance(table, dict) else None
        if isinstance(record, dict) and record.get("source") == "author":
            return rel.replace(os.sep, "/"), record
    return None, None


def record(root, run_arg, ask=input, out=print, now=None):
    """The author records this round's decisions in their own terminal; a typed yes writes them."""
    try:
        return _record(root, run_arg, ask, out, now)
    except OSError as exc:
        out("--record: %s. No decision was recorded." % exc)
        return 1


def _record(root, run_arg, ask, out, now):
    if ask is input and (sys.stdin is None or not sys.stdin.isatty()):
        out("--record: refused. The author must run this in their own terminal; nothing was written.")
        return 1
    prompt = ask

    def ask(text):
        try:
            return prompt(text)
        except EOFError:
            return ""
    run = run_name(root, run_arg)
    if run is None:
        out("--record: %r is not a run folder under %s/runs" % (run_arg, root))
        return 2
    data = load_run(root, run)
    if data["snapshot"] is None:
        out("--record: runs/%s has no manuscript snapshot" % run)
        return 1
    memory = Memory(root)
    path = memory.path
    if path is None:
        stems = [os.path.basename(p).split("_Findings_Ledger_")[0]
                 for p in _listed(os.path.join(root, "runs", run), "*_Findings_Ledger_*.md")]
        path = os.path.join(root, "%s_Revision_Memory.jsonl" % (stems[0] if stems else "Project"))
    receipts = _receipts_path(path)
    texts = memory.evidence()
    memory.require_receipts(texts)
    events = usable(memory.events, root, texts)
    entries = fold(events)
    stamp = (now or datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H-%M")
    stored = [ev.get("memory_id") for _n, ev, _e in memory.events if isinstance(ev, dict)]  # unattested lines too
    next_id = max([_rm_key(m)[0] for m in stored + sorted(memory.receipted) if isinstance(m, str) and _RM_RE.match(m)] + [0]) + 1
    pending, possible, settled = [], [], set()
    for row in compute_matches(entries, run, data):
        entry = entries[row["memory_id"]]
        if _own(entry, run) == row["matched_id"] or row["matched_id"] in entry["unbound"].get(run, ()):
            settled.add(row["matched_id"])  # the author already answered for this draft
        elif row["state"] in REVISIT_STATES:
            pending.append(row)
        elif row["grade"] in ("anchored", "structural"):
            possible.append(row)  # the author can correct a match that is not an exact quote
        elif row["grade"] == "exact":
            settled.add(row["matched_id"])
    decided_here = {e["decided_id"] for e in entries.values() if e["decided_run"] == run}
    by_id = {f["id"]: f for f in data["findings"]}
    plan = []
    for row in pending:
        entry = entries[row["memory_id"]]
        out("%s (%s): %s, decided %s. Now %s." % (row["memory_id"], _locus(entry["finding"]), entry["decision"],
                                                  entry["decided_run"], row["state"]))
        correctable = row["grade"] in ("anchored", "structural")
        answer = ask("  keep / reopen%s / Enter to skip: " % (" / different problem (d)" if correctable else "")).strip().lower()
        if answer == "d" and correctable:
            plan.append({"mid": row["memory_id"], "kind": "unbind", "label": row["matched_id"], "row": row})
        elif answer in ("keep", "reopen"):
            if answer == "keep":
                settled.add(row["matched_id"])
            plan.append({"mid": row["memory_id"], "kind": answer, "label": row["matched_id"] or "-", "row": row})
    for row in possible:
        entry, f = entries[row["memory_id"]], by_id[row["matched_id"]]
        out("%s (%s, %s) may be %s %s [%s]: %s" % (row["memory_id"], entry["decision"], _locus(entry["finding"]),
                                                  f["id"], f["chapter"], f["severity"], f["mechanism"]))
        answer = ask("  same problem (s) / different problem (d) / Enter to skip: ").strip().lower()[:1]
        if answer == "s":  # confirming rebinds the decision to this draft, so it is not asked again
            settled.add(f["id"])
            plan.append({"mid": row["memory_id"], "kind": "keep", "label": f["id"], "row": row})
        elif answer == "d":
            plan.append({"mid": row["memory_id"], "kind": "unbind", "label": f["id"], "row": row})
        else:
            settled.add(f["id"])
    for f in data["findings"]:
        if f["id"] in settled or f["id"] in decided_here:
            continue
        out("%s %s [%s]: %s" % (f["id"], f["chapter"], f["severity"], f["mechanism"]))
        kind = {"a": "accepted", "m": "modified", "r": "rejected", "d": "deferred"}.get(
            ask("  accepted (a) / modified (m) / rejected (r) / deferred (d) / Enter to skip: ").strip().lower()[:1])
        if not kind:
            continue
        extra = {}
        if kind == "modified":
            note = ask("  your note, optional, up to 280 characters: ").strip()
            if len(note) > 280:
                out("  note is over 280 characters; skipped")
                continue
            if note:
                extra["note"] = note
        if kind in DISPOSITION_OF:
            rel, rec = _disposition_for(root, run, f["id"])
            if rec is None or rec.get("disposition") != DISPOSITION_OF[kind]:
                out("  no author %s disposition for %s in this run; record it with the coach first. Skipped."
                    % (DISPOSITION_OF[kind], f["id"]))
                continue
            extra["disposition_ref"] = {"file": rel, "id": f["id"]}
            if kind == "deferred":
                extra["trigger"] = rec.get("trigger")
        plan.append({"mid": "RM-%02d" % next_id, "kind": kind, "label": f["id"], "finding": f, "extra": extra})
        next_id += 1
    if not plan:
        out("--record: nothing to record.")
        return 0
    out("\nAbout to record:")
    for item in plan:
        out("  %s: %s (%s)" % (item["mid"], item["kind"], item["label"]))
    if ask("Author, type yes to record these decisions: ").strip().lower() != "yes":
        out("--record: not confirmed; nothing was written.")
        return 1
    new, lines = [], []
    for item in plan:
        mid, kind = item["mid"], item["kind"]
        base = {"schema": SCHEMA_ID, "memory_id": mid, "decided_by": "author", "recorded_via": "terminal",
                "ts": stamp}
        if kind == "keep":
            old = entries[mid]["finding"]
            if item["row"]["matched_id"] in by_id:
                seen = finding_copy(run, by_id[item["row"]["matched_id"]])
                if not seen.get("evidence_quote") and old.get("evidence_quote"):
                    seen["evidence_quote"] = old["evidence_quote"]  # keep the author's anchor if it still stands
            else:
                seen = dict(old)  # nothing matched this round: keep the decision as it was
            seen = anchored(data["snapshot"], seen)
            base.update(event="rebind", run=run, finding=seen, fingerprint=fingerprint(data["snapshot"], seen))
        elif kind == "reopen":
            base.update(event="reopen", run=run)
        elif kind == "unbind":
            base.update(event="unbind", run=run, matched_id=item["row"]["matched_id"])
        else:
            f = anchored(data["snapshot"], finding_copy(run, item["finding"]))
            base.update(event="decide", decision=kind, finding=f,
                        fingerprint=fingerprint(data["snapshot"], f), **item["extra"])
        marker = "decision: %s %s author %s %s" % (mid, kind, stamp, _digest(base))
        base["decision_ref"] = {"run": run, "artifact": os.path.basename(receipts), "marker": marker}
        new.append(base)
        lines.append(_marker_line(mid, marker))
    if memory_path(root) != memory.path:
        raise OSError("the memory changed while you were answering")
    held = memory.receipts.get(receipts)
    _commit([(receipts, held, _added(held, lines if held else [RECEIPTS_HEAD] + lines)),  # first: a spare receipt is harmless
             (path, memory.start, _added(memory.start, [_dumps(ev) for ev in new]))])
    out("--record: wrote %d event(s) to %s" % (len(new), os.path.basename(path)))
    return 0


def match(root, run, write=False, out=print):
    """Print this run's match events; with write, append them to the memory."""
    memory = Memory(root)
    if not memory.path:
        out("match: no memory file; nothing to match")
        return 0
    texts = memory.evidence()
    if write:
        memory.require_receipts(texts)
    lines = [_dumps(ev) for ev in match_events(fold(usable(memory.events, root, texts)), run, load_run(root, run))]
    if write and lines:
        _commit([(memory.path, memory.start, _added(memory.start, lines))])
    for line in lines:
        out(line)
    return 0


# ---------------------------------------------------------------- the Ferry fixture

_FERRY_RUNS = ("2027-01-10_opus55_core-de", "2027-02-07_opus55_core-de", "2027-03-07_opus55_core-de")
_Q_KEEP = "At the far dock, Mara explained to herself why she had stayed."
_Q_REVEAL = "Tomas already knew where the ledger was."
_FERRY_DRAFTS = (
    "# Chapter 1\n\nMara counted the cars onto the ferry twice.\n\nThe engine coughed. " + _Q_REVEAL +
    "\n\n# Chapter 2\n\nThe crossing took longer than the timetable said.\n\n" + _Q_KEEP + "\n",
    "# Chapter 1\n\nMara counted the cars onto the ferry twice, then a third time.\n\nThe engine coughed. " +
    _Q_REVEAL + "\n\n# Chapter 2\n\nThe crossing took longer than the timetable said.\n\n" + _Q_KEEP + "\n",
    "# Chapter 1\n\nMara counted the cars onto the ferry twice, then a third time.\n\n# Chapter 2\n\n"
    "The engine coughed. " + _Q_REVEAL + "\n\n# Chapter 3\n\nThe crossing took longer than the timetable said.\n\n"
    + _Q_KEEP + "\n",
)


def _ferry_finding(fid, chapter, mechanism, severity, confidence, quote=None):
    obj = {"schema": "apodictic.finding.v1", "id": fid, "mechanism": mechanism, "severity": severity,
           "confidence": confidence, "evidence_refs": [chapter], "fix_class": "see the pass",
           "risk_if_fixed": "none recorded"}
    if quote:
        obj["evidence_quote"] = quote
    return obj


_FERRY_LEDGERS = (
    [_ferry_finding("F-P5-01", "Chapter 2", "closing line explains the choice the scene already dramatized",
                    "Should-Fix", "MEDIUM", _Q_KEEP),
     _ferry_finding("F-P8-01", "Chapter 1", "reveal arrives after the reader has inferred the ledger",
                    "Should-Fix", "MEDIUM", _Q_REVEAL),
     _ferry_finding("F-P2-01", "Chapter 2", "crossing chapter sags before the dock", "Could-Fix", "LOW")],
    [_ferry_finding("F-P5-01", "Chapter 1", "counting beat repeats without new pressure", "Could-Fix", "LOW",
                    "Mara counted the cars onto the ferry twice, then a third time."),
     _ferry_finding("F-P5-02", "Chapter 2", "closing line explains the choice the scene already dramatized",
                    "Should-Fix", "MEDIUM", _Q_KEEP),
     _ferry_finding("F-P8-01", "Chapter 1", "reveal arrives after the reader has inferred the ledger",
                    "Should-Fix", "MEDIUM", _Q_REVEAL),
     _ferry_finding("F-P2-01", "Chapter 2", "crossing chapter sags before the dock", "Could-Fix", "LOW")],
    [_ferry_finding("F-P5-01", "Chapter 3", "closing line explains the choice the scene already dramatized",
                    "Should-Fix", "MEDIUM", _Q_KEEP),
     _ferry_finding("F-P8-01", "Chapter 2", "ledger reveal lands late", "Should-Fix", "MEDIUM"),
     _ferry_finding("F-P2-01", "Chapter 3", "crossing chapter sags before the dock", "Could-Fix", "LOW")],
)


def _write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_run(root, run, draft, findings, project="Ferry"):
    label = run.rsplit("_", 1)[0]
    folder = os.path.join(root, "runs", run)
    _write(os.path.join(folder, "%s_Manuscript_Snapshot_%s.md" % (project, label)), draft)
    blocks = "".join("<!-- apodictic:finding\n%s\n-->\n\n" % json.dumps(f, indent=2) for f in findings)
    _write(os.path.join(folder, "%s_Findings_Ledger_%s.md" % (project, label)),
           "## Findings Ledger (synthetic Ferry fixture)\n\n" + blocks)


def scripted_author(**answers):
    """(ask, out) for --record: answers keyed by the RM or F id the prompt is about (F_P5_01 for
    F-P5-01), a list for several prompts; anything unnamed is skipped, and the author types yes."""
    seen = {"id": None}
    queues = {k.replace("_", "-"): list(v) if isinstance(v, list) else [v] for k, v in answers.items()}

    def out(*parts):
        words = " ".join(str(p) for p in parts).split()
        if words and re.match(r"^(RM|F)-", words[0]):
            seen["id"] = words[0]

    def ask(prompt):
        if prompt.startswith("Author, type yes"):
            return "yes"
        queue = queues.get(seen["id"]) or []
        return queue.pop(0) if queue else ""
    return ask, out


def build_ferry(root):
    """The synthetic three-draft Ferry project (spec § Acceptance checks); the canonical fixture."""
    for run, draft, findings in zip(_FERRY_RUNS, _FERRY_DRAFTS, _FERRY_LEDGERS):
        write_run(root, run, draft, findings)
    r1 = _FERRY_RUNS[0]
    _write(os.path.join(root, "runs", r1, "Diagnostic_State.meta.json"), json.dumps({
        "$comment": "Filed copy of the sidecar at draft 1: the author's set-aside decisions.",
        "project": "Ferry", "execution": {"finding_states": {}, "finding_dispositions": {
            "F-P5-01": {"schema": "apodictic.finding_disposition.v1", "id": "F-P5-01", "disposition": "declined",
                        "reason": "the closing explanation is Mara's voice", "source": "author", "session": 2,
                        "ts": "2027-01-10T15:02:00Z"},
            "F-P2-01": {"schema": "apodictic.finding_disposition.v1", "id": "F-P2-01", "disposition": "deferred",
                        "reason": "wait for the early readers", "source": "author", "session": 2,
                        "ts": "2027-01-10T15:04:00Z", "trigger": "2027-03-01"}}}}, indent=2) + "\n")
    ask, out = scripted_author(F_P5_01="r", F_P8_01=["m", "Cutting the flashback instead of moving it."], F_P2_01="d")
    record(root, r1, ask=ask, out=out,
           now=datetime.datetime(2027, 1, 10, 15, 2, tzinfo=datetime.timezone.utc))
    for run in _FERRY_RUNS[1:]:
        match(root, run, write=True, out=lambda *_a: None)
    r3 = _FERRY_RUNS[2]
    _write(os.path.join(root, "runs", r3, "Ferry_Editorial_Letter_%s.md" % r3.rsplit("_", 1)[0]),
           "# Development Edit: The Ferry (synthetic)\n\n## What Needs Work\n\n" + render(root, r3))


# ---------------------------------------------------------------- self-test (spec acceptance arms)

def run_self_test():
    failed = []

    def chk(name, cond):
        print("  %s: %s" % (name, "OK" if cond else "FAIL"))
        if not cond:
            failed.append(name)

    def rows(root, run):
        entries = fold(usable(Memory(root).events))
        return {r["memory_id"]: r for r in compute_matches(entries, run, load_run(root, run))}

    def fresh_copy(base, tag):
        dst = os.path.join(base, tag)
        shutil.copytree(os.path.join(base, "ferry"), dst)
        return dst

    def edit_memory(root, fn):
        path = memory_path(root)
        lines = [json.loads(line) for line in (_read(path) or "").splitlines() if line.strip()]
        fn(lines)
        _write(path, "".join(_dumps(ev) + "\n" for ev in lines))

    def quietly(argv):
        with contextlib.redirect_stdout(io.StringIO()):
            return main(argv)

    r1, r2, r3 = _FERRY_RUNS
    with tempfile.TemporaryDirectory(prefix="revision-memory-") as base:
        ferry = os.path.join(base, "ferry")
        build_ferry(ferry)
        code, _lines = validate(ferry, strict=True)
        chk("baseline_ferry_strict_pass", code == 0)

        # 1 + 2: exact, fresh, renumbered; Decided earlier; ledger untouched by matching.
        got = rows(ferry, r2)
        chk("a1_exact_fresh", got["RM-01"]["grade"] == "exact" and got["RM-01"]["state"] == "fresh")
        chk("a2_renumbered_id_still_exact", got["RM-01"]["matched_id"] == "F-P5-02")
        section = render(ferry, r2)
        chk("a1_decided_earlier_line", "Evidence unchanged. <!-- memory: RM-01 F-P5-02" in section)
        ledger = glob.glob(os.path.join(ferry, "runs", r2, "*_Findings_Ledger_*.md"))[0]
        before = _read(ledger)
        with contextlib.redirect_stdout(io.StringIO()):
            assert main(["revision_memory.py", "match", ferry, r2, "--write"]) == 0
        chk("a1_ledger_unchanged_by_matching", _read(ledger) == before)

        # 3: chapter split moves the quoted paragraph intact.
        got = rows(ferry, r3)
        chk("a3_moved_quote_anchored_fresh", got["RM-02"]["grade"] == "anchored" and got["RM-02"]["state"] == "fresh")

        # 4 + 7: edited paragraph -> one offer; keep rebinds; an unchanged next draft stays quiet.
        edited = fresh_copy(base, "edited")
        snap = glob.glob(os.path.join(edited, "runs", r3, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap).replace("The engine coughed.", "The engine coughed twice."))
        got = rows(edited, r3)
        section = render(edited, r3)
        chk("a4_edited_paragraph", got["RM-02"]["state"] == "evidence-edited" and
            section.count("revisit-offered: RM-02") == 1 and "memory: RM-02" not in section)
        ask, out = scripted_author(RM_02="keep", RM_03="keep")  # RM-03's deferral date has come too
        record(edited, r3, ask=ask, out=out)
        r4 = "2027-04-04_opus55_core-de"
        write_run(edited, r4, _read(snap), _FERRY_LEDGERS[2])
        got, section = rows(edited, r4), render(edited, r4)
        chk("a7_keep_then_quiet", got["RM-02"]["state"] == "fresh" and got["RM-03"]["state"] != "trigger-fired"
            and "revisit-offered" not in section)

        # Author corrections (increment 2): "different problem" unbinds for this run and frees the
        # finding for a fresh decision; "same problem" on a possibility rebinds it; the view lists all.
        fix = fresh_copy(base, "correct")
        ask, out = scripted_author(RM_02="d", F_P8_01="a")  # a different problem, then a fresh decision on it
        record(fix, r3, ask=ask, out=out)
        got = rows(fix, r3)
        chk("author_unbinds_a_wrong_match", got["RM-02"]["matched_id"] != "F-P8-01" and
            "memory: RM-02" not in render(fix, r3) and validate(fix, strict=True)[0] == 0 and
            any(ev["event"] == "decide" and ev["finding"]["id"] == "F-P8-01" for ev in usable(Memory(fix).events)))
        dup2 = fresh_copy(base, "confirm")
        snap = glob.glob(os.path.join(dup2, "runs", r2, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap) + "\n" + _Q_KEEP + "\n")
        ask, out = scripted_author(RM_01="s")  # RM-01's duplicated-quote possibility is the same problem
        record(dup2, r2, ask=ask, out=out)
        events = usable(Memory(dup2).events)
        asked = []
        record(dup2, r2, ask=lambda p: asked.append(p) or "", out=lambda *_a: None)
        chk("author_confirms_a_possibility", any(ev["event"] == "rebind" and ev["memory_id"] == "RM-01"
                                                 and ev["finding"]["id"] == "F-P5-02" for ev in events)
            and sum("same problem" in p for p in asked) == 1)  # a second pass asks only about RM-03
        listed = view(fix)
        chk("view_lists_every_entry", all("| %s |" % m in listed for m in ("RM-01", "RM-02", "RM-03")))

        # 5: the quote is cut; the mechanism still matches structurally.
        gone = fresh_copy(base, "gone")
        snap = glob.glob(os.path.join(gone, "runs", r2, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap).replace(_Q_KEEP, "She stayed."))
        ledger = glob.glob(os.path.join(gone, "runs", r2, "*_Findings_Ledger_*.md"))[0]
        _write(ledger, _read(ledger).replace(',\n  "evidence_quote": "%s"' % _Q_KEEP, ""))
        got, section = rows(gone, r2), render(gone, r2)
        chk("a5_gone_quote", got["RM-01"]["grade"] == "structural" and got["RM-01"]["state"] == "evidence-gone"
            and section.count("revisit-offered: RM-01") == 1 and "memory: RM-01" not in section)

        # 6: the quote now appears twice: a possibility only.
        dup = fresh_copy(base, "dup")
        snap = glob.glob(os.path.join(dup, "runs", r2, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap) + "\n" + _Q_KEEP + "\n")
        got, section = rows(dup, r2), render(dup, r2)
        chk("a6_duplicated_quote_structural", got["RM-01"]["grade"] == "structural" and
            "memory-possible: RM-01" in section and "memory: RM-01" not in section)

        # 9: no author.
        hostile = fresh_copy(base, "no-author")
        edit_memory(hostile, lambda evs: evs[0].pop("decided_by"))
        code, lines = validate(hostile, strict=True)
        chk("a9_missing_decided_by_fails_M2", code == 1 and any("M2 line 1" in ln for ln in lines))
        hostile = fresh_copy(base, "bad-marker")
        edit_memory(hostile, lambda evs: evs[0]["decision_ref"].update(marker="decision: RM-01 decide author 1999-01-01T00-00"))
        code, lines = validate(hostile, strict=True)
        chk("a9_missing_marker_fails_M2", code == 1 and any("M2 line 1: marker" in ln for ln in lines))
        chk("a9_unattested_decision_is_not_applied", "memory: RM-01" not in render(hostile, r2))
        before, stdin = _read(memory_path(hostile)), sys.stdin
        sys.stdin = io.StringIO("r\nyes\n")  # an agent piping answers is not an author at a terminal
        try:
            refused = record(hostile, r3, out=lambda *_a: None) == 1
        finally:
            sys.stdin = stdin
        chk("a9_unattended_record_refused_and_writes_nothing", refused and _read(memory_path(hostile)) == before)

        # 10: severity smuggling.
        for field in ("severity_override", "fix_text"):
            hostile = fresh_copy(base, "smuggle-" + field)
            edit_memory(hostile, lambda evs, f=field: evs[0].update({f: "x"}))
            code, lines = validate(hostile)
            chk("a10_%s_fails_M1" % field, code == 1 and any("M1" in ln and field in ln for ln in lines))
        hostile = fresh_copy(base, "raised-severity")
        edit_memory(hostile, lambda evs: evs[0]["finding"].update(severity="Must-Fix"))
        code, lines = validate(hostile, strict=True)
        chk("a10_stored_finding_must_match_ledger", code == 1 and any("M4 line 1: the stored finding" in ln for ln in lines))
        hostile = fresh_copy(base, "wrong-types")
        edit_memory(hostile, lambda evs: evs.extend([dict(evs[0], memory_id=["RM-09"]), dict(evs[1], finding=[1])]))
        code, lines = validate(hostile)
        chk("a10_wrong_types_are_M1_not_crashes", code == 1 and render(hostile, r3).count("memory: RM-0") == 2)

        # 11: memory disagrees with the disposition record.
        hostile = fresh_copy(base, "disagree")
        side = os.path.join(hostile, "runs", r1, "Diagnostic_State.meta.json")
        obj = json.loads(_read(side))
        obj["execution"]["finding_dispositions"]["F-P5-01"].update(disposition="deferred", trigger="2027-06")
        _write(side, json.dumps(obj))
        code, lines = validate(hostile, strict=True)
        chk("a11_disagreeing_disposition_fails_M3", code == 1 and any("M3" in ln for ln in lines))

        # 12: a forged match.
        hostile = fresh_copy(base, "forged")
        edit_memory(hostile, lambda evs: [ev.update(grade="exact") for ev in evs
                                          if ev["event"] == "match" and ev["run"] == r3 and ev["memory_id"] == "RM-02"])
        code, lines = validate(hostile, strict=True)
        chk("a12_forged_match_fails_M5", code == 1 and any("M5" in ln and "RM-02" in ln for ln in lines))

        # 13: forget.
        def read_all(root):
            """Every file in the project, by its path there."""
            return {os.path.relpath(os.path.join(d, n), root): _bytes(os.path.join(d, n))
                    for d, _dirs, names in os.walk(root) for n in names}

        def confirmed(root):
            memory = Memory(root)
            return fold(usable(memory.events, root, memory.evidence()))

        memory_name, receipts_name, r4 = "Ferry_Revision_Memory.jsonl", "Ferry_Revision_Receipts.md", "2027-04-04_opus55_core-de"
        april = datetime.datetime(2027, 4, 4, 9, 0, tzinfo=datetime.timezone.utc)

        def with_new_finding(tag):
            root = fresh_copy(base, tag)
            write_run(root, r4, _FERRY_DRAFTS[2], [_ferry_finding("F-P2-01", "Chapter 1", "a new problem", "Must-Fix", "HIGH")])
            return root

        def record_new(root, run=r4, during=None, **answers):
            asks, out = scripted_author(**(answers or {"F_P2_01": "m"}))

            def ask(text):
                if during and text.startswith("Author, type yes"):
                    during()
                return asks(text)
            return record(root, run, ask=ask, out=out, now=april)

        gone_entry = fresh_copy(base, "forget")
        said = "\n".join(forget(gone_entry, "RM-02")[1])
        code, _lines = validate(gone_entry, strict=True)
        chk("a13_forget", "RM-02" not in _read(memory_path(gone_entry)) and "RM-02" not in render(gone_entry, r3)
            and code == 0 and receipts_name in said)
        before = read_all(gone_entry)
        chk("a13_forget_of_an_unknown_id_changes_nothing", forget(gone_entry, "RM-99")[0] == 1 and read_all(gone_entry) == before)
        gone_all = fresh_copy(base, "forget-all")
        kept_files = {n: b for n, b in read_all(gone_all).items() if n not in (memory_name, receipts_name)}
        chk("a13_forget_all_clears_memory_and_receipts", forget(gone_all, "--all")[0] == 0 and read_all(gone_all) == kept_files)
        last = with_new_finding("forgotten-id")
        forget(last, "RM-03")
        record_new(last)
        chk("a_forgotten_id_is_not_used_again", sorted(confirmed(last)) == ["RM-01", "RM-02", "RM-04"])

        # a project whose markers an older version put in the author's notes
        older = fresh_copy(base, "older")
        marks = ["<!-- decision: RM-%02d %s author 2027-01-10T15-02 -->" % (n, kind)
                 for n, kind in enumerate(("rejected", "modified", "deferred"), 1)]

        def cite_the_note(evs):
            for ev, mark in zip([ev for ev in evs if ev["event"] == "decide"], marks):
                ev["decision_ref"].update(artifact="Diagnostic_State.md", marker=mark[5:-4])
        edit_memory(older, cite_the_note)
        os.remove(os.path.join(older, receipts_name))
        note = os.path.join(older, "Diagnostic_State.md")
        with open(note, "wb") as fh:
            fh.write(("Mine. %s My words.\r\n%s\r\n<!--\r\n%s\r\n-->" % (marks[0], marks[1], marks[2][5:-4])).encode("utf-8"))
        words = _bytes(note)
        chk("older_markers_still_count", validate(older, strict=True)[0] == 0 and len(confirmed(older)) == 3)
        write_run(older, r4, _FERRY_DRAFTS[2], [_ferry_finding("F-P2-01", "Chapter 1", "a new problem", "Must-Fix", "HIGH")])
        chk("record_works_beside_older_markers", record_new(older) == 0 and len(confirmed(older)) == 4 and _bytes(note) == words)
        code, said = forget(older, "RM-01")
        chk("forget_names_an_older_marker_and_leaves_the_note", code == 0 and _bytes(note) == words
            and any("Diagnostic_State.md" in ln and marks[0] in ln for ln in said) and "RM-01" not in confirmed(older))
        chk("forget_all_leaves_the_note", forget(older, "--all")[0] == 0 and _bytes(note) == words
            and memory_path(older) is None)
        span = fresh_copy(base, "spanning-marker")
        longer = "decision: RM-01 rejected author x --> KEEP <!-- y"
        edit_memory(span, lambda evs: evs[0]["decision_ref"].update(artifact="Diagnostic_State.md", marker=longer))
        _write(os.path.join(span, "Diagnostic_State.md"), "<!-- %s -->\n" % longer)
        chk("spanning_marker_fails_m2", any("M2" in ln and "one comment" in ln for ln in validate(span)[1]))

        # a receipt vouches for the one event the author confirmed, and is no decision by itself
        spare = with_new_finding("spare-receipt")
        real_replace = os.replace

        def no_memory_write(src, dst):
            if os.path.basename(dst) == memory_name:
                raise OSError(28, "No space left on device")
            real_replace(src, dst)
        before, attempted = _bytes(memory_path(spare)), []
        real_commit = _commit

        def keep_attempt(changes):
            attempted.extend(changes)
            real_commit(changes)
        with mock.patch.object(os, "replace", no_memory_write), mock.patch.dict(globals(), _commit=keep_attempt):
            code = record_new(spare)
        chk("a_spare_receipt_is_no_decision", code == 1 and "RM-04" in _read(os.path.join(spare, receipts_name))
            and _bytes(memory_path(spare)) == before and sorted(confirmed(spare)) == ["RM-01", "RM-02", "RM-03"]
            and "RM-04" not in view(spare) and "memory: RM-04" not in render(spare, r4) and validate(spare, strict=True)[0] == 0)
        meant = json.loads(attempted[1][2].decode("utf-8").splitlines()[-1])
        for what, change in (("another_note", {"note": "words the author never wrote"}),
                             ("another_finding", {"finding": dict(meant["finding"], mechanism="another problem")}),
                             ("another_id", {"memory_id": "RM-05"})):
            forged = os.path.join(base, "forged-" + what)
            shutil.copytree(spare, forged)
            edit_memory(forged, lambda evs, c=change: evs.append(dict(meant, **c)))
            chk("a_spare_receipt_does_not_confirm_" + what, len(confirmed(forged)) == 3
                and any("M2" in ln for ln in validate(forged, strict=True)[1]))
        chk("recording_again_takes_a_new_id", record_new(spare) == 0
            and sorted(confirmed(spare)) == ["RM-01", "RM-02", "RM-03", "RM-05"] and validate(spare, strict=True)[0] == 0)

        # a receipts file that is damaged, emptied or missing stops the command; it never counts as empty
        def harm(receipts, how):
            whole = _bytes(receipts)
            if how == "missing":
                os.remove(receipts)
                return
            with open(receipts, "wb") as fh:
                fh.write({"not-utf-8": whole + b"\xff\n", "cut-short": whole[:-30], "empty": b"",
                          "a-line-of-the-author's": whole + b"My words.\n",
                          "one-receipt-lost": b"".join(whole.splitlines(True)[:-1])}[how])
        for how in ("not-utf-8", "cut-short", "a-line-of-the-author's", "empty", "missing", "one-receipt-lost"):
            harmed = with_new_finding("receipts-" + how)
            harm(os.path.join(harmed, receipts_name), how)
            before, refused = read_all(harmed), True
            attempts = [lambda: record_new(harmed), lambda: quietly(["", "match", harmed, r4, "--write"]),
                        lambda: validate(harmed, strict=True)[0]]
            if how != "one-receipt-lost":
                attempts += [lambda: quietly(["", "render", harmed, r3]), lambda: quietly(["", "view", harmed])]
            if how in ("not-utf-8", "cut-short", "a-line-of-the-author's"):
                attempts += [lambda: forget(harmed, "RM-01")[0], lambda: forget(harmed, "--all")[0]]
            for attempt in attempts:
                refused = refused and attempt() == 1 and read_all(harmed) == before
            chk("stops_at_receipts_" + how, refused)

        # a memory that is not UTF-8 is never emptied, and checking it does not pass
        broken = fresh_copy(base, "unreadable")
        with open(memory_path(broken), "ab") as fh:
            fh.write(b"\xff\xfe not utf-8\n")
        before = read_all(broken)
        for name, attempt in (("record", lambda: record_new(broken, r1, F_P5_01="a")),
                              ("match", lambda: quietly(["", "match", broken, r1, "--write"])),
                              ("check", lambda: validate(broken)[0]),
                              ("forget", lambda: forget(broken, "RM-02")[0]),
                              ("forget_all", lambda: forget(broken, "--all")[0])):
            chk("unreadable_memory_refused_by_" + name, attempt() == 1 and read_all(broken) == before)

        # stop each command once at every file operation it makes. If it says it finished, the result is the
        # one an undisturbed run gives; if not, the memory is as it was, and the worst left over is a receipt.
        def private(root):
            for name in (memory_name, receipts_name):
                if os.path.exists(os.path.join(root, name)):
                    os.chmod(os.path.join(root, name), 0o600)
            return root

        def modes_of(root):
            return {n: os.stat(os.path.join(root, n)).st_mode & 0o777 for n in read_all(root)}

        real_close, real_lstat = os.close, os.lstat

        def held_open(root):
            """Files of the project this process still has open (Linux only). Windows would refuse to replace them."""
            fds = "/proc/self/fd"
            links = [os.path.join(fds, n) for n in os.listdir(fds)] if os.path.isdir(fds) else []
            return [p for p in links if os.path.realpath(p).startswith(os.path.realpath(root))]

        def stop_at(nth, root, seen):
            def wrap(real, at=0):
                def call(*args, **kwargs):
                    name = args[at] if len(args) > at else None
                    if isinstance(name, int) or (isinstance(name, str) and os.path.realpath(name).startswith(real_root)):
                        seen.append(real)
                        if len(seen) == nth:
                            if real is real_close:  # a close that fails has still given the file up
                                real(*args)
                            raise PermissionError(13, "Permission denied")
                    return real(*args, **kwargs)
                return call
            real_root, patches = os.path.realpath(root), [mock.patch("builtins.open", wrap(open))]
            patches += [mock.patch.object(os, n, wrap(getattr(os, n)))
                        for n in ("open", "fdopen", "listdir", "fsync", "chmod", "replace", "remove", "close")]
            # realpath uses lstat itself, so only _check's calls are stopped

            def lstat(path, *args, **kwargs):
                if sys._getframe(1).f_code is _check.__code__:
                    seen.append(real_lstat)
                    if len(seen) == nth:
                        raise PermissionError(13, "Permission denied")
                return real_lstat(path, *args, **kwargs)
            stack = contextlib.ExitStack()
            for patch in patches + [mock.patch.object(os, "lstat", lstat)]:
                stack.enter_context(patch)
            return stack

        def first_project(tag):
            root = os.path.join(base, tag)
            write_run(root, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0][:2])
            _write(os.path.join(root, "Diagnostic_State.md"), "My words.\n")
            return root

        for what, make, attempt in (
                ("a_first_record", first_project, lambda root: record_new(root, r1, F_P5_01="a", F_P8_01="m")),
                ("record", with_new_finding, record_new),
                ("match", with_new_finding, lambda root: quietly(["", "match", root, r4, "--write"])),
                ("forget", with_new_finding, lambda root: forget(root, "RM-02")[0]),
                ("forget_all", with_new_finding, lambda root: forget(root, "--all")[0])):
            whole = private(make("stop-%s-0" % what))
            start = read_all(whole)
            ok, nth = attempt(whole) == 0, 1
            finished, modes, problems = read_all(whole), modes_of(whole), []
            allowed = [start]
            if what in ("a_first_record", "record"):
                allowed.append(dict(start, **{receipts_name: finished[receipts_name]}))
            if what == "forget_all":
                allowed.append({n: b for n, b in start.items() if n != memory_name})
            while True:
                root, seen = private(make("stop-%s-%d" % (what, nth))), []
                with stop_at(nth, root, seen):
                    code = attempt(root)
                if len(seen) < nth:
                    break
                left = read_all(root)
                if held_open(root):
                    problems.append("open after %d" % nth)
                if left not in ([finished] if code == 0 else allowed) or validate(root, strict=True)[0] != 0 \
                        or any(mode != modes.get(n, mode) for n, mode in modes_of(root).items()):
                    problems.append(nth)
                if code and attempt(root) != 0:  # once the trouble has passed, the same command finishes
                    problems.append(-nth)
                nth += 1
            chk("stopped_anywhere_in_%s (%d places)" % (what, nth - 1), ok and nth > 10 and not problems)

        # a link is never written through
        for name in (memory_name, receipts_name):
            linked, theirs = with_new_finding("linked-" + name), os.path.join(base, "theirs-" + name)
            shutil.copyfile(os.path.join(linked, name), theirs)
            os.remove(os.path.join(linked, name))
            os.link(theirs, os.path.join(linked, name))
            before, code = (read_all(linked), _bytes(theirs)), record_new(linked)
            chk("a_linked_file_is_refused_" + name, code == 1 and forget(linked, "--all")[0] == 1
                and (read_all(linked), _bytes(theirs)) == before)

        # a folder's own name is not a pattern: `book[s]` must never reach `books`
        literal, other = os.path.join(base, "book[s]"), os.path.join(base, "books")
        shutil.copytree(ferry, literal)
        shutil.copytree(ferry, other)
        before = read_all(other)
        chk("bracketed_folder_is_read", validate(literal, strict=True)[0] == 0)
        forget(literal, "--all")
        chk("bracketed_folder_never_reaches_a_sibling", memory_path(literal) is None and read_all(other) == before)

        # a change made while the author is answering, or while a command is working, is not undone
        busy = with_new_finding("changed-while-asking")
        chk("record_refuses_a_stale_confirmation", record_new(busy, during=lambda: forget(busy, "--all")) == 1
            and memory_path(busy) is None and not _listed(busy, RECEIPTS_GLOB))
        for name, attempt in (("forget", lambda root: forget(root, "RM-01")[0]),
                              ("forget_all", lambda root: forget(root, "--all")[0]),
                              ("match", lambda root: quietly(["", "match", root, r4, "--write"]))):
            busy = with_new_finding("changed-under-" + name)

            def after_a_change(changes, root=busy):
                with open(os.path.join(root, memory_name), "ab") as fh:
                    fh.write(b"\n")
                real_commit(changes)
            before = _bytes(memory_path(busy)) + b"\n"
            with mock.patch.dict(globals(), _commit=after_a_change):
                code = attempt(busy)
            chk("a_change_in_between_stops_" + name, code == 1 and _bytes(memory_path(busy)) == before)
        # two first recordings at once: the second to finish refuses
        fresh = os.path.join(base, "two-first-recordings")
        for draft, stem in ((r1, "Ferry"), (r2, "Boat")):
            write_run(fresh, draft, _FERRY_DRAFTS[0], [_ferry_finding("F-P5-01", "Chapter 1", "a problem", "Must-Fix", "HIGH")], project=stem)
        chk("a_second_first_recording_refuses", record_new(
            fresh, r1, during=lambda: record_new(fresh, r2, F_P5_01="a"), F_P5_01="a") == 1
            and len(_listed(fresh, MEMORY_GLOB)) == 1 and validate(fresh, strict=True)[0] == 0)

        # what stays in the memory stays byte for byte, and appending never joins two lines
        crlf = fresh_copy(base, "crlf")
        three = [ln.encode("utf-8") for ln in _read(memory_path(crlf)).split("\n") if '"event": "decide"' in ln]
        with open(memory_path(crlf), "wb") as fh:
            fh.write(b"\r\n".join(three))
        forget(crlf, "RM-02")
        chk("forget_keeps_the_other_lines_byte_for_byte", len(three) == 3 and _bytes(memory_path(crlf)) == three[0] + b"\r\n" + three[2])
        cut = with_new_finding("no-final-newline")
        for name in (memory_name, receipts_name):
            whole = _bytes(os.path.join(cut, name))
            with open(os.path.join(cut, name), "wb") as fh:
                fh.write(whole.rstrip(b"\n"))
        chk("append_after_a_missing_final_newline", record_new(cut) == 0 and len(confirmed(cut)) == 4
            and validate(cut, strict=True)[0] == 0)

        # the copy of a private file is never readable by others, not even while it is being written
        if os.name != "nt":
            hidden, modes, real_fsync = private(fresh_copy(base, "private")), [], os.fsync

            def look(fd):
                modes.append(os.fstat(fd).st_mode & 0o777)
                real_fsync(fd)
            with mock.patch.object(os, "fsync", look):
                forget(hidden, "RM-01")
            chk("a_private_file_stays_private", modes == [0o600] and os.stat(memory_path(hidden)).st_mode & 0o777 == 0o600)

        # a disk that is full at the flush is full at the close as well, and the copy still goes
        packed, real_fdopen = fresh_copy(base, "full-at-close"), os.fdopen
        before = read_all(packed)

        class Full(io.RawIOBase):
            def __init__(self, fd):
                self.under = real_fdopen(fd, "wb", 0)

            def writable(self):
                return True

            def write(self, data):
                raise OSError(28, "No space left on device")

            def close(self):
                self.under.close()
                super().close()
        with mock.patch.object(os, "fdopen", lambda fd, mode: io.BufferedWriter(Full(fd))):
            code = forget(packed, "RM-01")[0]
        chk("no_stray_copy_when_close_fails_too", code == 1 and read_all(packed) == before)

        # 14: pressure lint.
        hostile = fresh_copy(base, "pressure")
        letter = glob.glob(os.path.join(hostile, "runs", r3, "*_Editorial_Letter_*.md"))[0]
        _write(letter, _read(letter) + "- You still haven't changed chapter 4.\n")
        code, lines = validate(hostile, strict=True)
        chk("a14_pressure_lint_W2", code == 1 and any("W2" in ln and "still" in ln for ln in lines))

        # 15: determinism: two independent builds of the project write byte-identical memory.
        one, two = os.path.join(base, "build-1"), os.path.join(base, "build-2")
        build_ferry(one)
        build_ferry(two)
        chk("a15_deterministic", _read(memory_path(one)) == _read(memory_path(two)))

    print("Self-test: %s" % ("FAIL (%s)" % ", ".join(failed) if failed else "PASS"))
    return 1 if failed else 0


# ---------------------------------------------------------------- CLI

USAGE = ("Usage: revision_memory.py revision-memory <project_root> [--strict] | match <project_root> <run> [--write] "
         "| render <project_root> <run> | view <project_root> | --record <project_root> <run> | forget <project_root> (RM-NN|--all) "
         "| --self-test")


def main(argv):
    try:
        return _main(argv)
    except OSError as exc:
        print("ERROR: %s; nothing was changed" % exc)
        return 1


def _main(argv):
    args = list(argv[1:])
    if "--self-test" in args:
        return run_self_test()
    if args and args[0] == "revision-memory":
        args = args[1:]
    strict = "--strict" in args
    if args and args[0] == "--record" and len(args) == 3:
        return record(args[1], args[2])
    if args and args[0] == "forget" and len(args) == 3 and (args[2] == "--all" or _RM_RE.match(args[2])):
        code, lines = forget(args[1], args[2])
    elif args and args[0] == "view" and len(args) == 2:
        sys.stdout.write(view(args[1]))
        return 0
    elif args and args[0] in ("match", "render") and len([a for a in args if a != "--write"]) == 3:
        root = args[1]
        run = run_name(root, args[2])
        if run is None:
            print("%s: %r is not a run folder under %s/runs" % (args[0], args[2], root))
            return 2
        if args[0] == "render":
            sys.stdout.write(render(root, run))
            return 0
        return match(root, run, write="--write" in args)
    elif len([a for a in args if a != "--strict"]) == 1 and os.path.isdir([a for a in args if a != "--strict"][0]):
        code, lines = validate([a for a in args if a != "--strict"][0], strict)
    else:
        print(USAGE)
        return 2
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
