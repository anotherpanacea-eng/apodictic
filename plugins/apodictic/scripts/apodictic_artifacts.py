#!/usr/bin/env python3
"""Shared parsing + schema validation for APODICTIC structured artifacts.

Stdlib-only. The JSON Schema files in `plugins/apodictic/schemas/` are the single
source of truth for the structured-artifact contracts (apodictic.finding.v1,
audit_trigger.v1, readiness.v1, diagnostic-state.v1). This module is a *subset*
JSON-Schema validator — it honors `required`, `const`, `enum`, `type`, array
`minItems`, and `pattern`, plus the `items.$schema_ref` extension for arrays of
typed objects. It is deliberately NOT a full JSON-Schema engine (the plugin
runtime is stdlib-only, no `jsonschema` dependency).

`structured_findings.py` and `honesty_check.py` both build on this module, so the
block grammar and the field contracts live in exactly one place.

  apodictic_artifacts.py --self-test
"""
import glob
import json
import os
import re
import sys
from pathlib import Path

try:
    import override_marker as _ovm  # code-span stripping SSoT (meta-linter M6); sibling module
except ImportError:
    _ovm = None

# One grammar for the embedded block carrier, shared by every validator. We match the
# CARRIER (`<!-- apodictic:<type> ... -->`) first and capture the whole payload up to the
# closing `-->`, rather than only comments that already contain a complete `{...}`. A broken
# payload (e.g. a missing closing brace) is then surfaced as a JSON error by parse_blocks
# instead of disappearing before validation.
BLOCK_RE = re.compile(r"<!--\s*apodictic:([A-Za-z_]+)\s*(.*?)\s*-->", re.DOTALL)

# Exact Finding Lifecycle ID token (boundary-guarded, so F-P5-01 != F-P5-011). The same pattern as
# the finding schema's `id` and honesty_check._id_present's per-id boundary match — hosted HERE
# because the disposition-marker grammar below (and its consumers: run_gate.py,
# disposition_check.py, feedback_triage.py W3) needs it and this module must stay dependency-free
# (finding_trace imports THIS module, so it cannot be imported from here). This is the SINGLE
# compiled source: finding_trace._ID_RE and regression_diff._ID_RE are re-pointed to this object
# (each keeps a byte-equal literal only as its art-less degraded fallback), and the
# fid_re_lockstep self-test below pins all three patterns equal so the fallbacks cannot drift.
FID_RE = re.compile(r"(?<![\w-])F-[A-Za-z0-9]+-[0-9]{2,}(?![\w-])")

# Finding-disposition marker grammar — the SINGLE SSoT (docs/finding-dispositions.md §Schema 3),
# sibling of finding_trace's `<!-- resolved: F-… -->` family. Pinned forms:
#   <!-- declined: F-P5-01 in: runs/<folder> — <one-line reason> -->
#   <!-- deferred: F-P5-01 in: runs/<folder> until: <trigger> — <one-line reason> -->
# `in:` names the draft the mark was made on. Finding numbers restart with each draft, so a mark
# without it, or with another draft's name, counts for nothing on this one (§Which draft below).
# Hosted HERE (not finding_trace) so run_gate.py can use it without the hard finding_trace
# dependency its lazy-import comment exists to avoid, and imported by BOTH run_gate.py and
# disposition_check.py — neither defines a local copy. Case-insensitive; no collision with the
# resolved:/override:/finding: comment families.
_DISPOSITION_RE = re.compile(r"<!--\s*(declined|deferred):(.*?)-->", re.DOTALL | re.IGNORECASE)
# Body grammar: the id must LEAD the body (a prose comment merely mentioning an id is not a
# disposition marker); `until:` (deferred only) then an em-/en-dash separates the reason.
_DISPOSITION_BODY_RE = re.compile(
    r"^\s*(F-[A-Za-z0-9]+-[0-9]{2,})(?![\w-])\s*(.*)$", re.DOTALL)
_DISPOSITION_DASH_RE = re.compile(r"\s*[—–]\s*")
# The label runs to the trigger, the reason or the end, so nothing after the folder name is lost.
_DISPOSITION_DRAFT_RE = re.compile(r"^in:\s*(.*?)\s*((?:(?<!\S)until:|[—–]).*)?$", re.DOTALL)
_RESOLVED_RE = re.compile(r"<!--\s*resolved:(.*?)-->", re.DOTALL | re.IGNORECASE)
_IN_RE = re.compile(r"(?<![\w-])in:", re.IGNORECASE)
_ANY_MARK_RE = re.compile(r"<!--\s*(?:resolved|declined|deferred):.*?-->", re.DOTALL | re.IGNORECASE)




def parse_disposition_markers(text):
    """Parse the pinned finding-disposition markers out of `text`.

    Returns [{"kind": "declined"|"deferred", "id": str, "draft": str|None, "trigger": str|None,
    "reason": str}, ...] in document order. Parsing is LENIENT, validation strict: a marker missing its reason (or a
    deferred marker missing `until: <trigger>`) still parses — with reason ""/trigger None — and is
    then refused by the record-shape gates (disposition-check DP0; run_gate's write-time guard),
    so a malformed marker is surfaced, never silently honored. A comment whose body does not LEAD
    with a Finding Lifecycle ID is not a disposition marker and is skipped (e.g. a docs example
    deferring a work item by slug). Code spans are stripped first through the override_marker SSoT
    (meta-linter M6) so a marker quoted in a fenced/inline documentation example is never live."""
    if not text:
        return []
    region = _ovm.strip_code_spans(text) if _ovm is not None else text
    out = []
    for kind, body in _DISPOSITION_RE.findall(region):
        m = _DISPOSITION_BODY_RE.match(body)
        if not m:
            continue  # no leading F-id -> not a disposition marker
        fid, rest = m.group(1), m.group(2).strip()
        kind = kind.lower()
        draft, dm = None, _DISPOSITION_DRAFT_RE.match(rest)
        if dm:
            draft, rest = draft_name(dm.group(1)), (dm.group(2) or "").strip()
            if len(_IN_RE.findall(body)) != 1:
                draft = None
        trigger = None
        if kind == "deferred":
            um = re.match(r"^until:\s*(.*)$", rest, re.DOTALL)
            if um:
                parts = _DISPOSITION_DASH_RE.split(um.group(1), maxsplit=1)
                trigger = parts[0].strip() or None
                reason = parts[1].strip() if len(parts) > 1 else ""
            else:
                # no `until:` -> no trigger; whole tail (past any dash) is the reason
                parts = _DISPOSITION_DASH_RE.split(rest, maxsplit=1)
                reason = parts[1].strip() if len(parts) > 1 else parts[0].strip()
        else:
            parts = _DISPOSITION_DASH_RE.split(rest, maxsplit=1)
            reason = parts[1].strip() if len(parts) > 1 else parts[0].strip()
        out.append({"kind": kind, "id": fid, "draft": draft, "trigger": trigger, "reason": reason})
    return out


def parse_resolved_markers(text):
    """[{"id": str, "draft": str|None}, ...] for every `<!-- resolved: F-… in: runs/<folder> -->`.
    One marker may list several ids before its `in:`. Unless it reads as ids, then one draft, then
    nothing or a dash and a note, it is unclear and its ids carry no draft."""
    out = []
    for body in _RESOLVED_RE.findall(text or ""):
        parts = _IN_RE.split(body)
        labelled = FID_RE.findall(parts[0])
        draft = None
        if len(parts) == 2 and not re.sub(r"\band\b|[\s,;&]", "", FID_RE.sub("", parts[0])):
            draft = draft_name(_DISPOSITION_DASH_RE.split(parts[1], maxsplit=1)[0].strip())
        out += [{"id": fid, "draft": draft if fid in labelled else None} for fid in FID_RE.findall(body)]
    return out


# ---------------------------------------------------------------- which draft a mark belongs to
#
# A finding number is unique only within one draft's ledger, so "fixed", "declined" and "deferred"
# belong to a number AND a draft. The draft is the run folder that holds the ledger. A mark counts
# only for the same number on the same draft; one with no draft, or an unclear one, counts for
# nothing, and the finding stays open. Marks live in execution.finding_marks:
#   {"runs/<folder>": {"states": {F-id: state}, "dispositions": {F-id: record}}}
# execution.finding_states and execution.finding_dispositions are the older maps with no draft.
# They stay in the file as history: nothing writes them, and no decision is read from them.

def draft_name(raw):
    """The run folder that `raw` spells, or None. The one check for every label, event and path: "." or
    exactly "runs/<one name>", with "\\" read as "/" and one trailing "/" allowed. Nothing else is
    repaired, so "runs/d2/..", "runs/d2..." and "./runs/d2" are not runs/d2. A run folder kept outside
    runs/ is its plain path from the sidecar."""
    name = raw.replace("\\", "/") if isinstance(raw, str) else ""
    name = name[:-1] if name.endswith("/") else name
    parts = name.split("/")
    if name == ".":
        return name
    if name == UNCLEAR_DRAFT:
        return None
    if any(p.strip() in ("", ".", "..") for p in parts) or ("runs" in parts and (len(parts) != 2 or parts[0] != "runs")):
        return None
    return name


def draft_key(run_folder, sidecar=None):
    """The name marks use for this run folder: "runs/<folder>", or the path from the sidecar's
    folder when it is not under a runs/ folder ("." when the two are the same). A link is named after
    the folder it leads to, unless the project has a different folder of that name: then it is unclear."""
    real = os.path.realpath(run_folder)
    if os.path.basename(os.path.dirname(real)) == "runs":
        name = "runs/" + os.path.basename(real)
        own = os.path.join(os.path.dirname(os.path.realpath(sidecar)), "runs", os.path.basename(real)) if sidecar else real
        return UNCLEAR_DRAFT if os.path.exists(own) and not os.path.samefile(own, real) else name
    if not sidecar:
        return "."
    try:
        return draft_name(os.path.relpath(real, os.path.dirname(os.path.realpath(sidecar)))) or UNCLEAR_DRAFT
    except ValueError:  # another drive on Windows: no path from the sidecar leads there
        return UNCLEAR_DRAFT


def draft_ledgers(run_folder):
    """The Findings Ledgers in a run folder. With more than one, the same number can mean two
    findings, so no mark can be trusted there."""
    return sorted(glob.glob(os.path.join(glob.escape(run_folder), "*_Findings_Ledger_*.md")))


UNCLEAR_DRAFT = "(unclear)"  # draft_name and draft_marks refuse it, so no mark ever counts for it


def why_unclear(run_folder):
    """Why draft_for_marks gave UNCLEAR_DRAFT for this run folder, in words for the author."""
    if len(draft_ledgers(run_folder)) > 1:
        return "this run folder holds more than one Findings Ledger, so a finding number there is not clear"
    real = os.path.realpath(run_folder)
    if os.path.basename(os.path.dirname(real)) == "runs":
        return ("this run folder is a different one from the project's own runs/%s, which has the same name, so its "
                "marks can't be tied to a draft. Move it into the project's runs/ folder under a name of its own and "
                "run this again" % os.path.basename(real))
    return ("this run folder is outside the project, so its marks can't be tied to a draft. Move it into the "
            "project's runs/ folder and run this again")


def draft_for_marks(run_folder, sidecar=None):
    """The draft whose marks count in this run folder; UNCLEAR_DRAFT when it has several ledgers."""
    return UNCLEAR_DRAFT if len(draft_ledgers(run_folder)) > 1 else draft_key(run_folder, sidecar)


def mentions(text, draft, report=False, about_another=False):
    """(this draft's, unclear, another draft's) finding numbers in a revision plan or report: THE
    rule for reading a number out of prose. A marker speaks for the draft it names, or is unclear.
    A bare number is this draft's, except:
      * a number that a marker in the same text gives to another draft, or to none;
      * in a report (`report`) that has any such marker, or is known to close an earlier draft's
        round (`about_another`): all of its bare numbers, since its prose is about both drafts."""
    text = text or ""
    marks = parse_resolved_markers(text) + parse_disposition_markers(text)
    mine = {m["id"] for m in marks if m["draft"] == draft}
    other = {m["id"] for m in marks if m["draft"] not in (None, draft)}
    unclear = {fid for c in _ANY_MARK_RE.findall(text) for fid in FID_RE.findall(c)} - mine - other
    bare = set(FID_RE.findall(_ANY_MARK_RE.sub("", text)))
    if report and (other or about_another):
        other |= bare
    elif report and unclear:
        unclear |= bare
    else:
        mine |= bare - other - unclear
    return mine, unclear - mine, other - mine - unclear


def event_draft(event):
    """The draft a gate event's marks belong to, or None when it names none, or when the name
    disagrees with the run folder the event was recorded for."""
    draft = draft_name(event.get("draft"))
    return draft if draft == draft_name(event.get("run_folder")) else None


def before_named_marks(execution):
    """True for a project last written before marks named a draft: no finding_marks, and no event
    that names one. Its checks pass as they did; its old marks settle nothing."""
    events = execution.get("gate_events")
    return "finding_marks" not in execution and not any(
        isinstance(e, dict) and "draft" in e for e in (events if isinstance(events, list) else ()))


_MARK_RANK = {"locked": 1, "delivered": 2, "revised": 3}


def fold_marks(events):
    """{draft: {"states", "dispositions"}} from a gate log. States only move forward within a draft;
    the last disposition wins. An event that names its draft counts in full, unless the name disagrees
    with its run folder: then it counts for nothing (check_state reports it). An older event counts
    only for "locked" and "delivered", and only on its own run folder: the gate took those from that
    folder's ledger, but took "revised" and dispositions by number, from wherever a marker sat."""
    marks = {}
    for e in events if isinstance(events, list) else []:
        if not isinstance(e, dict):
            continue
        named = "draft" in e
        key = event_draft(e) if named else draft_name(e.get("run_folder"))
        if key is None:
            continue
        states = e.get("finding_deltas")
        for fid, st in states.items() if isinstance(states, dict) else ():
            if not isinstance(st, str) or st not in _MARK_RANK or not (named or st != "revised"):
                continue
            have = marks.setdefault(key, {}).setdefault("states", {})
            if _MARK_RANK[st] >= _MARK_RANK.get(have.get(fid), 0):
                have[fid] = st
        records = e.get("disposition_deltas") if named else None
        for fid, rec in records.items() if isinstance(records, dict) else ():
            marks.setdefault(key, {}).setdefault("dispositions", {})[fid] = rec
    return marks


def draft_marks(execution, draft):
    """(states, dispositions) for one draft: THE reader, for every consumer. A project whose gate
    log is older than finding_marks is read from the log."""
    if draft == UNCLEAR_DRAFT:
        return {}, {}
    execution = execution if isinstance(execution, dict) else {}
    marks = execution.get("finding_marks")
    if marks is None:
        marks = fold_marks(execution.get("gate_events"))
    mine = marks.get(draft) if isinstance(marks, dict) else None
    mine = mine if isinstance(mine, dict) else {}
    states, records = mine.get("states"), mine.get("dispositions")
    return (states if isinstance(states, dict) else {}, records if isinstance(records, dict) else {})

# Canonical severity ORDER (semantic; the SET is cross-checked against the
# finding schema's `severity` enum by load_severity_values()).
SEVERITY_RANK = {"Could-Fix": 1, "Should-Fix": 2, "Must-Fix": 3}

_TYPES = {"string": str, "array": list, "object": dict,
          "integer": int, "number": (int, float), "boolean": bool}
_SCHEMA_CACHE = {}


def schema_dir():
    """Locate plugins/apodictic/schemas/ from either the plugin or root scripts copy."""
    env = os.environ.get("APODICTIC_SCHEMA_DIR")
    here = Path(__file__).resolve().parent
    candidates = ([Path(env)] if env else []) + [
        here / "schemas",
        here / ".." / "schemas",
        here / ".." / "plugins" / "apodictic" / "schemas",
        here / ".." / ".." / "plugins" / "apodictic" / "schemas",
    ]
    for c in candidates:
        c = c.resolve()
        if c.is_dir() and any(c.glob("*.schema.json")):
            return c
    return None


def load_schema(schema_id):
    """Load a schema by $id (filename stem). Returns the dict or None. Cached."""
    if schema_id in _SCHEMA_CACHE:
        return _SCHEMA_CACHE[schema_id]
    schema = None
    d = schema_dir()
    if d:
        f = d / (schema_id + ".schema.json")
        if f.exists():
            try:
                schema = json.loads(f.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                schema = None
    _SCHEMA_CACHE[schema_id] = schema
    return schema


def known_schema_ids():
    """All schema $ids available on disk (filename stems)."""
    d = schema_dir()
    return sorted(p.name[:-len(".schema.json")] for p in d.glob("*.schema.json")) if d else []


def schema_field_names(schema_id):
    """Declared `properties` keys of a schema, as a frozenset, or None if the schema is absent.

    The single source of truth a docs-no-re-list lint reads to assert no author-facing doc
    enumerates a field name the schema does not declare (Harness Contracts v2)."""
    schema = load_schema(schema_id)
    if schema is None:
        return None
    return frozenset((schema.get("properties") or {}).keys())


def fid_key(value):
    """A finding/ledger id normalized to a hashable, sortable form (a str, or None). The SINGLE source
    of truth for the recurring non-hashable/non-string id crash class: a malformed id (a JSON list/
    object/number kept as-is by parse_*) is str()-coerced — a valid string id is unchanged — so it can
    never crash a dict KEY (uniqueness maps, ledger indexes, comment-provenance joins) or a SORT key
    (`'<' not supported between str and int`). Lives here (the lowest shared lib) so finding_trace,
    annotation_manifest, annotation_export, reanchor, … all route through ONE coercion."""
    return value if value is None or isinstance(value, str) else str(value)


def load_severity_values():
    """Severity tokens, sourced from the finding schema's enum (fallback to RANK)."""
    s = load_schema("apodictic.finding.v1")
    enum = (s or {}).get("properties", {}).get("severity", {}).get("enum")
    return list(enum) if enum else list(SEVERITY_RANK.keys())


# Chapter-reference normalizer — SHARED so viz_manifest (chapter binning) and
# annotation_manifest (the anchor ladder's chapter rung) cannot drift. Recognizes the
# four canonical evidence-ref forms — "Chapter N" / "Ch. N" / "Ch.N" / "Ch N"
# (case-insensitive) — and returns the canonical token "Ch N", else None. A trailing
# page suffix (the "p.40" in "Ch.3 p.40") is ignored, never promoted to precision.
_CHAPTER_TOKEN_RE = re.compile(r"\bch(?:apter)?\.?\s*(\d+)\b", re.IGNORECASE)


def chapter_token(ref):
    """Canonical chapter token ('Ch N') from a reference string, or None if it names no chapter."""
    if ref is None:
        return None
    m = _CHAPTER_TOKEN_RE.search(str(ref))
    return ("Ch %s" % m.group(1)) if m else None


def array_item_schemas(container_schema):
    """field -> referenced schema id, from each array property's items.$schema_ref."""
    out = {}
    for key, spec in (container_schema or {}).get("properties", {}).items():
        if isinstance(spec, dict) and spec.get("type") == "array":
            ref = (spec.get("items") or {}).get("$schema_ref")
            if ref:
                out[key] = ref
    return out


def parse_blocks(text):
    """Return [(btype, obj, json_error_or_None), ...] for each apodictic:<type> block."""
    out = []
    for btype, payload in BLOCK_RE.findall(text):
        try:
            out.append((btype, json.loads(payload.strip()), None))
        except json.JSONDecodeError as exc:
            out.append((btype, None, str(exc)))
    return out


def _type_ok(val, t):
    py = _TYPES.get(t)
    if py is None:
        return True
    if t == "integer" and isinstance(val, bool):
        return False  # bool subclasses int; reject for integer fields
    return isinstance(val, py)


def validate_obj(obj, schema, where="<obj>"):
    """Subset JSON-Schema validation of a single object. Returns a list of errors."""
    if schema is None:
        return ["%s: no schema available to validate against" % where]
    if not isinstance(obj, dict):
        return ["%s: expected a JSON object" % where]
    errs = []
    for key in schema.get("required", []):
        if key not in obj:
            errs.append("%s: missing required field '%s'" % (where, key))
    for key, spec in schema.get("properties", {}).items():
        if key not in obj or not isinstance(spec, dict):
            continue
        val = obj[key]
        if "const" in spec and val != spec["const"]:
            errs.append("%s: '%s' must be '%s' (got %r)" % (where, key, spec["const"], val))
        if "enum" in spec and val not in spec["enum"]:
            errs.append("%s: '%s'=%r not in %s" % (where, key, val, spec["enum"]))
        if "type" in spec and not _type_ok(val, spec["type"]):
            errs.append("%s: '%s' must be type %s" % (where, key, spec["type"]))
        if spec.get("type") == "array" and isinstance(val, list):
            if len(val) < spec.get("minItems", 0):
                errs.append("%s: '%s' requires >= %d item(s)" % (where, key, spec["minItems"]))
            item_type = (spec.get("items") or {}).get("type")
            if item_type:
                for j, el in enumerate(val):
                    if not _type_ok(el, item_type):
                        errs.append("%s: '%s'[%d]=%r must be type %s" % (where, key, j, el, item_type))
        if "pattern" in spec and isinstance(val, str) and not re.search(spec["pattern"], val):
            errs.append("%s: '%s'=%r does not match pattern /%s/" % (where, key, val, spec["pattern"]))
    # Closed-key enforcement (Harness Contracts v2): opt-in per schema. When a schema declares
    # `additionalProperties: false`, every key not in `properties` is an error — this is what kills
    # a misspelled field (a `severty` typo) that today validates clean. Backward-compatible: schemas
    # default to `additionalProperties` absent/true, which keeps the permissive behavior the open
    # schemas (the sidecar, gate_event) intentionally rely on.
    if schema.get("additionalProperties") is False:
        declared = set(schema.get("properties", {}).keys())
        for key in obj:
            if key not in declared:
                errs.append("%s: unknown field '%s' (schema is closed; additionalProperties:false)" % (where, key))
    return errs


def run_self_test():
    rc = {"v": 0}

    def check(name, errs, expect_clean):
        ok = (len(errs) == 0) == expect_clean
        print("  %s: %s" % (name, "OK" if ok else "FAIL (errs=%s)" % errs))
        if not ok:
            rc["v"] = 1

    finding = load_schema("apodictic.finding.v1")
    if finding is None:
        print("  schema_load: FAIL (apodictic.finding.v1 not found via schema_dir=%s)" % schema_dir())
        print("Self-test: FAIL")
        return 1
    print("  schema_load: OK (%s)" % schema_dir())
    good = {"schema": "apodictic.finding.v1", "id": "F-P5-01", "mechanism": "m", "severity": "Must-Fix",
            "confidence": "HIGH", "evidence_refs": ["c"], "fix_class": "x", "risk_if_fixed": "y"}
    check("finding_valid", validate_obj(good, finding), True)
    check("bad_severity", validate_obj(dict(good, severity="Critical"), finding), False)
    check("bad_confidence", validate_obj(dict(good, confidence="SURE"), finding), False)
    check("missing_field", validate_obj({k: v for k, v in good.items() if k != "mechanism"}, finding), False)
    check("missing_id", validate_obj({k: v for k, v in good.items() if k != "id"}, finding), False)
    check("bad_id_pattern", validate_obj(dict(good, id="P5-1"), finding), False)
    check("empty_evidence", validate_obj(dict(good, evidence_refs=[]), finding), False)
    check("non_string_evidence_item", validate_obj(dict(good, evidence_refs=[123]), finding), False)
    check("wrong_const", validate_obj(dict(good, schema="apodictic.readiness.v1"), finding), False)
    check("severity_enum_matches_rank",
          [] if set(load_severity_values()) == set(SEVERITY_RANK) else ["mismatch"], True)
    blocks = parse_blocks('<!-- apodictic:finding\n{"schema":"apodictic.finding.v1"}\n-->')
    check("parse_blocks", [] if (len(blocks) == 1 and blocks[0][0] == "finding" and blocks[0][1]) else ["bad"], True)
    # A broken carrier (no closing brace before -->) must be detected as a malformed block
    # (json error), not silently disappear before validation.
    broken = parse_blocks('<!-- apodictic:finding\n{"schema":"apodictic.finding.v1"\n-->')
    check("parse_blocks_broken_carrier",
          [] if (len(broken) == 1 and broken[0][0] == "finding" and broken[0][1] is None
                 and broken[0][2]) else ["bad"], True)
    # chapter_token — the shared chapter-ref normalizer (all four canonical forms; page suffix ignored)
    ct_ok = (chapter_token("Chapter 9") == "Ch 9" and chapter_token("Ch. 12") == "Ch 12"
             and chapter_token("Ch.3 p.40") == "Ch 3" and chapter_token("Ch 7") == "Ch 7"
             and chapter_token("Pass 1 §Orientation") is None and chapter_token("§Scene Turns") is None
             and chapter_token(None) is None)
    check("chapter_token", [] if ct_ok else ["chapter_token mismatch"], True)
    # Closed-key enforcement (Harness Contracts v2): a schema with additionalProperties:false rejects
    # an unknown key; the same schema without the flag (absent/true) still permits it — no regression
    # to the open schemas (the sidecar, gate_event).
    closed = {"type": "object", "required": ["schema"],
              "properties": {"schema": {"const": "x"}, "a": {"type": "string"}},
              "additionalProperties": False}
    open_ = {k: v for k, v in closed.items() if k != "additionalProperties"}
    check("closed_key_rejects_unknown", validate_obj({"schema": "x", "a": "y", "stray": 1}, closed), False)
    check("closed_key_allows_declared", validate_obj({"schema": "x", "a": "y"}, closed), True)
    check("open_key_permits_unknown", validate_obj({"schema": "x", "a": "y", "stray": 1}, open_), True)
    check("closed_key_true_permits_unknown",
          validate_obj({"schema": "x", "a": "y", "stray": 1}, dict(open_, additionalProperties=True)), True)
    # schema_field_names — single source the docs-no-re-list lint reads; absent schema -> None.
    fn = schema_field_names("apodictic.finding.v1")
    sfn_ok = (fn is not None and "severity" in fn and "evidence_refs" in fn
              and schema_field_names("apodictic.does_not_exist.v1") is None)
    check("schema_field_names", [] if sfn_ok else ["schema_field_names mismatch"], True)
    # parse_disposition_markers — the shared finding-disposition marker grammar (the SSoT both
    # run_gate.py and disposition_check.py import; docs/finding-dispositions.md §Schema 3).
    dm = parse_disposition_markers(
        "<!-- declined: F-P5-01 in: runs/d2 — reader intent is deliberate -->\n"
        "<!-- deferred: F-DP-02 until: beta reads back — waiting on reader signal -->")
    dm_ok = (len(dm) == 2
             and dm[0] == {"kind": "declined", "id": "F-P5-01", "draft": "runs/d2", "trigger": None,
                           "reason": "reader intent is deliberate"}
             and dm[1] == {"kind": "deferred", "id": "F-DP-02", "draft": None, "trigger": "beta reads back",
                           "reason": "waiting on reader signal"})
    check("disposition_markers_pinned_forms", [] if dm_ok else ["parse mismatch: %r" % dm], True)
    # Which draft a mark names. Every bad spelling of runs/d2 names nothing, or a folder with that exact
    # name, in every place that reads one: both marker families, and an event's two names for its folder.
    good = ("runs/d2", "runs\\d2", "runs/d2/")
    bad = ("", ".", "runs", "runs/", "runs/.", "runs/..", "runs/d2/..", "runs/d2/.", "runs/d2...", "runs/d2,", "runs/d2//",
           "runs//d2", "./runs/d2", "../runs/d2", "../../runs/d2", "/runs/d2", "/x/runs/d2", "old/runs/d2", "runs/runs/d2",
           "runs/d1/../d2", "runs/d1/runs/d2", "runs/d2/runs/d1", "runs/d2 in: runs/d1", "runs/d2, runs/d1", "runs/d1, runs/d2",
           "runs/d2 and runs/d1", "runs/d2 d1", "Runs/d2", "runs/ d2", "runs/D2", "`runs/d2`", "d2", UNCLEAR_DRAFT)

    def places(label):
        event = {"finding_deltas": {"F-P5-01": "revised"}}
        return ([m["draft"] for body in ("<!-- resolved: F-P5-01 in: %s -->", "<!-- resolved: F-P5-01 in: %s — done -->",
                                         "<!-- declined: F-P5-01 in: %s — held -->",
                                         "<!-- deferred: F-P5-01 in: %s until: June — held -->")
                 for m in parse_resolved_markers(body % label) + parse_disposition_markers(body % label)]
                + [next(iter(fold_marks([dict(event, draft=a, run_folder=b)])), None)
                   for a, b in ((label, "runs/d2"), ("runs/d2", label))])
    wrong = [label for label in good if places(label) != ["runs/d2"] * 6]
    wrong += [label for label in bad if len(places(label)) != 6 or "runs/d2" in places(label)]
    check("only_an_exact_label_names_a_draft", ["wrong: %r" % w for w in wrong], True)
    paths = [label for label in bad if label.strip("`") != "runs/d2" and draft_name(label) is not None]
    check("a_bad_path_names_nothing", [] if paths == [
        ".", "runs/d2...", "runs/d2,", "runs/d2 d1", "Runs/d2", "runs/ d2", "runs/D2", "d2"] else [repr(paths)], True)
    # Nor does a marker with a second label anywhere, or with anything but numbers before the label.
    unclear = [m["draft"] for body in (
        "declined: F-P5-01 in: runs/d2 — held in: runs/d1", "declined: F-P5-01 in: runs/d2 — held in: .",
        "deferred: F-P5-01 in: runs/d2 until: June, In: summer — later", "resolved: F-P5-01 in: runs/d2 — also in: .",
        "resolved: F-P5-01 not in: runs/d2", "resolved: F-P5-01", "declined: F-P5-01 — held")
        for m in parse_resolved_markers("<!-- %s -->" % body) + parse_disposition_markers("<!-- %s -->" % body)]
    several = [m["draft"] for m in parse_resolved_markers("<!-- resolved: F-P5-01, F-P5-02 and F-P5-03 in: runs/d2 -->")]
    check("a_marker_names_one_draft_once", [] if unclear == [None] * 7 and several == ["runs/d2"] * 3 else
          ["%r %r" % (unclear, several)], True)
    # Whose finding a number in prose is: this draft's, unclear, or another draft's.
    closed = "F-P5-01 was rebuilt.\n<!-- resolved: F-P5-01 in: %s -->\nStill open: F-P5-02."
    told = [mentions(*args) for args in (
        ("Fix F-P5-01, F-P5-02.", "runs/d2"), ("Still open: F-P5-02.", "runs/d2", True),
        ("Still open: F-P5-02.", "runs/d2", True, True), (closed % "runs/d1", "runs/d2"),
        (closed % "runs/d1", "runs/d2", True), (closed % "", "runs/d2", True), (closed % "runs/d2", "runs/d2", True), (closed % "", "runs/d2"))]
    one, two_ = {"F-P5-01"}, {"F-P5-02"}
    check("whose_finding_a_number_is", [] if told == [
        (one | two_, set(), set()), (two_, set(), set()), (set(), set(), two_), (two_, set(), one),
        (set(), set(), one | two_), (set(), one | two_, set()), (one | two_, set(), set()), (two_, one, set())] else [repr(told)], True)
    broken = [None, [], {"finding_marks": []}, {"finding_marks": {"runs/d2": []}}, {"gate_events": "x"},
              {"finding_marks": {"runs/d2": {"states": [], "dispositions": 3}}},
              {"gate_events": [None, {"draft": "runs/d2", "finding_deltas": [], "disposition_deltas": 1},
                               {"draft": "runs/d2", "finding_deltas": {"F-P5-01": []}}]}]
    held = {"finding_marks": {UNCLEAR_DRAFT: {"states": {"F-P5-01": "revised"}, "dispositions": {"F-P5-02": {}}}}}
    check("an_unclear_draft_has_no_marks", [] if draft_marks(held, UNCLEAR_DRAFT) == ({}, {}) else ["read"], True)
    check("malformed_marks_count_for_nothing", [] if all(draft_marks(ex, "runs/d2") == ({}, {}) for ex in broken)
          else ["a malformed map was read"], True)
    # case-insensitive kind; en-dash reason separator accepted
    dm2 = parse_disposition_markers("<!-- DECLINED: F-P5-03 – held for voice -->")
    check("disposition_markers_case_insensitive",
          [] if (len(dm2) == 1 and dm2[0]["kind"] == "declined" and dm2[0]["id"] == "F-P5-03"
                 and dm2[0]["reason"] == "held for voice") else ["mismatch: %r" % dm2], True)
    # a comment that does not LEAD with an F-id is not a disposition marker (e.g. a docs example
    # deferring a work item by slug) — skipped, never honored
    check("disposition_markers_no_leading_id_skipped",
          [] if parse_disposition_markers(
              "<!-- deferred: orchestrator-pull-interface until later -->") == [] else ["not skipped"], True)
    # boundary-guarded id: F-P5-011 does not parse as F-P5-01 (the id is captured whole)
    dm3 = parse_disposition_markers("<!-- declined: F-P5-011 — x -->")
    check("disposition_markers_exact_boundary_id",
          [] if (len(dm3) == 1 and dm3[0]["id"] == "F-P5-011") else ["mismatch: %r" % dm3], True)
    # lenient parse, strict validation: a reason-less declined / trigger-less deferred still PARSES
    # (reason "" / trigger None) so DP0 / the write-time guard can refuse it by name
    dm4 = parse_disposition_markers("<!-- declined: F-P5-04 -->\n<!-- deferred: F-P5-05 — no trigger -->")
    check("disposition_markers_malformed_parse_for_refusal",
          [] if (len(dm4) == 2 and dm4[0]["reason"] == "" and dm4[1]["trigger"] is None) else
          ["mismatch: %r" % dm4], True)
    # code-span decoy: a marker quoted in a fenced documentation example is NOT live (stripping
    # goes through the override_marker SSoT — meta-linter M6)
    check("disposition_markers_codespan_decoy_rejected",
          [] if parse_disposition_markers(
              "```\n<!-- declined: F-P5-01 — decoy -->\n```\nprose") == [] else ["decoy honored"], True)
    # fid_re_lockstep — FID_RE is the single compiled id-token source; finding_trace._ID_RE and
    # regression_diff._ID_RE re-point to it, keeping byte-equal literals only as their art-less
    # degraded fallback. Pin all three patterns equal so the fallbacks cannot drift. Imported
    # locally (this module must stay dependency-free of both siblings — no top-level cycle).
    try:
        import finding_trace as _ft
        import regression_diff as _rd
        check("fid_re_lockstep",
              [] if FID_RE.pattern == _ft._ID_RE.pattern == _rd._ID_RE.pattern else
              ["pattern drift: art=%r ft=%r rd=%r"
               % (FID_RE.pattern, _ft._ID_RE.pattern, _rd._ID_RE.pattern)], True)
    except ImportError as e:  # a missing sibling would mask drift — fail loud, never skip
        check("fid_re_lockstep", ["sibling import failed: %s" % e], True)
    print("Self-test: %s" % ("PASS" if rc["v"] == 0 else "FAIL"))
    return rc["v"]


if __name__ == "__main__":
    sys.exit(run_self_test() if "--self-test" in sys.argv else 0)
