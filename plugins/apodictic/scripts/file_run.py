#!/usr/bin/env python3
"""file-run: file a finished run folder into a manuscript project's runs archive.

  file_run.py <run_folder> <project_root> [--date YYYY-MM-DD] [--model TAG] [--kind TYPE]
              [--passes TEXT] [--notes TEXT] [--dry-run]

Copies <run_folder> to <project_root>/runs/<date>_<model>_<kind>/ byte for byte, checks every
copied file's SHA-256 against its source, then appends one row to the Run Archive table of
<project_root>/README.md (output-structure.md § Project Manifest). Other README bytes are left
as they were. The source folder is never changed.

Naming follows output-structure.md § Run Folder Naming. --kind is one of the run types there,
optionally with the collision suffix (-2, -3, ...). --date and --model default to the source
folder's name when it already has the run-folder shape, else to the one runlabel
(YYYY-MM-DD_<tag>) its artifact filenames share.

Refuses, before writing anything: a destination that already exists, a README row that already
indexes the destination, a symlink or special file in the run folder, a file or subfolder of the
run folder it cannot read, an empty run folder, and a destination inside the run folder.
--dry-run prints the plan and writes nothing.

Exit: 0 filed (or dry run planned), 1 refused or failed, 2 usage.
"""
import argparse
import datetime
import hashlib
import os
import re
import shutil
import stat
import sys
import tempfile

RUN_TYPES = ("full-de", "core-de", "partial-de", "fragment-de", "audit", "consolidated", "coaching")
_TAG = r"[a-z0-9]+"
_KIND = r"(?:%s)(?:-(?:[2-9]|[1-9][0-9]+))?" % "|".join(re.escape(t) for t in RUN_TYPES)
_FOLDER_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_(%s)_(%s)$" % (_TAG, _KIND))
_RUNLABEL_RE = re.compile(r"_(\d{4}-\d{2}-\d{2})_(%s)\.[A-Za-z0-9]+$" % _TAG)
_ARCHIVE_HEADING_RE = re.compile(r"^##\s+Run\s+(?:Archive|Index)\s*$", re.IGNORECASE)
_TABLE_HEADER = "| Folder | Date | Model | Type | Passes/Audits | Notes |"
_TABLE_RULE = "|--------|------|-------|------|---------------|-------|"


class Refusal(Exception):
    pass


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _inventory(root):
    """Relative file paths under root, sorted. Refuses links, special files and anything unreadable."""
    def unreadable(error):
        raise Refusal("cannot read %s: %s; filing it would archive an incomplete run"
                      % (os.path.relpath(error.filename or root, root), error.strerror or error))

    files = []
    for current, dirs, names in os.walk(root, onerror=unreadable):
        for name in sorted(dirs + names):
            full = os.path.join(current, name)
            rel = os.path.relpath(full, root)
            try:
                mode = os.lstat(full).st_mode
            except OSError as error:
                unreadable(error)
            if stat.S_ISLNK(mode):
                raise Refusal("run folder holds a symlink, which would not copy byte for byte: %s" % rel)
            if stat.S_ISREG(mode):
                if not os.access(full, os.R_OK):
                    raise Refusal("cannot read %s; filing it would archive an incomplete run" % rel)
                files.append(rel)
            elif not stat.S_ISDIR(mode):
                raise Refusal("run folder holds a special file: %s" % rel)
        dirs.sort()
    return sorted(files)


def _defaults(source, files):
    match = _FOLDER_RE.match(os.path.basename(os.path.normpath(source)))
    if match:
        return match.group(1), match.group(2), match.group(3)
    labels = {m.groups() for m in (_RUNLABEL_RE.search(os.path.basename(f)) for f in files) if m}
    if len(labels) == 1:
        date, model = labels.pop()
        return date, model, None
    return None, None, None


def _cell(text, flag):
    if "\n" in text or "\r" in text:
        raise Refusal("%s must be one line" % flag)
    return text.replace("|", "\\|").strip()


def _newline(text):
    return "\r\n" if "\r\n" in text else "\n"


def _folder_cell(line):
    cells = line.strip().strip("|").split("|")
    return cells[0].strip().strip("`").rstrip("/") if cells else ""


def _plan_readme(text, name, row):
    """Return the README text with `row` appended to its Run Archive table."""
    nl = _newline(text)
    lines = text.splitlines(True)
    section = [nl.join(["## Run Archive", "", _TABLE_HEADER, _TABLE_RULE, row]) + nl]
    start = next((i for i, ln in enumerate(lines) if _ARCHIVE_HEADING_RE.match(ln.rstrip("\r\n"))), None)
    if start is None:
        if not text:
            return "".join(section)
        sep = nl if text.endswith(("\n", "\r")) else nl + nl
        return text + sep + "".join(section)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    table = [i for i in range(start + 1, end) if lines[i].lstrip().startswith("|")]
    if any(_folder_cell(lines[i]) == "runs/" + name for i in table):
        raise Refusal("README already indexes runs/%s/" % name)
    if table:
        # Insert after the first table's last row; nothing above or below it changes.
        cut = table[0]
        while cut + 1 < end and lines[cut + 1].lstrip().startswith("|"):
            cut += 1
        addition = row + nl
    else:
        cut = start
        addition = nl + nl.join([_TABLE_HEADER, _TABLE_RULE, row]) + nl
    head = "".join(lines[:cut + 1])
    if not head.endswith(("\n", "\r")):
        head += nl
    return head + addition + "".join(lines[cut + 1:])


def file_run(source, project, date=None, model=None, kind=None, passes="", notes="", dry_run=False):
    """File one run. Returns a list of output lines; raises Refusal."""
    if not os.path.isdir(source):
        raise Refusal("run folder is not a directory: %s" % source)
    if not os.path.isdir(project):
        raise Refusal("project folder is not a directory: %s" % project)
    files = _inventory(source)
    if not files:
        raise Refusal("run folder holds no files: %s" % source)
    d_date, d_model, d_kind = _defaults(source, files)
    date, model, kind = date or d_date, model or d_model, kind or d_kind
    missing = [flag for flag, value in (("--date", date), ("--model", model), ("--kind", kind)) if not value]
    if missing:
        raise Refusal("cannot infer %s from the run folder; pass %s" % (", ".join(missing), " ".join(missing)))
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            raise ValueError(date)
        datetime.date.fromisoformat(date)
    except ValueError:
        raise Refusal("--date is not an ISO date (YYYY-MM-DD): %s" % date)
    if not re.fullmatch(_TAG, model):
        raise Refusal("--model must be a model tag of lowercase letters and digits (output-structure.md): %s" % model)
    if not re.fullmatch(_KIND, kind):
        raise Refusal("--kind must be one of %s, optionally with a -2, -3, ... suffix: %s" % (", ".join(RUN_TYPES), kind))
    name = "%s_%s_%s" % (date, model, kind)
    runs = os.path.join(project, "runs")
    dest = os.path.join(runs, name)
    src_real = os.path.realpath(source)
    if os.path.realpath(dest) == src_real or os.path.realpath(dest).startswith(src_real + os.sep):
        raise Refusal("destination runs/%s/ is the run folder or inside it" % name)
    if os.path.lexists(runs) and not os.path.isdir(runs):
        raise Refusal("%s exists and is not a folder" % runs)
    if os.path.lexists(dest):
        raise Refusal("runs/%s/ already exists; a filed run is never overwritten "
                      "(a second run of the same date, model and type takes -2, -3, ...)" % name)
    readme = os.path.join(project, "README.md")
    try:
        with open(readme, "r", encoding="utf-8", newline="") as handle:
            old = handle.read()
    except FileNotFoundError:
        old = ""
    except OSError as error:
        raise Refusal("cannot read README.md: %s" % (error.strerror or error))
    row = "| `runs/%s/` | %s | %s | %s | %s | %s |" % (
        name, date, model, re.sub(r"-[0-9]+$", "", kind),
        _cell(passes, "--passes"), _cell(notes, "--notes"))
    new = _plan_readme(old, name, row)
    out = ["%s %d file(s) -> runs/%s/" % ("would copy" if dry_run else "copied", len(files), name),
           "%s README.md row: %s" % ("would append" if dry_run else "appended", row)]
    if dry_run:
        return out
    try:
        hashes = {rel: _sha256(os.path.join(source, rel)) for rel in files}
    except OSError as error:
        raise Refusal("cannot read %s: %s; nothing was filed" % (error.filename, error.strerror or error))
    os.makedirs(runs, exist_ok=True)
    staging = tempfile.mkdtemp(prefix="." + name + ".partial-", dir=runs)
    try:
        for rel in files:
            target = os.path.join(staging, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(source, rel), target)
        copied = _inventory(staging)
        if copied != files:
            raise Refusal("copied file set differs from the run folder")
        bad = [rel for rel in files if _sha256(os.path.join(staging, rel)) != hashes[rel]]
        if bad:
            raise Refusal("hash mismatch after copy: %s" % ", ".join(bad))
        if os.path.lexists(dest):
            raise Refusal("runs/%s/ appeared while copying; not overwritten" % name)
        os.rename(staging, dest)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    fd, tmp = tempfile.mkstemp(prefix=".README.", dir=project)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(new)
        if os.path.exists(readme):
            shutil.copymode(readme, tmp)
        os.replace(tmp, readme)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise Refusal("run copied to runs/%s/ but README.md was not updated; add its row by hand" % name)
    out.append("verified sha256 of %d file(s)" % len(files))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog="file_run.py", description=__doc__.split("\n\n")[0],
                                     allow_abbrev=False)
    parser.add_argument("run_folder")
    parser.add_argument("project_root")
    parser.add_argument("--date")
    parser.add_argument("--model")
    parser.add_argument("--kind")
    parser.add_argument("--passes", default="")
    parser.add_argument("--notes", default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        lines = file_run(args.run_folder, args.project_root, args.date, args.model, args.kind,
                         args.passes, args.notes, args.dry_run)
    except Refusal as refusal:
        print("REFUSED: %s" % refusal, file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
