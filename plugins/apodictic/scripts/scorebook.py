#!/usr/bin/env python3
"""author-scorebook: which kinds of finding later held up for this writer (AP-SCORE).

Spec: docs/author-scorebook.md. Each project keeps what its readers said, as the writer confirmed it, in
`Reader_Outcomes.json`. The scorebook is a tally of those files under one author-root: a display, rebuilt
on each fold, never read back, never sent anywhere. Revision memory is read (which findings the writer
declined) and never written.

Commands:
  scorebook.py record <project_root> <run> <triage.md>   the writer confirms, in their own terminal, what each
                                                         triaged note said about that run's findings
  scorebook.py view <project_root>                       what is recorded for one project
  scorebook.py forget <project_root> (OC-NN | --all)     drop one entry, or the project's whole record
  scorebook.py fold <author_root>                        write <author_root>/Author_Scorebook.md
  scorebook.py cite <author_root> <project_root> <run>   print the line a letter may put under each finding
  scorebook.py clear <author_root>                       delete the rendered file only
  scorebook.py --self-test

Consent is per project: `<!-- author-scorebook: opted-in -->` in its Diagnostic_State.md. A project
without it is neither recorded, counted nor given a line; `opted-out` later in the file withdraws it.

Counting: the unit is one entry, OC-NN: one finding, with every note the writer says is about it, in any
draft. Only the writer joins two drafts' findings. Notes that disagree make the entry mixed, unless the
writer ruled that the finding did not hold up. Declines are subsets.

`record` needs a person at a terminal, but the record is a plain local file: nothing here can prove who
edited it. A record that breaks a rule in problems() is not counted at all.

Exit: 0 done, 1 refused or nothing to fold, 2 usage.
"""
import contextlib
import copy
import glob
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import uuid

import apodictic_artifacts as art
import feedback_triage
import regression_diff as rd
import revision_memory as rm

OUTCOMES = "Reader_Outcomes.json"
SCOREBOOK = "Author_Scorebook.md"
LOCK = ".author-scorebook.lock"  # always empty, and stays in the project
TWO_LEDGERS = "runs/%s holds more than one Findings Ledger, so its finding numbers are not clear"
THRESHOLD = 5
CITATION = "For your past work, findings of this kind held up %d of %d times when readers weighed in."
# Origin codes the framework documents (findings-ledger-format.md). The namespace is open, so any other
# code is counted under OTHER, which mixes kinds and is therefore never cited.
KINDS = {
    "P0": "Pass 0, Reverse Outline", "P1": "Pass 1, Reader Experience", "P2": "Pass 2, Structural Mapping",
    "P3": "Pass 3, Rhythm and Modulation", "P4": "Pass 4, Emotional Value Tracking",
    "P5": "Pass 5, Character Audit", "P6": "Pass 6, Scene Function", "P7": "Pass 7, POV and Voice",
    "P8": "Pass 8, Reveal Economy", "P9": "Pass 9, Thematic Coherence", "P10": "Pass 10, Entity Tracking",
    "P11": "Pass 11, Critical Quality and Market Viability", "DP": "Decision Pressure audit",
}
OTHER = "other"
COLUMNS = ("confirmed", "contradicted", "mixed", "declined_and_confirmed", "declined_and_contradicted")
WORDS = {"confirms": "held up", "contradicts": "did not hold up"}
_NOTE_KEYS = {"key", "note", "run", "finding", "verdict"}
_OC_RE = re.compile(r"OC-([0-9]{2,})")
_HEX = {n: re.compile(r"[0-9a-f]{%d}" % n) for n in (16, 32)}  # a note's key, a project's id
_CONSENT_RE = re.compile(r"<!--\s*author-scorebook:\s*(opted-in|opted-out)\s*-->", re.IGNORECASE)
_HEAD_RE = re.compile(r"\A# Author scorebook\n<!-- author-scorebook: derived ([0-9a-f]{64}) -->\n")


# ---------------------------------------------------------------- one project's record

def opted_in(project):
    """The last consent marker in the project's Diagnostic_State.md decides."""
    marks = _CONSENT_RE.findall(rm._read(os.path.join(project, "Diagnostic_State.md")) or "")
    return bool(marks) and marks[-1].lower() == "opted-in"


def _origin(fid):
    return rd._origin_nn(fid)[0]


def _shape_ok(record):
    """The record as record() writes it: every key present, nothing else, every value of its type."""
    if not (isinstance(record, dict) and set(record) == {"project", "entries"} and isinstance(record["entries"], dict)
            and isinstance(record["project"], str) and _HEX[32].fullmatch(record["project"])):
        return False
    return all(_OC_RE.fullmatch(oc) and isinstance(e, dict) and set(e) == {"ruled", "notes"} and isinstance(e["ruled"], bool)
               and isinstance(e["notes"], list) and e["notes"]
               and all(isinstance(n, dict) and set(n) == _NOTE_KEYS and all(isinstance(v, str) for v in n.values())
                       and n["verdict"] in WORDS and _HEX[16].fullmatch(n["key"]) for n in e["notes"])
               for oc, e in record["entries"].items())


def _once(pairs):
    """A JSON object, refused if it names a member twice (the reader would see one, json the other)."""
    if len({k for k, _v in pairs}) != len(pairs):
        raise ValueError("a repeated member name")
    return dict(pairs)


def _ids_in(project):
    """The project ids in a record that can't be read, from its bytes. (Without NULs, UTF-16 reads as plain text.)"""
    try:
        data = _stamp(project) or b""
    except OSError:
        return set()
    return {i.decode() for i in re.findall(rb'"project"\s*:\s*"([0-9a-f]{32})"', data.replace(b"\0", b""))}


def _stamp(project):
    """The record's bytes, to tell whether it changed while the writer was answering."""
    path = os.path.join(project, OUTCOMES)
    if not os.path.lexists(path):
        return None
    with open(path, "rb") as fh:
        return fh.read()


def load(project):
    """(record or None, readable?). No file is an empty record with no project id yet."""
    path = os.path.join(project, OUTCOMES)
    if not os.path.lexists(path):
        return {"project": "", "entries": {}}, True
    try:
        record = json.loads(rm._read(path) or "", object_pairs_hook=_once)
    except ValueError:
        return None, False
    return (record, True) if _shape_ok(record) else (None, False)


def disagree(entry):
    return len({n["verdict"] for n in entry["notes"]}) > 1


def _two_ledgers(project, run):
    return len(art.draft_ledgers(os.path.join(project, "runs", run))) > 1


def problems(project, record):
    """Why the record cannot be counted: a finding no ledger has, or an entry that breaks the counting rules."""
    out, owner, keys, ledgers = [], {}, set(), {}
    for oc, entry in sorted(record["entries"].items()):
        of_run = {}
        for note in entry["notes"]:
            run, fid = note["run"], note["finding"]
            if run not in ledgers:
                known = run in rm.run_names(project)
                ledgers[run] = {f["id"] for f in rm.load_run(project, run)["findings"]} if known else set()
                if _two_ledgers(project, run):
                    out.append("%s: %s" % (oc, TWO_LEDGERS % run))
            if fid not in ledgers[run]:
                out.append("%s: no finding %s in the ledger of runs/%s" % (oc, fid, run))
            if owner.setdefault((run, fid), oc) != oc:
                out.append("%s: %s of runs/%s is already in %s" % (oc, fid, run, owner[(run, fid)]))
            if of_run.setdefault(run, fid) != fid:
                out.append("%s: joins two findings of runs/%s" % (oc, run))
            if note["key"] in keys:
                out.append("%s: %s is recorded twice" % (oc, note["note"]))
            keys.add(note["key"])
        if len({_origin(n["finding"]) for n in entry["notes"]}) > 1:
            out.append("%s: joins two kinds of finding" % oc)
        if entry["ruled"] and not disagree(entry):
            out.append("%s: a ruling where no readers disagree" % oc)
    return out


@contextlib.contextmanager
def _alone(project):
    """Hold the project's lock, so that no other command here changes its record meanwhile. It waits its turn, and
    the system lets go of the lock if the command dies."""
    with open(os.path.join(project, LOCK), "ab") as fh:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)  # OSError after ten seconds
            try:
                yield
            finally:
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX)
            yield


def _check_sole(path):
    """OSError if the file is shared with another name: replacing it would leave the old answers there."""
    if os.path.islink(path):
        raise OSError("%s is a link to another file. Put the file itself here" % os.path.basename(path))
    if os.path.lexists(path) and os.stat(path).st_nlink > 1:
        raise OSError("%s shares its contents with another file (a hard link). Replace it with a copy, and delete the "
                      "other file if it should be forgotten too" % os.path.basename(path))


def _replace(path, text):
    """Write path whole or not at all. OSError, in words for the writer, when it can't be."""
    _check_sole(path)
    handle, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.lexists(tmp):  # the write failed or was interrupted
            os.remove(tmp)


def _save(project, record):
    _replace(os.path.join(project, OUTCOMES), json.dumps(record, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


def note_key(item):
    """A note's identity: its id, reader and words. The file it sits in can be renamed or archived."""
    return hashlib.sha256(json.dumps([item["id"], item["source"], item["claim"]]).encode("utf-8")).hexdigest()[:16]


def _drop(entries, key):
    """Take one note out of whichever entry holds it, and name that entry. That reopens its ruling."""
    was = set()
    for oc, entry in list(entries.items()):
        kept = [n for n in entry["notes"] if n["key"] != key]
        if len(kept) != len(entry["notes"]):
            was.add(oc)
            entry.update(notes=kept, ruled=False)
            if not kept:
                del entries[oc]
    return was


def record_outcomes(project, run_arg, triage_path, ask=input, out=print):
    """The writer confirms what each triaged note (its bears_on) said about a finding of this run."""
    if ask is input and (sys.stdin is None or not sys.stdin.isatty()):
        out("record: refused. The writer must run this in their own terminal; nothing was written.")
        return 1

    def prompt(text):
        try:
            return ask(text).strip().lower()
        except EOFError:
            return ""
    run = rm.run_name(project, run_arg)
    if run is None:
        out("record: %r is not a run folder under %s/runs" % (run_arg, project))
        return 2
    if not opted_in(project):
        out("record: this project has not opted in; nothing was written.")
        return 1
    if _two_ledgers(project, run):
        out("record: %s. Nothing was written." % (TWO_LEDGERS % run))
        return 1
    _check_sole(os.path.join(project, OUTCOMES))
    start = _stamp(project)
    before, readable = load(project)
    broken = problems(project, before) if readable else ["%s cannot be read" % OUTCOMES]
    if broken:
        out("\n".join(["record: nothing was written. Fix or forget these first:"] + broken))
        return 1
    items = feedback_triage.parse_items(rm._read(triage_path))
    ids = [obj.get("id") for obj, errs, _i in items if obj is not None and not errs]
    if not items or len(ids) != len(items) or len(set(ids)) != len(ids):
        out("record: %s has no feedback items, or has broken ones; run feedback-triage on it first." % triage_path)
        return 1
    record = copy.deepcopy(before)
    record["project"] = record["project"] or uuid.uuid4().hex
    entries = record["entries"]
    by_id = {f["id"]: f for f in rm.load_run(project, run)["findings"]}
    touched = set()  # entries this session changes, whichever run their other notes are about
    for obj, _errs, _i in items:
        if "bears_on" not in obj:
            continue
        fid, verdict = obj["bears_on"]["finding"], obj["bears_on"]["verdict"]
        if fid not in by_id:
            out("%s names %s, which is not in the ledger of runs/%s. Skipped." % (obj["id"], fid, run))
            continue
        note = {"key": note_key(obj), "note": "%s, %s" % (obj["id"], os.path.basename(triage_path)),
                "run": run, "finding": fid, "verdict": verdict}
        if any(all(n[k] == note[k] for k in ("key", "run", "finding", "verdict")) for e in entries.values() for n in e["notes"]):
            continue  # already recorded
        out("%s (%s): %s" % (obj["id"], obj["source"], obj["claim"]))
        out("  %s %s [%s]: %s" % (fid, by_id[fid]["chapter"], by_id[fid]["severity"], by_id[fid]["mechanism"]))
        if prompt("  %s was in the letter before this note arrived, and the note says it %s: yes (y) / Enter to skip: "
                  % (fid, WORDS[verdict])) not in ("y", "yes"):
            continue
        # a note says one thing about one finding, so a new answer replaces the old
        same = next(((o, n) for o, e in entries.items() for n in e["notes"]
                     if (n["key"], n["run"], n["finding"]) == (note["key"], run, fid)), None)
        if same:  # only the answer changed: the entry, and what the writer joined into it, stays
            same[1].update(note)
            entries[same[0]]["ruled"] = False
            touched.add(same[0])
            continue
        touched |= _drop(entries, note["key"])
        oc = next((o for o, e in entries.items() if any((n["run"], n["finding"]) == (run, fid) for n in e["notes"])), None)
        if oc is None:
            oc = _same_problem(project, entries, run, fid, prompt, out)
        entry = entries.setdefault(oc, {"ruled": False, "notes": []})
        entry["notes"].append(note)
        entry["ruled"] = False
        touched.add(oc)
    shown = [(oc, e) for oc, e in sorted(entries.items()) if oc in touched or any(n["run"] == run for n in e["notes"])]
    for oc, entry in shown:
        if disagree(entry) and not entry["ruled"]:
            out("%s (%s): your readers disagree on whether this finding held up." % (oc, entry["notes"][-1]["finding"]))
            entry["ruled"] = prompt("  You say it did not hold up (n) / Enter to leave it mixed: ") in ("n", "no")
    if entries == before["entries"]:
        out("record: nothing to record.")
        return 0
    out("\nAfter this, the record will say:")
    for oc, entry in shown:
        out("  %s: %s" % (oc, _summary(entry)))
    for oc in sorted(touched - set(entries)):
        out("  %s: removed, because no note is left in it" % oc)
    if prompt("Type yes to record this: ") != "yes":
        out("record: not confirmed; nothing was written.")
        return 1
    with _alone(project):
        if _stamp(project) != start or not opted_in(project):
            out("record: the record or your consent changed while you were answering, so nothing was written. Run it again.")
            return 1
        _save(project, record)
    out("record: wrote %s" % OUTCOMES)
    return 0


def _same_problem(project, entries, run, fid, prompt, out):
    """The entry for a finding readers were not heard on before: one from another draft if the writer says so, else new."""
    others = sorted(o for o, e in entries.items() if _origin(e["notes"][0]["finding"]) == _origin(fid)
                    and all(n["run"] != run for n in e["notes"]))
    if others:
        out("  Readers have spoken about these findings in other drafts:")
        for i, oc in enumerate(others, 1):
            last = entries[oc]["notes"][-1]
            f = next(f for f in rm.load_run(project, last["run"])["findings"] if f["id"] == last["finding"])
            out("    %d. %s, %s (%s): %s" % (i, f["id"], f["chapter"], last["run"], f["mechanism"]))
        answer = prompt("  Is %s the same problem as one of them? Its number / Enter for no: " % fid)
        if answer.isdecimal() and 1 <= int(answer) <= len(others):
            return others[int(answer) - 1]
    return "OC-%02d" % (max([int(_OC_RE.fullmatch(o).group(1)) for o in entries] + [0]) + 1)


def result(entry):
    if disagree(entry) and not entry["ruled"]:
        return "mixed"
    return "contradicted" if entry["ruled"] or entry["notes"][0]["verdict"] == "contradicts" else "confirmed"


def _summary(entry):
    seen = sorted({"%s of runs/%s" % (n["finding"], n["run"]) for n in entry["notes"]})
    words = {"mixed": "readers disagreed", "confirmed": "held up", "contradicted": "did not hold up"}[result(entry)]
    return "%s: %s%s" % (" and ".join(seen), words, " (your ruling)" if entry["ruled"] else "")


def view(project):
    record, readable = load(project)
    if not readable:
        return 1, ["view: %s cannot be read" % OUTCOMES]
    lines = []
    for oc, entry in sorted(record["entries"].items()):
        lines.append("%s: %s" % (oc, _summary(entry)))
        lines += ["  %s: %s" % (n["note"], WORDS[n["verdict"]]) for n in entry["notes"]]
    lines += ["not counted: " + p for p in problems(project, record)]
    return 0, lines or ["view: nothing recorded"]


def forget(project, target):
    with _alone(project):
        return _forget(project, target)


def _forget(project, target):
    if not os.path.lexists(os.path.join(project, OUTCOMES)):
        return 0, ["forget: nothing recorded here"]
    record, readable = load(project)
    if target == "--all" and readable:
        # The project's id stays, so a backup of what was forgotten is still seen as a copy and not counted.
        _save(project, {"project": record["project"], "entries": {}})
        return 0, ["forget: every entry removed; %s keeps only the project's random id" % OUTCOMES]
    if not readable or target not in record["entries"]:
        return 1, ["forget: %s; nothing was changed" % ("no %s here" % target if readable else "%s cannot be read" % OUTCOMES)]
    del record["entries"][target]
    _save(project, record)
    return 0, ["forget: %s removed" % target]


# ---------------------------------------------------------------- the tally

def projects(author_root):
    """Every folder under the author-root with a record, one inside another included, so that no copy is missed."""
    out = []
    for folder, subs, files in os.walk(author_root):
        subs[:] = sorted(d for d in subs if d != "runs" and not d.startswith("."))
        if OUTCOMES in files:
            out.append(folder)
    return out


def declined(project, record):
    """({(run, finding)} the writer has declined, in the drafts readers were heard on, by revision memory's own
    matching, [what revision memory could not use])."""
    try:
        memory = rm.Memory(project)
    except rm.MemoryProblem as problem:
        return set(), ["declines are not shown. %s" % problem]
    entries, out = rm.fold(memory.events), set()
    for run in {n["run"] for e in record["entries"].values() for n in e["notes"]} if entries else ():
        for row in rm.compute_matches(entries, run, rm.load_run(project, run)):
            entry = entries[row["memory_id"]]
            sure = row["grade"] in ("exact", "anchored") or rm._own(entry, run) == row["matched_id"]
            if entry["decision"] == "rejected" and row["matched_id"] and sure and row["state"] == "fresh":
                out.add((run, row["matched_id"]))
    return out, memory.notices()


def tally(author_root):
    """({kind: {column: count}}, [notes]) over the opted-in projects, or (None, notes) if there are none."""
    rows, notes, found, holders = {}, [], [], {}
    for project in projects(author_root):
        name = os.path.relpath(project, author_root)
        record, readable = load(project)
        # before anything else can rule the project out, or its backup would stand in for it
        ids = {record["project"]} if readable else _ids_in(project)
        for project_id in ids:
            holders.setdefault(project_id, []).append(name)
        if readable:
            found.append((name, project, record))
        elif ids:
            notes.append("%s: %s cannot be read, not counted" % (name, OUTCOMES))
        else:
            return None, ["%s: %s cannot be read, and neither can the project id in it, so a backup of it could be "
                          "counted in its place. Nothing is counted until you repair it or move it out" % (name, OUTCOMES)]
    counted = False
    for name, project, record in found:
        if not opted_in(project):
            notes.append("%s: not opted in, not counted" % name)
        elif len(holders[record["project"]]) > 1:
            notes.append("%s: the same project is in %s, so none of them is counted. Keep one here and move "
                         "the others out" % (name, " and ".join(holders[record["project"]])))
        elif problems(project, record):
            notes.append("%s: not counted. %s" % (name, "; ".join(problems(project, record))))
        else:
            counted = True
            said_no, unused = declined(project, record)
            notes += ["%s: %s" % (name, n) for n in unused]
            for entry in record["entries"].values():
                origin = _origin(entry["notes"][0]["finding"])
                row, what = rows.setdefault(origin if origin in KINDS else OTHER, dict.fromkeys(COLUMNS, 0)), result(entry)
                row[what] += 1
                if what != "mixed" and any((n["run"], n["finding"]) in said_no for n in entry["notes"]):
                    row["declined_and_" + what] += 1
    return (rows if counted else None), notes


def render(rows):
    lines = ["", "How often findings of each kind held up when readers weighed in, by your own reading of their notes.",
             "Readers can be wrong too, and small counts are mostly noise. This file is rebuilt from your projects'",
             "%s files and stays on this machine. If you edit it, it is yours and is no longer updated." % OUTCOMES, "",
             "| Kind | Held up | Did not | Readers disagreed | Of those, you have declined: held up | did not |",
             "|---|---|---|---|---|---|"]
    order = list(KINDS) + [OTHER]
    for kind in sorted(rows, key=order.index):
        lines.append("| %s | %s |" % (KINDS.get(kind, "Other"), " | ".join(str(rows[kind][c]) for c in COLUMNS)))
    if not rows:
        lines.append("| Nothing recorded yet | 0 | 0 | 0 | 0 | 0 |")
    body = "\n".join(lines) + "\n"
    return "# Author scorebook\n<!-- author-scorebook: derived %s -->\n%s" % (rm._sha(body), body)


def _ours(path):
    """True if there is no file, or it is exactly as render() left it: the head names the digest of the rest."""
    if not os.path.lexists(path):
        return True
    text = rm._read(path) if os.path.isfile(path) and not os.path.islink(path) else None
    head = _HEAD_RE.match(text or "")
    return bool(head) and rm._sha(text[head.end():]) == head.group(1)


def fold(author_root):
    """(exit code, rows or None, lines). Writes the file, or removes a stale one when nothing may be counted."""
    path = os.path.join(author_root, SCOREBOOK)
    if not _ours(path):
        return 1, None, ["author-scorebook: %s is not as this command wrote it; left alone" % SCOREBOOK]
    rows, notes = tally(author_root)
    if rows is None:
        clear(author_root)
        return 1, None, notes + ["author-scorebook: nothing to count here; nothing written"]
    _replace(path, render(rows))
    return 0, rows, notes + ["author-scorebook: wrote %s" % SCOREBOOK]


def citation(rows, origin):
    """The fixed line for a finding of this origin, or None below the threshold."""
    row = rows.get(origin) if origin in KINDS else None
    total = row["confirmed"] + row["contradicted"] if row else 0
    return CITATION % (row["confirmed"], total) if total >= THRESHOLD else None


def cite(author_root, project, run_arg):
    """`<finding id>: <line>` for each finding of the run whose kind has enough outcomes. Writes nothing."""
    base, target = os.path.realpath(author_root), os.path.realpath(project)
    if not target.startswith(os.path.join(base, "")):
        return 2, ["cite: the project is outside the author-root"]
    run = rm.run_name(project, run_arg)
    if run is None:
        return 2, ["cite: %r is not a run folder under %s/runs" % (run_arg, project)]
    if not opted_in(project):
        return 0, ["cite: this project has not opted in; no line"]
    if _two_ledgers(project, run):
        return 1, ["cite: %s. No line" % (TWO_LEDGERS % run)]
    rows, _notes = tally(author_root)
    cited = [(f["id"], citation(rows or {}, f["origin"])) for f in rm.load_run(project, run)["findings"]]
    return 0, ["%s: %s" % c for c in cited if c[1]] or ["cite: no kind of finding in this run has %d outcomes yet" % THRESHOLD]


def clear(author_root):
    path = os.path.join(author_root, SCOREBOOK)
    if not os.path.lexists(path):
        return 0, ["clear: no %s here" % SCOREBOOK]
    if not _ours(path):
        return 1, ["clear: %s is not as this command wrote it; left alone" % SCOREBOOK]
    os.remove(path)
    return 0, ["clear: removed %s. What readers said stays in each project; use forget to drop it." % SCOREBOOK]


# ---------------------------------------------------------------- self-test (spec acceptance arms)

def run_self_test():
    global _replace
    failed = []
    consent = "<!-- author-scorebook: opted-in -->\n"
    yes, no = "confirms", "contradicts"

    def chk(name, cond):
        print("  %s: %s" % (name, "OK" if cond else "FAIL"))
        if not cond:
            failed.append(name)

    def hear(project, run, notes, name="Notes_Feedback_Triage_1.md", refuse=(), same=None, ruling="", final="yes", first=1):
        """Triage `notes` [(finding, verdict or None, extra fields)] and answer record() as the writer would.
        same: {finding: part of the line that names the earlier finding it is the same problem as}."""
        blocks = []
        for i, (fid, verdict, extra) in enumerate(notes, first):
            item = dict({"schema": "apodictic.feedback_item.v1", "id": "FB-%02d" % i, "source": "Reader %d" % i,
                         "claim": "A note.", "assessment": "pending", "triage": "monitor", "disposition": "Noted."}, **extra)
            if verdict:
                item["bears_on"] = {"finding": fid, "verdict": verdict}
            blocks.append("<!-- apodictic:feedback_item\n%s\n-->\n" % rm._dumps(item))
        triage, said = os.path.join(project, name), []
        rm._write(triage, "\n".join(blocks))

        def ask(text):
            if "was in the letter" in text:
                asked = next(ln for ln in reversed(said) if ln.startswith("FB-"))
                return "" if int(asked[3:5]) in refuse else "y"
            if "the same problem" in text:
                want = (same or {}).get(text.split()[1])
                start = max(i for i, ln in enumerate(said) if "in other drafts" in ln)
                return next((ln.split(".")[0].strip() for ln in said[start:] if want and want in ln), "")
            return final if text.startswith("Type yes") else ruling
        return record_outcomes(project, run, triage, ask=ask, out=lambda s: said.extend(s.split("\n")))

    def book(base, name, findings, runs=("2027-05-01_opus55_core-de",)):
        project = os.path.join(base, name)
        for run in runs:
            rm.write_run(project, run, "# Chapter 1\n\nThe bell rang.\n",
                         [rm._ferry_finding(f, "Chapter 1", "beat %d" % i, "Should-Fix", "MEDIUM")
                          for i, f in enumerate(findings)], project=name)
        rm._write(os.path.join(project, "Diagnostic_State.md"), consent)
        return project, runs[0]

    def state(rows):
        return {k: tuple(v[c] for c in COLUMNS) for k, v in (rows or {}).items()}

    def edit(project, fn):
        path = os.path.join(project, OUTCOMES)
        good = rm._read(path)
        data = json.loads(good)
        fn(data["entries"])
        rm._write(path, json.dumps(data))
        return lambda: rm._write(path, good)

    r1, r2, r3 = rm._FERRY_RUNS
    with tempfile.TemporaryDirectory(prefix="author-scorebook-") as base:
        # Ferry (three drafts): F-P5-01 declined at draft 1, renumbered F-P5-02 at draft 2.
        root = os.path.join(base, "books")
        ferry = os.path.join(root, "Ferry")
        rm.build_ferry(ferry)
        with open(os.path.join(ferry, "Diagnostic_State.md"), "a", encoding="utf-8") as fh:
            fh.write(consent)
        memory, letter = rm._read(rm.memory_path(ferry)), rm.render(ferry, r2)
        hear(ferry, r1, [("F-P5-01", yes, {}), ("F-P2-01", yes, {}), ("F-P2-01", no, {}),
                         ("F-P8-01", None, {"maps_to": "F-P8-01", "assessment": "refuted"}),
                         ("F-P8-01", yes, {})], refuse=(5,))
        hear(ferry, r2, [("F-P5-02", yes, {})] * 3, name="Later_Feedback_Triage_1.md", same={"F-P5-02": "F-P5-01"}, first=11)
        # Lantern repeats the id F-P5-01 for a different book.
        lantern, run = book(root, "Lantern", ["F-P5-01", "F-ZZ-01", "F-P1-01", "F-P1-02"])
        hear(lantern, run, [("F-P5-01", no, {}), ("F-ZZ-01", yes, {}), ("F-P1-01", yes, {}), ("F-P1-01", no, {})], ruling="n")
        code, rows, _lines = fold(root)
        expected = {"P5": (1, 1, 0, 1, 0), "P2": (0, 0, 1, 0, 0), "P1": (0, 1, 0, 0, 0), OTHER: (1, 0, 0, 0, 0)}
        chk("fold_gives_the_stated_table", code == 0 and state(rows) == expected)
        chk("rendered_file_has_the_row", "| Pass 5, Character Audit | 1 | 1 | 0 | 1 | 0 |"
            in rm._read(os.path.join(root, SCOREBOOK)))
        chk("revision_memory_and_letter_untouched", rm._read(rm.memory_path(ferry)) == memory and rm.render(ferry, r2) == letter
            and rm.validate(ferry)[0] == 0)
        chk("view_names_every_note", sum("FB-" in ln for ln in view(lantern)[1]) == 4)

        # A corrected note replaces its old answer, in whatever entry or file; it reopens a ruling.
        hear(lantern, run, [("F-P5-01", yes, {})], name="Renamed_Feedback_Triage_9.md")
        chk("correction_replaces", state(tally(root)[0])["P5"][:2] == (2, 0))
        hear(lantern, run, [("F-P5-01", yes, {}), ("F-ZZ-01", yes, {}), ("F-P1-01", yes, {}), ("F-P1-02", no, {})])
        chk("a_note_moved_to_another_finding_leaves_the_first", state(tally(root)[0])["P1"] == (1, 1, 0, 0, 0))
        hear(lantern, run, [("F-P1-01", no, {"source": "Another reader"})], name="Notes_Feedback_Triage_2.md")
        chk("the_same_id_from_another_reader_is_another_note", state(tally(root)[0])["P1"] == (0, 1, 1, 0, 0))
        spare = os.path.join(base, "spare")
        shutil.copytree(lantern, spare)
        chk("declining_the_last_question_writes_nothing", hear(spare, run, [("F-P5-01", no, {})], final="y") == 1
            and rm._read(os.path.join(spare, OUTCOMES)) == rm._read(os.path.join(lantern, OUTCOMES)))

        # Forgetting is final, whatever was corrected or joined before it.
        before = state(tally(root)[0])
        forget(ferry, next(oc for oc, e in load(ferry)[0]["entries"].items() if len(e["notes"]) == 4))
        chk("forget_drops_every_note_of_the_entry", state(tally(root)[0]) == {**before, "P5": (1, 0, 0, 0, 0)})
        chk("forget_of_an_unknown_entry_changes_nothing", forget(ferry, "OC-99")[0] == 1 and state(tally(root)[0])["P5"][0] == 1)

        # A record that breaks a rule is not counted, and record() will not add to it.
        def first(entries, kind):
            return next(e for e in entries.values() if _origin(e["notes"][0]["finding"]) == kind)
        for name, change in (
                ("unknown_run", lambda es: first(es, "P5")["notes"][0].update(run="missing")),
                ("unknown_finding", lambda es: first(es, "P5")["notes"][0].update(finding="F-P5-77")),
                ("same_finding_in_two_entries", lambda es: es.update({"OC-50": copy.deepcopy(first(es, "P5"))})),
                ("two_findings_of_one_run", lambda es: first(es, "P5")["notes"].append(
                    dict(first(es, "P5")["notes"][0], key="0" * 16, finding="F-ZZ-01"))),
                ("ruling_without_a_disagreement", lambda es: first(es, "P5").update(ruled=True)),
                ("entry_without_notes", lambda es: first(es, "P5").update(notes=[])),
                ("unknown_field", lambda es: first(es, "P5").update(weight=5))):
            undo = edit(lantern, change)
            chk("not_counted_" + name, "P5" not in state(tally(root)[0]) and hear(lantern, run, [("F-P5-01", no, {})]) == 1)
            undo()

        path = os.path.join(lantern, OUTCOMES)
        whole = rm._read(path)
        for name, old, new in (("repeated_member", '"ruled": false', '"ruled": true, "ruled": false'),
                               ("malformed_key", '"key": "', '"key": "z')):
            rm._write(path, whole.replace(old, new, 1))
            chk("not_counted_" + name, old in whole and load(lantern) == (None, False))
        rm._write(path, whole)

        # Two copies of one project: the writer says which is real. A forgotten outcome cannot come back from the other.
        backup = os.path.join(root, "A backup")
        shutil.copytree(lantern, backup)
        forget(lantern, next(oc for oc, e in load(lantern)[0]["entries"].items() if e["notes"][0]["finding"] == "F-P5-01"))
        rows, notes = tally(root)
        chk("copies_are_named_and_not_counted", "P5" not in state(rows) and sum("the same project" in n for n in notes) == 2)
        spare_copy = rm._read(os.path.join(lantern, OUTCOMES))
        forget(lantern, "--all")
        chk("a_backup_cannot_stand_in_after_forget_all", "P1" not in state(tally(root)[0]))
        rm._write(os.path.join(lantern, OUTCOMES), spare_copy.replace('"entries"', '"entries": 1, "entries"', 1))
        chk("a_backup_cannot_stand_in_for_a_broken_record", "P1" not in state(tally(root)[0]))
        raw = spare_copy.encode("utf-8")
        for name, damaged in (("record_with_a_bad_byte", raw.replace(b"Reader", b"\xff", 1).replace(b"Triage", b"\xff", 1)),
                              ("record_saved_as_utf_16", spare_copy.encode("utf-16")),
                              ("record_with_a_damaged_id", raw.replace(b'"project": "', b'"project": "\xff', 1))):
            with open(path, "wb") as fh:
                fh.write(damaged)
            rows, notes = tally(root)
            chk("a_backup_cannot_stand_in_for_a_" + name, damaged != raw and load(lantern) == (None, False)
                and "P1" not in state(rows) and any(n.startswith("Lantern: ") for n in notes))
        rm._write(os.path.join(lantern, OUTCOMES), spare_copy)
        nested = os.path.join(backup, "working")
        shutil.move(lantern, nested)
        chk("a_copy_inside_a_copy_is_seen", "P1" not in state(tally(root)[0]))
        shutil.move(nested, lantern)
        shutil.rmtree(backup)
        chk("one_copy_left_counts", "P1" in state(tally(root)[0]) and "P5" not in state(tally(root)[0]))

        # Consent, and files that are not ours.
        with open(os.path.join(lantern, "Diagnostic_State.md"), "a", encoding="utf-8") as fh:
            fh.write("<!-- author-scorebook: opted-out -->\n")
        chk("opted_out_project_not_counted_or_cited", "P1" not in state(tally(root)[0]) and
            cite(root, lantern, run) == (0, ["cite: this project has not opted in; no line"]) and
            hear(lantern, run, [("F-P5-01", no, {})]) == 1)
        theirs = os.path.join(root, SCOREBOOK)
        fold(root)
        for name, text in (("own_file", "My notes.\n<!-- author-scorebook: derived -->\n"),
                           ("edited_file", rm._read(theirs) + "My notes.\n"),
                           ("notes_above", "My notes.\n" + rm._read(theirs))):
            rm._write(theirs, text)
            chk("left_alone_" + name, fold(root)[0] == 1 and clear(root)[0] == 1 and rm._read(theirs) == text)
        os.remove(theirs)

        # The threshold: 4 outcomes no line, 5 the fixed line; the ledger is untouched in both.
        shelf = os.path.join(base, "shelf")
        ids = ["F-P5-%02d" % i for i in range(1, 6)] + ["F-ZZ-%02d" % i for i in range(1, 6)]
        novel, run = book(shelf, "Novel", ids)
        ledger = glob.glob(os.path.join(novel, "runs", run, "*_Findings_Ledger_*.md"))[0]
        text = rm._read(ledger)
        hear(novel, run, [(i, no if i == "F-P5-01" else yes, {}) for i in ids if i != "F-P5-05"])
        chk("four_outcomes_not_cited", not any("held up" in ln for ln in cite(shelf, novel, run)[1]))
        hear(novel, run, [("F-P5-05", yes, {})], name="Notes_Feedback_Triage_2.md", first=20)
        line = "For your past work, findings of this kind held up 4 of 5 times when readers weighed in."
        chk("five_outcomes_cited_in_fixed_wording_never_for_other",
            cite(shelf, novel, run)[1] == ["F-P5-%02d: %s" % (i, line) for i in range(1, 6)])
        chk("ledger_unchanged_and_cite_writes_nothing", rm._read(ledger) == text and not os.path.exists(os.path.join(shelf, SCOREBOOK)))
        stranger, _run = book(os.path.join(base, "elsewhere"), "Stranger", ids)
        chk("cite_refuses_a_project_outside_the_author_root", cite(shelf, stranger, run)[0] == 2)

        # Drafts are joined only by the writer, never two findings of one draft, and the order of recording is no matter.
        runs = ("2027-07-01_opus55_core-de-2", "2027-07-01_opus55_core-de-10")
        for order in (runs, runs[::-1]):
            twice, _run = book(base, "Twice" + order[0][-2:], ["F-P5-01", "F-P5-02"], runs)
            hear(twice, order[0], [("F-P5-01", yes, {}), ("F-P5-02", yes, {})])
            hear(twice, order[1], [("F-P5-01", no, {}), ("F-P5-02", no, {})], same={"F-P5-01": "F-P5-01", "F-P5-02": "F-P5-01"}, first=5)
            got = [result(e) for e in load(twice)[0]["entries"].values()]
            chk("joined_by_the_writer_%s_first" % order[0].rsplit("-", 1)[1], sorted(got) == ["confirmed", "contradicted", "mixed"])

        # A corrected answer keeps the writer's join; a note that leaves an entry reopens and shows it.
        kept, _run = book(base, "Kept", ["F-P5-01", "F-P5-02"], runs)
        hear(kept, runs[0], [("F-P5-01", yes, {})])
        hear(kept, runs[1], [("F-P5-01", yes, {})], same={"F-P5-01": "F-P5-01"}, first=2)
        hear(kept, runs[1], [("F-P5-01", no, {})], first=2)
        chk("a_correction_keeps_the_join", [result(e) for e in load(kept)[0]["entries"].values()] == ["mixed"])
        hear(kept, runs[0], [("F-P5-01", no, {})], first=3, ruling="n")
        asked = []
        rm._write(os.path.join(kept, "Moved.md"), rm._read(os.path.join(kept, "Notes_Feedback_Triage_1.md"))
                  .replace("FB-03", "FB-02").replace("Reader 3", "Reader 2").replace("F-P5-01", "F-P5-02"))
        record_outcomes(kept, runs[1], os.path.join(kept, "Moved.md"),
                        ask=lambda t: "yes" if t.startswith("Type yes") else "y" if "was in the letter" in t else "", out=asked.append)
        chk("the_entry_a_note_leaves_is_reopened_and_shown", any(ln.startswith("OC-01") and "disagree" in ln for ln in asked)
            and sorted(result(e) for e in load(kept)[0]["entries"].values()) == ["contradicted", "mixed"])
        two = [dict(id="FB-01", source=a, claim=b) for a, b in (("A", "B\nC"), ("A\nB", "C"))]
        chk("notes_that_differ_have_different_keys", note_key(two[0]) != note_key(two[1]))

        # A forget or an opt-out that finishes while record() is asking is not undone by it.
        triage = os.path.join(kept, "Late.md")
        rm._write(triage, rm._read(os.path.join(kept, "Moved.md")).replace("FB-02", "FB-09"))

        def late(change):
            def ask(text):
                if text.startswith("Type yes"):
                    change()
                    return "yes"
                return "y" if "was in the letter" in text else ""
            return record_outcomes(kept, runs[1], triage, ask=ask, out=lambda *_a: None)
        chk("record_refuses_after_a_forget", late(lambda: forget(kept, "--all")) == 1 and load(kept)[0]["entries"] == {})
        chk("record_refuses_after_an_opt_out", late(lambda: rm._write(os.path.join(kept, "Diagnostic_State.md"),
            consent + "<!-- author-scorebook: opted-out -->\n")) == 1 and load(kept)[0]["entries"] == {})

        # A decline the letter has suspended (its paragraph changed) is not counted as a decline.
        edited = os.path.join(base, "Edited")
        rm.build_ferry(edited)
        with open(os.path.join(edited, "Diagnostic_State.md"), "a", encoding="utf-8") as fh:
            fh.write(consent)
        folded = rm.fold(rm.Memory(edited).events)
        rows3 = {r["memory_id"]: r for r in rm.compute_matches(folded, r3, rm.load_run(edited, r3))}
        fid3 = rows3["RM-01"]["matched_id"]
        probe = {"entries": {"OC-01": {"notes": [{"run": r3, "finding": fid3}]}}}
        standing = declined(edited, probe)[0]
        snap = glob.glob(os.path.join(edited, "runs", r3, "*_Manuscript_Snapshot_*.md"))[0]
        rm._write(snap, rm._read(snap).replace(folded["RM-01"]["finding"]["evidence_quote"],
                                             folded["RM-01"]["finding"]["evidence_quote"] + " Later."))
        chk("a_suspended_decline_is_not_counted", standing == {(r3, fid3)} and declined(edited, probe) == (set(), []))

        # What revision memory can't use is said, and outcomes still count without it.
        shared = os.path.join(base, "shared")
        torn = os.path.join(shared, "Torn")
        rm.build_ferry(torn)
        rm._write(os.path.join(torn, "Diagnostic_State.md"), consent)
        hear(torn, r1, [("F-P5-01", yes, {})])
        whole = tally(shared)
        with open(rm.memory_path(torn), "a", encoding="utf-8") as fh:
            fh.write("{not json")
        part = tally(shared)
        shutil.copy(rm.memory_path(torn), os.path.join(torn, "Old_Revision_Memory.jsonl"))
        none = tally(shared)
        chk("unusable_revision_memory_is_named", state(whole[0])["P5"] == (1, 0, 0, 1, 0) and whole[1] == []
            and state(part[0])["P5"] == (1, 0, 0, 1, 0) and any("isn't used" in n for n in part[1])
            and state(none[0])["P5"] == (1, 0, 0, 0, 0) and any("declines are not shown" in n for n in none[1]))

        # Two ledgers in one run folder: its numbers can mean two findings, so nothing is recorded or counted there.
        ledger = glob.glob(os.path.join(torn, "runs", r1, "*_Findings_Ledger_*.md"))[0]
        shutil.copy(ledger, ledger.replace("_Findings_Ledger_", "_Findings_Ledger_second_"))
        chk("two_ledgers_are_not_counted", tally(shared)[0] is None and any("more than one Findings Ledger" in n for n in tally(shared)[1]))
        code, lines = cite(shared, torn, r1)
        chk("two_ledgers_are_not_cited", code == 1 and "more than one Findings Ledger" in lines[0])
        os.remove(os.path.join(torn, OUTCOMES))
        chk("two_ledgers_are_not_recorded", hear(torn, r1, [("F-P5-01", yes, {})]) == 1 and not os.path.exists(os.path.join(torn, OUTCOMES)))

        # A write that fails changes nothing and leaves no copy of the notes behind.
        files, replace = sorted(os.listdir(novel)), os.replace

        def refuse(*_a):
            raise PermissionError("in use")
        os.replace = refuse
        try:
            code = main(["", "forget", novel, "--all"])
        finally:
            os.replace = replace
        chk("a_failed_write_leaves_nothing_behind", code == 1 and sorted(os.listdir(novel)) == files and load(novel)[0]["entries"])

        def interrupt(*_a):
            raise KeyboardInterrupt
        os.replace = interrupt
        try:
            forget(novel, "--all")
        except KeyboardInterrupt:
            pass
        finally:
            os.replace = replace
        chk("ctrl_c_leaves_nothing_behind", sorted(os.listdir(novel)) == files and load(novel)[0]["entries"])

        # Two commands at once: the second waits for the first, so neither undoes the other.
        write = _replace

        def at_once(first, second):
            """Run `second` at the moment `first` is about to write."""
            global _replace
            other = threading.Thread(target=second)

            def meanwhile(path, text):
                global _replace
                _replace = write
                other.start()
                other.join(0.5)
                write(path, text)
            _replace = meanwhile
            try:
                first()
            finally:
                _replace = write
            other.join()
        busy, _run = book(base, "Busy", ids)
        hear(busy, run, [(i, yes, {}) for i in ids[:3]])
        at_once(lambda: forget(busy, "OC-01"), lambda: forget(busy, "OC-02"))
        chk("two_forgets_at_once_both_hold", list(load(busy)[0]["entries"]) == ["OC-03"])
        at_once(lambda: hear(busy, run, [(ids[3], yes, {})], first=9), lambda: forget(busy, "OC-03"))
        chk("a_forget_during_a_record_holds", list(load(busy)[0]["entries"]) == ["OC-04"])

        twin = os.path.join(base, "Twin.json")
        try:
            os.link(os.path.join(busy, OUTCOMES), twin)
        except OSError:
            twin = None  # this disk has no hard links
        if twin:
            whole = rm._read(twin)
            chk("a_hard_linked_record_is_not_replaced", main(["", "forget", busy, "--all"]) == 1
                and rm._read(twin) == rm._read(os.path.join(busy, OUTCOMES)) == whole)
        if os.name != "nt":  # links need a right there that a test can't count on
            linked, _run = book(base, "Linked", ids)
            os.symlink(os.path.join(novel, OUTCOMES), os.path.join(linked, OUTCOMES))
            chk("a_linked_record_is_not_replaced", main(["", "forget", linked, "--all"]) == 1
                and os.path.islink(os.path.join(linked, OUTCOMES)) and load(novel)[0]["entries"])

        # No person at a terminal, no outcome.
        before, stdin = rm._read(os.path.join(novel, OUTCOMES)), sys.stdin
        sys.stdin = io.StringIO("y\nyes\n")
        try:
            refused = record_outcomes(novel, run, os.path.join(novel, "Notes_Feedback_Triage_1.md"), out=lambda *_a: None)
        finally:
            sys.stdin = stdin
        chk("unattended_record_refused", refused == 1 and rm._read(os.path.join(novel, OUTCOMES)) == before)

    print("Self-test: %s" % ("FAIL (%s)" % ", ".join(failed) if failed else "PASS"))
    return 1 if failed else 0


USAGE = ("Usage: scorebook.py record <project_root> <run> <triage.md> | view <project_root> | forget <project_root> (OC-NN|--all) "
         "| fold <author_root> | cite <author_root> <project_root> <run> | clear <author_root> | --self-test")


def main(argv):
    args = list(argv[1:])
    if "--self-test" in args:
        return run_self_test()
    if args and args[0] == "author-scorebook":
        args = args[1:]
    command, rest = (args[0], args[1:]) if args else ("", [])
    arity = {"record": 3, "view": 1, "forget": 2, "fold": 1, "cite": 3, "clear": 1}
    if arity.get(command) != len(rest) or not os.path.isdir(rest[0]):
        print(USAGE)
        return 2
    try:
        if command == "record":
            return record_outcomes(*rest)
        if command == "fold":
            code, _rows, lines = fold(rest[0])
        else:
            code, lines = {"view": view, "forget": forget, "cite": cite, "clear": clear}[command](*rest)
    except OSError as problem:
        code, lines = 1, ["%s: a file can't be read or written, and nothing was changed. %s" % (command, problem)]
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
