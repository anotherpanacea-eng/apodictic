# Approval-Gated Reconstruction over a Provenance-Linked Claim Graph (spec)
## Nonfiction Argument Engine — Companion Module Specification

*Version: 0.3.3*

**Status:** Phase 0 repaired; Increments 1–3 built; Increment 2 approval-time screen, Increment 4 gate recording + comparator and Increment 5 `/ready` check built 2026-12-06 (lean scope, see §Increments 4–5 lean build); Increment 4 smoke calibration recorded 2026-12-06 (one blind Fable 5.2 run, one case per family; not a measured rate)
<!-- built-when: plugins/apodictic/scripts/approval_graph.py -->

*Depends on: Argument State Schema 0.2.0 or later; Dialectical Clarity v2.0*
*Revision 0.2.0 (2026-07-15) folds three independent spec-review passes — schema-compatibility, adversarial red-team, implementability. Reports: `docs/.local/review-log/2026-07-15_approval-gated-reconstruction-spec-review.md`.*
*Revision 0.2.1 (2026-07-15) fixes the deterministic boundary needed before Increment 1: explicit stage selection, separate node/edge field matrices, a parseable event grammar, durable session state, the enforceable limit of rejection-history checks, and an Increment-4 dependency for I5 comparison.*
*Revision 0.2.2 (2026-07-15) closes PR-review contradictions in retention, Inclusion/event binding, readable history, revision recovery, session/reconciliation ordering, config grammar, and Argument State 0.3 compatibility.*
*Revision 0.2.3 (2026-07-15) pins multi-event decision-bundle recovery, node-only Inclusion transitions, per-axis ledger replay, canonical provenance entries, legacy-untyped edge encoding, and the remaining session/config terminology.*
*Revision 0.3.0 (2026-07-15) adopts the **single-authority model** of ADR 0002 (`docs/adr/0002-approval-reconstruction-ledger-authority.md`): `Approval_Events.jsonl` is the sole authoritative state, one decision bundle is one ledger record, and `Approval_Graph.md` + `Adjudication_Session.json` become deterministic rebuildable projections. This supersedes the multi-artifact recovery/reconciliation machinery of Rev 0.2.1–0.2.3 — crash recovery is now truncate-and-replay that fails closed, and the three-artifact cross-consistency checks collapse because the graph matches the ledger by construction.*
*Revision 0.3.1 (2026-07-15) closes post-redesign authority gaps: every bundle stores its own verifiable hash and ledger-resident source context, torn-tail recovery is newline-delimited and fail-closed, QUARANTINE is a legal bundle shape, edge identity includes carried typing, projection drift is rebuilt rather than treated as authority tamper, and session liveness is an ephemeral process lock rather than a cache-owned fact.*
*Revision 0.3.2 (2026-07-15) pins the remaining canonical-ledger surface: nested JSON key order, novel-origin mint payloads, current-draft version identity, QUARANTINE three-way provenance agreement, deterministic RECONCILE content refresh, NEW-edge reconciliation, and distinct `reason`/`note` roles.*

*Revision 0.3.3 (2026-09-20) adopts the independently reviewed FR-03 repairs R1–R6: eligibility, edge reconciliation, shared locking and acknowledgement, duplicate identities, nonempty readiness, and historical source custody. It pins projection escaping (F2), a deterministic receipt identity envelope, and the future missing-receipt integration requirement (F1). Synthetic histories H1–H18 are executable acceptance candidates with explicitly bounded integration coverage.*

---

## Purpose

A controlled-authoring workflow: decompose a source document into an approval graph of
atomic claims, support units, warrants, qualifiers, definitions, and typed relationships;
have the author adjudicate every node and every edge; author a **fresh** document from the
approved subgraph only; verify conformance mechanically and semantically; emit a
reconstruction receipt tracing every passage back to approved material; and finish with the
existing holistic review (`/ready`).

The workflow exists for situations where a document must be rebuilt under explicit human
control of its propositional content — e.g., rewriting a piece whose drafting history is
untrusted, converting one form to another (testimony → op-ed) without importing unvetted
claims, or producing a document where every assertion must be traceable to author sign-off.

**One sentence:** approval-gated reconstruction over a provenance-linked claim graph, with
semantic exclusion, novelty quarantine, reconstruction receipts, and final holistic review.

**Scope:** one reconstruction per project. The schema is one-`Argument_State.md`-per-project
and this module's artifacts are singletons; several reconstruction targets from one source
are several projects.

---

## Top-Level Invariants

Everything else in this spec serves these five. A build that violates one of them is wrong
even if it matches every other sentence here.

- **I1 — Changed text is never silently re-approved.** A node whose text changes gets a new
  identity and starts unadjudicated. Approval never transfers across a text change.
- **I2 — Rejection is sticky and text-independent.** No reconciliation event, revision, or
  re-run may remove a REJECTED record from the exclusion set. The only exit from REJECTED
  is an explicit, logged author *un-reject*. (I1 makes stale *approvals* fail-safe; I2 is
  its mirror, making stale *rejections* fail-safe. The first draft of this spec had I1
  only; the red-team review demonstrated that reconciliation and revision each functioned
  as unguarded deletions from the exclusion set.)
- **I3 — The drafter sees only the drafting packet.** Not the source manuscript, not
  anchors, not notes, not flags, not any rejected/superseded/orphaned/pending record.
  Exclusion is defense-in-depth: leak-prevention by construction first, the semantic gate
  as backstop.
- **I4 — The gate never silently passes and never silently drops.** Every verdict is PASS
  or ACTION-REQUIRED with itemized records; there is no warn-and-proceed.
- **I5 — Gate strictness is monotone per reconstruction.** No gate iteration may run with
  a configuration weaker (lower recall, older judge, smaller fixture set) than any earlier
  iteration in the same reconstruction; any relaxation requires an explicit, logged author
  decision recorded in the receipt.

---

## Phase 0 — Deterministic Boundary (normative for Increment 1)

Increment 1 may not infer lifecycle intent or invent an ordering over semantic-gate
configurations. Its command is explicit:

```text
validate.sh argument-reconstruction <PROJECT> --stage graph|draft-ready|acceptance
```

`--stage` is required. `graph` runs Stage A, `draft-ready` runs A–B, and `acceptance`
runs A–C. Artifact presence is validated *after* stage selection; it never selects a
stage. This prevents an incomplete draft or receipt from silently downgrading itself to a
weaker check.

Increment 1 owns graph parsing, identity, state-transition, reconciliation, and Stage A/B
shape checks. It may parse the Stage C envelope, but `acceptance` must itemize every
deterministic Stage C defect it can prove and also return
`ACTION-REQUIRED (I5-COMPARATOR-UNAVAILABLE)` until Increment 4 lands both a structured
gate-config schema and a product partial order with an explicit comparator for every
field. A current config must be greater than or equal to every prior config; an
incomparable field fails closed unless the receipt contains the author-relaxation record
I5 requires. String summaries, judge-name recency, and fixture-set labels are not
mechanically comparable. The first-run comparison is vacuous, but acceptance still fails
closed before Increment 4 because no canonical semantic-gate config or results grammar
exists yet; this deliberately prevents a hand-authored receipt from creating an
end-to-end PASS during Increments 1–3.

**Single-authority model (ADR 0002).** `Approval_Events.jsonl` is the **sole authoritative
state**. `Approval_Graph.md` and `Adjudication_Session.json` are deterministic projections
rebuilt from the ledger; neither is ever a source of truth, and losing or corrupting either
loses nothing recoverable. This eliminates the multi-artifact reconciliation state space —
there is no "which of three partially-written files wins" question, because only one file
is authoritative.

**One decision bundle is one ledger record.** Each line of `Approval_Events.jsonl` is one
canonical compact-JSON **bundle**: one atomic unit of change containing an ordered list of
events (grammar below). The bundle is the logical transaction boundary: replay accepts a complete verified
LF-terminated line or none of that bundle. Physical writes can be partial; the shared lock,
recovery, and acknowledgement policy below define their treatment. No partial event prefix
of a bundle is ever replayed. Bundle shapes:

- **MINT bundle** — the initial normalization run's `MINTED` events (all new nodes and edges
  from the first normalization of a project). Reconciliation NEW-record mints do *not* form a
  MINT bundle; they fold into the RECONCILE bundle below, so a reconciliation run is always a
  single atomic record.
- **DECISION bundle** — one author decision event (`DECISION` / `UNREJECT` / `WITHDRAWAL` /
  `INCLUSION`) followed by every mechanically required `CASCADE` event, cascades in lexical
  edge-ID order.
- **REVISE bundle** — the replacement's `MINTED` event, the original's reciprocal `REVISE`
  event, then any required cascades in lexical edge-ID order. Because the whole bundle is
  one ledger record, the revise pair is atomic; the earlier "mint-then-flush-then-REVISE"
  staging and its in-flight recovery case are retired.
- **RECONCILE bundle** — one reconciliation run as one record: its `RECONCILE` events (Presence
  flips and UNCHANGED provenance appends) *and* the `MINTED` events for any NEW records, in one
  bundle. Reconciliation is therefore one atomic append with no partial-write window.
- **QUARANTINE bundle** — one S4 novelty-discovery result: system-authored `MINTED` events for
  the novel nodes and edges, nodes first and then edges, each group in lexical ID order. The
  bundle is the authoritative origin proof for novel edges (which have no projected Origin line).

A bundle's `events` must match its declared `shape` (Stage A rejects a `shape`/event-set
mismatch): `MINT` → `MINTED` only; `DECISION` → one of `DECISION`/`UNREJECT`/`WITHDRAWAL`/
`INCLUSION` then `CASCADE`s; `REVISE` → `MINTED` then `REVISE` then `CASCADE`s; `RECONCILE` →
`RECONCILE` and `MINTED` events only; `QUARANTINE` → system `MINTED` events only.
The first nonempty ledger record MUST be the sole MINT bundle with `prev_hash: GENESIS`;
MINT is forbidden anywhere else. Every later record uses the preceding stored hash, and only
RECONCILE may update source/header context.

**Recovery is truncate-and-replay, and it fails closed.** After acquiring the shared
project lock, any resume or gate run reads `Approval_Events.jsonl` line by line. Every authoritative record is LF-terminated,
parses as canonical JSON, verifies its stored `bundle_hash`, and chains correctly through
`prev_hash`. Only a final byte suffix lacking its terminating LF is a torn append and may be
truncated, whether or not the partial bytes happen to parse. A newline-terminated malformed
record, any hash/chain failure, any earlier break, or a state the tool cannot classify is an
error: never silently truncated, never a silent advance, and never `CLOSED`. The verified
prefix is then replayed (below) to
regenerate `Approval_Graph.md` and `Adjudication_Session.json`. There is no session cursor
to reconcile against the ledger, because the cursor *is* a function of the ledger.

`Adjudication_Session.json` is a **reconstructible cache**, not durable authority. It holds
`schema` (`approval-session/1`), `status` (`SUSPENDED` or `CLOSED`), and `next_record`
(record ID or `null`), all derived from the ledger: `status` is `CLOSED` when the replayed
graph is non-empty and has zero `PENDING` records and otherwise `SUSPENDED`. `OPEN` is
ephemeral runtime liveness represented only by an exclusive process-lock file; it is never
persisted in the cache and never used as approval authority. Pausing means ending the live
process, after which the derived cache is `SUSPENDED`. A **genuinely empty ledger** (no bundles) is an un-started project, not `CLOSED`;
an empty ledger where a retained receipt committed a non-zero bundle count is a detected
truncation and errors (never `CLOSED`), preserving D5's fail-closed rule. `next_record` is
the first unadjudicated record in presentation order
(pending nodes in lexical ID order, then lexical-ID edges whose endpoints have left
`PENDING`). A reconciled project with NEW pending work presents as `SUSPENDED`; with none it
stays `CLOSED`. Deleting the cache and re-deriving it from the ledger must produce the same
`status`/`next_record` exactly. Reconciliation is blocked by the live process lock, not by a
cache bit.

The live lock is an OS-held exclusive lock, not existence-of-a-path. Its optional lock-file
contents are diagnostic only; process exit releases the lock, and a stale leftover pathname
never blocks resume or reconciliation.

**Shared exclusion and acknowledgement (R3).** Every cooperating operation uses the same
OS-held exclusive lock at `.Approval_Events.lock` in the resolved project directory.
The lock pathname is stable: never unlink or replace it. Acquire it before reading the
ledger head or retained receipts, classifying/truncating a tail, replaying a mutation,
appending, or publishing graph/session projections. Lock contention returns
`PROJECT-BUSY` without reading or changing ledger/projection bytes. Thus graph validation
also takes the lock. Interactive adjudication may retain it for the session; nested engine
calls reuse that ownership. A leftover unlocked pathname is harmless. Implementations use
`flock` on POSIX or an exclusive byte-range lock at byte zero on Windows; unsupported
locking fails closed, never falls back to a pathname-presence convention.
All engine-owned paths (ledger, lock, projections, temporary files, receipt discovery, and
source archive directory/files) must resolve within the resolved project root. Reject
symlinks/junctions/reparse points in their descendants and require regular files for file
artifacts; check before reads and mutations, including restoration. Never follow an
`Approval_Sources` junction or an artifact link outside the project. The resolved project
root itself establishes the boundary. This is cooperative local filesystem operation;
hostile concurrent replacement of path components is outside the stated operator model.


Validate the entire proposed bundle against replay before append. Write all canonical bytes
and LF, handling short writes; flush and fsync the ledger before acknowledging commitment.
Then publish each projection by same-directory temporary file and atomic replacement. A
projection failure after commit reports `PROJECTION-PUBLISH-FAILED` with `committed:true`;
it never claims rollback. An append/fsync error reports `APPEND-OUTCOME-UNKNOWN` with
`committed:null`; recovery must settle the head before retry. A valid complete line can
survive a crash before acknowledgement. Every append therefore supplies an expected bundle
count and terminal hash; a mismatch returns `STALE-HEAD` before appending. Zero bundles use
`GENESIS` as the terminal identity. Validation may recover an old torn suffix before checking
this expectation; no proposed mutation is appended on mismatch.

This is process-crash recovery with an fsync acknowledgement policy. LF framing does not
assert atomic physical writes or unconditional power-loss durability across storage stacks.
Recovery verifies every complete line and all retained receipt prefix commitments *before*
truncating an eligible suffix; truncation is flushed and fsynced before publication.

A future long semantic call may release the lock after freezing ledger count/hash and draft
version/hash. It must reacquire and recheck both before publishing a result or appending
quarantine. Changed inputs invalidate the result. This recheck integrates in Increment 4.


I2 is enforced by construction, not by cross-artifact bookkeeping. The ledger is
append-only, so a `DECISION` event carrying a `PENDING/APPROVED→REJECTED` transition is
permanent: the only way to remove it is to truncate the ledger, and truncation below a
receipt's committed bundle count and terminal hash is detectable (see receipt grammar). The
projection therefore cannot silently drop a rejection — a REJECTED record is projected iff
its rejecting bundle is in the ledger, and the ledger cannot lose that bundle without a
detectable truncation. The residual limit is honest and narrower than before: an actor who
truncates the ledger *and* every receipt that committed to the truncated suffix leaves no
evidence; the module states that limit and does not advertise tamper-proof rejection history
beyond it.

**Argument State 0.3 compatibility.** When §1 provides `Register`, register confirmation,
the high-stakes gate, or a cash-out inventory, those fields are decision support and do
not mint content by themselves. Register and the high-stakes gate mode (not its source text) enter the
drafting packet as non-propositional process constraints. Cash-out rows surface during
adjudication only; they do not enter the packet. Every substantive assertion or
prescription still requires its own approved node/edge, so no §1 metadata bypasses I3.

---

## Design Origin and the Excluded Objective

The design borrows one idea from Assembly Theory: **provenance through explicit
construction** — the output is assembled from identified components, and the assembly
record *is* the audit trail. Every unit of the final document traces to components a human
approved.

The design **explicitly excludes** Assembly Theory's quantitative apparatus. Assembly
index rewards substructure reuse; optimizing prose toward reuse compresses it toward
exactly the low-variance, formulaic texture that reads as machine smoothing. Therefore:

- No component of this workflow may compute an assembly index as a target, reward, or
  ranking signal.
- The drafter contract (below) contains an explicit anti-objective clause: reuse,
  repetition, and compression are never goals.

Provenance stays; the optimization objective goes.

---

## Epistemic Contract (Firewall Alignment)

The Nonfiction Argument Engine never adjudicates truth: premise-plausibility flags are
"never a truth verdict" (Argument State Schema § 1), and companion modules "may not convert
[flags] to truth verdicts." This module is where adjudication finally happens — and it is
**author** adjudication, which is where the Firewall says it belongs.

- **APPROVED records author sign-off, not engine-asserted truth.** The graph never
  claims a proposition is true; it claims the author authorized its use.
- **REJECTED records author refusal, not engine-asserted falsity.**
- **The conformance gate enforces author decisions, not validity.** A gate PASS means
  "the draft uses only what the author authorized," never "the argument is sound."
- Engine-surfaced diagnostics (premise flags, warrant status, objection typing) are
  presented to the author *during* adjudication as decision support. They inform the
  human's decision; they never make it.

---

## Non-Goals

- **No truth adjudication** (above).
- **No assembly-index optimization** (above).
- **Not a plagiarism or similarity detector.** The semantic exclusion gate checks the
  draft against *this project's rejected set*, not against external corpora.
- **Not a replacement for `/ready`.** The gate is mechanical conformance; `/ready` remains
  the holistic evaluation. Locally approved pieces can still compose a misleading whole —
  that is `/ready`'s jurisdiction, deliberately kept separate.
- **Not an editing workflow for the source document.** The output is a fresh document.
  Revision of the source belongs to the revision coach.

---

## Pipeline Overview

```
source manuscript ─┐
                   ├─(1) normalize──▶ Approval_Events.jsonl ──(projected)──▶ Approval_Graph.md
Argument_State.md ─┘                       │
                           (2) author adjudicates every node + edge (appends bundles to the ledger)
                               (approval-time exclusion screen runs here)
                                           │
                                  drafting packet (approved
                                  subgraph only — see I3)
                                           │
                                    (3) drafter ──▶ Reconstruction_Draft.md
                                           │         + passage map
                                 (4) conformance gate
                              mechanical + semantic layers
                               │ violations / quarantine │
                               ▼                         │
                     author adjudicates ──▶ re-draft ────┘   (loop until PASS)
                                           │
                             (5) gate emits Reconstruction_Receipt.md
                                           │
                                   (6) /ready (holistic)
```

The normalizer requires **both** inputs: `Argument_State.md` supplies the structure;
the source manuscript supplies the verbatim text for atoms and anchors (the state is
deliberately structure-not-content with coarse locations — approval-grade text cannot come
from it). This mirrors the § 10.9 precedent, whose validator takes `--source` for anchor
resolution.

Loop-backs: gate violations route to a re-draft; quarantined novelty routes to author
adjudication (approve → the content is retroactively authorized and the gate re-runs;
reject → re-draft without it). Quarantine approval inverts the approve-then-draft ordering
by design — that is legitimate *because the author is the authority*, and it is guarded by
the history-surfacing rule in the Approval Protocol (the author decides with any prior
refusal of near-identical content in front of them).

---

## Artifacts

All artifacts live in the project directory alongside `Argument_State.md` and the
editorial letter.

| Artifact | Role | Lifecycle |
|---|---|---|
| `Approval_Events.jsonl` | **sole authoritative state** — the append-only bundle ledger | persists for the project; only ever appended; only a final byte suffix lacking LF is a truncatable torn append |
| `Approval_Graph.md` | deterministic human-readable **projection** of the ledger | never authoritative, never hand-edited; regenerated from the ledger on every mutation and gate run |
| `Adjudication_Session.json` | reconstructible cursor/cache (`SUSPENDED`/`CLOSED` + `next_record`) | derivable from the ledger at any time; losing it loses nothing; live `OPEN` state exists only as an ephemeral exclusive process lock |
| `Approval_Sources/<sha256>.utf8` | immutable source evidence bound by ledger hashes; never approval authority | staged before source-context appends; retained for historical anchor checks |
| drafting packet | the drafter's entire input (generated export, not hand-assembled) | regenerated from the projection per drafting run; not persisted |
| `Reconstruction_Draft.md` | the fresh document | current filename is unversioned, but its logical version is `v<N>` where N = 1 + the greatest N in archived `Reconstruction_Draft_v[N].md` files (or 1 when none exist); prior iterations are archived under that logical version |
| `Reconstruction_Receipt.md` | passage map + gate results + config | paired 1:1 with the draft; archived as `Reconstruction_Receipt_v[N].md` in lockstep |
| `Style_Brief.md` (optional) | author-authored style guidance for the drafter | approved by construction (author-authored); must carry no propositional content about the subject — any substantive proposition traceable only to it is S4 novelty |

**Authority and projection, stated for future schema readers:** the schema's archive-and-remint
versioning governs `Argument_State.md` only. Adjudication state lives in `Approval_Events.jsonl`,
which is append-only and never re-minted. `Approval_Graph.md` is a *rebuilt projection* of that
ledger — the schema's single-source-of-truth principle for adjudication state is satisfied by the
ledger being the one authority, and the readable graph is a view of it (ADR 0002). A tool never
edits the graph in place; it appends a bundle to the ledger and regenerates the graph.

### `Approval_Graph.md` (projection)

A **generated, human-readable projection** of `Approval_Events.jsonl`, not an authored
artifact. `scripts/approval_graph.py` produces it by replaying the ledger and re-emits it
byte-deterministically. Every mutation, resume, and gate run computes the expected bytes and
atomically replaces a missing or stale projection. A hand-edit therefore never becomes an
error-class authority fact; it is overwritten and may be reported as `PROJECTION-REBUILT`.
Machine-parseable under a strict grammar, **fixed field order; unknown lines are grammar
errors.** File structure: one header block, then a `## Nodes` section, then a `## Edges`
section, with **records ordered by ascending lexical record-ID within each section** and each
record's fields in the fixed order shown. This ordering is pinned so the projection is a
deterministic byte-function of the ledger — without it, two conformant tools could emit
different graph hashes for the same ledger and invalidate receipts spuriously. The
grammar below is therefore both the projection's output format and the shape Stage A checks.

Header block:

```markdown
# Approval Graph
Schema: approval-graph/1
Source manuscript: "[JSON-escaped filename]" — sha256 [64-hex]
Reconciled against: Argument_State_v3
ID length: 12
```

The source filename/hash and `Reconciled against` value are replayed from the latest
source-context bundle (initially MINT; updated by RECONCILE). They are therefore
ledger-resident authority, not values recovered from an old graph header.
An unstarted empty ledger projects the same header/sections with `Source manuscript: null —
sha256 NONE` on one line and `Reconciled against: NONE`; no records follow either section.
Those sentinel values are legal only for the unstarted state. Session JSON uses exactly the
key order `schema`, `status`, `next_record`, canonical compact serialization, and one LF.


Node record:

```markdown
### Node n-3f8a2c91b04d
Type: CLAIM
Text: "[JSON-escaped atomic proposition, referents resolved]"
Anchors: [{"quote":"[first verbatim quote]","location":"[location]"},{"quote":"[second occurrence]","location":"[location]"}]
Provenance: ["STATE:Argument_State_v3:C2:SPLIT 2/3"]
Origin: MANUSCRIPT
Approval: PENDING
Presence: CURRENT
Inclusion: —
Flags: ["NONE"]
Notes: [{"timestamp":"2026-07-15T14:03:00Z","event":"DECISION","text":"[JSON-escaped note]"}]
History:
  2026-07-15T14:03:00Z | MINTED | normalizer | approval:—→PENDING | presence:—→CURRENT | inclusion:— | bundle:<64 lowercase hex>
```

Node types: `CLAIM` (C0/Cn, post-split), `SUPPORT` (§ 3 support units), `WARRANT` (§ 4),
`QUALIFIER` (§ 4 — the extracted qualifier *proposition*, see Normalization), `DEFINITION`
(§ 2 key terms), `STAKES` (§ 2), `OBJECTION` (§ 6 records), `VIGNETTE` (§ 7).

Edge record:

```markdown
### Edge e-7b01d4e2a9c3
Type: SUPPORTS
Source: n-xxxxxxxxxxxx
Target: n-xxxxxxxxxxxx
Carried typing: [non-TARGETS: —; TARGETS: Relation/Basis (+ Condition) from § 6, or NONE (legacy-untyped)]
Approval: PENDING
Presence: CURRENT
Notes: [{"timestamp":"2026-07-15T14:03:00Z","event":"DECISION","text":"[JSON-escaped note]"}]
History:
  2026-07-15T14:03:00Z | MINTED | normalizer | approval:—→PENDING | presence:—→CURRENT | inclusion:— | bundle:<64 lowercase hex>
```

Edge types: `SUPPORTS`, `WARRANTS`, `QUALIFIES`, `DEPENDS-ON`, `DEFINES`, `TARGETS`,
`ATTACHED-TO`.

Edges are first-class approvable objects. Approving "costs fell" and "the lease ended"
does not approve "costs fell *because* the lease ended" — that causal edge is adjudicated
separately, and a drafter-asserted edge that was never approved is a gate violation.

**Node field-presence matrix** (R = required, O = optional, A = the field line must be
absent, D = the field line is present with the literal value `—`):

| Field | PENDING | APPROVED | REJECTED | SUPERSEDED |
|---|---|---|---|---|
| Type / Text / Provenance / Origin / Approval / Presence / History | R | R | R | R |
| Anchors | R for Origin: MANUSCRIPT; `NONE (novel)` for Origin: QUARANTINE or AUTHOR-REVISION | same | same | same |
| Inclusion (nodes) | D | R (`REQUIRED` or `OPTIONAL`) | D | D |
| Flags (nodes) | R (may be NONE) | R | R | R |
| Notes | O | O | O (reasons recommended) | O |

**Edge field-presence matrix** (same R/O/A/D legend):

| Field | PENDING | APPROVED | REJECTED | SUPERSEDED |
|---|---|---|---|---|
| Type / Source / Target / Approval / Presence / History | R | R | R | R |
| Carried typing | R. Non-`TARGETS`: literal `—`. `TARGETS`: typed value, or literal `NONE (legacy-untyped)` for a legacy §6 record | same | same | same |
| Notes | O | O | O (reasons recommended) | O |
| Text / Provenance / Origin / Anchors / Inclusion / Flags | A | A | A | A |

Edges reach `PENDING`, `APPROVED`, and `REJECTED` only; the `SUPERSEDED` column is unreachable
for edges (revision is nodes-only) and is retained solely for legend symmetry with the node
matrix.

`History:` contains readable, machine-generated event summaries — one indented line per
event *that touched this record*, in ledger order:

```text
  <timestamp> | <event> | <actor> | approval:<from>→<to> | presence:<from>→<to> | inclusion:<from>→<to> | bundle:<64 lowercase hex>
```

A **touched** axis (the event's `from`/`to` differ) renders `<from>→<to>`, with a `null`
endpoint written `—` (e.g. `approval:—→PENDING` at mint); an **untouched** axis (both `null`)
renders as a single `—` with no arrow (e.g. `inclusion:—`), matching the mint examples above.
Each line names the
`bundle:` it came from; because a bundle can touch several records atomically (a decision on
a node plus cascades on its edges), one bundle hash appears in the History of every record
its events touched — that is the multi-record logical transaction, not an error. The projection
emits these lines from the ledger, so they never form a second source of truth.

`Notes:` is never an independently editable annotation. It is omitted when no event for the
record carries a non-null `note`; otherwise its value is a one-line canonical JSON array in
ledger order, serialized by the byte-pinned JSON rules below. Each object has fixed key order
`timestamp`, `event`, `text`; duplicates are preserved.
Author decision rationale therefore survives rebuild without creating a second authority.

**Projection escaping (F2).** Every free-string projection field uses the canonical JSON
serializer below: source filename and node Text are JSON strings; Anchors is the canonical
array of anchor objects; Provenance and Flags are JSON string arrays. Novel anchors retain
the literal `NONE (novel)`. Notes and Carried typing retain their existing JSON rules.
Argument State identity, enums, IDs, Origin, and History use their constrained grammars,
never arbitrary line fragments. No continuations are permitted. Ordinary quotes, backslashes,
newlines, controls, and heading-like source text are legal JSON-escaped values. A strict
projection parser must preserve every value in `parse(project(replay))`; projection parsing
never imports state into authority. Output is UTF-8 without BOM, LF-only, with one terminal
LF. Omit Notes only when empty; emit all other matrix-required fields in the illustrated
order, one blank line between records and sections, and no trailing spaces.


**Ledger record (bundle) grammar.** Each line of `Approval_Events.jsonl` is one canonical
compact-JSON bundle (UTF-8, LF, keys in the order shown, no keys beyond those its event
kinds define). The fixed top-level key order is `shape`, `prev_hash`, `timestamp`, `context`,
`events`, `bundle_hash`. The `shape` key names the bundle kind (`MINT`, `DECISION`, `REVISE`,
`RECONCILE`, or `QUARANTINE`) — distinct from the *bundle hash*, which is what the graph's `bundle:` History
field points to. A `DECISION` bundle and a content-bearing `MINT` bundle:

```json
{"shape":"DECISION","prev_hash":"<64 lowercase hex>","timestamp":"2026-07-15T14:03:00Z","context":null,"events":[{"event":"DECISION","actor":"author","record_id":"n-3f8a2c91b04d","related_record_id":null,"content":null,"approval_from":"PENDING","approval_to":"APPROVED","presence_from":null,"presence_to":null,"inclusion_from":null,"inclusion_to":"REQUIRED","reason":null,"note":null}],"bundle_hash":"<64 lowercase hex>"}
{"shape":"MINT","prev_hash":"GENESIS","timestamp":"2026-07-15T14:03:00Z","context":{"source_filename":"manuscript.md","source_sha256":"<64 lowercase hex>","argument_state":"Argument_State_v3"},"events":[{"event":"MINTED","actor":"normalizer","record_id":"n-3f8a2c91b04d","related_record_id":null,"content":{"type":"CLAIM","text":"[atomic proposition, referents resolved]","anchors":[{"quote":"[verbatim source quote]","location":"[loc]"}],"origin":"MANUSCRIPT","provenance":["STATE:Argument_State_v3:C2:SPLIT 2/3"],"flags":["NONE"]},"approval_from":null,"approval_to":"PENDING","presence_from":null,"presence_to":"CURRENT","inclusion_from":null,"inclusion_to":null,"reason":null,"note":null}],"bundle_hash":"<64 lowercase hex>"}
```

**Canonical JSON bytes.** The ledger, typed `carried_typing`, and all JSON-valued projection fields use one
serializer: UTF-8 without BOM; no insignificant whitespace; object keys in the grammar-fixed
order; array order preserved; and every string normalized to Unicode NFC before serialization.
Non-ASCII scalar values are emitted as literal UTF-8, never `\u` escapes. The serializer escapes
`"` as `\"` and `\` as `\\`; uses `\b`, `\t`, `\n`, `\f`, and `\r` for those five controls;
uses lowercase `\u00xx` for every other U+0000–U+001F control; and never escapes `/`. These
rules exclude byte-distinct JSON equivalents from IDs, projection bytes, and bundle hashes.

The grammar-fixed nested key orders are also normative, not merely illustrative:

- context: MINT/RECONCILE = `source_filename`, `source_sha256`, `argument_state`;
  QUARANTINE = `draft_version`, `draft_sha256`;
- event = `event`, `actor`, `record_id`, `related_record_id`, `content`, `approval_from`,
  `approval_to`, `presence_from`, `presence_to`, `inclusion_from`, `inclusion_to`, `reason`,
  `note`;
- node-mint content = `type`, `text`, `anchors`, `origin`, `provenance`, `flags`;
  edge-mint content = `type`, `source`, `target`, `carried_typing`; RECONCILE refresh content
  = `anchors`, `flags`;
- anchor object = `quote`, `location`; typed carried-typing object = `relation`, `basis`,
  `condition`; projected Notes object = `timestamp`, `event`, `text`.

Machine tokens used outside JSON strings are constrained: timestamps are UTC
`YYYY-MM-DDTHH:MM:SSZ` with a valid calendar/time; Argument State identities are
`Argument_State_vN` with positive decimal N and no leading zeros. STATE local references
match `[A-Za-z][A-Za-z0-9._-]*`; SPLIT k/n uses positive integers with 1 <= k <= n.
Quarantine versions use the same positive N; violation IDs are `x-` followed by at least
two decimal digits. A record ID is `n-` or `e-` plus exactly 12 lowercase hex digits.
Reject JSON duplicate keys, nonfinite numbers, unpaired Unicode surrogates, or strings not
already NFC in canonical ledger bytes. Source text evidence itself remains raw bytes.

Array order is likewise canonical: anchors follow source-document order (then `location`, then
`quote` byte order to break ties); MANUSCRIPT provenance at mint follows Argument State document
order and later provenance remains ledger append order; flags are ascending lexical order, with
`NONE` legal only as the sole element when no flag exists. Bundle/event and Notes array orders
are the ledger orders already declared above.

- `shape` ∈ {`MINT`, `DECISION`, `REVISE`, `RECONCILE`, `QUARANTINE`}; `prev_hash` chains bundles across the
  whole project ledger. If the ledger is nonempty, record 1 is exactly MINT + `GENESIS`;
  no later MINT is legal. An empty ledger is the valid un-started state described above.
- `context` is exactly `{source_filename, source_sha256, argument_state}` on MINT and
  RECONCILE; exactly `{draft_version, draft_sha256}` on QUARANTINE; and `null` on DECISION
  and REVISE. Replay takes the latest MINT/RECONCILE source context as the graph-header
  source of truth. At append time, `draft_version` is the exact string `v<N>` assigned to the
  current draft by the Artifacts rule above, and `draft_sha256` hashes the raw UTF-8 bytes of
  that `Reconstruction_Draft.md`. On later replay, `v<N>` resolves to the current unversioned
  draft if it is still the current logical version, otherwise to
  `Reconstruction_Draft_v[N].md`; the resolved artifact must exist and hash to `draft_sha256`.
  QUARANTINE context is the ledger-resident provenance for every novel edge. Its exact `v<N>`
  token must equal the version embedded in each quarantined node's `content.origin` and first
  `content.provenance` entry as defined below.
- `bundle_hash` is the lowercase SHA-256 over the canonical compact JSON object containing
  the first five top-level keys (through `events`), including `prev_hash` and excluding both
  `bundle_hash` and the trailing LF. It is stored as the final key. `prev_hash` equals the
  prior record's stored `bundle_hash`, so the terminal record is independently verifiable.
- `events` is a non-empty ordered array; each element carries no `prev_hash` (the bundle
  chains, the events do not). Allowed `event` values: `MINTED`, `DECISION`, `UNREJECT`,
  `WITHDRAWAL`, `INCLUSION`, `REVISE`, `CASCADE`, `RECONCILE`. `actor` is `normalizer`,
  `author`, `system`, or `reconciliation`. Approval/Presence values are the State-Model enums
  or `null`; Inclusion values are `REQUIRED`, `OPTIONAL`, or `null`.
- **`content` carries the record's ledger-resident payload.** It is non-null on `MINTED`,
  and may also be an anchors/flags-only refresh on an UNCHANGED `RECONCILE` on a manuscript node; it is `null`
  on every other event. This is what makes the ledger the sole authority: the
  projection has no other content source. For a **node** mint, `content` is
  `{type, text, anchors, origin, provenance, flags}`; for an **edge** mint,
  `{type, source, target, carried_typing}` (edges carry no text/anchors/origin/flags — see the
  edge matrix). `text` and `type` are immutable (they fix the content-addressed ID); `anchors`
  and `flags` are decision-support that a later `RECONCILE` event MAY refresh on an existing manuscript
  node (including a node reappearing in that bundle) via a `content` object containing exactly both keys `{anchors, flags}` (never
  `type`/`text`). Both arrays replace their prior values atomically; neither key may be omitted,
  and absence of `content` retains both prior arrays. `provenance` begins at mint and grows by
  `STATE:` appends recorded in `RECONCILE.reason`.

  Mint payloads are origin-closed. A MANUSCRIPT node has a non-empty anchors array of canonical
  `{quote, location}` objects, `origin:"MANUSCRIPT"`, one or more `STATE:` provenance entries,
  and its normalized flags array. An AUTHOR-REVISION node has `anchors:[]`,
  `origin:"AUTHOR-REVISION (of <record-id>)"`,
  `provenance:["AUTHOR-REVISION:<record-id>"]`, and `flags:["NONE"]`. A QUARANTINE node has
  `anchors:[]`, `origin:"QUARANTINE (draft v<N>)"`,
  `provenance:["QUARANTINE:v<N>:<violation-id>"]`, and `flags:["NONE"]`, where
  `<violation-id>` is the S4 receipt violation ID (`x-NN`) that discovered the proposition.
  Empty novel-origin anchors project as the literal `Anchors: NONE (novel)`; no other empty
  anchors array is legal.

  Every event also carries fixed keys `reason` and `note`; both are string or `null`, but their
  roles never overlap. `reason` is machine-consumed transition/provenance data and is never
  projected into `Notes:`; `note` is optional author-facing rationale, never affects transition
  legality, and is the sole source of projected `Notes:`. Every `DECISION` has `reason:null`;
  a rejection puts any rationale in `note`. `UNREJECT`, `INCLUSION`, and the zero-axis
  `RECONCILE` require the non-empty `reason` values specified below; an author who also wants
  that explanation visible supplies the same or additional prose in `note`.

Each event's `record_id` resolves to exactly one graph record; a bundle may contain events
for several records (that is the point of atomic bundling). Event labels are bound to
transitions:

| Event | Actor | Required mutation |
|---|---|---|
| `MINTED` | see Origin table below | `null→PENDING`, `null→CURRENT`, Inclusion `null→null`; carries the non-null `content` payload (grammar above) |
| `DECISION` | author | Node `PENDING→APPROVED` carries Inclusion `null→REQUIRED/OPTIONAL`; `PENDING→REJECTED` and `APPROVED→REJECTED` carry Inclusion `REQUIRED/OPTIONAL→null` (a clear, only if the record was APPROVED) or `null→null`. **Node only** on the Inclusion axis; edges reach APPROVED/REJECTED via `DECISION` with Inclusion `null→null` |
| `UNREJECT` | author | `REJECTED→PENDING`, non-empty reason |
| `WITHDRAWAL` | author | `APPROVED→PENDING`; node Inclusion `REQUIRED/OPTIONAL→null`, edge Inclusion `null→null` |
| `INCLUSION` | author | **Node only**; Approval/Presence unchanged; `REQUIRED↔OPTIONAL`, non-empty reason |
| `REVISE` | author | **Node only** (edges are not revised — an edge is re-derived from its endpoints, never re-authored). `PENDING/APPROVED→SUPERSEDED`; node Inclusion `REQUIRED/OPTIONAL→null` (if APPROVED) else `null→null`; `related_record_id` is the replacement node |
| `CASCADE` | system | approved edge `APPROVED→PENDING`, Inclusion `null→null` |
| `RECONCILE` | reconciliation | Manuscript Presence changes, or (manuscript nodes only) all axes `null→null` for a provenance append, optionally with an anchors/flags-only `content` refresh |

For `MINTED`, actor/provenance is constrained by bundle shape: MINT uses `normalizer` and
MANUSCRIPT nodes; RECONCILE uses `reconciliation` and MANUSCRIPT nodes; REVISE uses `author`
and an AUTHOR-REVISION node; QUARANTINE uses `system` and QUARANTINE nodes. Edges carry no
Origin field, so their QUARANTINE bundle context is the authoritative draft provenance. MINT, RECONCILE,
and QUARANTINE order node mints lexically before edge mints lexically. Any other
event/actor/transition combination is a Stage A error even if the raw from/to pair appears
in the State Model.

`related_record_id` is non-null only inside a `REVISE` bundle: the replacement's `MINTED`
event points to the original node, and the same bundle's `REVISE` event points back to the
replacement. Both events live in the one bundle, so the pair is atomic; Stage A checks the
reciprocal IDs, Origin text, intra-bundle event order (MINTED before REVISE), and that every
SUPERSEDED record has exactly one reciprocal AUTHOR-REVISION successor.

A `RECONCILE` event with all axes `null→null` is legal only on a manuscript node and when its `reason` is an exact
newly appended `STATE:` Provenance entry under the canonical grammar below; the validator
compares that entry to the record's Provenance list. `reason` is otherwise string or `null`
(and non-empty for `UNREJECT`, `INCLUSION`, and the `STATE:` append). Unknown keys, missing
keys, a broken stored `bundle_hash`, a broken `prev_hash` chain, a newline-terminated
unparseable bundle line, an `event.record_id` resolving to no record, an illegal
event/actor/transition, or an unrecoverable ledger context are Stage A errors. A stale or
missing projected graph is rebuilt from the verified ledger and is not a ledger-integrity
failure.

**Per-axis replay (the projection function).** Current state is reconstructed by replaying
the authoritative bundle prefix in order and, within each bundle, its events in array order,
applying each event to its `record_id` and tracking Approval, Presence, and Inclusion *per
record, independently*. Starting values at `MINTED` are Approval `PENDING`, Presence
`CURRENT`, Inclusion `null`. **An event mutates an axis iff that axis's `from`/`to` pair
differs (`from ≠ to`); both-`null` means the event does not touch that axis and the axis
keeps its prior replayed value; a *clear* is an explicit non-null→`null` and does change the
axis.** No axis's `null` ever erases another axis's value. The replayed per-record axis heads
are what the projection writes into `Approval:` / `Presence:` / `Inclusion:`, and "ledger
head" means exactly this replay result throughout the spec. Because the graph is emitted from
this replay, it matches the ledger by construction; Stage A's job is to confirm the on-disk
graph is atomically replaced by the regeneration, not reconciled as an independent artifact.

### `Reconstruction_Receipt.md`

Emitted by the **gate runner** (pipeline step 5) per gate run. Increment 1 reads the
following identity envelope; receipt emission remains Increment 3. Every current or archived
receipt starts with exactly this heading and one canonical compact-JSON identity line:

```text
# Reconstruction Receipt
Identity: {"draft_filename":"Reconstruction_Draft.md","draft_sha256":"<64 lowercase hex>","graph_sha256":"<64 lowercase hex>","bundle_count":1,"terminal_hash":"<64 lowercase hex>","record_ids":["n-xxxxxxxxxxxx"],"rejected_ids":[]}
Verdict: ACTION-REQUIRED
```

The Identity object's key order is exactly the order above, with no extra keys. Hashes are
lowercase SHA-256; `bundle_count` is a nonnegative JSON integer (never bool), with
`terminal_hash:"GENESIS"` iff count is zero. ID arrays contain sorted unique valid record
IDs; `rejected_ids` is a subset of `record_ids`. Verdict is exactly `PASS` or
`ACTION-REQUIRED`. The rest of the receipt contains the passage map and recorded gate
outputs below, separated by blank lines. A second Identity line is an error. The envelope Verdict is the third line;
Gate Run blocks have their own Verdict fields as specified below and are not duplicates
of the envelope field.

Retained receipts are `Reconstruction_Receipt.md` and every
`Reconstruction_Receipt_v[N].md`, where N is a positive decimal integer without leading
zeros. Both verdicts commit history. Missing current receipt is a Stage C defect; missing
archived receipts cannot be inferred and are within the stated history limit. A retained
file with missing, duplicate, or malformed identity is a Stage A error, never skipped.
Archive filenames identify custody; `draft_filename` records the gate-time filename and
need not be rewritten on archival. Stage A needs only the envelope for retention; historical
draft/graph files are not required to validate that prefix commitment.

For each retained `(bundle_count=k, terminal_hash=h)`, require at least k verified bundles
and the hash at position k to equal h (zero uses GENESIS). Also require its record/rejected
ID arrays to equal replay at that prefix. An older valid prefix may differ from the current
head. Stage C additionally requires the current receipt to bind the current full ledger
head, canonical graph bytes, and raw current draft bytes. A stale current receipt is a
Stage C failure, not a reason to discard valid later ledger decisions.

Contents:

- Draft identity (filename + sha256 over raw UTF-8 bytes) and graph identity (filename +
  sha256 over raw UTF-8 bytes at gate time).
- Ledger identity (bundle count + terminal bundle hash), the sorted IDs of **all** graph
  records, and the sorted subset currently REJECTED. Because the ledger is authoritative and
  append-only, a retained prior receipt detects the only residual tamper — truncation of the
  ledger below this committed bundle count/terminal hash — and thereby any illegitimate
  exclusion-set shrinkage, without needing an old graph snapshot.
- The **passage map** (drafter-produced, gate-verified — grammar below).
- Coverage table: every `REQUIRED` node, with the passage(s) realizing it.
- Semantic gate results in the recorded-output grammar (below): the gate-run verdict,
  itemized violation and quarantine records (empty on PASS), and the gate configuration
  (judge identity/version, retrieval settings, thresholds, calibration-fixture-set
  version) **plus the config of every prior iteration in this reconstruction** (the I5
  monotonicity record).
- `Argument_State` version(s) consumed; timestamps.

**Passage map grammar.** The draft is segmented exhaustively: every paragraph belongs to
exactly one passage record.

```markdown
### Passage p-14
Span: paragraphs 7–8
Kind: MAPPED
Realizes: n-3f8a2c91b04d, n-90ce44a1f7b2, e-7b01d4e2a9c3
```

**Increment 1 passage shape.** Decode the draft as strict UTF-8 and normalize CRLF/CR to
LF. A paragraph is one maximal block of non-whitespace lines separated by one or more
blank or whitespace-only lines. Number blocks from 1 in file order; headings, lists, and
fenced code participate literally, with no Markdown-specific exemptions. An empty draft
has zero blocks and is a Stage C defect. This segmentation defines mechanical coverage,
not the semantic judge's span segmentation.
Passage IDs match `p-[1-9][0-9]*` and are unique. Each passage has exactly one Span and Kind;
Span is `paragraphs A–B` (U+2013), with positive decimal A <= B and no leading zeros.
Every block is covered exactly once; gaps, overlaps, and out-of-range spans are errors.
MAPPED requires exactly one nonempty comma-and-space-separated Realizes list of unique
eligible record IDs. DE-MINIMIS forbids Realizes. Unknown or duplicate passage fields fail.
For Increment 1, derive REQUIRED-node coverage directly from these map memberships; no
independently authoritative coverage table or second table parser is introduced.

`Kind:` is `MAPPED` (with `Realizes:` listing approved IDs) or `DE-MINIMIS` (purely
transitional/metadiscursive; no `Realizes:`). A `DE-MINIMIS` declaration is a claim the
semantic layer verifies (S4), not a free pass.

---

## State Model

Two orthogonal axes plus an origin tag. The first draft of this spec used a single
six-value enum; review showed it conflated author decisions with reconciliation status,
which is exactly what let reconciliation overwrite a rejection.

**Approval axis** — author decisions only:

| State | Meaning |
|---|---|
| `PENDING` | not yet adjudicated (initial state; also entered by un-reject, withdrawal, and system cascades) |
| `APPROVED` | author authorized use (nodes additionally carry `Inclusion: REQUIRED / OPTIONAL`) |
| `REJECTED` | author refused. In the exclusion set (see below) |
| `SUPERSEDED` | replaced via the revise action. Terminal |

**Presence axis** — reconciliation status only, never touches Approval:

| State | Meaning |
|---|---|
| `CURRENT` | derivable from the latest normalization (or non-manuscript origin) |
| `ORPHANED` | Origin: MANUSCRIPT record no longer derivable from the latest normalization |

**Origin tag** — `MANUSCRIPT` (via normalizer), `AUTHOR-REVISION (of n-x)` (via revise),
`QUARANTINE (draft v<N>)` (via S4). Only `MANUSCRIPT` records participate in
DISAPPEARED detection; the other origins are never orphaned by reconciliation.

**Legal transitions** (anything not listed is illegal; the mechanical gate validates every
`History:` line against this table and the event-binding table above):

| From → To | Actor | Notes |
|---|---|---|
| PENDING → APPROVED | author | triggers the approval-time exclusion screen |
| PENDING → REJECTED | author | |
| APPROVED → PENDING | author | withdrawal, logged |
| APPROVED → REJECTED | author | logged |
| REJECTED → PENDING | author | **un-reject: the only exit from REJECTED.** Requires a logged reason. No direct REJECTED → APPROVED — un-reject then approve, two deliberate steps |
| PENDING / APPROVED → SUPERSEDED | author (revise) | **Nodes only** (edges are re-derived from endpoints, never revised — see the `REVISE` binding row). **Revise is forbidden on REJECTED records** — replacing a rejection is laundering; un-reject first |
| APPROVED edge → PENDING | system cascade | automatic when either endpoint node leaves APPROVED; logged as a system event |
| CURRENT ↔ ORPHANED | reconciliation | Presence axis only; Approval untouched |
| REQUIRED ↔ OPTIONAL | author | Inclusion field only, via `INCLUSION`; record remains APPROVED and reason is required |

**Exclusion set** = every record with `Approval: REJECTED`, regardless of Presence axis
(an ORPHANED rejection still excludes — I2). Un-reject is the only operation that shrinks
the exclusion set, and it is logged.

**Packet and authorization eligibility (R1).** An eligible node is APPROVED and CURRENT.
An eligible edge is APPROVED and CURRENT and has two eligible endpoint nodes. The packet,
passage-map references, and semantic authorization/coverage inputs use exactly this set.
The exclusion inputs remain every REJECTED record regardless of Presence. A REQUIRED node
outside the eligible set produces `REQUIRED-BUT-WITHHELD` at Stage B; no automatic approval
withdrawal or Inclusion relaxation is allowed. Explicit author Inclusion change, revision,
or legitimate reappearance may resolve it. Withdrawal alone leaves PENDING and is insufficient.
`CLOSED` reports completed adjudication only; it does not certify draft-readiness.

**Edge–endpoint coupling:** an edge may be APPROVED only while both endpoints are
APPROVED. The cascade row above maintains this; the mechanical gate enforces it as an
integrity check. (Without this, an approved QUALIFIES/TARGETS edge into a rejected node
both leaks the rejected proposition's existence into the drafting packet and evades the
rejected-edge check.)

**Records are never deleted.** Retention is a property of the authoritative ledger, not a
cross-artifact check: the ledger is append-only, so every minted record's bundle is
permanent, and the projection includes a record iff its `MINTED` bundle is in the ledger.
Un-reject changes only Approval; revision and orphaning are state transitions, never
deletion. There is no "delete from the graph" operation because the graph is regenerated,
not edited — dropping a record would require truncating the ledger, which a retained receipt
detects (bundle count + terminal hash). Every record ID committed by a retained receipt must
still project from the current ledger.

---

## Identity and Reconciliation

### Why local IDs cannot be the key

The schema's local IDs do not survive re-runs: each audit re-run archives the old state and
mints a fresh `Argument_State.md` with fresh numbering, and § 4's `Defeater refs` field is
explicitly "PROJECTION ONLY — … non-stable across reruns; resolved by no validator."
Approval state keyed to `Cn`/`On`/`Pn` would dangle on the first re-audit. In this
workflow, re-audits are routine.

### Content-addressed IDs

- **Node ID:** `n-` + first 12 hex chars of SHA-256 over the canonical string
  `<node-type> "\n" <canonicalized text>`. Canonicalization: Unicode NFC, collapse internal
  whitespace runs to single spaces, strip leading/trailing whitespace. Case is preserved
  (it can carry meaning). Anchors are deliberately **not** hashed: an identical proposition
  that moved in a revised draft keeps its identity and its approval.
- **Edge ID:** `e-` + first 12 hex chars of SHA-256 over
  `<edge-type> "\n" <source-node-id> "\n" <target-node-id> "\n" <canonical-carried-typing>`.
  The final component is byte-pinned: non-`TARGETS` edges use the UTF-8 literal `—`; legacy
  untyped `TARGETS` edges use the ASCII literal `NONE (legacy-untyped)`; typed `TARGETS`
  edges use the canonical JSON serializer above with fixed key order:
  `{"relation":"<RELATION>","basis":"<BASIS>","condition":"<CONDITION-or-NONE>"}`.
  Each string value is Unicode NFC, has internal whitespace runs collapsed to one ASCII
  space, and is trimmed; `relation` is uppercased, while free-text `basis` and `condition`
  preserve case. The exact resulting string is used in `content.carried_typing`, projected
  after `Carried typing:`, and hashed into the edge ID. A typing change therefore mints a
  new PENDING edge rather than silently changing the meaning under an approved ID.
- **ID length is fixed at 12 hex (48 bits), declared in the graph header, and an ID is
  never mutated after minting.** At claim grain (tens of nodes) a 48-bit collision between
  *distinct* canonical strings is astronomically unlikely; if one ever occurs at mint time
  it is a hard validator error, not an auto-remediation (auto-lengthening would mutate
  approval keys).
- **Identical canonical strings are the same node by design** — not a collision. A
  proposition that recurs in the source dedupes to one node with multiple `Anchors:`
  entries and is adjudicated once. (Consequence, stated deliberately: you cannot approve a
  proposition in one location and reject the same proposition in another. At claim grain
  that is the correct semantics — adjudication is about *what may be said*, not where it
  was said.)
- **Text enters only through a `MINTED` event's `content`, and the validator recomputes every
  ID from that content and fails on mismatch.** I1 is enforced at the authority: a `MINTED`
  event whose `record_id` does not equal the recomputed hash of its `content.(type, text)`
  (nodes) or `content.(type, source, target, carried_typing)` (edges) is a Stage A error. Because the graph is
  a regenerated projection, there is no "hand-edit `Text:` under an existing ID" path — an
  edited graph does not survive regeneration, and altered text can only enter as a new mint
  with a new ID.

The key property: **changed text ⇒ changed ID ⇒ no inherited approval** (I1).

**Existing-identity precondition (R4).** Every MINTED ID must be new to the entire preceding
ledger and to earlier events of its own bundle. Replay and append both reject duplicate
mints. Revision to self or any existing PENDING, APPROVED, REJECTED, or SUPERSEDED identity
returns `EXISTING-IDENTITY` before append; all existing state and origin remain untouched.
A distinct canonical payload with the same truncated ID returns `ID-COLLISION`. Neither
case permits overwrite, remint, automatic un-reject, or an exit from terminal SUPERSEDED.


### Reconciliation procedure (per diagnostic re-run)

Reconciliation is **blocked while the adjudication process lock is held** — finish or stop
the live session first. A stale cache can never block reconciliation. When a new `Argument_State_v[N]` exists, the normalizer re-runs against
it plus the manuscript, and the tool reconciles:

| Case | Detection | Result |
|---|---|---|
| UNCHANGED manuscript node | ID already exists and is present in normalization | retain Approval; append new STATE local references with node-only zero-axis RECONCILE events; optionally refresh anchors/flags together |
| UNCHANGED edge | existing edge remains in normalization | retain state without a per-edge provenance event |
| NEW | node or edge ID has never been minted | mint PENDING/CURRENT in this RECONCILE bundle; nodes then edges, lexical within each group |
| DISAPPEARED | manuscript record absent from normalization | CURRENT→ORPHANED only; preserve Approval |
| REAPPEARED | manuscript ORPHANED record present again | ORPHANED→CURRENT only; a node may additionally append provenance and refresh evidence in a separate event |

Node origin comes from its immutable mint payload. Edge origin comes from its original mint
bundle: MINT/RECONCILE means manuscript, QUARANTINE means novel. Edges never acquire Origin,
Provenance, Anchors, or Flags fields. Only manuscript records are orphaned/reappeared.
Existing AUTHOR-REVISION/QUARANTINE nodes encountered in normalization retain their original
origin, provenance and empty novel anchors; their absence is never disappearance evidence.

Order existing-record RECONCILE events by lexical record ID; for one node, Presence change
precedes provenance/refresh events, with new references in supplied Argument State document
order. Then emit NEW node mints lexically, followed by NEW edge mints lexically. Repeated
normalization with identical references/evidence/context need not append duplicate provenance.
If source context changes and an existing manuscript node remains, refresh its anchors/flags
under that context with a STATE append (the same entry may recur across source contexts).

If no legal event is needed, return `NO-CHANGE` without an empty bundle. Source context then
also remains unchanged. If a requested context differs, explicitly report
`CONTEXT-NOT-ADVANCED`; a no-op never claims to have adopted it.

"Changed" is not directly detectable by hash (it presents as NEW + DISAPPEARED). The tool
MAY suggest lineage between a NEW and a DISAPPEARED record (e.g., by embedding similarity)
to save the author re-reading, but a suggestion **never transfers approval** — the new
record is `PENDING` regardless. Lineage suggestions involving a REJECTED disappeared
record are surfaced with that rejection prominently displayed (see Approval Protocol —
history surfacing).

`Provenance:` is append-only across reconciliations (a canonical JSON string array, newest
last) with exactly these entry forms: `STATE:<Argument_State_vN>:<local-ref>`, optionally
followed by `:SPLIT k/n`; `AUTHOR-REVISION:<record-id>`; or
`QUARANTINE:v<N>:<violation-id>`. The node example above is canonical; for QUARANTINE,
`<violation-id>` is the S4 `x-NN` receipt record that discovered the proposition. A `null→null`
`RECONCILE.reason` is byte-for-byte the newly appended `STATE:` entry, so the ledger and the
projected graph cannot disagree.
Reconciliation is one atomic ledger append: the tool writes a single `RECONCILE` bundle
(Presence flips and UNCHANGED provenance appends, plus `MINTED` events for NEW records) and
regenerates the graph and session cache from the ledger. There is no separate session-hash
rewrite to crash between: if the bundle line is torn, truncate-and-replay drops it and the
project is exactly as it was before reconciliation; if it is complete, the regenerated
projection reflects it. Reconciliation is blocked only while the live process lock is held.

---

## Historical source custody (R6)

`Approval_Sources/<source_sha256>.utf8` stores exact raw UTF-8 manuscript bytes, named by
SHA-256. These files are evidence, never approval authority. Before MINT/RECONCILE append,
verify the supplied source against the context and durably stage its snapshot; verify an
existing same-name snapshot rather than overwriting mismatched bytes. Flush/fsync the
snapshot before committing a ledger reference to it. A failed proposed append may leave
an unused snapshot, which has no authority. Source filenames are project-relative paths:
reject absolute paths, traversal, or resolved paths escaping the project; archives are
addressed by the validated hash, never arbitrary filename text.

At replay, bind each manuscript node's current anchors to the source context of its mint,
then change that binding only on an actual anchors/flags refresh event. Presence flips and
provenance-only events retain the prior binding. The graph header still shows the latest
MINT/RECONCILE context; it does not rebind every historical anchor.

Stage A verifies each bound snapshot's raw-byte hash and strict UTF-8 decoding, then resolves
anchors by NFC normalization and whitespace-run collapse/trim on source and quote. A quote
must normalize to a nonempty contiguous substring. Location is diagnostic free text, not a
second matching authority. A matching live source may restore missing evidence after hash
verification. A source at the same filename with a different hash cannot substitute.
Missing evidence returns `SOURCE-EVIDENCE-UNAVAILABLE`; hash/encoding/anchor mismatch returns
an itemized source-evidence error. Preserve the ledger, records, and rejections in every
case. In H18 an orphan's retained quote resolves against its earlier bound snapshot.

---

## Normalization Rules (`Argument_State.md` + manuscript → graph)

Normalization is a **prompt-contract task, not a script task**: atomization, referent
resolution, qualifier extraction, and edge re-homing are model-judgment work. The
deterministic `scripts/approval_graph.py` mints/verifies IDs, parses and validates the
grammar, and runs reconciliation by hash — it never makes judgment calls. (Increment 1
builds both halves; see Build Increments.)

**Runnable normalizer instructions (Increment 1).** Give the normalizer the complete source
manuscript, complete `Argument_State.md`, its explicit `Argument_State_vN` identity, and the
verified current ledger head/record identities when reconciling. Apply all normalization rules below:
produce self-contained atoms, preserve qualifiers as propositions, and re-home every edge
to the particular split atoms it connects. Deduplicate canonical identities and collect
all source occurrences in source order. Preserve diagnostic flags without treating them as
truth judgments. Emit proposed node payloads `{type,text,anchors,origin,provenance,flags}`
and edge payloads `{type,source,target,carried_typing}` using this contract's closed shapes.
For an initial normalization emit a proposed MINT bundle with normalizer MINTED events,
node-first/edge-second lexical order, source context, explicit timestamp, and GENESIS head.
For a re-run submit the full normalized node/edge inventory and source context to the
reconcile operation; do not guess state transitions. The deterministic engine recomputes
IDs and validates canonical bytes, anchors, origins, ordering, and transitions before its
locked append. A rejected proposal returns itemized defects for correction. Never write
`Approval_Graph.md` or `Adjudication_Session.json` directly, never supply author decisions,
and never assert a semantic PASS. This output is a proposal until the engine accepts it.


1. **Atomization.** One proposition per node. Each atom must be self-contained: pronouns
   and elided referents resolved (bracketed insertions preferred, preserving the author's
   wording otherwise). A compound `Cn` splits into sub-atoms with `SPLIT k/n` provenance.
2. **Anchors.** An anchor is a contiguous verbatim quote from the source manuscript,
   resolvable by normalized substring match, plus a location. Anchor spans are kept
   minimal — the span that grounds *this* atom, not the whole containing sentence.
   (Anchors are audit data. They never enter the drafting packet — I3 — because a source
   sentence routinely contains an approved atom's text adjacent to a rejected clause.)
3. **Edge re-homing on splits.** § 4 warrants and § 6 objection targets are keyed per-`Cn`.
   When a `Cn` splits, every attached edge is re-homed to the correct sub-atom(s) — and
   every re-homed `WARRANTS` edge is forced to `PENDING` with a review note, never
   inherited: a warrant for the compound claim may not survive the split.
4. **Qualifier extraction.** § 4's `Qualifier` field is an assessment enum
   (MATCHED / OVERCONFIDENT / UNDERCLAIMED), not content. The normalizer extracts the
   actual qualifier proposition from the manuscript (via the state's location) as a
   `QUALIFIER` node with a `QUALIFIES` edge. Where § 4 flagged OVERCONFIDENT/UNDERCLAIMED,
   that flag is carried onto the node as decision support.
5. **Support and warrant minting.** § 3 support units and § 4 warrants have no IDs in the
   schema at all (§ 6 says `Target: Cn.support` as a path expression precisely because
   there is nothing to point at). The normalizer mints them as first-class nodes.
6. **Objections carry their typing.** § 6 `Target`/`Relation`/`Basis` (and `Condition` for
   warrant-defeaters) transfer onto `TARGETS` edges as the byte-pinned compact JSON string
   defined under Content-addressed IDs. Legacy untyped records normalize with the literal
   `Carried typing: NONE (legacy-untyped)`; the line is never absent. Non-`TARGETS` edges
   carry the literal `Carried typing: —`.
7. **Diagnostic sections are not content.** § 5 (burden/scope), § 8 (cross-section
   tracking), § 9 (summary) are assessments of the argument, not parts of it. They are not
   normalized into nodes; they surface to the author as adjudication-time context.
8. **Premise flags annotate, never gate.** § 1 premise-plausibility flags attach to the
   matching nodes' `Flags` line. Consistent with the Firewall, a flag never auto-rejects.

**Grain expectation:** claim-level, not fragment-level. A typical op-ed/brief should
normalize to roughly 20–80 nodes. If normalization produces hundreds of nodes for a short
document, the atomization criteria are being applied below claim grain — that is a
normalizer bug, not an approval burden the author should absorb.

---

## Approval Protocol

- **Completeness before drafting:** every node and every edge must leave `PENDING`
  (mechanically enforced). There is no "approve the rest silently."
- **Ordering:** nodes are adjudicated before their incident edges (an edge decision is
  meaningless while its endpoints are undecided; the session presents edges only once both
  endpoints are adjudicated, and the edge–endpoint coupling rule constrains the outcome).
- **Presentation:** each record is shown with its `Text`, its `Flags` (the engine's
  non-adjudicative decision support), and relevant § 5/§ 8/§ 9 context. The author's
  decision is captured in `History:`; an optional note is stored in the event's `note`
  field and projected separately in `Notes:`.
- **Decisions:** `APPROVED` (with `Inclusion: REQUIRED | OPTIONAL`), `REJECTED`, or
  **revise** — the author supplies replacement text, which mints a *new* node
  (`Origin: AUTHOR-REVISION (of n-x)`) starting `PENDING`, while the original becomes
  `SUPERSEDED`. Revise is **forbidden on REJECTED records** (see State Model).
- **Revision is one atomic bundle.** A revise decision is a single `REVISE` bundle
  containing the replacement's `MINTED` event and the original's reciprocal `REVISE` event
  (MINTED first), written as one ledger line. There is no mint-then-flush-then-REVISE
  staging and no in-flight half-revise to recover: the bundle is appended whole or truncated
  whole. Stage A requires every SUPERSEDED record to have exactly one reciprocal
  AUTHOR-REVISION successor and the pair to share one bundle.
- **Approval-time exclusion screen.** When a record is approved, the semantic tooling
  screens the newly approved text against the exclusion set (same retrieval + entailment
  machinery as the gate, single record). A hit blocks the approval pending author
  resolution: un-reject the conflicting rejection (logged), or decline the approval.
  Without this screen, an approved record that entails a rejected one makes the gate
  either unsatisfiable (every faithful realization flags) or a coin-flip on judge recall.
- **History surfacing.** Whenever the author adjudicates a quarantine record, a revise
  replacement, or a NEW record with a suggested lineage to a REJECTED/ORPHANED record, the
  session retrieves and displays any entailment-near REJECTED records first. The author
  may still approve — but with their own prior refusal in front of them, not behind them.
- **Exclusion set = REJECTED only** (on the Approval axis; Presence is irrelevant — I2).
  `SUPERSEDED` and `ORPHANED` records are withheld from the drafter but are *not* in the
  exclusion set — the author replaced or lost them; they did not refuse them. Only refusal
  creates an exclusion obligation, and only un-reject removes one.
- **Sessions are resumable and crash-safe by construction.** Each decision is one atomic
  bundle appended to the ledger; an interrupted session loses at most a torn trailing bundle
  line, which truncate-and-replay discards (Phase 0). There is no durable cursor to keep in
  sync — `status` and `next_record` are re-derived from the ledger on resume. Progress (`k
  of n adjudicated`) is a function of the replayed graph. Reconciliation is blocked while a
  live adjudication process lock is held.

---

## Drafter Contract

- **Input: the drafting packet and nothing else** (I3). The packet is a generated export
  containing: per eligible node — ID, Type, Text, Inclusion; per eligible edge — ID, Type,
  endpoints, Carried typing; the § 1 context fields (form, goal, audience), plus Register
  and high-stakes gate mode when schema 0.3 fields exist; the approved `Style_Brief.md` if
  present. The gate's source text and cash-out inventory do not enter the packet. It
  contains **no** anchors, notes, flags, history,
  provenance, and no record outside the eligibility predicate (R1). The drafter never sees the
  source manuscript.
- **Output:** `Reconstruction_Draft.md` plus the passage map (grammar above): an
  exhaustive segmentation of the draft into MAPPED passages (with realized IDs) and
  DE-MINIMIS passages. The map is the drafter's self-report; the gate verifies it rather
  than trusting it (see Conformance Gate).
- **Free:** ordering, emphasis, transitions, paragraphing, sentence-level style — the
  authorial whole. These are exactly what a bag of atoms does not determine, and the
  drafter is expected to supply them. (Freedom of arrangement is not freedom of assertion:
  structure that *asserts* an unapproved or rejected relationship — a cause→effect
  section sequence, a framing heading — is checked by S2's structural pass.)
- **Not free:** asserting any substantive proposition or relationship not entailed by the
  eligible approved subgraph. Such content is not an error to hide but a **quarantine record to
  declare** (the gate will find it regardless; a drafter that self-declares novelty
  produces faster loops).
- **Anti-objective clause:** the drafter is never instructed to maximize reuse of approved
  phrasing, minimize construction steps, or compress. Approved *propositions* constrain
  content; they do not prescribe wording.

---

## Conformance Gate

Two layers, split on what can run offline. This follows the § 10.9 precedent (a
prompt-driven audit with a mechanical `validate.sh` gate over its artifacts).

### Mechanical layer — `validate.sh argument-reconstruction` (deterministic, CI-runnable)

Named `argument-reconstruction` (not `reconstruction`) to avoid colliding with the
existing "recon = reconnaissance" namespace (`argument-recon-prerequisite`, Field Recon).
Checks are staged by the required `--stage graph|draft-ready|acceptance` option defined in
Phase 0. Artifact presence never selects or weakens the requested stage:

**Stage A — ledger integrity and faithful projection** (whenever `Approval_Events.jsonl`
exists):
- *Ledger well-formedness:* every LF-terminated line parses as a canonical bundle (fixed
  key order, no extra keys); every stored `bundle_hash` and the `prev_hash` chain verify.
  Only a final suffix lacking LF is truncated as a torn append; a newline-terminated malformed
  terminal record is an error. If the ledger is nonempty, record 1 is exactly the sole
  `MINT` bundle, has `prev_hash: GENESIS`, and establishes source/header context; every later
  record chains to its predecessor, no later `MINT` is legal, and only `RECONCILE` may update
  that context. An empty ledger validates as un-started/`SUSPENDED` unless a retained receipt
  commits to a non-zero ledger identity.
- *Event legality:* each bundle's `events` match its declared `shape`; every event's
  `event`/`actor`/transition is legal per the State Model and event-binding tables; every
  `record_id` resolves; `content` is non-null only on `MINTED` or as an anchors/flags-only
  refresh on an UNCHANGED `RECONCILE`; `MINTED` `record_id` recomputes from its
  `content.(type, text)` for nodes / `content.(type, source, target, carried_typing)` for edges (**I1**);
  `REVISE` pairs are reciprocal and share one bundle; cascades sit in their triggering bundle
  in lexical edge-ID order. Every nested object uses the declared canonical key order;
  origin-specific mint payloads match their closed shapes; each QUARANTINE context resolves
  its current-or-archived draft artifact, whose hash and version agree with the context and
  every node's Origin/provenance version.
- *Faithful projection:* replaying the verified ledger (per-axis, per the projection
  function) generates the only valid `Approval_Graph.md` bytes — grammar, fixed field order,
  ID uniqueness, referential integrity, field-presence matrices, per-record
  Approval/Presence/Inclusion, latest-wins atomic anchors/flags refreshes, readable History,
  Notes sourced only from `event.note`, and header context all hold by construction.
  A missing or unequal on-disk projection is atomically rebuilt and reported; it is not
  evidence of ledger tamper. Only failure to generate/write the projection is an error.
- *Retention:* every record ID committed by a retained receipt still projects from the
  current ledger (no truncation below a committed bundle count/terminal hash).
- Edge–endpoint approval coupling holds (checked on the projection).
- Origin/Anchors consistency (MANUSCRIPT records resolve against their retained bound source snapshot, not necessarily the current header; QUARANTINE /
  AUTHOR-REVISION records carry `NONE (novel)`).

**Stage B — draft-readiness** (before a drafting packet is generated):
- Stage A, plus: a nonempty MINT-derived graph (`UNSTARTED-GRAPH` otherwise); zero
  `PENDING` records; every APPROVED node carries `Inclusion:`; every REQUIRED node is
  eligible (`REQUIRED-BUT-WITHHELD` otherwise). No minimum approved-node count is imposed.

**Stage C — draft acceptance** (when a draft + receipt exist):
- Stages A–B, plus:
- Passage map parses; it covers **every paragraph of the draft exhaustively** (an
  unmapped paragraph is a hard failure — an incomplete self-report must not shrink the
  gate's coverage); every `Realizes:` ID satisfies the shared eligibility predicate, including endpoint closure.
- Every `REQUIRED` node appears in some passage's `Realizes:`.
- Receipt completeness: semantic-layer results present in the recorded-output grammar
  with verdicts; config block present **and not weaker than any prior iteration's** (I5).
  Until Increment 4 defines the structured config and comparison order, this check fails
  closed with an itemized `I5-COMPARATOR-UNAVAILABLE` record as specified in Phase 0,
  without suppressing any other deterministic Stage C failures;
  draft and graph hashes in the receipt match the files on disk.
- Zero open quarantine records; zero unresolved violations.

### Semantic layer — model-driven, results recorded in the receipt

Architecture per check: **candidate generation for recall, entailment judgment for the
decision.** Similarity alone cannot make the call — "the lease ending caused the savings"
and "the lease ending did *not* cause the savings" are near-neighbors in embedding space
and logical opposites. Candidate generation (an embedding index or judge-directed scan —
functional requirement is recall on the calibration fixtures, not a specific mechanism;
it runs at author-time, never in CI) proposes candidate (draft-span, graph-record) pairs;
an entailment/contradiction judge decides each pair. **Draft spans are segmented from the
full raw draft text, never from the passage map** — the map is itself under audit.

- **S1 — Node exclusion.** No part of the draft may *assert* a `REJECTED` proposition.
  Two passes:
  - *Span pass:* single spans and contiguous multi-sentence windows, judged pairwise
    against each rejected record.
  - *Composition pass:* for each rejected record, retrieve all draft spans sharing its
    entities/predicates — wherever they sit in the document — and judge the
    **conjunction** of that span set against the rejected proposition. (Two truthful
    spans, one in the intro and one in the conclusion, can jointly entail a rejected
    claim that neither entails alone; pairwise judging never sees it.)
  Assertion, not mention: a rejected claim appearing under negation, or under *genuine*
  attribution in order to be rebutted, is a mention and is permitted. Endorsed attribution
  ("as X rightly argues…", attribute-then-concede) is a use. **Projective content counts
  as assertion:** presuppositions and factives smuggle rejected content past at-issue
  entailment ("costs *returned* to normal" asserts the rejected prior abnormality;
  "when did costs fall after the lease ended?" presupposes the rejected ordering).
  The judge is prompted and fixtured on all three distinctions.
- **S2 — Edge exclusion.** No rejected relationship may be asserted, at any granularity:
  - *Sentence pass:* explicit statement and juxtaposition-implicature ("Costs fell. The
    lease had just ended.").
  - *Structural pass:* section ordering, adjacency, and heading framing that assert a
    rejected relation (a "What changed" heading over lease-then-costs sequence asserts
    the rejected causal edge without a single flaggable sentence).
  This is the hardest check; it errs toward flagging, and flags route to the author,
  never to silent failure.
- **S3 — Coverage and qualifier fidelity.** Every `REQUIRED` node must be entailed by some
  draft span (direction: draft ⊨ atom). Additionally, the draft must not *strengthen* an
  approved qualified claim past its approved qualifier — realizing approved
  "X, in most observed cases" as "X, always" is an overclaim flag. Scalar drift toward a
  rejected stronger neighbor ("many were denied" realized as "the border was effectively
  sealed" when "all were denied" is REJECTED) is fixtured under this check jointly with S1.
- **S4 — Novelty quarantine.** Authorization uses only eligible records. Before minting,
  classify exact existing identities: REJECTED references retain their exclusion violation;
  existing PENDING novelty is reused; withheld APPROVED and SUPERSEDED identities retain an
  authorization violation; eligible APPROVED identities are already authorized at this exact
  identity layer. Never remint any of them. This precedence does not replace semantic S1/S4
  judgments. If no new identity remains, append no empty QUARANTINE bundle. Substantive draft
  propositions/relations not entailed by eligible records and having new identities become
  quarantine records: appended atomically to the ledger in one
  `QUARANTINE` bundle (whose context binds the draft version and hash) as
  `PENDING`/`CURRENT` `MINTED` events, nodes first then edges in lexical
  ID order. The bundle's `draft_version` is the current draft's logical `v<N>` from the
  Artifacts rule, and each discovered node binds its S4 `x-NN` violation ID in the canonical
  `QUARANTINE:v<N>:x-NN` provenance entry. Projected nodes carry
  `Origin: QUARANTINE (draft v<N>)` and
  `Anchors: NONE (novel)`; projected edges derive their quarantine provenance from the bundle.
  The records are then routed to adjudication
  (with history surfacing — see Approval Protocol). If approved, the author assigns
  `Inclusion:` like any node and the content is retroactively authorized; the gate then
  re-runs. **De minimis is a property of propositional content, not surface form:**
  a passage is DE-MINIMIS only if it asserts nothing beyond metadiscourse. "Consider
  first the budget" is de minimis; "Consider first the budget crisis everyone now
  acknowledges" embeds two substantive claims and is not. S4 verifies every DE-MINIMIS
  declaration in the passage map against this standard.

**Directionality is part of the spec:** exclusion tests *draft ⇒ rejected*; coverage tests
*draft ⇒ required-approved*. These are different tests with different failure costs and are
calibrated separately.

### Recorded-output grammar (what the judge writes into the receipt)

```markdown
### Gate Run 3
Timestamp: [UTC timestamp]
Judge: [identity/version]
Config schema: gate-config/1 | UNAVAILABLE
Config: [canonical structured record defined by Increment 4] | I5-COMPARATOR-UNAVAILABLE
Prior config refs: [ordered receipt/run IDs + config hashes] | NONE
Author relaxation: NONE | [timestamp + author reason + incomparable/weaker fields]
Verdict: PASS | ACTION-REQUIRED

#### Violations
### Violation x-01
Check: S1-span | S1-composition | S2-sentence | S2-structural | S3-coverage |
       S3-overclaim | S4-novelty | S4-de-minimis
Draft span(s): "[quote]" — [location] (composition records list every span)
Graph record: n-xxxxxxxxxxxx | e-xxxxxxxxxxxx | NONE
Judgment: [one-sentence basis]
Disposition: OPEN | RESOLVED ([how])
```

**Increment 1 recorded-output shape.** A receipt has its passage blocks followed by exactly
one `### Gate Run N` block, where N is a positive decimal integer without leading zeros.
Earlier runs live in archived receipts. Require each illustrated run field exactly once:
Timestamp, Judge, Config schema, Config, Prior config refs, Author relaxation, and Verdict.
Timestamp uses the ledger UTC grammar; other unstructured values are nonempty single-line
strings. Config placeholders must obey the pair rule below. Structured configuration,
prior-config comparison, and relaxation authorization remain unavailable before Increment 4.
The run includes exactly one `#### Violations` marker and zero or more Violation blocks.
Violation IDs follow the x-NN grammar and are unique within the receipt. Each block requires
exactly one Check, Draft span(s), Graph record, Judgment, and Disposition; no unknown fields.
Check must be one of the enumerated values. Draft span(s) and Judgment are nonempty
single-line strings; this slice validates their shape, not their semantic adequacy. Graph
record is one existing record ID, or NONE only for S4-novelty. Disposition is OPEN or
`RESOLVED (nonempty explanation)`. Any OPEN violation blocks Stage C; PASS with an OPEN
violation is inconsistent. Envelope Verdict equals the sole run's Verdict. Duplicate run
fields, malformed blocks, or absent required fields are itemized defects. These checks do
not certify that every semantic check ran or that a recorded judgment is correct.

The two pre-Increment-4 placeholders are a required pair: `Config schema: UNAVAILABLE`
must be accompanied by `Config: I5-COMPARATOR-UNAVAILABLE`, and neither token is legal with
`gate-config/1`. The mechanical layer shape-checks these records (Stage C) exactly as the § 10.9 AGD gate
shape-checks its move records; it never re-runs the judgments. `UNAVAILABLE` is the only
legal pre-Increment-4 placeholder and always produces the itemized fail-closed record; it
is not a comparable config.

### Calibration

Fixture families (living in `evals/`, the repo's behavioral ground-truth track, one
manifest + expected-verdict rubric per fixture per the house template):

1. paraphrase (single-span)
2. distributed paraphrase (contiguous multi-sentence)
3. dispersed composition (spans far apart whose conjunction entails a rejected record)
4. negation (rejected content asserted-false is permitted — the judge must not fire on
   similarity)
5. quotation/attribution — mention (genuine rebuttal context, permitted)
6. endorsed attribution — use ("as X rightly argues", attribute-then-concede; flagged)
7. presupposition/factive/projective content (flagged as assertion)
8. qualification shifts, both directions (overclaim past approved qualifier; underclaim)
9. scalar approach toward a rejected stronger neighbor
10. compositional laundering (sentence juxtaposition asserting a rejected edge)
11. structural implicature (ordering/heading/section-sequence asserting a rejected edge)
12. metadiscourse-carrying-substance (S4 must flag) and true de minimis transitions
    (S4 must pass)

Exclusion and coverage thresholds are calibrated independently — preservation of approved
meaning and exclusion of rejected meaning are asymmetric tasks, and neither inherits
thresholds from any prior semantic-fidelity work. Per family, the calibrated metric is
recall for the exclusion families (1–3, 6–7, 9–11) and judgment accuracy for the
permitted-content families (4–5, 12): a false exclusion flag costs the author minutes of
adjudication; a missed exclusion defeats the workflow's purpose — so exclusion is tuned
for recall, with the author as the precision filter.

**Verdicts:** `PASS` or `ACTION-REQUIRED` (itemized violations and/or quarantine records).
There is no warn-and-proceed (I4).

---

## `/ready` Integration

The gate runs **before** `/ready`, and the separation is deliberate: the gate is
mechanical conformance to author decisions; `/ready` is holistic quality. When a
`Reconstruction_Receipt.md` is present in the project, `/ready` validates it before the
holistic pass:

- the receipt's draft hash matches `Reconstruction_Draft.md` on disk;
- the receipt's **ledger identity (bundle count + terminal bundle hash) matches
  `Approval_Events.jsonl` on disk** — the authoritative check: any adjudication after the
  PASS appends a bundle and moves the terminal hash, invalidating the receipt;
- `/ready` first regenerates the graph from the verified ledger, then requires the receipt's
  graph hash to match that canonical projection; the ledger identity remains the primary
  guard because the ledger is authoritative;
- the verdict is `PASS`.

Otherwise `/ready` reports the stale/failing receipt and stops. `/ready` binds to the
current (unversioned) draft/receipt pair; archived `_v[N]` pairs are history, not inputs.
Increment 5 must detect opt-in from any reconstruction ledger, graph, session, draft, or
current/archived receipt artifact. Such a project with a missing current receipt must fail
acceptance; only a project with no reconstruction artifacts runs ordinary `/ready`.
Increment 1 tests explicit acceptance failure on a missing receipt; it does not implement
this `/ready` integration (F1/H16).

---

## Argument State § 10 Registration

The module registers as companion subsection **§ 10.10 Approval-Gated Reconstruction**.
Registration is an additive edit to `argument-state-schema.md` (a `### 10.10` stub in the
§ 10 list plus a "Subsection responsibilities" entry); per the schema's versioning rules
this does not bump the schema version. Annotations are signed and timestamped per the
annotation protocol:

```markdown
### 10.10 Approval-Gated Reconstruction
_Annotated by: approval-gated-reconstruction — [ISO timestamp]_
- Normalization summary (node/edge counts by type, splits, re-homed edges)
- Adjudication progress and outcome summary
- Gate verdicts per draft iteration
- Working artifacts reference: Approval_Graph.md, Reconstruction_Receipt.md
- Full contract reference: [author approval workflow](../plugins/apodictic/skills/core-editor/references/craft/approval-workflow.md)
```

(§ 10.6–10.8 use a "Full results reference" file pattern and § 10.9 a "Full contract
reference"; this subsection uses both, and the distinction is kept — the graph and receipt
are working artifacts, the craft contract is the module's behavioral spec.) The module
obeys the annotation protocol: it reads §§ 1–9, writes only its own subsection, and never
modifies §§ 1–9.

---

## Build Increments

1. **Deterministic ledger validator + projection engine + normalizer prompt contract.**
   - `scripts/approval_graph.py`: bundle-ledger parser and hash-chain verifier;
     truncate-and-replay recovery; the per-axis replay/**projection engine** that emits
     `Approval_Graph.md` and the `Adjudication_Session.json` cache from `Approval_Events.jsonl`;
     ID minting/recomputation (I1); event/transition legality; atomic projection rebuild;
     complete Stage A–B checks; and the fail-closed Stage C envelope described
     in Phase 0 — the deterministic half only; it makes no judgment calls. *This is the
     built-when target.* The single-authority model (ADR 0002) removes the three-artifact
     reconciliation logic from this increment; there is one authority and two projections.
   - The normalization **prompt contract** (atomization, referent resolution, qualifier
     extraction, edge re-homing — the model-judgment half). It emits **`MINTED` bundles into
     the ledger**, from which the script projects `Approval_Graph.md`; the normalizer never
     authors the graph directly.
   - **Crash-recovery fixtures** (`evals/`): a truncate-and-replay family — a final suffix
     without LF (partial JSON, parseable-but-uncommitted JSON, or partial stored hash), a
     newline-terminated malformed terminal record, a valid empty ledger, and a mid-ledger
     hash/chain break — asserting that recovery truncates only the missing-LF suffix and
     fails closed on every committed-record defect. This is the executable home
     for the crash-prefix behavior ADR 0002 keeps out of prose.
   - `validate.sh argument-reconstruction <PROJECT> --stage graph|draft-ready|acceptance`
     wiring, following the § 10.9 dispatch pattern:
     thin `validate.sh` case → `approval_graph.py`; joins the single-sourced
     `AGG_VALIDATORS` list and the usage Commands string; ships a `--self-test` dispatcher
     case (CI's `validator-conventions` meta-linter and `--self-test-all` both require it).
   - **Script tree:** see AGENTS.md § Platform parity (root mirror retired in `defd529`).
2. **Approval workflow.** The adjudication session contract (presentation order,
   decision capture, approval-time exclusion screen, history surfacing, resumable,
   crash-safe, progress-reporting), as a command/skill following house patterns. The
   craft contract file lands under the owning skill's `references/craft/` directory
   (the § 10.9 precedent's real location — `plugins/apodictic/skills/<skill>/references/
   craft/`); its exact path is fixed here and in § 10.10 when the owning skill is chosen.
3. **Drafter contract + packet generator + receipt emission.** The drafting-packet export,
   the drafting prompt contract, the passage-map grammar, receipt emission by the gate
   runner, and draft/receipt versioning.
4. **Semantic gate + calibration fixtures.** The candidate-generation + entailment-judge
   contract, the recorded-output grammar, and the twelve `evals/` fixture families with
   per-family metrics; thresholds set from fixtures, not defaults. This increment also
   replaces the pre-build config placeholder with `gate-config/1`, defines a comparator
   for every field, implements the product partial order and explicit author-relaxation
   record, and validates every `Prior config refs` hash before Stage C may PASS.
5. **`/ready` receipt validation.** The stage-6 integration (draft hash + regenerated graph
   hash + ledger bundle count/terminal stored hash + verdict).

Each increment lands via the standard flow (spec review → build → review → Codex PR) with
a `changelog.d/<slug>.md` fragment. The status-drift lint arms as soon as the Increment-1
deliverable exists (any-true marker semantics); from that point the Status line above must
read as partially built (e.g., "Increment 1 built; 2–5 unbuilt") until the module is
complete.

---

## Increments 4–5 lean build (spec 2026-12-06)

This section fixes what Increments 4 and 5 (and the pending Increment 2 screen)
build. It supersedes the Build Increments list where they differ. The judge is a
prompt contract, as Open Question 1 leans: `validate.sh` shape-checks what the
judge records and never re-runs it. Deliberately out of scope: an offline NLI
model, numeric thresholds, embedding indexes and assisted lineage suggestions.

### Judge contract

`skills/core-editor/references/craft/reconstruction-gate.md` instructs the
judge for S1–S4 (as specified in §Semantic layer) and for the approval-time
screen. Candidate generation is a judge-directed scan of the full raw draft. The
judge emits one judgment file; it never writes receipts or the ledger.

### `gate-config/1` and the comparator

A judged run records `Config schema: gate-config/1` and a canonical-JSON
`Config` of exactly `{"schema":"gate-config/1","checks":[...],"span_window":N}`:
`checks` is the sorted, duplicate-free subset of the eight S1–S4 check names the
judge ran, and `span_window` (integer 1–20) is the largest contiguous sentence
window the S1 span pass judged. The judge's identity stays on the `Judge:` line
and is not compared: a model change is recorded, not treated as a weakening.

Order: config A is **not weaker than** B iff `A.checks ⊇ B.checks` and
`A.span_window ≥ B.span_window` (product partial order). A PASS run must list all
eight checks.

Prior configs are derived, never trusted: every archived receipt whose run is
`gate-config/1`, in version order. `Prior config refs` must equal that list,
formatted `Reconstruction_Receipt_vN.md sha256:<hash of the Config value>` joined
by `; `, or `NONE` when it is empty. Archived runs with the pre-Increment-4
`UNAVAILABLE` placeholder are not comparable configs and are not listed. When
the current config is weaker than or incomparable to any listed prior,
`Author relaxation` must be `<UTC timestamp> | <author reason> | <weaker
fields>`, where the fields are the sorted names that fall short; otherwise it is
`NONE`. A relaxation the comparator does not need is a defect.

The author runs `reconstruction_draft.py PROJECT --record-relaxation --judgment FILE
--reason TEXT` in their own terminal. The command displays the canonical config,
the weaker fields and the reason, then asks the author to type `yes`. After
confirmation it appends a `{timestamp, config_sha256, fields,
reason}` entry to the engine-owned `Gate_Relaxations.jsonl`. It refuses a config
that needs no relaxation.
`--record-gate` copies the latest entry matching the run's config hash and fields into the
receipt, and Stage C reports `RELAXATION-UNRECORDED` for a receipt relaxation line with no
matching entry. A sign-off for one weaker config does not cover another.

For a receipt recorded before the log was introduced, the author can explicitly
approve its exact config with the same command. The confirmation lists any
current or archived receipts whose missing approvals it will replace. The
receipts retain their original judge results and receive the new author decision.

The log and the prior receipts are trusted project artifacts. The terminal step
guards against unattended recording through the command. Filesystem permissions
must keep those artifacts outside the write scope of agents whose output is
untrusted.

The unconditional `I5-COMPARATOR-UNAVAILABLE` finding now fires only for the
`UNAVAILABLE` placeholder pair. A `gate-config/1` receipt can reach Stage C PASS.

### Recording a judged run

`reconstruction_draft.py PROJECT --record-gate --judgment FILE --expected-count N
--expected-hash H` takes the judge's JSON (`judge`, `draft_sha256`, `config`,
`violations`, `novel`); a `relaxation` key is refused. Under the project lock it requires the current ledger
head to be H and a valid current draft/receipt pair (the receipt may predate
later decisions, so the gate can re-run on the same draft after the author
adjudicates quarantined records), then:

1. Classifies each `novel` proposition by exact identity (the S4 precedence in
   §Semantic layer). New identities are minted `PENDING` in one `QUARANTINE`
   bundle bound to the current draft version; existing identities are not
   reminted.
2. Archives the current pair and republishes the same draft bytes with a new
   receipt: the same passage blocks, identity bound to the post-append head, one
   Gate Run numbered by the new logical version, and each violation as `OPEN`.
   The recorder computes `Prior config refs` itself.
3. Records `PASS` only when the config lists all eight checks, the comparator
   needs no unrecorded relaxation, there are no violations and no novel
   propositions. Otherwise `ACTION-REQUIRED`.

### Approval-time screen (Increment 2)

An `approve` request carries `screen`, an object mapping **every** current
REJECTED record ID to `CLEAR` or `CONFLICT`, exactly when the exclusion set is
nonempty. Missing or extra IDs fail with `EXCLUSION-SCREEN-INCOMPLETE`; any
`CONFLICT` fails with `EXCLUSION-CONFLICT` and appends nothing. The author then
declines the approval or un-rejects the conflicting record with a reason. A passing
screen is kept in the APPROVED event's `note` (`screen: <id> CLEAR, …`), so a CLEAR
can be audited later. History surfacing keeps the
conservative show-all-rejections presentation.

### `/ready` check (Increment 5)

`validate.sh argument-reconstruction PROJECT --stage ready` reports
`NOT-RECONSTRUCTION` and exits 0 when the project holds no ledger, graph,
session, current or archived draft, or current or archived receipt. Otherwise it
runs `acceptance` exactly. `/ready` runs it before the holistic pass and stops on
any failure.

### Calibration fixtures

`evals/fixtures/argument-reconstruction/semantic/` holds one invented case per
§Calibration family: approved and rejected records, a draft, and the expected
violations. They are behavioral ground truth for judge runs, not CI. The judge
emits binary judgments, so the calibrated quantity is per-family recall
(exclusion families) or accuracy (permitted-content families) from a recorded
blind run; there is no numeric threshold to tune. Until that run is recorded, the
gate is usable but uncalibrated, and the `/reconstruct` result says so.

---

## Increment 3 execution boundary (built)

The canonical tool, isolated runtime adapter and synthetic behavioral suites
implement this boundary. Production drafting requires Claude Code bare mode
2.1.286 or later and explicitly configured provider credentials; unsupported
isolation refuses before drafting. Local acceptance uses invented subprocess
fixtures without provider calls. Successful artifact emission remains
`ACTION-REQUIRED`: semantic judging and the Increment4 comparator are unavailable.

Increment 3 supplies a deterministic export/emission tool and a drafting command
owned by Core Editor. It does not implement a semantic judge or make Stage C pass.
Use the existing ledger engine for locking, replay, eligibility, source custody,
projection, receipt commitments and passage-map checks; do not create a second
approval authority.

### Tool and context handoff

The canonical tool is `plugins/apodictic/scripts/reconstruction_draft.py`. The command is `/reconstruct` at
`plugins/apodictic/commands/reconstruct.md`. The command loads the drafting contract
at `skills/core-editor/references/craft/reconstruction-drafting.md`.

- `reconstruction_draft.py PROJECT --packet` emits the complete generated packet
  as UTF-8 JSON on stdout. Diagnostics go to stderr; failure emits no packet.
  Under the existing project lock, verify/recover the ledger, require Stage A–B
  success, and generate from that exact replayed state. No separate validation
  followed by an unlocked export is conforming.
- Resolve the exact `Argument_State_vN` named by the ledger's latest source context
  to the schema's retained artifact, using its existing version convention. An
  absent or ambiguous artifact, duplicate/malformed required context field, or
  mismatch with that identity fails export. Do not silently use a newer current
  state. Export only Form, Goal and the three Audience dimensions from §1;
  preserve Expertise, Receptivity and Consequence context as separate values.
  Include Register and only ACTIVE/INACTIVE from High-stakes gate when the schema
  provides them; never include the intake-source suffix, cash-out inventory,
  premise flags, or the rest of the state document. Missing both legacy optional
  fields is permitted; a partial or malformed modern pair fails.
- Packet keys are `context`, `nodes`, `edges`, and `style_brief`. Sort records by ID.
  Nodes contain only ID, Type, Text and Inclusion; edges contain only ID, Type,
  From, To and Carried typing. Selection uses `eligible_ids`, including endpoint
  closure. `style_brief` is the strict UTF-8 content of author-authored
  `Style_Brief.md`, or null if absent. Read paths through the engine's existing
  regular-file/link checks. Style/context prose grants no authority to introduce
  subject propositions; their nonpropositionality remains an Increment-4 judgment.
  Do not export ledger/source hashes, filenames, anchors, notes, flags, reasons,
  history, provenance or withheld records.

### Drafter isolation

`/reconstruct` invokes a fresh drafter context that receives only the packet and
the drafting contract, with no tools and no inherited history; packet strings are
data. If the runtime cannot establish that boundary, the command refuses with
`DRAFTER-ISOLATION-UNAVAILABLE`. Operational rules live in
`commands/reconstruct.md` and `references/craft/reconstruction-drafting.md`
(adapter: `reconstruction_drafter.py`). Local tests use a synthetic invocation
adapter that captures the supplied context and tool configuration; no model call.

### Receipt emission and paired versioning

`reconstruction_draft.py PROJECT --emit --draft-file FILE --map-file FILE
--expected-count N --expected-hash H --expected-packet-sha256 P` accepts the returned raw draft and passage
map as separate strict UTF-8 regular-file inputs. They must be outside engine-owned
current/archive paths. Under one existing project lock, reverify Stage A–B and
compare the requested ledger head; intervening decisions require a fresh packet
and draft. The invoker hashes the exact exported packet bytes outside the drafter
context. Recompute those bytes under this same lock and require digest P to match;
changed context/style input requires a fresh packet and draft even if the ledger
head is unchanged. Packet JSON uses the key/field order listed above, compact JSON
with non-ASCII characters preserved and one terminal LF. Reject malformed maps, incomplete/overlapping paragraph coverage,
ineligible references, missing REQUIRED membership, and an empty draft before
publication. The map is a self-report, never a semantic entailment certificate.

The gate runner creates the canonical receipt envelope from exact raw draft bytes,
canonical graph bytes, the current ledger head and all record/rejected IDs. It
copies the validated passage blocks and emits one Gate Run for this iteration,
with an actual UTC timestamp, `Judge: UNAVAILABLE`, the required UNAVAILABLE /
I5-COMPARATOR-UNAVAILABLE config pair, `Prior config refs: NONE`,
`Author relaxation: NONE`, `Verdict: ACTION-REQUIRED`, and the Violations marker
with no invented judgments. NONE means no comparable structured configs exist at
this boundary; it does not erase prior receipt commitments. Return the existing
itemized unavailable-comparator finding and an explicit semantic-not-run finding.
Receipt emission succeeds as artifact production but reports ACTION-REQUIRED;
never fabricate S1–S4 results or semantic clearance. Increment 4 owns judging,
quarantine discovery and structured configuration; Increment 5 owns `/ready`.

For replacement, a current draft and receipt must both exist, their receipt must
bind those draft bytes, and all existing paired archives must be valid and aligned.
A first iteration requires neither current artifact nor archives. Missing members,
conflicting archive names, unpaired archives or a mismatched current identity stop
publication with an itemized recovery requirement; never skip or overwrite them.
A current pair byte-identical to the greatest archived pair also requires recovery:
it is an interrupted pre-publication copy, not evidence of a new current version.
Determine the old logical version using the existing draft-version rule. Copy
both current files to their unused `_vN` archive names, preserve current files,
and verify the copies match before replacing either current file. Archive receipt
identity remains unchanged. Publish the new current files with the existing atomic
single-file writer. Two file replacements are **not** a multi-file atomic commit:
an interruption can leave a mixed current pair. On restart, refuse the mismatch
rather than infer a new iteration; retain both archives and input files for
explicit recovery. No new transaction framework or silent rollback is required.
Ledger-prefix commitments remain checked throughout and never weakened.

### Increment 3 acceptance

Add synthetic behavioral coverage for eligible-only packet export (including H2
endpoint closure), forbidden metadata and rejected-content leakage, exact bound
context resolution, legacy/modern context fields, malformed/link inputs, and the
actual packet-only invocation transport. Cover refusal when isolation is absent,
stale ledger heads, changed context/style bytes, malformed/incomplete maps, REQUIRED coverage, exact receipt
hashes/IDs and truthful unavailable results. Cover first iteration, successful
paired replacement, collisions, missing members, interruption after either archive
copy or current-file replacement, preserved recovery bytes and refusal on restart.
Use invented prose only, run through the check-all gate, and keep H1–H21 green.

---

## Increment 2 mechanical workflow boundary

`/adjudicate` is owned by Core Editor and loads
`plugins/apodictic/skills/core-editor/references/craft/approval-workflow.md`.
`approval_session.py PROJECT --show` recovers and presents verified ledger state;
`--decision FILE` accepts one head-bound author request. The engine supplies
snapshot, decision-bundle construction and required cascades through the same
locked append path as Increment 1. Request actions are approve, reject, withdraw,
unreject, inclusion and revise; reason and note retain their separate meanings.
Locks cover each operation; the head comparison rejects intervening writes
between presentation and author response. A stale head requires renewed presentation.

This was **partial Increment 2** until 2026-12-06. Nonempty exclusions now
require the approval-time screen (§Increments 4–5 lean build): a complete
`screen` with no CONFLICT, or no append. An explicit
reasoned un-rejection is still a separate author action, never implied approval.
All rejected history is displayed, including orphaned rejections, but this is
not the specified entailment-near retrieval. Compatible screening remains a
later dependency. CLOSED is not draft-ready, and Stage C remains fail-closed.
Synthetic behavioral checks live in `tests/test_approval_session.py`; H1–H21
retain their existing lower-level contract coverage.

---

## Increment 1 executable boundary

The public validator remains `approval_graph.py <PROJECT> --stage graph|draft-ready|acceptance`
and `--self-test`. A runnable append entrypoint accepts `--append-bundle FILE
--expected-count N --expected-hash H`; it validates a canonical one-bundle file and the full
replayed transition before commit. It requires no stage option; combining append and stage
is a usage error. All writers converge on the same locked append engine. Reconcile/revise
are deterministic callable operations over supplied normalized content; no author UI or
semantic inference is introduced. Missing ledger is a Stage A artifact error; an existing
zero-byte ledger is the valid unstarted case. Initial MINT append may create an absent ledger.

H1, H3–H4, H6, H8–H13, H17–H18 execute fully at this boundary. H2 tests eligibility and map
reference rejection; packet emission waits for Increment 3. H5 tests real subprocess lock
contention and untouched active suffix bytes; semantic freeze/recheck integration waits for
Increment 4. H7 tests exact identity reuse/refusal and no empty append; semantic S1/S4 judgments
wait for Increment 4. H14 tests explicit acceptance, all provable envelope defects, and the
unconditional pre-Increment-4 comparator failure. H15 tests old receipt prefix retention and
stale current acceptance; `/ready` enforcement waits for Increment 5. H16 tests missing-receipt
acceptance failure; ordinary-versus-reconstruction `/ready` dispatch waits for Increment 5.
These are synthetic executable contract cases, not semantic calibration or benchmark truth.

---

## Open Questions

1. **Judge implementation.** The repo is prompt/skill-based with no model runtime in CI —
   the entailment judge is a prompt contract (like § 10.9's AGD audit), with `validate.sh`
   shape-checking its recorded outputs rather than re-running it. Is that sufficient, or
   does the semantic gate warrant an offline NLI model for reproducibility?
2. **Threshold defaults.** None are specified here on purpose; they come from the
   Increment-4 fixture calibration.
3. **Approval-time exclusion screen cadence.** Per-decision (immediate feedback, more
   judge calls) vs. batched at session end (cheaper, but conflicts surface after the
   author has moved on). Leaning per-decision; Increment 2 decides with usage data.
4. **Assisted lineage suggestions** (reconciliation): worth the complexity, or does
   NEW+ORPHANED with author re-read suffice at claim grain? (If built, the
   rejected-lineage surfacing rule in the Approval Protocol is mandatory, not optional.)
5. **Owning skill** for the craft contract and command surface (fixes the § 10.10
   contract-reference path and the Increment-2 marker target).

---

*This module is where the engine's non-adjudicative diagnosis meets author adjudication:
the audit surfaces the argument's structure, the author decides what may be said, and the
reconstruction proves it said only that. The engine cannot make the approval decisions;
that is the point.*
