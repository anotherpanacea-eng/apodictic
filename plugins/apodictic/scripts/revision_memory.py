#!/usr/bin/env python3
"""revision-memory: remember what the author decided about findings, across drafts (RVM-1).

Spec: docs/revision-memory-across-drafts.md (increment 1, plugin side). One project file,
`[Project]_Revision_Memory.jsonl`, holds apodictic.revision_decision.v1 events; the memory is
the fold of all lines in order. Run folders (`runs/<date>_<model>_<kind>/`, filed by file_run.py)
are read, never written. The tool only adds lines to the memory file, and writes no other file.

Commands:
  revision_memory.py revision-memory <project_root> [--strict]    validate (below)
  revision_memory.py match <project_root> <run> [--write]         grade each entry against a run;
                                                                  prints match events, --write appends
  revision_memory.py render <project_root> <run>                  the letter's "Decided earlier" section
  revision_memory.py --record <project_root> <run>                author records decisions (terminal,
                                                                  typed yes; the only decide writer)
  revision_memory.py --record <project_root> <run> RM-NN          keep or reopen that one decision
  revision_memory.py view <project_root>                          the writer's memory view
  revision_memory.py --self-test

Checks (M1 is always an ERROR; the rest WARN, ERROR under --strict):
  M1 schema, closed keys, per-event fields, unique decide per entry, event order.
  M2 author attestation: decided_by author, recorded_via set, and a checksum that fits the line.
  M3 rejected/deferred agree with the cited finding_disposition.v1 record.
  M4 fingerprint recomputes from the cited run's snapshot.
  M5 the last stored match for each entry and run recomputes (checked, never trusted).
  W1 a stale or trigger-fired entry with no revisit offer in that run.
  W2 pressure language in a letter's "Decided earlier" section (backstop under the prose rule).

Exit: 0 clean / WARN-only, 1 ERROR (or WARN under --strict), 2 usage.
"""
import contextlib
import datetime
import glob
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

import apodictic_artifacts as art
import regression_diff as rd

SCHEMA_ID = "apodictic.revision_decision.v1"
CHANGE_YOUR_MIND = """To change your mind about a decision, run `revision-memory --record <project_root> <newest run> RM-NN` with
your decision's number, and answer reopen. To decide afresh, run it once more without the number. The tool only
adds lines, so the earlier decision stays in the file.
To remove your words, edit or delete the memory file yourself; no command does it. Make a copy first. Delete
every line whose memory_id is your decision's number, then run `revision-memory <project_root>` to check the
file. Letters already filed under runs/ may quote your note, and they keep their text."""
MEMORY_GLOB = "*_Revision_Memory.jsonl"
AUTHOR_EVENTS = ("decide", "rebind", "reopen", "unbind")
# Per-event fields beyond schema/memory_id/event/ts: (required, optional). Extend here, with the
# schema enum, to add an event (AP-SCORE's `outcome`).
EVENT_FIELDS = {
    "decide": ({"decision", "decided_by", "recorded_via", "checksum", "finding", "fingerprint"},
               {"note", "trigger", "disposition_ref", "session"}),
    "match": ({"run", "matched_id", "grade", "state"}, set()),
    "rebind": ({"decided_by", "recorded_via", "checksum", "run", "finding", "fingerprint"}, {"session"}),
    "reopen": ({"decided_by", "recorded_via", "checksum", "run"}, {"session"}),
    "unbind": ({"decided_by", "recorded_via", "checksum", "run", "matched_id"}, {"session"}),
}
# M2 owns attestation, so these are not M1 failures when missing.
ATTEST_FIELDS = {"decided_by", "recorded_via", "checksum"}
REVISIT_STATES = ("evidence-edited", "evidence-gone", "finding-changed", "trigger-fired")
CONFIDENCE_RANK = {"UNCERTAIN": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3}
GRADE_RANK = {"exact": 0, "anchored": 1, "structural": 2}
DISPOSITION_OF = {"rejected": "declined", "deferred": "deferred"}
_DATE_RE = re.compile(r"^(\d{4}-\d{2}(?:-\d{2})?)$")
_RUN_DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_")
_RM_RE = re.compile(r"^RM-([0-9]{2,})$")
_DECIDED_HEAD_RE = re.compile(r"^#{1,6}\s+Decided earlier\s*$", re.IGNORECASE | re.MULTILINE)
_PRESSURE_RE = re.compile(
    r"\b(?:still|again|you keep|keeps? (?:on )?(?:choosing|declining|refusing)|as noted before|as we said|"
    r"(?:second|third|fourth|fifth|\d+(?:st|nd|rd|th)) (?:draft|time|round)s?(?: running| in a row)?|"
    r"other writers|most writers)\b", re.IGNORECASE)


# ---------------------------------------------------------------- reading

def _glob(folder, *parts):
    """Files matching parts under a folder whose own name may hold brackets ("Novel [draft]")."""
    return glob.glob(os.path.join(glob.escape(folder), *parts))


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):
        return None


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


def _found_memory(root):
    return sorted(_glob(root, MEMORY_GLOB))


def memory_path(root):
    found = _found_memory(root)
    return found[0] if found else None


class MemoryProblem(Exception):
    """The memory file can't be read, or can't safely be added to. The message is for the author."""


class Memory:
    """The project's memory file, read once.

    lines is [(lineno, object_or_None, error_or_None)] for each non-blank line, events is what the
    commands may use (used, by line number), and skipped is [(lineno, reason)] for the lines they may not."""

    def __init__(self, root):
        self.root, self.data = root, None
        found = _found_memory(root)
        if len(found) > 1:
            raise MemoryProblem("This project has %d memory files (%s). Keep one in the project folder and move "
                                "the others out." % (len(found), ", ".join(os.path.basename(p) for p in found)))
        self.path = found[0] if found else None
        if self.path:
            try:
                with open(self.path, "rb") as fh:
                    self.data = fh.read()
            except OSError as exc:
                raise MemoryProblem("Can't read %s (%s)." % (os.path.basename(self.path), exc.strerror or exc))
        self.lines = parse_lines(self.data or b"")
        self.used, self.skipped, state = {}, [], {}
        for n, ev, err in self.lines:
            why = [err] if err else _line_errors(ev, "")
            if not why and ev["event"] in AUTHOR_EVENTS:
                why = _m2(ev, "") or _order_errors(state, ev)
            if why:
                self.skipped.append((n, why[0].split(": ", 1)[-1]))
            else:
                self.used[n] = ev
        self.events = list(self.used.values())

    def notices(self):
        """One plain line for each line of the file that the commands leave out."""
        return ["Line %d of %s isn't used: %s" % (n, os.path.basename(self.path), why) for n, why in self.skipped]

    def check_writable(self):
        if self.path and os.path.islink(self.path):
            raise MemoryProblem("%s is a link to another file. Put the file itself in the project folder."
                                % os.path.basename(self.path))
        if self.path and self.data is not None and os.stat(self.path).st_nlink > 1:
            raise MemoryProblem("%s shares its contents with another file (a hard link), so writing to it would change "
                                "both. Replace it with a copy." % os.path.basename(self.path))
        for n, _ev, err in self.lines:
            if err:
                raise MemoryProblem("Line %d of %s can't be read: %s. Fix or remove that line first."
                                    % (n, os.path.basename(self.path), err))

    def append(self, events):
        """Add events at the end of the file, in one write. Earlier bytes are never touched."""
        new = "".join(_dumps(ev) + "\n" for ev in events).encode("utf-8")
        now = Memory(self.root)
        if now.data != self.data or (now.path or self.path) != self.path:
            raise MemoryProblem("The memory file changed after this command read it. Run the command again.")
        now.check_writable()
        if self.data and not self.data.endswith(b"\n"):
            new = b"\n" + new  # a hand edit can drop the last newline; keep one event to a line
        with open(self.path, "xb" if self.data is None else "ab", buffering=0) as fh:
            left = memoryview(new)
            while left:
                left = left[fh.write(left):]
            os.fsync(fh.fileno())


def parse_lines(data):
    """[(lineno, object_or_None, error_or_None)] for each non-blank line. Each line is read on its own."""
    out, rows = [], data.split(b"\n")
    for n, row in enumerate(rows, 1):
        if not row.strip():
            continue
        try:
            obj, err = json.loads(row.decode("utf-8-sig")), None
            if not isinstance(obj, dict):
                obj, err = None, "it is not a JSON object"
        except (ValueError, RecursionError):
            obj, err = None, ("it is unfinished, probably from a write that stopped partway" if n == len(rows)
                              else "it is not complete JSON")
        out.append((n, obj, err))
    return out


def run_names(root):
    runs = os.path.join(root, "runs")
    return sorted(d for d in os.listdir(runs) if os.path.isdir(os.path.join(runs, d))) if os.path.isdir(runs) else []


def draft_runs(root):
    """Run folders that hold a manuscript snapshot, in date order: the drafts, numbered from 1."""
    return [n for n in run_names(root)
            if _glob(root, "runs", n, "*_Manuscript_Snapshot_*.md")]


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
    snaps = sorted(_glob(folder, "*_Manuscript_Snapshot_*.md"))
    ledgers = sorted(_glob(folder, "*_Findings_Ledger_*.md"))
    raw = _read(snaps[0]) if snaps else None
    data = {"snapshot": _norm(raw) if raw is not None else None,
            "findings": findings_of(_read(ledgers[0]) or "") if ledgers else []}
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


def _dumps(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def checksum(ev):
    """SHA-256 of the event without its checksum: it shows a line changed after the author confirmed it."""
    body = _dumps({k: v for k, v in ev.items() if k != "checksum"})
    return hashlib.sha256(body.encode("utf-8", "surrogatepass")).hexdigest()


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


def _evidence(row):
    """What the match says about the evidence. A structural match doesn't check the text."""
    if row["state"] == "fresh" and row["grade"] == "structural":
        return "not checked against the text"
    return _VIEW_WORDS[row["state"]]


def _phrase(entry):
    text = _DECISION_PHRASE.get(entry["decision"], "you decided")
    if entry["decision"] == "modified" and entry.get("note"):
        text += " (\u201c%s\u201d)" % entry["note"]
    if entry["decision"] == "deferred" and entry.get("trigger"):
        text += " until %s" % entry["trigger"]
    return text


def render(root, run, memory=None):
    """The "Decided earlier" section for a run, or '' when no entry matched."""
    entries = fold((memory or Memory(root)).events)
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


def _cell(text):
    """Text for one Markdown table cell, so that it reads as the author wrote it."""
    return " ".join(str(text).split()).replace("\\", "\\\\").replace("|", "\\|")


def view(root):
    """The writer's memory view: every remembered decision and where it stands (no coach-only copy).
    The match columns are worked out for the newest draft, not read from the file."""
    memory = Memory(root)
    if not memory.path:
        return "No revision memory in this project.\n"
    entries, drafts = fold(memory.events), draft_runs(root)
    draft = {name: i + 1 for i, name in enumerate(drafts)}
    now = {r["memory_id"]: r for r in compute_matches(entries, drafts[-1], load_run(root, drafts[-1]))} if drafts else {}
    lines = ["# Revision memory", "", "Memory file: %s" % os.path.basename(memory.path), ""]
    lines += [line + "\n" for line in memory.notices()]
    lines += ["| Entry | Where | Decision | Made on | Checked against | Match | Evidence |",
              "|---|---|---|---|---|---|---|"]
    for mid in sorted(entries, key=_rm_key):
        entry, row = entries[mid], now.get(mid)
        decision = _phrase(entry) if entry["active"] else "reopened (was: %s)" % _phrase(entry)
        if entry["kept_run"]:
            decision += "; kept on draft %s" % draft.get(entry["kept_run"], "?")
        checked = (("draft %d" % len(drafts), _VIEW_WORDS[row["grade"]], _evidence(row))
                   if row else ("-", "-", "-"))
        cells = (mid, _locus(entry["finding"]), decision, "draft %s" % draft.get(entry["decided_run"], "?")) + checked
        lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    return "\n".join(lines) + "\n\n" + CHANGE_YOUR_MIND + "\n"


# ---------------------------------------------------------------- validation

def _nested_errors(obj, where):
    schema = art.load_schema(SCHEMA_ID)
    errs = [e for e in art.validate_obj(obj, schema, where)
            if not any(e.endswith("missing required field '%s'" % f) for f in ATTEST_FIELDS)]
    for key in ("disposition_ref", "finding", "fingerprint"):
        if isinstance(obj.get(key), dict):
            errs += art.validate_obj(obj[key], schema["properties"][key], "%s.%s" % (where, key))
    if isinstance(obj.get("note"), str) and len(obj["note"]) > 280:
        errs.append("%s: note is longer than 280 characters" % where)
    return errs


def _line_errors(ev, where):
    """Shape errors one line carries on its own (schema, nested objects, per-event fields)."""
    if "decision_ref" in ev:
        return ["%s: it was recorded by an earlier build, so it isn't confirmed. Make a copy of the file, remove every "
                "line whose memory_id is %s, then record the decision again" % (where, ev.get("memory_id"))]
    errs = _nested_errors(ev, where)
    for key in ("finding", "fingerprint", "disposition_ref"):
        if key in ev and not isinstance(ev[key], dict):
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
        if err is not None:
            errs.append("%s: can't be read: %s" % (where, err))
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
        errs += ["%s: %s" % (where, e) for e in _order_errors(state, ev)]
    return errs


def _order_errors(state, ev):
    """Why this event can't follow the ones before it, if it can't. state is {memory_id: active | reopened}."""
    kind, mid = ev["event"], ev["memory_id"]
    if kind == "decide":
        if state.get(mid) == "active":  # two sessions can pick the same number: the first line keeps it
            return ["%s was already taken by an earlier decision. Remove this line, then record its decision again" % mid]
        state[mid] = "active"
    elif mid not in state:
        return ["%s event for %s before its decide" % (kind, mid)]
    elif kind == "reopen":
        state[mid] = "reopened"
    elif state[mid] != "active" and kind in ("rebind", "unbind"):
        return ["%s on reopened %s" % (kind, mid)]
    return []


def _m2(ev, where):
    errs = []
    if ev.get("decided_by") != "author":
        errs.append("M2 %s: decided_by is not author" % where)
    if ev.get("recorded_via") not in ("terminal", "desktop"):
        errs.append("M2 %s: no author action recorded the event (recorded_via)" % where)
    if "checksum" not in ev:
        errs.append("M2 %s: it has no checksum, so nothing shows that the author confirmed it" % where)
    elif ev["checksum"] != checksum(ev):
        errs.append("M2 %s: it changed after the author confirmed it (the checksum doesn't fit). Put the line back as "
                    "it was, or remove %s and answer again"
                    % (where, "every line whose memory_id is %s" % ev.get("memory_id") if ev.get("event") == "decide" else "it"))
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
    record = art.draft_marks(execution, "runs/%s" % (ev.get("finding") or {}).get("run"))[1].get(ref.get("id"))
    if record is None:  # decisions recorded before marks named their draft cite the older map
        table = execution.get("finding_dispositions") if isinstance(execution, dict) else None
        record = table.get(ref.get("id")) if isinstance(table, dict) else None
    if not isinstance(record, dict):
        return ["M3 %s: no disposition record %s in %r" % (where, ref.get("id"), ref.get("file"))]
    errs = []
    if record.get("source") != "author":
        errs.append("M3 %s: the disposition record for %s was not the author's" % (where, ref.get("id")))
    if record.get("id") != ref.get("id"):
        errs.append("M3 %s: the disposition record filed under %s is for %s" % (where, ref.get("id"), record.get("id")))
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
    for path in sorted(_glob(root, "runs", "*", "*_Editorial_Letter_*.md")):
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
        memory = Memory(root)
    except MemoryProblem as exc:
        return 1, ["ERROR: M1 %s" % exc, "revision-memory: FAIL"]
    if not memory.path:
        return 0, ["revision-memory: PASS (no %s in %s)" % (MEMORY_GLOB, root)]
    events = memory.lines
    errs = ["M1 " + e for e in _m1(events)]
    warns = []
    good = [(n, ev) for n, ev, err in events if err is None and not _line_errors(ev, "")]
    # the file only grows, so a later match for the same entry and run replaces an earlier one
    latest = {(ev["memory_id"], ev["run"]): n for n, ev in good if ev["event"] == "match"}
    cache, so_far, recomputed = {}, [], {}
    current = {}  # the line of the decision each number stands for now, unless it was reopened
    for n, ev in memory.used.items():
        if ev["event"] == "decide":
            current[ev["memory_id"]] = n
        elif ev["event"] == "reopen":
            current.pop(ev["memory_id"], None)
    revisits, answered = [], set()
    for n, ev in good:
        where, kind = "line %d" % n, ev.get("event")
        if kind in AUTHOR_EVENTS:
            warns += _m2(ev, where)
            if n in memory.used:
                answered.add((ev["memory_id"], ev.get("run") or ev["finding"]["run"]))
        if kind == "decide" and current.get(ev["memory_id"]) == n:  # a reopened decision's record may have moved on
            warns += _m3(root, ev, where)
        if kind in ("decide", "rebind"):
            warns += _m4(root, ev, where, cache)
        if kind == "match":
            if latest[(ev["memory_id"], ev["run"])] != n:
                continue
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
                    fix = ("To store it afresh, run `revision-memory match <project_root> %s --write`" % name if ev["memory_id"] in current else
                           "Put that decision's line back if it was changed or removed; otherwise remove this line")
                    warns.append("M5 %s: stored match %s for %s does not recompute (recomputed: %s). %s"
                                 % (where, _dumps(got), ev.get("memory_id"),
                                    _dumps({k: want[k] for k in got}) if want else "no active entry", fix))
                if want and want["state"] in REVISIT_STATES:
                    revisits.append((ev["memory_id"], name, want["state"]))
            continue
        if n in memory.used:  # the same effective memory match and render use
            so_far.append(ev)
    for mid, run, state in sorted(revisits):
        if mid not in current or any(m == mid and later >= run for m, later in answered):  # run names sort by date
            continue
        offered = any(re.search(r"<!--\s*revisit-offered:\s*%s\s*-->" % re.escape(mid), _read(p) or "")
                      for p in _glob(root, "runs", run, "*.md"))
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

def _save(memory, events, out):
    """Append the events and say what is in the file afterwards. -> exit code."""
    code, name = 1, os.path.basename(memory.path)
    try:
        memory.append(events)
        return 0
    except MemoryProblem as exc:
        out("%s Nothing was written." % exc)
        return 1
    except OSError as exc:
        out("The write to %s failed (%s)." % (name, exc.strerror or exc))
    except KeyboardInterrupt:
        out("The write to %s was interrupted." % name)
        code = 130
    try:  # some lines may have landed, and a complete line is a decision the author confirmed
        after = Memory(memory.root).lines[len(memory.lines):]
    except MemoryProblem as exc:
        out("%s Run `revision-memory <project_root>` to see what was recorded." % exc)
        return code
    landed = [ev for _n, ev, _err in after]
    for label, group in (("Recorded", [ev for ev in events if ev in landed]),
                         ("Not recorded", [ev for ev in events if ev not in landed])):
        out("%s: %s." % (label, ", ".join("%s (%s)" % (ev["memory_id"], _kind(ev)) for ev in group) or "none"))
    for n, _ev, err in after:
        if err:
            out("Line %d is unfinished. Remove it before you record anything else." % n)
    return code


def _kind(ev):
    return {"decide": ev.get("decision"), "rebind": "keep"}.get(ev["event"], ev["event"])


def _problems(root, lines, ev):
    """What the check would say about this event if it were added after these lines."""
    where = "line 0"
    errs = [e for e in _m1(lines + [(0, ev, None)]) if e.startswith(where)] or _m2(ev, where)
    if not errs and ev["event"] == "decide":
        errs += _m3(root, ev, where)
    if not errs and ev["event"] in ("decide", "rebind"):
        errs += _m4(root, ev, where, {})
    try:
        _dumps(ev).encode("utf-8")
    except UnicodeEncodeError:
        errs.append("%s: it has characters that can't be saved" % where)
    return [e.split(": ", 1)[-1] for e in errs]


def _coach_file(root, draft, run=None, earlier=False):
    """The author's dispositions in the sidecar filed with a run, or in the project's own -> {finding number: (record,
    what it says, whether it names this draft)}, or None if there is no file. A record that names this draft stands in for one with the same number
    that names none; one that names another draft is left out. A damaged file mustn't pass for one that sets nothing aside, so it is a
    MemoryProblem. An earlier draft's is only used to leave out its records: without it, the author sees them."""
    rel = "runs/%s/Diagnostic_State.meta.json" % run if run else "Diagnostic_State.meta.json"
    path = os.path.join(root, *rel.split("/"))
    if not os.path.lexists(path):
        return None
    try:
        execution = json.loads(_read(path) or "").get("execution", {})
        marks = execution.get("finding_marks", {})
        for mark in marks.values():
            mark.get("states", {}).values(), mark.get("dispositions", {}).values()  # every draft's must be readable
        mine, named = art.draft_marks(execution, "runs/%s" % draft)
        table = {**execution.get("finding_dispositions", {}), **named}
        states = {**execution.get("finding_states", {}), **{fid: mine.get(fid, "locked") for fid in named},
                  **{fid: state for fid, state in mine.items() if state != "delivered"}}
        if (all(state in ("locked", "delivered", "revised") for state in states.values())
                and all(rec["id"] == fid and rec["source"] in ("author", "triage") and isinstance(rec["ts"], str)
                        and (rec["disposition"] == "declined"
                             or rec["disposition"] == "deferred" and isinstance(rec["trigger"], str) and rec["trigger"].strip())
                        for fid, rec in table.items())):
            return {fid: (rec, "revised" if states.get(fid) == "revised" else _says(rec["disposition"], rec.get("trigger")),
                          fid in named)
                    for fid, rec in table.items() if rec["source"] == "author"}
    except (AttributeError, KeyError, RecursionError, TypeError, ValueError):
        pass
    if earlier:
        return None
    raise MemoryProblem("the coach's record in %s is damaged. Repair that file, or put back a good copy." % rel)


def _says(word, trigger):
    return "%s until %s" % (word, trigger) if word == "deferred" and trigger else str(word)


def _conflict(decision, trigger, fid, record, fresh):
    """Why a decision and the coach's record for the finding can't both stand, or None. The coach skips a finding that
    its record sets aside, so the two must say the same. fresh is a new decision; a kept one needs no new record."""
    want = DISPOSITION_OF.get(decision)
    if record is None:
        return ("the coach has no %s record for %s in this draft. Record it with the coach first" % (want, fid)
                if want and fresh else None)
    have = record.get("disposition")
    if have == want and (want != "deferred" or record.get("trigger") == trigger):
        return None
    return ("your decision is %s, but the coach's record has %s as %s. %s" % (
        _says(decision, trigger), fid, _says(have, record.get("trigger")),
        "Ask the coach to change its record, or reopen your decision and record one that matches" if want else
        "Coaching skips it until it is marked revised, or until the next draft. Until then, only a decision that matches "
        "the coach's record can be recorded"))


def record(root, run_arg, only=None, ask=input, out=print, now=None):
    """The author records this round's decisions in their own terminal; a typed yes writes them.
    With only (an RM id), asks about that one decision: keep it, or reopen it."""
    if ask is input and (sys.stdin is None or not sys.stdin.isatty()):
        out("--record: refused. The author must run this in their own terminal; nothing was written.")
        return 1
    prompt = ask

    def ask(text):
        try:
            return prompt(text)
        except EOFError:
            return ""
        except KeyboardInterrupt:  # every question comes before the write
            out("\n--record: stopped; nothing was written.")
            raise SystemExit(130) from None
    run = run_name(root, run_arg)
    if run is None:
        out("--record: %r is not a run folder under %s/runs" % (run_arg, root))
        return 2
    data = load_run(root, run)
    if data["snapshot"] is None:
        out("--record: runs/%s has no manuscript snapshot" % run)
        return 1
    try:
        memory = Memory(root)
        memory.check_writable()
        drafts = draft_runs(root)

        def coach_files():
            return _coach_file(root, run, run) or {}, _coach_file(root, run) if drafts[-1] == run else None
        filed, project = coach_files()
        filed_before = [_coach_file(root, d, d, earlier=True) or {} for d in drafts[:drafts.index(run)]]
    except MemoryProblem as exc:
        out("--record: %s Nothing was written." % exc)
        return 1
    if memory.path is None:
        stems = [os.path.basename(p).split("_Findings_Ledger_")[0]
                 for p in _glob(root, "runs", run, "*_Findings_Ledger_*.md")]
        memory.path = os.path.join(root, "%s_Revision_Memory.jsonl" % (stems[0] if stems else "Project"))
    for line in memory.notices():
        out(line)
    entries = fold(memory.events)
    if only is not None and not entries.get(only, {}).get("active"):
        out("--record: %s" % ("%s is already reopened." % only if only in entries else
                              "there is no decision %s. `revision-memory view` lists them." % only))
        return 1
    stamp = (now or datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H-%M")
    stored = [ev.get("memory_id") for _n, ev, _e in memory.lines if ev]  # lines left out of the memory too
    next_id = max([_rm_key(m)[0] for m in stored if isinstance(m, str) and _RM_RE.match(m)] + [0]) + 1
    by_id = {f["id"]: f for f in data["findings"]}
    plan = []

    answers = {}

    def coach_records(fid):
        """[(where it is, record, what it says)] that may be about this finding: not one filed with an earlier draft."""
        return [(where, *table[fid][:2]) for where, table in (("runs/%s/" % run, filed), ("", project or {}))
                if fid in table and (table[fid][2] or all(table[fid][0] != t[fid][0] for t in filed_before if fid in t))]

    def coach_record(fid):
        """(where it is, record) of the disposition about this finding, (None, None) if none is, or None if the author
        didn't say. Numbers repeat between drafts and an older record doesn't name its draft, so it always asks."""
        if fid in answers:
            return answers[fid]
        none, shown = (None, None, "revised"), {str(n): f for n, f in enumerate(coach_records(fid), 1)}
        pick = none
        if any(says != "revised" for _where, _rec, says in shown.values()):
            out("  The coach's records for the number %s:" % fid)
            for n, (where, rec, says) in shown.items():
                out("    %s. %s%s, dated %s, in %s" % (
                    n, _says(rec["disposition"], rec.get("trigger")), ", since marked revised" * (says == "revised"),
                    rec["ts"], "this draft's folder" if where else "the project's own file"))
            pick = dict(shown, n=none, none=none).get(ask("  Which one is about this finding? %s / none (n) / Enter to skip: "
                                                          % " / ".join(shown)).strip().lower())
            live = project.get(fid, none[1:])[1] if project is not None else None
            if pick is None:
                out("  Skipped: you didn't say which of the coach's records is about it.")
            elif live not in (None, pick[2]):
                out("  The project's record %s, and coaching goes by that. Ask the coach to update it." % (
                    "doesn't set %s aside" % fid if live == "revised" else "has %s as %s" % (fid, live)))
        answers[fid] = pick and ((None, None) if pick[2] == "revised" else pick[:2])
        return answers[fid]

    def propose(mid, label, **fields):
        """Add an event to the plan if it agrees with the coach's record and the check would accept it."""
        ev = {"schema": SCHEMA_ID, "memory_id": mid, "decided_by": "author", "recorded_via": "terminal",
              "ts": stamp, **fields}
        ev["checksum"] = checksum(ev)
        fresh, clash = ev["event"] == "decide", None
        if fresh or ev["event"] == "rebind" and label in by_id:
            said = ev if fresh else entries[mid]
            coach = coach_record(label)
            if coach is None:
                return False
            clash = _conflict(said["decision"], said.get("trigger"), label, coach[1], fresh)
        problems = [clash] if clash else _problems(root, memory.lines + [(0, e, None) for _label, e in plan], ev)
        if problems:
            out("  This can't be recorded, so it was skipped: %s." % "; ".join(problems))
            return False
        plan.append((label, ev))
        return True

    def keep(row):
        old = entries[row["memory_id"]]["finding"]
        if row["matched_id"] in by_id:
            seen = finding_copy(run, by_id[row["matched_id"]])
            if not seen.get("evidence_quote") and old.get("evidence_quote"):
                seen["evidence_quote"] = old["evidence_quote"]  # keep the author's anchor if it still stands
        else:
            seen = dict(old)  # nothing matched this round: keep the decision as it was
        seen = anchored(data["snapshot"], seen)
        propose(row["memory_id"], row["matched_id"] or "-", event="rebind", run=run, finding=seen,
                fingerprint=fingerprint(data["snapshot"], seen))

    def reopen(row):
        done = propose(row["memory_id"], row["matched_id"] or "-", event="reopen", run=run)
        found = coach_records(row["matched_id"]) if done else []
        if found and found[-1][2] != "revised":
            out("  The coach's record still has %s as %s, so coaching skips it until it is marked revised, or until the "
                "next draft." % (row["matched_id"], found[-1][2]))
        return done

    def unbind(row):
        return propose(row["memory_id"], row["matched_id"], event="unbind", run=run, matched_id=row["matched_id"])

    pending, possible, settled = [], [], set()
    for row in compute_matches(entries, run, data):
        entry = entries[row["memory_id"]]
        if only is not None:
            pending += [row] if row["memory_id"] == only else []
        elif _own(entry, run) == row["matched_id"] or row["matched_id"] in entry["unbound"].get(run, ()):
            settled.add(row["matched_id"])  # the author already answered for this draft
        elif row["state"] in REVISIT_STATES:
            pending.append(row)
        elif row["grade"] in ("anchored", "structural"):
            possible.append(row)  # the author can correct a match that is not an exact quote
        elif row["grade"] == "exact":
            settled.add(row["matched_id"])
    decided_here = {e["decided_id"] for e in entries.values() if e["active"] and e["decided_run"] == run}
    for row in pending:
        entry = entries[row["memory_id"]]
        f, own = by_id.get(row["matched_id"]), _own(entry, run) == row["matched_id"]
        out("%s (%s): %s, decided %s." % (row["memory_id"], _locus(entry["finding"]), entry["decision"], entry["decided_run"]))
        out("  In this draft: %s; evidence: %s." % (
            "%s, %s %s [%s]: %s" % (_VIEW_WORDS[row["grade"]], f["id"], f["chapter"], f["severity"], f["mechanism"])
            if f else "not found", _evidence(row)))
        # a structural match is a guess, so keeping it means saying that it is the same problem
        tentative = row["grade"] == "structural" and not own
        correctable = row["grade"] in ("anchored", "structural") and not own
        answer = ask("  %s / reopen%s / Enter to skip: " % ("keep, as the same problem (s)" if tentative else "keep",
                                                          " / different problem (d)" if correctable else "")).strip().lower()
        freed = (answer == "d" and correctable and unbind(row)) or (answer == "reopen" and reopen(row))
        if answer == ("s" if tentative else "keep"):
            keep(row)
        if not freed:  # the decision stands, so this finding isn't offered for a second one
            settled.add(row["matched_id"])
    for row in possible:
        entry, f = entries[row["memory_id"]], by_id[row["matched_id"]]
        out("%s (%s, %s) may be %s %s [%s]: %s" % (row["memory_id"], entry["decision"], _locus(entry["finding"]),
                                                  f["id"], f["chapter"], f["severity"], f["mechanism"]))
        answer = ask("  same problem (s) / different problem (d) / Enter to skip: ").strip().lower()[:1]
        if answer == "s":  # confirming rebinds the decision to this draft, so it is not asked again
            keep(row)
        if not (answer == "d" and unbind(row)):
            settled.add(f["id"])
    for f in data["findings"] if only is None else []:
        if f["id"] in settled or f["id"] in decided_here:
            continue
        out("%s %s [%s]: %s" % (f["id"], f["chapter"], f["severity"], f["mechanism"]))
        kind = {"a": "accepted", "m": "modified", "r": "rejected", "d": "deferred"}.get(
            ask("  accepted (a) / modified (m) / rejected (r) / deferred (d) / Enter to skip: ").strip().lower()[:1])
        if not kind:
            continue
        coach = coach_record(f["id"])
        if coach is None:
            continue
        extra = {}
        if kind == "modified":
            note = ask("  your note, optional, up to 280 characters: ").strip()
            if len(note) > 280:
                out("  note is over 280 characters; skipped")
                continue
            if note:
                extra["note"] = note
        if kind in DISPOSITION_OF and coach[1]:
            extra["disposition_ref"] = {"file": coach[0] + "Diagnostic_State.meta.json", "id": f["id"]}
            if kind == "deferred":
                extra["trigger"] = coach[1].get("trigger")
        saw = anchored(data["snapshot"], finding_copy(run, f))
        if propose("RM-%02d" % next_id, f["id"], event="decide", decision=kind, finding=saw,
                   fingerprint=fingerprint(data["snapshot"], saw), **extra):
            next_id += 1
    if not plan:
        out("--record: nothing to record.")
        return 0
    out("\nAbout to record:")
    for label, ev in plan:
        out("  %s: %s (%s)" % (ev["memory_id"], _says(_kind(ev), ev.get("trigger")), label))
    if ask("Author, type yes to record these decisions: ").strip().lower() != "yes":
        out("--record: not confirmed; nothing was written.")
        return 1
    try:  # the coach may have written while the author was answering
        changed = coach_files() != (filed, project)
    except MemoryProblem as exc:
        out("--record: %s Nothing was written." % exc)
        return 1
    if changed:
        out("--record: the coach's records changed while you were answering. Nothing was written. Run it again.")
        return 1
    code = _save(memory, [ev for _label, ev in plan], out)
    if code == 0:
        try:
            out("--record: wrote %d event(s) to %s" % (len(plan), os.path.basename(memory.path)))
            for line in Memory(root).notices():  # another session may have taken a number in the same moment
                out(line)
        except (OSError, ValueError, MemoryProblem):
            pass  # the terminal has gone, but the decisions are in the file
    return code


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
    ask, out = scripted_author(F_P5_01=["r", "1"], F_P8_01=["m", "Cutting the flashback instead of moving it."],
                               F_P2_01=["d", "1"])
    record(root, r1, ask=ask, out=out,
           now=datetime.datetime(2027, 1, 10, 15, 2, tzinfo=datetime.timezone.utc))
    for run in _FERRY_RUNS[1:]:
        memory = Memory(root)
        memory.append(match_events(fold(memory.events), run, load_run(root, run)))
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
        entries = fold(Memory(root).events)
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

    def every_file(root):
        found = {}
        for folder, _dirs, names in os.walk(root):
            for name in names:
                found[os.path.join(folder, name)] = raw(os.path.join(folder, name))
        return found

    def raw(path):
        with open(path, "rb") as fh:
            return fh.read()

    def told(root, run, only=None, **answers):
        """Run --record with these answers -> (exit code, everything it said)."""
        ask, note = scripted_author(**answers)
        said = []
        code = record(root, run, only, ask=ask, out=lambda *parts: (note(*parts), said.append(" ".join(parts))))
        return code, "\n".join(said)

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
            any(ev["event"] == "decide" and ev["finding"]["id"] == "F-P8-01" for ev in Memory(fix).events))
        dup2 = fresh_copy(base, "confirm")
        snap = glob.glob(os.path.join(dup2, "runs", r2, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap) + "\n" + _Q_KEEP + "\n")
        ask, out = scripted_author(RM_01="s")  # RM-01's duplicated-quote possibility is the same problem
        record(dup2, r2, ask=ask, out=out)
        events = Memory(dup2).events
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
        hostile = fresh_copy(base, "changed-line")
        edit_memory(hostile, lambda evs: evs[0].update(ts="1999-01-01T00-00"))
        code, lines = validate(hostile, strict=True)
        chk("a9_changed_line_fails_M2", code == 1 and any("M2 line 1: it changed" in ln for ln in lines))
        chk("a9_unattested_decision_is_named_and_not_applied", "memory: RM-01" not in render(hostile, r2)
            and "Line 1 of Ferry_Revision_Memory.jsonl isn't used" in view(hostile))
        stale = [ln for ln in lines if "M5" in ln and "for RM-01 " in ln]
        chk("a9_matches_of_a_changed_decision_say_what_helps", len(stale) == 2
            and all("remove this line" in ln and "--write" not in ln for ln in stale))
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
        chk("a12_view_works_the_match_out_itself", view(hostile) == view(ferry))
        with contextlib.redirect_stdout(io.StringIO()):
            main(["revision_memory.py", "match", hostile, r3, "--write"])
        chk("a12_matching_afresh_clears_it", validate(hostile, strict=True)[0] == 0)

        # 13: there is no forget command; asking for one changes nothing.
        kept = fresh_copy(base, "no-forget")

        before = every_file(kept)
        for target in ("RM-02", "--all"):
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                code = main(["revision_memory.py", "forget", kept, target])
            chk("a13_forget_refused_%s" % target, code == 2 and CHANGE_YOUR_MIND in said.getvalue()
                and every_file(kept) == before)

        # An author's editor may save the memory file without its last newline.
        edited = fresh_copy(base, "no-last-newline")
        edit_memory(edited, lambda evs: evs.__setitem__(slice(None), [ev for ev in evs if ev["event"] != "match"]))
        path = memory_path(edited)
        text = _read(path).rstrip("\n")
        _write(path, text)
        with contextlib.redirect_stdout(io.StringIO()):
            wrote = main(["revision_memory.py", "match", edited, r3, "--write"])
        chk("append_after_a_missing_last_newline", wrote == 0 and _read(path).startswith(text + "\n{")
            and validate(edited, strict=True)[0] == 0)

        # Changing one's mind: a decision whose evidence is unchanged can be reopened by its number.
        mind = fresh_copy(base, "changed-mind")
        _write(os.path.join(mind, "Diagnostic_State.md"), "The author's own notes, no last newline")
        path = memory_path(mind)
        before, inode = every_file(mind), os.stat(path)
        code, said = told(mind, r2, "RM-01", RM_01="reopen")
        after = every_file(mind)
        chk("reopen_by_number_only_adds_to_the_memory_file", code == 0 and "evidence: unchanged" in said
            and [p for p in after if after[p] != before.get(p)] == [path] and after[path].startswith(before[path])
            and after[path].count(b"\n") == before[path].count(b"\n") + 1)
        chk("append_keeps_the_same_file_and_permissions",
            (os.stat(path).st_ino, os.stat(path).st_mode) == (inode.st_ino, inode.st_mode))
        chk("reopened_decision_is_not_applied", "RM-01" not in render(mind, r2) and "reopened (was:" in view(mind))
        code, said = told(mind, r2, F_P5_02="a")
        chk("reopened_finding_can_be_decided_afresh", "RM-04: accepted (F-P5-02)" in said
            and validate(mind, strict=True)[0] == 0)
        told(mind, r2, "RM-04", RM_04="reopen")
        chk("a_decision_made_this_round_can_be_reversed", "RM-05: modified" in told(mind, r2, F_P5_02=["m", ""])[1])
        before = every_file(mind)
        chk("reopen_needs_an_active_decision", told(mind, r2, "RM-01")[0] == 1 and told(mind, r2, "RM-77")[0] == 1
            and every_file(mind) == before)

        # Brackets in the project folder's name are part of the name; "Book[1]" is not "Book1".
        sibling, bracketed = fresh_copy(base, "Book1"), fresh_copy(base, "Book[1]")
        before = every_file(sibling)
        code, said = told(bracketed, r2, "RM-01", RM_01="reopen")
        chk("a_folder_name_with_brackets_is_itself", code == 0 and "reopened (was:" in view(bracketed)
            and validate(bracketed, strict=True)[0] == 0 and every_file(sibling) == before)

        # Same round, set aside and then taken back: the coach's record still skips the finding.
        for mid, fid in (("RM-01", "F-P5-01"), ("RM-03", "F-P2-01")):
            back = fresh_copy(base, "taken-back-" + mid)
            said = told(back, r1, mid, **{mid.replace("-", "_"): "reopen"})[1]
            again = told(back, r1, **{fid.replace("-", "_"): ["a", "1"]})[1]
            chk("%s_accepting_waits_for_the_coach's_record" % mid, "coaching skips it" in said
                and "but the coach's record has %s" % fid in again and "RM-04" not in again)
            side = json.loads(_read(os.path.join(back, "runs", r1, "Diagnostic_State.meta.json")))
            side["execution"]["finding_states"][fid] = "revised"
            _write(os.path.join(back, "runs", r1, "Diagnostic_State.meta.json"), json.dumps(side))
            chk("%s_accepted_once_revised" % mid, "RM-04: accepted (%s)" % fid in told(back, r1, **{fid.replace("-", "_"): "a"})[1])
        # A decision and the coach's record must agree, for a new decision and for one kept on the next draft.
        def side(root, run=None, **change):
            """Write the coach's record for F-P5-01 or F-P5-02, whichever number the finding has on that draft."""
            fid = "F-P5-01" if run in (None, r1) else "F-P5-02"
            fid, state = change.pop("id", fid), change.pop("state", None)
            record = {"schema": "apodictic.finding_disposition.v1", "id": fid, "reason": "x", "source": "author",
                      "session": 2, "ts": "%sT15:02:00Z" % _run_date(run or r1), **change}
            path = os.path.join(root, *(["runs", run] if run else []), "Diagnostic_State.meta.json")
            _write(path, json.dumps({"execution": {"finding_states": {fid: state} if state else {},
                                                   "finding_dispositions": {fid: record}}}))
            return path

        declined, june, march = ({"disposition": "declined"}, {"disposition": "deferred", "trigger": "2027-06"},
                                 {"disposition": "deferred", "trigger": "2027-03"})
        coach = {"none": None, "declined": declined, "deferred June": june, "deferred March": march,
                 "declined, since revised": dict(declined, state="revised")}
        lapsed = {"none", "declined, since revised"}
        agrees = {"decide": {"a": lapsed, "m": lapsed, "r": {"declined"}, "d": {"deferred June", "deferred March"}},
                  "keep": {"a": lapsed, "m": lapsed, "r": lapsed | {"declined"}, "d": lapsed | {"deferred June"}}}
        wrong = []
        for n, (says, change) in enumerate(coach.items()):
            for key in "amrd":
                for act in ("decide", "keep"):
                    trial = os.path.join(base, "agree-%d-%s-%s" % (n, key, act))
                    write_run(trial, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
                    if act == "keep":  # decided on draft 1 (deferred until June), then kept on draft 2
                        if key in "rd":
                            side(trial, r1, **(declined if key == "r" else june))
                        told(trial, r1, F_P5_01=[key, "1"])
                        write_run(trial, r2, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])
                    if change:
                        side(trial, r1 if act == "decide" else r2, **change)
                    said = (told(trial, r1, F_P5_01=[key, "1"]) if act == "decide" else
                            told(trial, r2, "RM-01", RM_01=["keep", "1"]))[1]
                    if ("wrote 1 event" in said) != (says in agrees[act][key]) or validate(trial, strict=True)[0]:
                        wrong.append((act, key, says))
        chk("decisions_agree_with_the_coach's_record %s" % (wrong or ""), not wrong)

        # The project's live record counts for the newest draft only, and a changed date is a change.
        live = os.path.join(base, "live-record")
        write_run(live, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
        filed = side(live, r1, **march)
        side(live, **june)
        told(live, r1, F_P5_01=["d", "2"])
        chk("a_changed_deferral_date_is_used", Memory(live).events[0]["trigger"] == "2027-06"
            and validate(live, strict=True)[0] == 0)
        side(live, **declined)
        told(live, r1, "RM-01", RM_01="reopen")
        chk("a_deferral_can_become_a_rejection", "RM-02: rejected (F-P5-01)" in told(live, r1, F_P5_01=["r", "2"])[1]
            and validate(live, strict=True)[0] == 0)
        side(live, r1, **declined)
        told(live, r1, "RM-02", RM_02="reopen")
        write_run(live, r2, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])
        os.remove(filed)
        chk("the_live_record_says_nothing_about_an_older_draft", "RM-03: accepted (F-P5-01)" in told(live, r1, F_P5_01="a")[1])

        write_run(live, r3, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])  # draft 3 repeats draft 2, with its numbers
        side(live, id="F-P5-02", **declined)
        told(live, r2, "RM-03", RM_03="keep")
        kept = {n: told(live, r3, "RM-03", RM_03=["keep", n])[1] for n in ("", "1", "n")}
        chk("keeping_a_decision_asks_too", "you didn't say which" in kept[""]
            and "nothing to record" in kept[""] and "but the coach's record has" in kept["1"]
            and "RM-03: keep (F-P5-02)" in kept["n"])

        # Only the author can say which of the coach's records is about a finding, so --record asks and never works it out.
        def asked(answers, filed, at_project, run=r1, before=None):
            """Decide the draft's first finding -> (whether it asked, the event recorded or None, everything printed). On
            another run, draft 1 used the same number; before is the record filed with draft 1."""
            root = tempfile.mkdtemp(dir=base)
            if run != r1:
                write_run(root, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
                if before:
                    side(root, r1, **before)
            write_run(root, run, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])
            for where, change in ((run, filed), (None, at_project)):
                if change:
                    side(root, where, id="F-P5-01", **change)
            said = told(root, run, F_P5_01=answers)[1]
            return "coach's records for the number F-P5-01" in said, (Memory(root).events or [None])[0], said

        told_apart, one, two = asked(["d", "1"], june, march)[2], *(asked(["d", n], june, march) for n in "12")
        chk("records_that_differ_are_shown_and_asked_about", "1. deferred until 2027-06, dated 2027-01-10T15:02:00Z, in this "
            "draft's folder" in told_apart and "2. deferred until 2027-03, dated 2027-01-10T15:02:00Z, in the project's own "
            "file" in told_apart and one[1]["trigger"] == "2027-06" and two[1]["trigger"] == "2027-03")
        chk("the_coach_is_asked_to_catch_up", "Ask the coach to update it" in one[2] and "to update it" not in two[2]
            and "to update it" not in asked(["d", "1"], june, None)[2])
        chk("a_disposition_that_was_not_the_author's_is_left_out", asked("a", dict(june, source="triage"), None)[0] is False)
        both = asked("d", june, june)
        chk("records_that_agree_are_asked_about_too", both[0] and both[1] is None and "    2. " in both[2]
            and asked(["d", "1"], june, None)[1]["trigger"] == "2027-06" and asked("d", june, None)[1] is None)
        chk("the_author_sees_the_trigger_again_before_confirming", "RM-01: deferred until 2027-06 (F-P5-01)" in one[2])
        chk("none_of_these_allows_an_acceptance_only", all(
            asked(["a", n], june, march)[1]["decision"] == "accepted" for n in ("n", "None"))
            and "has no deferred record for F-P5-01" in asked(["d", "n"], june, march)[2])
        chk("no_answer_records_nothing", all(asked([key, ""], june, march)[1] is None for key in "amrd")
            and asked(["d", "3"], june, march)[1] is None)
        older = dict(march, state="revised", ts="2027-01-10T12:00:00Z")
        chk("an_older_revised_record_does_not_erase_a_newer_one", asked("a", june, older)[1] is None
            and "2. deferred until 2027-03, since marked revised, dated" in asked("a", june, older)[2]
            and asked(["a", "1"], june, older)[1] is None and asked(["d", "1"], june, older)[1]["trigger"] == "2027-06"
            and "doesn't set F-P5-01 aside, and coaching goes by that. Ask the coach" in asked(["d", "1"], june, older)[2]
            and "to update it" not in asked(["a", "n"], june, older)[2])
        same_day = r1 + "-2"
        chk("a_reused_number_is_asked_about", all(
            asked("d", None, june, run)[1] is None and asked(["d", "1"], None, june, run)[1]["trigger"] == "2027-06"
            and asked(["a", "n"], None, june, run)[1]["decision"] == "accepted" for run in (same_day, r2)))
        was_asked, ev, _said = asked("a", None, dict(june, state="revised"), r2)
        chk("a_revised_record_alone_is_not_asked_about", not was_asked and ev["decision"] == "accepted")
        was_asked, ev, said = asked("d", None, june, r2, june)
        chk("a_record_filed_with_an_earlier_draft_is_that_draft's", not was_asked and ev is None
            and "has no deferred record for F-P5-01" in said)

        # A missing or damaged file never passes for "no record". This draft's and the project's stop --record before any
        # question; an earlier draft's only means that the author is asked.
        def with_file(where, name, content):
            """Drafts 1 and 2 share a number, and the project's record was filed with draft 1. Change one file (None removes
            it), then defer that finding on draft 2 -> (exit code, whether it asked, everything printed, events)."""
            root = tempfile.mkdtemp(dir=base)
            write_run(root, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
            write_run(root, r2, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])
            for run in (r1, None):
                side(root, run, id="F-P5-01", **june)
            path = os.path.join(root, *(["runs", where] if where else []), name)
            if content is not None:
                _write(path, content)
            elif os.path.exists(path):
                os.remove(path)
            code, said = told(root, r2, F_P5_01="d")
            return code, "coach's records for" in said, said, Memory(root).events

        # A record that names a draft is about that draft only, and stands in for one that names none.
        def marked(root, draft, older=None, state=None, **change):
            """The project's file: a record for F-P5-01 that names this draft, beside one that names none."""
            path = side(root, None, id="F-P5-01", **(older or change))
            made = json.loads(_read(path))
            record = dict(made["execution"]["finding_dispositions"]["F-P5-01"], **change)
            if not older:
                made["execution"] = {}
            made["execution"]["finding_marks"] = {"runs/" + draft: {
                "states": {"F-P5-01": state or "delivered"}, "dispositions": {"F-P5-01": record}}}
            _write(path, json.dumps(made))

        def named(answers, draft, **change):
            root = tempfile.mkdtemp(dir=base)
            write_run(root, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
            write_run(root, r2, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])
            marked(root, draft, **change)
            told(root, r2, F_P5_01=answers)
            return (Memory(root).events or [None])[0], validate(root, strict=True)[0], root

        ev, code, root = named(["d", "1"], r2, **june)
        chk("a_record_that_names_this_draft_is_used", ev["trigger"] == "2027-06" and code == 0)
        for n, (label, change) in enumerate({"another_draft": {}, "no_draft": None}.items()):
            other = json.loads(_read(os.path.join(root, "Diagnostic_State.meta.json")))
            marks = other["execution"].pop("finding_marks")
            if change is not None:
                other["execution"]["finding_marks"] = {"runs/" + r1: marks["runs/" + r2]}
            _write(os.path.join(root, "Diagnostic_State.meta.json"), json.dumps(other))
            chk("M3_needs_the_record_on_the_decision's_own_draft_%s" % label, validate(root, strict=True)[0] == 1)
            _write(os.path.join(root, "Diagnostic_State.meta.json"), json.dumps({"execution": {"finding_marks": marks}}))
        chk("a_record_that_names_another_draft_is_left_out", named(["a", "x"], r1, **june)[0]["decision"] == "accepted")
        ev, code, _root = named(["d", "1"], r2, older=march, **june)
        chk("a_named_record_stands_in_for_an_unnamed_one", ev["trigger"] == "2027-06" and code == 0)
        ev, code, root = named(["d", "1"], r2, older=dict(march, state="revised"), **june)
        chk("an_unnamed_revised_state_does_not_undo_a_named_record", ev and ev["trigger"] == "2027-06" and code == 0)
        path = os.path.join(root, "Diagnostic_State.meta.json")
        _write(path, json.dumps({"execution": {
            "finding_dispositions": {"F-P5-01": dict(declined, id="F-P5-01", source="author", ts="x")},
            "finding_marks": {"runs/" + r2: {"states": {"F-P5-01": "revised"}}}}}))
        chk("a_state_named_for_this_draft_applies_to_an_unnamed_record",
            _coach_file(root, r2)["F-P5-01"][1:] == ("revised", False))
        # the label settles it, even when the last draft's own folder holds a record that reads the same
        root = tempfile.mkdtemp(dir=base)
        write_run(root, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
        write_run(root, r2, _FERRY_DRAFTS[1], _FERRY_LEDGERS[1])
        side(root, r1, id="F-P5-01", **june)
        marked(root, r2, **dict(june, ts="%sT15:02:00Z" % _run_date(r1)))
        told(root, r2, F_P5_01=["d", "1"])
        chk("a_named_record_is_not_taken_for_an_earlier_draft's", [ev["decision"] for ev in Memory(root).events] == ["deferred"])
        chk("a_finding_revised_on_this_draft_is_not_set_aside",
            named("a", r2, state="revised", **june)[0]["decision"] == "accepted")

        def coach_writes_meanwhile(change):
            root = tempfile.mkdtemp(dir=base)
            write_run(root, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
            side(root, **june)
            script, out = scripted_author(F_P5_01=["d", "1"])

            def answer(prompt):
                if "type yes" in prompt:
                    change(root)
                return script(prompt)
            said = []
            return record(root, r1, ask=answer, out=lambda *p: (said.append(" ".join(map(str, p))), out(*p))), \
                Memory(root).events, "\n".join(said)
        for label, change, told_why in (
                ("changed", lambda root: side(root, **march), "changed while you were answering"),
                ("damaged", lambda root: _write(os.path.join(root, "Diagnostic_State.meta.json"), "{"), "is damaged"),
                ("removed", lambda root: os.remove(os.path.join(root, "Diagnostic_State.meta.json")), "changed while")):
            code, events, said = coach_writes_meanwhile(change)
            chk("the_coach's_file_is_read_again_before_saving_%s" % label, code == 1 and not events and told_why in said)

        sidecar, good = "Diagnostic_State.meta.json", dict(june, id="F-P5-01", source="author", ts="x")
        held = lambda **execution: json.dumps({"execution": execution})  # noqa: E731
        damaged = ["", "{", "[]", "null", '{"execution": []}', '{"execution": null}', "[" * 100000,
                   held(finding_dispositions=[]), held(finding_dispositions=None), held(finding_states=[]),
                   held(finding_states=None), held(finding_states={"F-P5-01": 3}), held(finding_states={"F-P5-01": "Revised"}),
                   held(finding_dispositions={"F-P5-01": "deferred"})] + [
                       held(finding_marks=marks) for marks in (
                           None, [], {"runs/" + r2: []}, {"runs/" + r2: {"dispositions": None}}, {"runs/" + r1: {"states": []}},
                           {"runs/" + r2: {"dispositions": {"F-P5-01": dict(good, ts=5)}}})] + [
                       held(finding_dispositions={"F-P5-01": dict(good, **change)}) for change in (
                           {"id": "F-P5-02"}, {"source": None}, {"ts": 5}, {"disposition": "later"}, {"trigger": None},
                           {"trigger": ""}, {"trigger": "  "})]
        for where, name in ((r2, "this_draft"), (None, "the_project")):
            wrong = [text[:60] for text in damaged for code, was_asked, said, events in [with_file(where, sidecar, text)]
                     if code != 1 or was_asked or events or "accepted (a)" in said or "Nothing was written." not in said
                     or ("runs/%s/%s" % (where, sidecar) if where else "record in " + sidecar) not in said]
            chk("a_damaged_coach's_file_stops_it_%s %s" % (name, wrong or ""), not wrong)
            chk("a_missing_or_empty_record_does_not_%s" % name, all(
                with_file(where, sidecar, text)[:2] == (0, False) for text in (None, "{}", held(), held(
                    finding_states={}, finding_dispositions={}))))
        chk("an_earlier_draft's_missing_or_damaged_file_means_asking", with_file(r1, "x", "")[1] is False and all(
            with_file(r1, sidecar, text)[:2] == (0, True) for text in [None] + damaged))
        ledger = "Ferry_Findings_Ledger_%s.md" % r1.rsplit("_", 1)[0]
        chk("an_earlier_draft's_ledger_makes_no_difference", all(
            with_file(r1, ledger, text)[1] is False for text in (None, "", "{")) and asked("d", None, june, r2)[0])
        folder = tempfile.mkdtemp(dir=base)
        write_run(folder, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
        os.mkdir(os.path.join(folder, sidecar))
        chk("a_coach's_file_that_can't_be_read_stops_it", told(folder, r1, F_P5_01="a")[0] == 1)

        # The same number decided again after a reopening: only the line that stands now is checked against the record.
        twice = os.path.join(base, "decided-twice")
        write_run(twice, r1, _FERRY_DRAFTS[0], _FERRY_LEDGERS[0])
        side(twice, r1, **declined)
        told(twice, r1, F_P5_01=["r", "1"])
        told(twice, r1, "RM-01", RM_01="reopen")
        side(twice, r1, **june)
        ev = dict(Memory(twice).events[0], decision="deferred", trigger="2027-06")
        ev["checksum"] = checksum(ev)
        Memory(twice).append([ev])
        chk("M3_checks_the_decision_that_stands", validate(twice, strict=True)[0] == 0)

        # Two sessions took the same number: the first keeps it, and the second line is named, never hidden.
        clash = fresh_copy(base, "clash")
        ev = dict(Memory(clash).events[1], memory_id="RM-01")
        ev["checksum"] = checksum(ev)
        with open(memory_path(clash), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(_dumps(ev) + "\n")
        chk("a_number_taken_twice_keeps_the_first", render(clash, r3) == render(ferry, r3) and validate(clash)[0] == 1
            and "RM-01 was already taken" in view(clash)
            and fold(Memory(clash).events)["RM-01"] == fold(Memory(ferry).events)["RM-01"])

        # Keeping a match that is only a guess takes "same problem", with the finding on show.
        guess = fresh_copy(base, "guess")
        chk("a_guess_is_not_confirmed_by_keep", told(guess, r2, "RM-03", RM_03="keep")[1].endswith("nothing to record."))
        said = told(guess, r2, "RM-03", RM_03="s")[1]
        chk("a_guess_is_shown_and_confirmed", "possible, F-P2-01 Ch 2" in said and "evidence: not checked" in said
            and "RM-03: keep (F-P2-01)" in said)

        # A bad stored match on a decision that was reopened since: following the message clears it.
        bad = fresh_copy(base, "bad-match-reopened")
        edit_memory(bad, lambda evs: [ev.update(grade="structural") for ev in evs
                                      if ev["event"] == "match" and ev["run"] == r3 and ev["memory_id"] == "RM-01"])
        told(bad, r3, "RM-01", RM_01="reopen")
        found = [ln for ln in validate(bad)[1] if "M5" in ln]
        edit_memory(bad, lambda evs: evs.remove(next(ev for ev in evs if ev["event"] == "match" and ev["run"] == r3
                                                     and ev["memory_id"] == "RM-01")))
        chk("a_bad_match_on_a_reopened_decision_can_be_cleared", len(found) == 1 and "remove this line" in found[0]
            and "--write" not in found[0] and validate(bad, strict=True)[0] == 0)

        # A missing offer stays missing when another draft is matched afresh.
        missing = fresh_copy(base, "missing-offer")
        letter = glob.glob(os.path.join(missing, "runs", r3, "*_Editorial_Letter_*.md"))[0]
        _write(letter, _read(letter).replace("revisit-offered: RM-03", ""))
        with contextlib.redirect_stdout(io.StringIO()):
            main(["revision_memory.py", "match", missing, r2, "--write"])
        chk("W1_missing_offer_is_kept_per_draft", any("W1 RM-03" in ln and r3 in ln for ln in validate(missing)[1]))

        # An offer missed on one draft is settled by the author's answer on a later one.
        late = fresh_copy(base, "answered-later")
        snap = glob.glob(os.path.join(late, "runs", r2, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap).replace("The engine coughed.", "The engine coughed twice."))
        with contextlib.redirect_stdout(io.StringIO()):
            for run in (r2, r3):
                main(["revision_memory.py", "match", late, run, "--write"])
        owed = any("W1 RM-02" in ln and r2 in ln for ln in validate(late)[1])
        told(late, r3, "RM-02", RM_02="keep")
        chk("W1_is_settled_by_a_later_answer", owed and validate(late, strict=True)[0] == 0)

        # Lines from an earlier build of main: following the message leaves a clean file.
        legacy = fresh_copy(base, "earlier-build")
        edit_memory(legacy, lambda evs: [(ev.pop("checksum"), ev.update(decision_ref={"run": r1}))
                                         for ev in evs if ev["event"] == "decide"])
        named = [ln for ln in validate(legacy)[1] if "earlier build" in ln]
        edit_memory(legacy, lambda evs: evs.__setitem__(slice(None), [
            ev for ev in evs if not any("memory_id is %s," % ev["memory_id"] in ln for ln in named)]))
        told(legacy, r1, F_P5_01=["r", "1"], F_P8_01="a", F_P2_01=["d", "1"])
        chk("earlier_build_lines_can_be_replaced", len(named) == 3 and validate(legacy, strict=True)[0] == 0
            and len(fold(Memory(legacy).events)) == 3)

        # Enter means "not now": a skipped revisit offer must not turn into a second decision.
        skipped = fresh_copy(base, "skipped")
        snap = glob.glob(os.path.join(skipped, "runs", r3, "*_Manuscript_Snapshot_*.md"))[0]
        _write(snap, _read(snap).replace("The engine coughed.", "The engine coughed twice."))
        said = told(skipped, r3, F_P8_01="a")[1]
        chk("a_skipped_offer_holds_its_finding", "RM-02 (" in said and "RM-04" not in said)

        # A decision the check would reject is refused before the author confirms it.
        unusable = fresh_copy(base, "unusable")
        os.remove(memory_path(unusable))
        side(unusable, r1, disposition="deferred", trigger="\ud800")
        said = told(unusable, r1, F_P5_01=["d", "1"], F_P8_01="a")[1]
        chk("an_unusable_decision_is_refused", "can't be recorded" in said and "RM-01: accepted (F-P8-01)" in said
            and validate(unusable, strict=True)[0] == 0)

        # A half-written last line: readers leave it out and name it; writers stop.
        torn = fresh_copy(base, "torn")
        path = memory_path(torn)
        with open(path, "ab") as fh:
            fh.write(b'{"decided_by": "author", "note": "caf\xc3')
        before, name = every_file(torn), "Line %d of " % (raw(path).count(b"\n") + 1)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            codes = [main(["revision_memory.py", "render", torn, r3]), main(["revision_memory.py", "match", torn, r3, "--write"])]
        chk("half_written_line_is_left_out_and_named", out.getvalue() == render(ferry, r3)
            and name in err.getvalue() and name in view(torn) and validate(torn)[0] == 1)
        code, said = told(torn, r3, "RM-01", RM_01="reopen")
        chk("half_written_line_stops_every_writer", codes == [0, 1] and code == 1 and name in said
            and every_file(torn) == before)

        # A write that stops partway: say which decisions are in the file.
        real_open = open

        class Stops(io.RawIOBase):
            """The first line and part of the second land, then the write stops."""
            def __init__(self, path, why):
                self.path, self.why = path, why

            def write(self, data):
                data = bytes(data)
                with real_open(self.path, "ab") as fh:
                    fh.write(data[:data.index(b"\n") + 20])
                raise self.why
        for tag, why, want in (("disk-full", OSError(28, "No space left on device"), 1), ("ctrl-c", KeyboardInterrupt(), 130)):
            partly = fresh_copy(base, tag)
            globals()["open"] = lambda path, mode="r", *a, _why=why, **k: (
                Stops(path, _why) if mode == "ab" else real_open(path, mode, *a, **k))
            try:
                code, said = told(partly, r3, RM_02="d", RM_03="keep", F_P8_01="a")
            finally:
                del globals()["open"]
            chk("partly_failed_write_names_what_landed_%s" % tag, code == want and "Recorded: RM-03 (keep)." in said
                and "Not recorded: RM-02 (unbind), RM-04 (accepted)." in said and "is unfinished" in said)

        # The terminal goes away after the write: the decision is saved, so the command says so.
        ask, _out = scripted_author()
        gone_out = fresh_copy(base, "no-terminal")

        def broken(*parts):
            if "wrote" in " ".join(parts):
                raise BrokenPipeError()
        code = record(gone_out, r2, "RM-01", ask=lambda p: "yes" if p.startswith("Author") else "reopen", out=broken)
        chk("lost_terminal_after_the_write_is_not_a_failure", code == 0
            and not fold(Memory(gone_out).events)["RM-01"]["active"])

        # Another session adds a line while the author is answering: keep that line, record nothing.
        busy = fresh_copy(base, "busy")
        other = json.dumps(Memory(busy).events[-1]) + "\n"

        def meanwhile(prompt):
            if not prompt.startswith("Author"):
                return "reopen"
            with open(memory_path(busy), "a", encoding="utf-8", newline="\n") as fh:
                fh.write(other)
            return "yes"
        said = []
        code = record(busy, r2, "RM-01", ask=meanwhile, out=said.append)
        chk("another_session's_line_is_kept", code == 1 and "changed after" in said[-1]
            and _read(memory_path(busy)) == _read(memory_path(ferry)) + other)

        # Which file: two memory files, or a link, stop the command.
        two = fresh_copy(base, "two-files")
        shutil.copy(memory_path(two), os.path.join(two, "Old_Revision_Memory.jsonl"))
        before = every_file(two)
        with contextlib.redirect_stderr(io.StringIO()):
            codes = [main(["revision_memory.py", cmd, two] + rest) for cmd, rest in
                     (("view", []), ("render", [r3]), ("match", [r3, "--write"]))]
        code, said = told(two, r3, "RM-01", RM_01="reopen")
        chk("two_memory_files_are_refused", codes == [1, 1, 1] and code == 1 and "2 memory files" in said
            and validate(two)[0] == 1 and every_file(two) == before)
        shared = fresh_copy(base, "hard-linked")
        notes = os.path.join(shared, "Diagnostic_State.md")
        try:
            os.link(memory_path(shared), notes)
        except OSError:
            pass  # not every disk has hard links
        else:
            before = every_file(shared)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                wrote = main(["revision_memory.py", "match", shared, r3, "--write"])
            code, said = told(shared, r3, "RM-01", RM_01="reopen")
            chk("a_hard_linked_memory_file_is_not_written", wrote == 1 and code == 1 and "hard link" in said
                and every_file(shared) == before)
        linked = fresh_copy(base, "linked")
        path = memory_path(linked)
        try:
            os.replace(path, os.path.join(base, "elsewhere.jsonl"))
            os.symlink(os.path.join(base, "elsewhere.jsonl"), path)
        except OSError:
            pass  # Windows needs a privilege to make a link
        else:
            before = _read(path)
            code, said = told(linked, r3, "RM-01", RM_01="reopen")
            chk("a_linked_memory_file_is_not_written", code == 1 and "is a link" in said and _read(path) == before)

        # The view shows the author's note as they wrote it, in one table cell.
        noted = os.path.join(base, "noted")
        shutil.copytree(os.path.join(ferry, "runs"), os.path.join(noted, "runs"))
        told(noted, r1, F_P8_01=["m", "either | or"])
        chk("view_keeps_the_note_as_written", "either \\| or" in view(noted))

        # 14: pressure lint.
        hostile = fresh_copy(base, "pressure")
        letter = glob.glob(os.path.join(hostile, "runs", r3, "*_Editorial_Letter_*.md"))[0]
        _write(letter, _read(letter) + "- You still haven't changed chapter 4.\n")
        code, lines = validate(hostile, strict=True)
        chk("a14_pressure_lint_W2", code == 1 and any("W2" in ln and "still" in ln for ln in lines))

        # 15: determinism: two independent builds of the project write byte-identical memory.
        builds = [os.path.join(base, "build-1"), os.path.join(base, "build-2")]
        for build in builds:
            build_ferry(build)
        chk("a15_deterministic", _read(memory_path(builds[0])) == _read(memory_path(builds[1])))

    print("Self-test: %s" % ("FAIL (%s)" % ", ".join(failed) if failed else "PASS"))
    return 1 if failed else 0


# ---------------------------------------------------------------- CLI

USAGE = ("Usage: revision_memory.py revision-memory <project_root> [--strict] | match <project_root> <run> [--write] "
         "| render <project_root> <run> | view <project_root> | --record <project_root> <run> [RM-NN] "
         "| --self-test\n\n" + CHANGE_YOUR_MIND)


def main(argv):
    args = list(argv[1:])
    if "--self-test" in args:
        return run_self_test()
    if args and args[0] == "revision-memory":
        args = args[1:]
    strict = "--strict" in args
    try:
        return _run_command(args, strict)
    except MemoryProblem as exc:
        print("revision-memory: %s" % exc, file=sys.stderr)
        return 1


def _run_command(args, strict):
    if args and args[0] == "--record" and (len(args) == 3 or len(args) == 4 and _RM_RE.match(args[3])):
        return record(*args[1:])
    if args and args[0] == "view" and len(args) == 2:
        sys.stdout.write(view(args[1]))
        return 0
    elif args and args[0] in ("match", "render") and len([a for a in args if a != "--write"]) == 3:
        root = args[1]
        run = run_name(root, args[2])
        if run is None:
            print("%s: %r is not a run folder under %s/runs" % (args[0], args[2], root))
            return 2
        memory = Memory(root)
        for line in memory.notices():
            print(line, file=sys.stderr)
        if args[0] == "render":
            sys.stdout.write(render(root, run, memory))
            return 0
        if not memory.path:
            print("match: no memory file; nothing to match")
            return 0
        if "--write" in args:
            memory.check_writable()
        events = match_events(fold(memory.events), run, load_run(root, run))
        for ev in events:
            print(_dumps(ev))
        if "--write" in args and events:
            return _save(memory, events, lambda line: print(line, file=sys.stderr))
        return 0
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
