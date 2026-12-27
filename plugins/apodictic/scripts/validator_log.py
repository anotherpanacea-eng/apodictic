#!/usr/bin/env python3
"""Local one-line log of validator failures in editing runs (stdlib only).

    validator_log.py summary [--log FILE]
    validator_log.py mark <line> <fixed | false alarm | ignored | clear> [--log FILE]

log_failure() appends one JSON line to `.apodictic/validator-failures.jsonl` in the
workspace that holds the project. It never raises and never changes a run's result.

Privacy rule: no text from a validator's output, a path or a manuscript is ever written.
Validator messages mix fixed wording with names, titles and excerpts, often without
quotation marks, so filtering the message is not enough. Instead the message is matched
against the string templates in the validator's own source code, and the TEMPLATE is
logged, with every filled-in value shown as [...]. An unmatched message is not logged.
A filled-in value could itself equal a string in the source (a stock heading, say), so a
source string with no slot counts only if the script marks or reports it as a message,
and only against the whole failure message.
See docs/validator-failure-log.md.
"""
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import warnings

HERE = Path(__file__).resolve().parent
WORKSPACE_DIR = ".apodictic"
LOG_NAME = "validator-failures.jsonl"
OFF_NAME = "validator-log-off"
OFF_VAR = "APODICTIC_VALIDATOR_LOG"
# Commands that print something and check nothing. Every other command is logged.
NOT_LOGGED = ("contract-hash", "state-lines")
ACTIONS = ("fixed", "false alarm", "ignored")
MAX_REASON = 160
WITHHELD = "reason withheld (message not recognised)"

_SLOT = "\0"
_CONVERSION = re.compile(r"%(?:\(\w+\))?[-+0#]*\d*(?:\.\d+)?[sdrfiox]|\{\w*(?:![rsa])?(?::[^{}]*)?\}")
_PREFIX = re.compile(r"^\s*(?:ERROR|Error|FAILED|FAIL|BLOCKED|WARNING|WARN)\b(?: \(--strict\))?\s*:?\s*")
_MARKED = re.compile(r"\s*(?:ERROR|Error|FAILED|FAIL|BLOCKED|WARNING|WARN): ")
_REPORTERS = ("append", "print", "write", "_line")  # calls that take a finished message
_QUOTED = re.compile(r'"[^"]*"|“[^”]*”|«[^»]*»|`[^`]*`|‘[^’]*’|(?<!\w)\'[^\']*\'(?!\w)')
_OPEN_QUOTE = re.compile(r'["“”«»`‘].*|(?<!\w)\'.*')
_RUN_NAME = re.compile(
    r"(\d{4}-\d{2}-\d{2})_.+_"
    r"(full-de|core-de|partial-de|fragment-de|audit|consolidated|coaching)(?:-\d+)?")


# ---------------------------------------------------------------- reason

def _flatten(node):
    """Source text of a string expression, with every runtime value as a slot."""
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else _SLOT
    if isinstance(node, ast.JoinedStr):
        return "".join(_flatten(part) for part in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _flatten(node.left) + _flatten(node.right)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        return _flatten(node.left)
    return _SLOT


def _string_nodes(node):
    """(string expression, is it reported?) pairs, without docstrings and self-test samples."""
    reports = (isinstance(node, ast.Call) and
               getattr(node.func, "attr", getattr(node.func, "id", "")) in _REPORTERS)
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.FunctionDef) and re.search(r"self_?test", child.name):
            continue
        if isinstance(child, ast.Constant) and isinstance(node, (ast.Expr, ast.JoinedStr, ast.BinOp)):
            continue  # a docstring, or a fragment of a longer message
        if isinstance(child, (ast.Constant, ast.JoinedStr, ast.BinOp)):
            yield child, reports
        yield from _string_nodes(child)


def _templates(script):
    """Message templates in a validator script and the sibling scripts it imports."""
    found, seen, queue = set(), set(), [script]
    while queue:
        name = queue.pop()
        path = HERE / name
        if name in seen or not path.is_file():
            continue
        seen.add(name)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # a syntax warning would reach the run's stderr
            tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                queue += [alias.name + ".py" for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                queue.append(node.module + ".py")
        for node, reported in _string_nodes(tree):
            text = _CONVERSION.sub(_SLOT, _flatten(node)).replace("%%", "%")
            for line in text.splitlines():
                marked = _MARKED.match(line)
                line = re.sub(_SLOT + "+", _SLOT, _PREFIX.sub("", line).strip())
                # Require some fixed wording, or a bare "%s" would match everything.
                words = len(re.findall(r"[A-Za-z]{2,}", line))
                if words >= 2 and (_SLOT in line or marked or (reported and words >= 5)):
                    found.add(line)
    # Most specific (most fixed text) first.
    return sorted(found, key=lambda t: (-len(t.replace(_SLOT, "")), t))


def _matches(template, line):
    """Whole-line match where each slot stands for any text. Linear, no backtracking."""
    pieces = template.split(_SLOT)
    if len(pieces) == 1:
        return template == line
    first, last = pieces[0], pieces[-1]
    if (not line.startswith(first) or not line.endswith(last)
            or len(line) < len(first) + len(last)):
        return False
    position, end = len(first), len(line) - len(last)
    for piece in pieces[1:-1]:
        position = line.find(piece, position, end)
        if position < 0:
            return False
        position += len(piece)
    return True


def _clean(text):
    """Second guard: no quoted text, one line, at most MAX_REASON characters."""
    text = _OPEN_QUOTE.sub("[...]", _QUOTED.sub("[...]", text))
    text = " ".join(text.split())
    return text if len(text) <= MAX_REASON else text[:MAX_REASON - 3].rstrip() + "..."


def _rank(line):
    """Order in which to try output lines; None for a line that reports no failure."""
    if re.match(r"\s*(?:ERROR|Error)\b", line):
        return 0
    if re.match(r"\s*(?:FAIL|FAILED|BLOCKED)\b", line):
        return 1
    if re.search(r"\b(?:ERROR|FAIL|FAILED|BLOCKED)\b", line):
        return 2
    return 3 if re.match(r"\s*WARN", line) else None


def reason_for(script, output):
    """Fixed wording from `script` that produced the main failure line in `output`."""
    lines = [line for line in output.splitlines()
             if len(line) <= 2000 and _rank(line) is not None]
    templates = _templates(script)
    for line in sorted(lines, key=_rank)[:50]:
        message = _PREFIX.sub("", line).strip()
        # Some validators print "<rule or id>: <message>"; try the parts after a colon too.
        parts = message.split(": ", 3)
        for start in range(len(parts)):
            message = ": ".join(parts[start:])
            for template in templates:
                if start and _SLOT not in template:
                    continue  # this part may be a filled-in value
                if _matches(template, message):
                    return _clean(template.replace(_SLOT, "[...]"))
    return WITHHELD


# ---------------------------------------------------------------- run and location

def _digest(text):
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()[:10]


def _is_project(folder):
    return any((folder / name).is_file()
               for name in ("Diagnostic_State.meta.json", "Diagnostic_State.md"))


# Commands that read their options with argparse, which also takes `--out=FILE`, a
# shortened `--ou FILE`, and `--` before a file name. For each option: does it name a
# file being checked ("source"), take some other value ("value"), or take none ("flag")?
# In every other command an option is a whole word, and the paths stand on their own.
_OPTIONS = {
    "argument-aif-export": {"--state-schema": "value", "--out": "value", "--strict": "flag"},
    "argument-aif-check": {"--source": "source"},
    "argument-reconstruction-draft": {
        **dict.fromkeys(("--packet", "--emit", "--record-gate", "--record-relaxation",
                         "--self-test"), "flag"),
        **dict.fromkeys(("--draft-file", "--map-file", "--expected-count", "--expected-hash",
                         "--expected-packet-sha256", "--judgment", "--reason"), "value"),
    },
}


def _checked_files(validator, args):
    """The arguments that may name a file being checked, the deciding one last."""
    if validator not in _OPTIONS:
        return [arg for arg in args if not arg.startswith("--")]
    options = _OPTIONS[validator]
    files, sources, rest = [], [], list(args)
    while rest:
        arg = rest.pop(0)
        if arg == "--":
            return files + rest + sources
        if not arg.startswith("--"):
            files.append(arg)
            continue
        name, attached, value = arg.partition("=")
        kinds = [options[name]] if name in options else [
            kind for option, kind in options.items() if option.startswith(name)]
        if len(kinds) != 1 or kinds[0] == "flag":
            continue  # a flag, or a name that the command itself refuses
        if not attached:
            value = rest.pop(0) if rest else ""
        if kinds[0] == "source":
            sources.append(value)
    return files + sources


def _find_runs(validator, args):
    """(project_root, run_folder or None) for each path being checked in a project."""
    found = []
    for arg in _checked_files(validator, args):
        try:
            path = Path(arg).resolve()
            if not arg or not path.exists():
                continue
        except (OSError, ValueError):
            continue
        chain = [path, *path.parents]
        run = next((folder for folder in chain
                    if folder.parent.name == "runs" and folder.is_dir() and (
                        _RUN_NAME.fullmatch(folder.name) or _is_project(folder.parent.parent))), None)
        project = run.parent.parent if run else next(filter(_is_project, chain), None)
        if project is not None:
            found.append((project, run))
    return found


def _run_id(folder):
    """Date and run type, plus a short hash. The folder name itself is free text."""
    if folder is None:
        return ""
    match = _RUN_NAME.fullmatch(folder.name)
    label = "_".join(match.groups()) if match else "run"
    return label + "_" + _digest(folder.name)


def _find_workspace(start):
    """Nearest folder at or above `start` holding `.apodictic/`, as for the registry."""
    for folder in (start, *start.parents):
        if (folder / WORKSPACE_DIR).is_dir():
            return folder
    return None


def _workspace_of(project):
    """The workspace that holds a project. The search starts above the project (above the
    outermost one, if nested), so the log is never kept with the manuscript."""
    outermost = [folder for folder in (project, *project.parents) if _is_project(folder)]
    return _find_workspace((outermost or [project])[-1].parent)


def _opted_out(workspace=None):
    if os.environ.get(OFF_VAR, "").strip().lower() in ("0", "off", "false", "no"):
        return True
    return workspace is not None and (workspace / WORKSPACE_DIR / OFF_NAME).exists()


# ---------------------------------------------------------------- public API

_reported = False


def _report_once(message):
    global _reported
    if _reported:
        return
    _reported = True
    try:
        print("validator-log: not logged (%s)" % message, file=sys.stderr)
    except Exception:
        pass


def log_failure(validator, args, output=""):
    """Append one line for a failed validator. Returns True if a line was written.

    validator: command name as in validate.py. args: its command-line arguments, used
    only to find the run. output: what it printed, used only to pick a source template.
    Does nothing outside a project or run folder. Never raises.
    """
    try:
        if _opted_out() or validator in NOT_LOGGED:
            return False
        runs = _find_runs(validator, [str(arg) for arg in args])
        # A check that reads two projects is logged only if neither has opted out.
        if not runs or any(_opted_out(_workspace_of(project)) for project, _ in runs):
            return False
        project, run = runs[-1]
        if project.parent == project:
            return False
        workspace = _workspace_of(project)
        if workspace is None:
            _report_once("no .apodictic workspace folder above the project")
            return False
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        from validate import ROUTES
        if validator not in ROUTES:
            _report_once("unknown validator")
            return False
        try:
            reason = reason_for(ROUTES[validator].helper or "validate.py", str(output))
        except Exception:
            reason = WITHHELD
        entry = {
            "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "validator": validator,
            "run": _run_id(run),
            "project": "p_" + _digest(project.relative_to(workspace).as_posix()),
            "result": "fail",
            "reason": reason,
            "action": "",
        }
        with open(workspace / WORKSPACE_DIR / LOG_NAME, "ab+") as log:
            # A cut-off last line must not swallow this one.
            joined = b""
            if log.seek(0, os.SEEK_END):
                log.seek(-1, os.SEEK_END)
                joined = b"" if log.read(1) == b"\n" else b"\n"
            log.write(joined + json.dumps(entry).encode("ascii") + b"\n")
        return True
    except Exception as exc:
        # The type only: an exception's message can hold a path, and so a title.
        _report_once(type(exc).__name__)
        return False


# ---------------------------------------------------------------- CLI

def _entry(line):
    try:
        value = json.loads(line)
    except (ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) and isinstance(value.get("validator"), str) else None


def _read_lines(path):
    # Split on LF only, so summary and mark number the lines the same way.
    with open(path, encoding="utf-8", newline="") as source:
        return source.read().split("\n")


def summary(path):
    """Text lines: counts per validator and action, then the lines still to mark."""
    counts, unmarked, unreadable = {}, [], 0
    for number, line in enumerate(_read_lines(path), 1):
        if not line.strip():
            continue
        entry = _entry(line)
        if entry is None:
            unreadable += 1
            continue
        action = entry.get("action")
        action = action if action in ACTIONS else "unmarked"
        counts.setdefault(entry["validator"], Counter())[action] += 1
        if action == "unmarked":
            unmarked.append(number)
    columns = (*ACTIONS, "unmarked")
    width = max([len("validator"), *map(len, counts)])
    row = "%-" + str(width) + "s  %5s" + "  %11s" * len(columns)
    out = [row % ("validator", "total", *columns)]
    total = Counter()
    for name in sorted(counts, key=lambda n: (-sum(counts[n].values()), n)):
        out.append(row % (name, sum(counts[name].values()), *(counts[name][c] for c in columns)))
        total.update(counts[name])
    out.append(row % ("all", sum(total.values()), *(total[c] for c in columns)))
    if unmarked:
        out.append("Unmarked lines: " + ", ".join(map(str, unmarked)))
    if unreadable:
        out.append("Unreadable lines skipped: %d" % unreadable)
    return out


def mark(path, number, action):
    """Set the action on one line (1 = first). Returns an error message or None."""
    path = path.resolve()  # keep a linked log linked
    lines = _read_lines(path)
    entry = _entry(lines[number - 1]) if 1 <= number <= len(lines) else None
    if entry is None:
        return "line %d is not a log entry" % number
    entry["action"] = action
    entry["result"] = "false alarm" if action == "false alarm" else "fail"
    lines[number - 1] = json.dumps(entry)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    try:
        with open(descriptor, "w", encoding="utf-8", newline="") as target:
            target.write("\n".join(lines))
        shutil.copymode(path, temporary)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise
    return None


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    path = None
    if "--log" in args:
        at = args.index("--log")
        if at + 1 >= len(args):
            print(__doc__.split("\n\n")[1])
            return 2
        path = Path(args[at + 1])
        del args[at:at + 2]
    action = " ".join(args[2:]).replace("-", " ").strip().lower()
    is_mark = (len(args) >= 3 and args[0] == "mark" and args[1].isdecimal()
               and action in (*ACTIONS, "clear"))
    if args != ["summary"] and not is_mark:
        print(__doc__.split("\n\n")[1])
        return 2
    if path is None:
        workspace = _find_workspace(Path.cwd())
        path = workspace / WORKSPACE_DIR / LOG_NAME if workspace else None
    if path is None or not path.is_file():
        print("No validator log found. Run this inside your workspace, or pass --log FILE.")
        return 0 if args == ["summary"] else 1
    try:
        if args == ["summary"]:
            print("\n".join(summary(path)))
            return 0
        error = mark(path, int(args[1]), "" if action == "clear" else action)
    except (OSError, ValueError) as exc:
        error = "cannot use the log (%s)" % type(exc).__name__
    print("validator-log: " + (error or "line %s marked" % args[1]))
    return int(error is not None)


if __name__ == "__main__":
    sys.exit(main())
