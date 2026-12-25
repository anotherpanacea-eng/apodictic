#!/usr/bin/env python3
"""lifecycle-node — derive a project's lifecycle node from its sidecar (Project Addressability, Increment 3).

`validate.py lifecycle-node <sidecar> [run_folder]` delegates here. State-driven dispatch needs one
authoritative, *tested* answer to "where is this project?" so `/start`, `/projects`, and the Increment-4
loop dispatcher don't each re-derive it in prose. This computes the node by a single precedence
(FIRST MATCH WINS) over the existing Diagnostic_State.meta.json sidecar — no new stored state:

    cold -> blocked_gate -> execution -> pre_writing -> diagnosing (run underway) -> submission -> revising
         -> diagnosed -> diagnosing

The set is TOTAL: any readable sidecar resolves to exactly one node, with `diagnosing` the catch-all
default (intake done, passes/synthesis in progress, no editorial letter yet — the case that matched no
node in the first draft). Each node's signal:

  cold          no sidecar / unreadable (no bound project)
  blocked_gate  execution.pending_gate present (resolve the gate first)
  execution     mode == "execution"
  pre_writing   next_action.key == "pre_writing" (pre-writing minimal sidecar)
  diagnosing    (run underway) next_action is a step before the letter and the run it belongs to has none:
                an older run's letter, readiness entries or revision steps don't make this run finished
  submission    readiness[] non-empty (a submission-readiness assessment was recorded)
  revising      revision_progress.steps_complete > 0
  diagnosed     a synthesis/editorial letter exists: {project_root}/SYNTHESIS.md or, in
                {project_root}/runs/*/, *_Synthesis_<runlabel>.md or *_Editorial_Letter_<runlabel>.md
                (project_root = the sidecar's dir; run_folder chooses which
                diagnosis the returning-writer check is about; the node doesn't depend on it)
  diagnosing    default — mode == "diagnostic" and nothing above matched

It also prints the returning-writer check (state-lifecycle.md §Returning-Writer Check): whether the
finished diagnosis (the newest, or the one in run_folder) is more than six months old, and which
contract and snapshot go with it. That is the one place that decides it, for every way back into a project.

`diagnosed` and `diagnosing` need a filesystem check; when no synthesis is found anywhere,
derivation falls through to `diagnosing` (the safe pre-letter default). Reads the sidecar directly
(stdlib JSON). See docs/project-addressability.md.

  lifecycle_node.py lifecycle-node <sidecar | project root> [run_folder]
  lifecycle_node.py --self-test

Exit: 0 (prints the node), 2 usage. (Pure derivation — there is no failure verdict; an unreadable
sidecar is reported as `cold`, exit 0.)
"""
import datetime
import json
import os
import re
import sys

NODES = ("cold", "blocked_gate", "execution", "pre_writing",
         "submission", "revising", "diagnosed", "diagnosing")


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None


# An artifact's type sits right before its runlabel: a date and what follows, or one word. So a title that
# reads like a type ("The_Editorial_Letter_Contract_2026-01-04_opus46.md") is not taken for one.
_LABEL = r"_(?:\d{4}-\d{2}-\d{2}[^/]*|[^_/]+)\.md$"
_LETTER_RE = re.compile(r"(?:^|_)(?:Synthesis|Editorial_Letter)" + _LABEL)
_CONTRACT_RE = re.compile(r"(?:^|_)Contract" + _LABEL)
_SNAPSHOT_RE = re.compile(r"(?:^|_)Manuscript_Snapshot" + _LABEL)
_CHECKED_RE = re.compile(r"<!--\s*returning-check:\s*(\S+)\s+(\d{4}-\d{2}-\d{2})\s*-->")
_OUTGROWN_RE = re.compile(r"<!--\s*returning-check:\s*(\S+)\s+outgrown\s+(\S+)\s*-->")
_BEFORE_THE_LETTER = ("run_passes", "run_synthesis", "run_audits")


def _files(folder, pattern):
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    return [n for n in names if pattern.search(n) and os.path.isfile(os.path.join(folder, n))]


def _run_folders(project_root):
    """Every run folder, oldest first by its name, which starts with its date."""
    runs = os.path.join(project_root, "runs") if project_root else ""
    return [os.path.join(runs, n) for n in (sorted(os.listdir(runs)) if os.path.isdir(runs) else [])
            if os.path.isdir(os.path.join(runs, n))]


def find_run(project_root, given):
    """The run folder of THIS project meant by `given` ("runs/<name>", a bare name, or a full path), or None.
    A folder in another project, or in the current folder, is never it."""
    runs = os.path.join(project_root, "runs")
    for place in (os.path.join(project_root, given or ""), os.path.join(runs, given or "")):  # a full path stays itself
        place = os.path.abspath(place)
        if given and os.path.isdir(place) and os.path.isdir(runs) and os.path.samefile(os.path.dirname(place), runs):
            return place
    return None


def _letter_exists(project_root):
    """True if a synthesis/editorial letter exists for the project."""
    return bool(project_root and os.path.isfile(os.path.join(project_root, "SYNTHESIS.md"))
                or any(_files(f, _LETTER_RE) for f in _run_folders(project_root)))


def _next_action(sidecar):
    na = sidecar.get("next_action")
    return na.get("key") if isinstance(na, dict) else na  # tolerate the bare-string form


def unfinished_run(sidecar, project_root):
    """The run folder the project is in the middle of (passes begun, no letter yet), or None."""
    if not project_root or _next_action(sidecar) not in _BEFORE_THE_LETTER:
        return None
    folders = _run_folders(project_root)
    last = sidecar.get("last_session")
    last = last if isinstance(last, dict) else {}
    name, label = last.get("run_folder"), last.get("runlabel")
    if isinstance(name, str) and name.strip():
        name = re.split(r"[\\/]", name.strip().rstrip("\\/"))[-1]  # a path saved on Windows is read elsewhere too
        mine = [f for f in folders if os.path.basename(os.path.normpath(f)) == name]
    else:  # an older sidecar names no folder: the one its runlabel picks out, or else the newest with a contract
        mine = [f for f in folders if isinstance(label, str) and label
                and os.path.basename(os.path.normpath(f)).startswith(label + "_")]
        if len(mine) != 1:
            mine = [f for f in folders if _files(f, _CONTRACT_RE)][-1:]
    return mine[0] if mine and not _files(mine[0], _LETTER_RE) else None


def _date(text):
    m = re.match(r"\d{4}-\d{2}-\d{2}", text)
    try:
        return datetime.date.fromisoformat(m.group(0)) if m else None
    except ValueError:
        return None


def returning_check(project_root, run_folder=None, today=None):
    """What to do about a finished diagnosis's age -> [lines]. Letter, date, contract and snapshot all come
    from one run folder: the one given, when it holds a letter, or else the newest that does. A run still underway
    changes nothing here: this is about the finished diagnosis. A given folder that isn't there, or holds no letter,
    gets no answer about another run in its place. A date that isn't known is asked for, never taken from a later session."""
    head = "  returning-writer check: "
    today = today or datetime.date.today()
    chosen = find_run(project_root, run_folder)
    if run_folder and not (chosen and _files(chosen, _LETTER_RE)):
        return [head + "WHICH RUN (%s %s: give the folder of the diagnosis the work rests on, or no folder for the newest)"
                % (run_folder, "holds no letter" if chosen else "was not found in this project")]
    if not _letter_exists(project_root):
        return [head + "not needed (no finished diagnosis)"]
    # the work rests on the chosen diagnosis, whatever is newer
    found = [chosen] if chosen else [f for f in _run_folders(project_root) if _files(f, _LETTER_RE)]
    dated = [f for f in found if _date(os.path.basename(os.path.normpath(f)))]
    folder = (dated or found or [None])[-1]
    name = "runs/" + os.path.basename(os.path.normpath(folder)) if folder else "SYNTHESIS.md"
    made = _date(name[len("runs/"):]) if folder else None
    if made and made > today:
        made = None
    try:
        with open(os.path.join(project_root, "Diagnostic_State.md"), encoding="utf-8") as fh:
            state = fh.read()
    except (OSError, UnicodeDecodeError):
        state = ""
    outgrown = [day for which, day in _OUTGROWN_RE.findall(state) if which == name]
    if outgrown:  # the writer said so: neither date can settle this letter again
        return [head + "DUE (%s is outgrown, %s: plan nothing from it)" % (name, outgrown[-1])]
    asked = [_date(day) for which, day in _CHECKED_RE.findall(state) if which == name]
    asked = max((d for d in asked if d and d <= today), default=None)
    if any(d and (today - d).days <= 183 for d in (made, asked)):
        return [head + "not needed (%s: %s)" % (name, "made %s" % made if not asked or made and made > asked
                                                else "checked, %s" % asked)]
    lines = [head + ("DUE (%s was made %s, more than six months ago)" % (name, made) if made else
                     "ASK WHEN (%s has no date: ask the writer when the letter was made)" % name)]
    for what, pattern in (("contract", _CONTRACT_RE), ("snapshot", _SNAPSHOT_RE)):
        files = _files(folder, pattern) if folder else []
        lines.append("    its %s: %s" % (what, "%s/%s" % (name, files[0]) if len(files) == 1 else
                                         "none that can be told apart in %s" % name if files else "none on file"))
    lines.append("    record, only when state-lifecycle.md §Returning-Writer Check says to: <!-- returning-check: %s %s -->" % (name, today))
    return lines


def derive_node(sidecar, project_root=None):
    """Return (node, reason) by first-match precedence. TOTAL: any input resolves to a known node.

    Defensive against malformed-but-readable sidecars (a non-dict top level, or fields with the
    wrong type — e.g. `next_action` as a bare string, which docs/project-addressability.md notes
    the denormalized copy can be). Anything that isn't a usable JSON object is `cold`."""
    if not isinstance(sidecar, dict):
        return "cold", "no sidecar / not a JSON object (no usable bound state)"
    execution = sidecar.get("execution")
    if isinstance(execution, dict) and execution.get("pending_gate"):
        return "blocked_gate", "execution.pending_gate=%r" % execution.get("pending_gate")
    if sidecar.get("mode") == "execution":
        return "execution", "mode == execution"
    if _next_action(sidecar) == "pre_writing":
        return "pre_writing", "next_action key == pre_writing"
    unfinished = unfinished_run(sidecar, project_root)
    if unfinished:
        return "diagnosing", "runs/%s has no letter yet" % os.path.basename(os.path.normpath(unfinished))
    readiness = sidecar.get("readiness")
    if isinstance(readiness, list) and readiness:
        return "submission", "readiness[] has %d entr(y/ies)" % len(readiness)
    rp = sidecar.get("revision_progress")
    steps = rp.get("steps_complete", 0) if isinstance(rp, dict) else 0
    if isinstance(steps, int) and steps > 0:
        return "revising", "revision_progress.steps_complete == %d" % steps
    if _letter_exists(project_root):
        return "diagnosed", "synthesis/editorial letter present"
    return "diagnosing", "no higher-precedence signal; no letter yet (default)"


def run(paths):
    if not paths:
        return 2, ["lifecycle-node: usage: lifecycle-node <sidecar | project root> [run_folder]"]
    sidecar_path = paths[0]
    if os.path.isdir(sidecar_path):
        sidecar_path = os.path.join(sidecar_path, "Diagnostic_State.meta.json")
    sidecar = _read_json(sidecar_path)
    project_root = os.path.dirname(os.path.abspath(sidecar_path))
    run_folder = paths[1] if len(paths) > 1 else None
    node, reason = derive_node(sidecar, project_root=project_root)
    # a project with no sidecar is `cold`, and can still hold a finished diagnosis to come back to
    return 0, ["lifecycle-node: %s" % node, "  reason: %s" % reason] + returning_check(project_root, run_folder)


# ---------------------------------------------------------------- self-test

def run_self_test():
    import tempfile
    import shutil
    rc = {"v": 0}

    def chk(name, cond):
        print("  %s: %s" % (name, "OK" if cond else "FAIL"))
        if not cond:
            rc["v"] = 1

    # non-UTF8 sidecar: _read_json must degrade to the unreadable path (None), never
    # a traceback (the disposition_check adjacent-exception class, swept repo-wide)
    _fd, _nu = tempfile.mkstemp(suffix=".json")
    with os.fdopen(_fd, "wb") as _fh:
        _fh.write(b"\xff\xfenot utf-8\xff")
    chk("non_utf8_read_json_returns_none", _read_json(_nu) is None)
    os.unlink(_nu)

    def node(sidecar, project_root=None):
        return derive_node(sidecar, project_root=project_root)[0]

    base = {"schema": "apodictic.diagnostic-state.v1", "mode": "diagnostic",
            "next_action": {"key": "run_passes", "description": ""},
            "revision_progress": {"steps_complete": 0}, "readiness": []}

    # cold — no sidecar
    chk("cold_no_sidecar", node(None) == "cold")

    # B1 — fresh / mid-pass Core-DE project must be diagnosing, NOT undefined
    chk("b1_fresh_project_diagnosing", node(dict(base)) == "diagnosing")

    # blocked_gate beats everything else
    sc = dict(base, mode="execution", execution={"pending_gate": "run_synthesis"})
    chk("blocked_gate_precedence", node(sc) == "blocked_gate")

    # execution
    chk("execution", node(dict(base, mode="execution", active_scene_scope="ch3"))== "execution")

    # pre_writing (minimal sidecar)
    chk("pre_writing", node({"mode": "diagnostic", "next_action": {"key": "pre_writing"}}) == "pre_writing")

    # submission — readiness[] non-empty
    sc = dict(base, readiness=[{"schema": "apodictic.readiness.v1", "dimension": "query",
                                "verdict": "weak", "rationale": "x"}])
    chk("submission_readiness", node(sc) == "submission")

    # revising — steps_complete > 0
    chk("revising", node(dict(base, revision_progress={"steps_complete": 2})) == "revising")

    # precedence: submission before revising (both true -> submission)
    sc = dict(base, readiness=[{"schema": "apodictic.readiness.v1", "dimension": "d",
                                "verdict": "v", "rationale": "r"}],
              revision_progress={"steps_complete": 3})
    chk("submission_beats_revising", node(sc) == "submission")

    # diagnosed — synthesis present at project root
    d = tempfile.mkdtemp()
    try:
        open(os.path.join(d, "SYNTHESIS.md"), "w", encoding="utf-8", newline="").close()
        chk("diagnosed_root_synthesis", node(dict(base), project_root=d) == "diagnosed")
        # via runs/*/*_Synthesis_*.md
        d2 = tempfile.mkdtemp()
        os.makedirs(os.path.join(d2, "runs", "2026-06-08_opus_core-de"))
        open(os.path.join(d2, "runs", "2026-06-08_opus_core-de", "Proj_Core_DE_Synthesis_run.md"), "w", encoding="utf-8", newline="").close()
        chk("diagnosed_runs_glob", node(dict(base), project_root=d2) == "diagnosed")
        run_dir = os.path.join(d2, "runs", "2026-06-08_opus_core-de")
        os.remove(os.path.join(run_dir, "Proj_Core_DE_Synthesis_run.md"))
        open(os.path.join(run_dir, "Proj_Synthesis_Read_Manifest_run.md"), "w", encoding="utf-8", newline="").close()
        chk("read_manifest_alone_is_not_a_letter", node(dict(base), project_root=d2) == "diagnosing")
        open(os.path.join(run_dir, "Proj_Editorial_Letter_run.md"), "w", encoding="utf-8", newline="").close()
        chk("diagnosed_editorial_letter", node(dict(base), project_root=d2) == "diagnosed")
        # a bracket in the project's folder name is part of the name, not a pattern
        bracketed = os.path.join(d2, "book[s]")
        shutil.copytree(os.path.join(d2, "runs"), os.path.join(d2, "books", "runs"))
        os.makedirs(os.path.join(bracketed, "runs"))
        chk("bracketed_folder_ignores_its_sibling", node(dict(base), project_root=bracketed) == "diagnosing")
        shutil.copytree(os.path.join(d2, "books", "runs", "2026-06-08_opus_core-de"), os.path.join(bracketed, "runs", "r"))
        chk("bracketed_folder_finds_its_letter", node(dict(base), project_root=bracketed) == "diagnosed")
        shutil.rmtree(d2, ignore_errors=True)
        # S4 — no letter anywhere -> diagnosing (safe default), even though project_root given
        d3 = tempfile.mkdtemp()
        chk("s4_no_letter_diagnosing", node(dict(base), project_root=d3) == "diagnosing")
        shutil.rmtree(d3, ignore_errors=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)

    # The returning-writer check, and an unfinished run beside an older letter
    d = tempfile.mkdtemp()
    try:
        def put(*path, text=""):
            os.makedirs(os.path.join(d, *path[:-1]), exist_ok=True)
            with open(os.path.join(d, *path), "w", encoding="utf-8", newline="") as fh:
                fh.write(text)

        def check(today="2026-12-25", run=None):
            return "\n".join(returning_check(d, run and os.path.join(d, "runs", run), datetime.date.fromisoformat(today)))
        old, new = "2026-01-04_opus46_core-de", "2026-12-20_opus56_core-de"
        put("runs", new, "The_Editorial_Letter_Contract_2026-12-20_opus56.md")
        chk("a_title_that_reads_like_a_letter_is_not_one", node(dict(base), project_root=d) == "diagnosing"
            and "no finished diagnosis" in check())
        shutil.rmtree(os.path.join(d, "runs", new))
        for kind in ("Editorial_Letter", "Contract", "Manuscript_Snapshot"):
            put("runs", old, "Ferry_%s_2026-01-04_opus46.md" % kind)
        coaching = dict(base, next_action={"key": "coaching"}, last_session={"date": "2026-12-24", "run_folder": old})
        said = check()
        chk("the_date_is_the_diagnosis's_own", "DUE (runs/%s was made 2026-01-04" % old in said)
        chk("contract_and_snapshot_come_from_the_letter's_run",
            "its contract: runs/%s/Ferry_Contract_2026-01-04_opus46.md" % old in said
            and "its snapshot: runs/%s/Ferry_Manuscript_Snapshot_2026-01-04_opus46.md" % old in said)
        chk("six_months_is_the_line", "not needed" in check("2026-07-06") and "DUE" in check("2026-07-07"))
        chk("a_project_with_no_sidecar_is_checked_too", any("DUE" in ln for ln in returning_check(
            d, today=datetime.date(2026, 12, 25))) and run([d])[1][0] == "lifecycle-node: cold")
        # a new run has begun: its passes come first, whatever older runs left behind
        put("runs", new, "Ferry_Contract_2026-12-20_opus56.md")
        older = {"readiness": [{"dimension": "query"}], "revision_progress": {"steps_complete": 2}}
        for label, last in (("named", {"run_folder": new}), ("path", {"run_folder": "runs/%s/" % new}),
                            ("windows_path", {"run_folder": "runs\\" + new}), ("by_runlabel", {"runlabel": "2026-12-20_opus56"}), ("newest", {})):
            for key in ("run_passes", "run_synthesis", "run_audits"):
                sc = dict(base, next_action={"key": key}, last_session=last, **older)
                chk("unfinished_run_is_diagnosing_%s_%s" % (label, key),
                    node(sc, project_root=d) == "diagnosing")
        # that run doesn't hide the older diagnosis's age from anything that still rests on it
        chk("an_unfinished_run_does_not_stop_the_check", "DUE (runs/%s" % old in check())
        chk("coaching_on_the_old_run_is_not_an_unfinished_one", node(coaching, project_root=d) == "diagnosed"
            and node(dict(coaching, last_session={"run_folder": new}), project_root=d) == "diagnosed")
        chk("the_run_the_sidecar_names_is_the_one_that_counts",
            node(dict(base, last_session={"run_folder": old}), project_root=d) == "diagnosed")
        # its letter arrives: the new diagnosis is the one that counts
        put("runs", new, "Ferry_Core_DE_Synthesis_2026-12-20_opus56.md")
        chk("a_finished_new_run_is_not_due", "not needed (runs/%s: made" % new in check())
        chk("an_older_diagnosis_the_writer_chose_is_checked_by_its_own_age", "DUE (runs/%s" % old in check(run=old)
            and "its contract: runs/%s/" % old in check(run=old) and "its snapshot: runs/%s/" % old in check(run=old))
        # a chosen folder is found however it is spelled, and never swapped for another run
        for given, said in ((os.path.join(d, "runs", old), "DUE (runs/" + old), ("runs/" + old, "DUE (runs/" + old),
                            (old, "DUE (runs/" + old), ("runs/gone", "WHICH RUN (runs/gone was not found"),
                            (os.path.join(d, "runs", "gone"), "was not found")):
            chk("a_chosen_folder_%s" % os.path.relpath(given, d) if os.path.isabs(given) else "a_chosen_name_%s" % given,
                said in run([d, given])[1][2])
        put("runs", "2026-12-22_opus56_core-de", "Ferry_Contract_2026-12-22_opus56.md")
        chk("a_chosen_folder_with_no_letter_says_so", "holds no letter" in run([d, "runs/2026-12-22_opus56_core-de"])[1][2])
        # working inside another project that has a run of the same name, or giving its full path
        other, was = os.path.join(d, "other"), os.getcwd()
        put("other", "runs", "2026-12-23_opus56_core-de", "Other_Editorial_Letter_2026-12-23_opus56.md")
        os.chdir(other)
        try:
            said = [run([d, given])[1][2] for given in ("runs/2026-12-23_opus56_core-de", "2026-12-23_opus56_core-de", ".",
                                                        "runs", os.path.join(other, "runs", "2026-12-23_opus56_core-de"))]
        finally:
            os.chdir(was)
        chk("a_run_of_another_project_is_never_used", all("was not found in this project" in ln for ln in said))
        shutil.rmtree(other)
        shutil.rmtree(os.path.join(d, "runs", "2026-12-22_opus56_core-de"))
        # once per return: a line about this diagnosis holds for six months, one about another doesn't
        shutil.rmtree(os.path.join(d, "runs", new))
        for about, day, due in ((old, "2026-12-01", False), (old, "2026-05-01", True), ("other", "2026-12-01", True),
                                (old, "2027-05-01", True), (old, "2026-13-45", True)):
            put("Diagnostic_State.md", text="# State\n<!-- returning-check: runs/%s %s -->\n" % (about, day))
            chk("asked_%s_%s" % (about, day), ("DUE" in check()) == due)
        # an outgrown letter stays so, however recent it or a later line about it is
        for about, due in ((old, True), ("other", False)):
            put("Diagnostic_State.md", text="<!-- returning-check: runs/%s outgrown 2026-11-30 -->\n"
                                            "<!-- returning-check: runs/%s 2026-12-01 -->\n" % (about, old))
            chk("outgrown_%s_after_a_later_line" % about, ("is outgrown" in check()) == due and ("DUE" in check()) == due)
        put("Diagnostic_State.md", text="<!-- returning-check: runs/%s outgrown 2026-01-20 -->" % old)
        chk("a_recent_letter_can_be_outgrown", "is outgrown" in check("2026-02-01"))
        os.remove(os.path.join(d, "Diagnostic_State.md"))
        chk("a_date_still_to_come_is_not_a_date", "ASK WHEN" in check("2025-12-25"))
        # no date anywhere: ask
        os.rename(os.path.join(d, "runs", old), os.path.join(d, "runs", "first"))
        chk("a_run_with_no_date_is_asked_about", "ASK WHEN (runs/first has no date" in check())
        shutil.rmtree(os.path.join(d, "runs"))
        put("SYNTHESIS.md")
        chk("a_root_synthesis_alone_is_asked_about", "ASK WHEN (SYNTHESIS.md" in check() and "its snapshot: none on file" in check())
        put("Diagnostic_State.md", text="<!-- returning-check: SYNTHESIS.md 2026-12-20 -->")
        chk("and_asked_once", "not needed (SYNTHESIS.md: checked, 2026-12-20)" in check())
        put("Diagnostic_State.md", text="<!-- returning-check: SYNTHESIS.md 2026-12-20 -->\n<!-- returning-check: SYNTHESIS.md outgrown 2026-12-20 -->")
        chk("a_root_synthesis_can_be_outgrown", "DUE (SYNTHESIS.md is outgrown" in check())
        chk("a_chosen_folder_is_checked_even_with_no_finished_diagnosis",
            "WHICH RUN" in "\n".join(returning_check(os.path.join(d, "empty"), "runs/gone")))
        chk("cli_takes_a_project_folder", run([d])[1][0] == "lifecycle-node: cold" and "SYNTHESIS.md" in run([d])[1][2])
    finally:
        shutil.rmtree(d, ignore_errors=True)

    # B1 (build review) — malformed-but-readable inputs must NOT crash and must resolve to a node
    chk("malformed_next_action_string", node({"next_action": "pre_writing"}) == "pre_writing")
    chk("malformed_toplevel_list", node([]) == "cold")
    chk("malformed_toplevel_scalar", node(42) == "cold")
    chk("malformed_empty_dict", node({}) == "diagnosing")
    chk("malformed_execution_nondict", node({"execution": "oops", "mode": "diagnostic"}) == "diagnosing")
    chk("malformed_revprog_nondict", node({"revision_progress": "oops"}) == "diagnosing")
    chk("malformed_steps_string", node({"revision_progress": {"steps_complete": "3"}}) == "diagnosing")

    # totality — a wide range of sidecars all resolve to a known node
    import itertools
    for mode, na, steps, rdy in itertools.product(
            ["diagnostic", "execution"], ["run_passes", "pre_writing", "run_synthesis", "coaching"],
            [0, 1], [[], [{"schema": "apodictic.readiness.v1", "dimension": "d", "verdict": "v", "rationale": "r"}]]):
        n = node({"mode": mode, "next_action": {"key": na},
                  "revision_progress": {"steps_complete": steps}, "readiness": rdy})
        if n not in NODES:
            chk("totality_%s_%s_%d" % (mode, na, steps), False)
    chk("totality_all_known", True)

    # CLI resolution (real sidecar file)
    df = tempfile.mkdtemp()
    try:
        p = os.path.join(df, "Diagnostic_State.meta.json")
        with open(p, "w", encoding="utf-8", newline="") as fh:
            json.dump(dict(base), fh)
        chk("cli_file_resolution", run([p])[0] == 0 and "diagnosing" in run([p])[1][0])
        chk("cli_usage", run([])[0] == 2)
        # unreadable / missing path -> cold, exit 0
        chk("cli_missing_cold", "cold" in run([os.path.join(df, "nope.json")])[1][0])
    finally:
        shutil.rmtree(df, ignore_errors=True)

    print("Self-test: PASS" if rc["v"] == 0 else "Self-test: FAIL")
    return rc["v"]


def main(argv):
    if "--self-test" in argv:
        return run_self_test()
    args = [a for a in argv[1:] if a != "lifecycle-node"]
    paths = [a for a in args if not a.startswith("--")]
    code, lines = run(paths)
    for ln in lines:
        print(ln)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
