---
name: nonfiction-argument-engine
description: >
  Argument-shaped nonfiction development engine for op-ed, policy brief, testimony,
  academic argument, open letter, white paper, advocacy argument, legal brief,
  regulatory comment, expert affidavit, and writer-confirmed lens/exploratory essays. Provides Dialectical Clarity audit,
  Argument Red Team, Argument Persuasion, Argument Evidence Deep-Dive, Adversarial
  Evidence Review, Field Reconnaissance, and Citation Verifier as companion audits.
  Also covers nonfiction argument coaching and nonfiction pre-draft argument spine work.
  Invoked when intake resolves constraint=nonfiction + persuasive-argument form.
version: 2.20.0
---

# Nonfiction Argument Engine

*A named, first-class skill within the APODICTIC Development Editor. The argument path
has always existed — this skill makes it explicit, discoverable, and bounded.*

---

## Canonical Source

This skill is the named orchestrator for argument-shaped nonfiction. It does not duplicate
the core-editor's spine; it specializes it for argument runs. The core-editor owns the
editorial framework; this skill owns the argument-specific routing, audit activation, and
state management.

**Upstream:** Invoked by `core-editor/SKILL.md §Delegation Rules — Nonfiction Argument Engine`
when intake resolves `constraint=nonfiction + persuasive-argument form`.

---

## The Firewall

*The no-content-invention firewall applies in argument mode exactly as in fiction mode.
Argument editing = diagnosing inferential structure, not authoring claims.*

<!-- Load `../core-editor/references/firewall.md` for the canonical Firewall definition.
     This skill references the same file; there is exactly one canonical source. -->

See `core-editor/references/firewall.md` for the full definition. In argument context:
the Firewall means the engine diagnoses warrant gaps, objection architecture, and claim
integrity — it does NOT author new claims, invent evidence, or fill in the argument for
the writer. It also draws the line the warrant/premise split depends on: the engine returns
a **warrant verdict** (whether the reasoning warrants the conclusion — the inference axis,
Local Relevance + Local Sufficiency) and, separately, **premise-plausibility flags** (whether
a load-bearing premise is contestable — the acceptability axis, Local Acceptability). The flags
surface a premise for the writer to earn; they never rule it true or false, and they never
change the warrant verdict by themselves.

---

## Delegation Contract (core-editor → engine)

**Trigger:** intake router resolves `constraint=nonfiction` AND form is in the persuasive-
argument family per `core-editor/references/intake-router-runtime.md §6 Table A`:
  - op-ed, policy brief, testimony (oral/written), academic article, open letter
  - white paper, advocacy argument, legal brief, regulatory comment, expert affidavit
  - grant proposal, book review, recommendation memo

**NOT argument-shaped:** memoir, narrative nonfiction, creative nonfiction, personal essay
without a discernible persuasive claim ladder. Those route via their own §4a rows.

**Run-shape fields passed from core-editor:**
  - `form` — the specific argument form (op-ed, policy brief, etc.)
  - `register` — `asserted` (default) or writer-confirmed `generative`
  - `register_confirmation` — `DEFAULT-ASSERTED`, `WRITER-CONFIRMED`, or `FORCED-ASSERTED`
  - `audience_burden` — HIGH / MEDIUM / LOW per §Step 1 of Dialectical Clarity
  - `stakes` — moral / epistemic / practical / mixed
  - `high_stakes_flag` — boolean (triggers Hard Prerequisite tier for Field Recon)
  - `constraint` — `nonfiction` (always set on this delegation path)

**Artifact set returned to core-editor:** unchanged from the fiction path:
  - Editorial letter (Argument-DE class)
  - Findings Ledger (`apodictic.finding.v1` blocks with argument-cluster severities)
  - `Argument_State.md` (Pass-10-Class rolling artifact; schema per argument-state-schema)
  - Marked-up manuscript (Annotation Manifest + Annotated copy)

The synthesis spine is UNCHANGED: root causes → triage → adversarial self-check →
editorial letter → mechanical validation. The argument-specific path only adds the
argument-cluster audit activation and the Argument_State artifact.

---

## Scope Boundary

**Owned (argument-shaped nonfiction):**
- Dialectical Clarity (primary diagnostic audit)
- Argument Red Team (adversarial pressure testing)
- Argument Persuasion (audience-fit testing)
- Argument Evidence Deep-Dive (evidence-chain integrity)
- Adversarial Evidence Review (hostile-expert survivability)
- Field Reconnaissance (literature-counterevidence surfacing)
- Citation Verifier (citation provenance)
- Argument_State.md (rolling argument spine state)
- Nonfiction argument coaching (post-diagnosis revision guidance)
- Nonfiction pre-draft argument spine (idea-stage claim ladder seeding)

**Adjacent but NOT owned (flag, do not own):**
- Narrative nonfiction / reported features → route via `genre/narrative-nonfiction.md`
- Memoir / creative nonfiction → route via `genre/memoir-creative-nonfiction.md`
- Fiction with argument themes (philosophical fiction, didactic fiction) → core-editor
  handles via Pass 9 + Dialectical Clarity; this engine does NOT activate on fiction

---

## Owned References

This skill loads the following reference files:

| Reference | Role |
|-----------|------|
| `core-editor/references/firewall.md` | Canonical Firewall definition (single source) |
| `core-editor/references/argument-audits-routing.md` | Argument-cluster audit routing rows (§4a/§4b fragment) |
| `core-editor/references/argument-audits-propagation.md` | Argument-cluster §4e signal-propagation rows (fragment) |
| `core-editor/references/nonfiction-intake-routing.md` | Nonfiction triage routing fragment (§6 Table A + triage logic) |
| `core-editor/references/synthesis-argument.md` | Argument-DE decision-layer schema (§8 Argument-DE class fragment) |
| `core-editor/references/intake-router-runtime.md` | Full intake routing (for §6 Table A / form identification) |
| `core-editor/references/pass-dependencies.md` | Pass resolver + audit tier definitions + §4e table |
| `core-editor/references/run-synthesis.md` | Synthesis spine (shared with fiction path) |
| `argument-audits/references/craft/rhetorical-stance-triage.md` | Argument-move stance taxonomy and pre-lock calibration protocol |

---

## Argument Engine Workflow

### 1. Argument Intake

Load `core-editor/references/intake-router-runtime.md §6`. Run nonfiction triage per
the fragment `core-editor/references/nonfiction-intake-routing.md`:

- Identify form, audience, stakes, constraint=high-stakes
- Propose `generative` only for a lens/exploratory form and obtain writer confirmation;
  otherwise record the asserted default. A high-stakes signal forces asserted.
- Propose AT6 (address) only from textual signals and obtain writer confirmation in plain words
- For AT4 testimony, confirm whether the writer seeks recognition or advances a claim;
  a stated purpose of being heard permits `C0 type: ADDRESS` without changing AT4 to AT6
- Seed `Argument_State.md` with the initial `apodictic:argument_spine` block, except for an
  `ADDRESS` C0 (writer-confirmed AT6 or AT4 whose stated purpose is to be heard):
  skip the spine (it requires a proposition, subclaims, and antithesis) and
  initialize Argument_State §1 and the typed C0 directly
- Identify the Hard Prerequisite tier requirement (high-stakes signal → Field Recon first)

Draft this block from the text in place of the fiction Contract Schema and Questions 1-25 in `core-editor/references/run-core.md` (the missing fiction fields are never a finding). With supplied intake, use the written confirmations and defaults in `core-editor/references/intake-router-runtime.md` §8 for the triage above. Otherwise confirm the draft with the writer.

```
FORM / AT: [op-ed, policy brief, ... ; AT code]
AUDIENCE: [who must be moved, and their starting posture]
STAKES: [ordinary / high-stakes]
CENTRAL CLAIM (C0): [one sentence from the text's argument, or what a confirmed address asks of its audience]
PURPOSE: [advance a claim / address (AT6) / be heard (AT4)]
REGISTER: [asserted / generative (lens or exploratory)]
NOT ARGUING: [what the writer excludes]
NON-NEGOTIABLES:
KNOWN PROBLEMS:
DRAFT STAGE:
```

`PURPOSE` and `REGISTER` are where the existing confirmations above are recorded.

A supplied answers file may also carry the two run settings below. They set up the run and are not contract fields, so note them in the contract's intake record, marked author-supplied or inferred like the rest. Leave them out of the interactive block: the router asks for both.

```
GOAL: [draft / repair / submit / coach]
EXECUTION MODE: [single-agent / sequential / hybrid / swarm]
```

The router's Table A (`core-editor/references/intake-router-runtime.md` §6) decides which goals fit the draft in hand. Leave `EXECUTION MODE` out to use the router's default for the stated goal, subject to its manuscript-fit and quality-risk rules (§§2b, 8).

### 2. Audit Activation (Pre-Pass)

Load `core-editor/references/argument-audits-routing.md` to resolve which argument-cluster
audits activate at which tier per the run-shape:

- Hard Prerequisite tier (high-stakes): resolve Field Reconnaissance before passes per QA guardrail 3 below
- Pre-DE Prerequisite tier (high-stakes): Citation Verifier runs before the DE begins
- Auto-run: Dialectical Clarity **kernel** (Steps 1–4: type and audience, claim ladder,
  support map, warrant) on every full argument diagnosis; it cannot be declined. The full
  audit (Steps 5 onward) stays available on request or by §4b trigger
- Additional audits per §4a/§4b trigger logic in the routing fragment

### 3. Pass Execution (Shared Spine)

The argument engine uses the SAME pass numbers, artifacts and ledger format as the fiction
path (Passes 0, 1, 2, 5, 8 for the baseline floor; full pass set for expanded runs), with no
new passes. On an argument-shaped run each baseline pass builds and detects the following;
its row goes into the pass's dispatch:

| Pass | Argument reading |
|---|---|
| 0 Reverse Outline | Per section: the rhetorical move and the claim it makes; measured word counts kept |
| 1 Reader Experience | Comprehension, relevance and uptake by the contract's declared audience; orientation failures = where the reader loses the claim; belief failures = a step the audience would not accept |
| 2 Structural Mapping | Claim-dependency map: which claims rest on which, where warrants are missing, how far each claim extends (scope), where objections are placed; proportional analysis kept |
| 5 Character Audit | The argument's commitments and burdens; character analysis only for embedded narrative (Dialectical Clarity Step 7 handles narrative-as-evidence) |
| 8 Reveal Economy | When definitions, evidence, qualifications and necessary context arrive relative to the claims that need them |

The fiction terms in the run-core pass specs (scene, beat, inciting incident, midpoint,
climax, want/fear/lie, who-knows-what) do not apply here, and their absence is never a
finding. Under an `ADDRESS` C0 (§1) or a confirmed span function, Passes 2 and 5 do not
impose a proposition ladder. Under an `ADDRESS` C0, Pass 1's orientation failures are where
the reader loses who is addressed or what is asked.

Run-core fields with no argument reading: record `complexity_signals.pov_count: 1` and
`nonlinear_timeline: false`. Pass headers use §3's Argument Question
(`core-editor/references/pass-dependencies.md`), not the fiction User Question.

**Kernel timing and record.** Run the Dialectical Clarity kernel after Pass 2 and before
synthesis. It writes `Argument_State.md` at the project root and appends one
`## Audit: Dialectical Clarity Kernel (Steps 1–4)` section to the Findings Ledger; there is
no separate kernel artifact.

### 4. Synthesis (Argument-DE Class)

Load `core-editor/references/synthesis-argument.md` for the Argument-DE decision-layer
schema. The synthesis spine is unchanged; only the decision-layer section names differ
(Protected Elements → Strengths / Protected Elements; Author Decisions → Editorial-Dispute
Territory). See `core-editor/references/run-synthesis.md §Step 8 Argument-DE class` for
the full schema.

Signal propagation for argument-cluster audits follows `core-editor/references/argument-audits-propagation.md`
(the §4e fragment for the argument cluster).

### 5. Argument_State.md Update

After synthesis, update `Argument_State.md` at the project root per the schema in
`core-editor/references/run-synthesis.md §Argument_State`. This is the argument path's
Pass-10-Class rolling artifact — it persists across runs and is diffed on re-runs.

### 6. Optional: author decisions and export

Offer these only when the writer asks, or when the letter's next steps call for them:

- **`/adjudicate`** — the author approves, rejects, or revises the claims and relationships in an existing reconstruction claim graph, one decision at a time, with resumable state beside the manuscript. It records decisions; it never drafts. Semantic screening of rejections is not built yet, so a nonempty rejection set blocks new approvals (the command explains this).
- **AIF export** — a one-way, loss-aware projection of `Argument_State.md` into the AIF-Core graph format (Toulmin-style I-nodes, RA-nodes carrying the warrant, CA-nodes for typed objections) for argument-mapping tools: plugin-bundled `python scripts/validate.py argument-aif-export <project>/Argument_State.md --state-schema 0.4.0 --out <project>/Argument_AIF.json`, then `argument-aif-check` on the output. Declare the actual source schema version; 0.2.0, 0.3.0, and 0.4.0 are supported, with 0.2.0 retained as the Python API default for older callers. Every construct it cannot map is listed as a named loss, never invented. The export is never read back to set findings or severities. It does not apply when §2 records `C0 type: ADDRESS` (AT6 or heard-witness AT4): say so instead of running it; the exporter refuses such a state with `address-c0-not-exportable`.

---

## QA Guardrails

All core-editor gates apply (`core-editor/references/run-synthesis.md` Step 10 and `run-core.md` §Mechanical Validation Protocol). Argument-specific additions:

1. **Warrant verification before severity assignment.** Every WR-class flag must name the specific
   inferential gap — "the audience must supply X" — not a generic "needs more evidence."
2. **Burden calibration.** Audience burden (HIGH/MEDIUM/LOW per §Step 1 of Dialectical Clarity)
   governs severity floors for WR0 and related flags. Verify burden level before assigning Must-Fix.
3. **Hard Prerequisite compliance.** Before Tier 2 on high-stakes runs, complete Field Reconnaissance or resolve its decline per `core-editor/references/run-core.md` §Execution Protocol step 6. Supplied intake selects downgrade with disclosure unless the answers request Field Reconnaissance.
4. **Firewall in argument context.** The engine diagnoses inferential structure; it does NOT author
   claims, invent evidence, or complete the argument. See `core-editor/references/firewall.md`.
5. **Premise-plausibility flags are not truth adjudications.** A Step-9 / GT8 premise flag records
   that a load-bearing premise's *acceptability* is contestable, overloaded, or unearned; it never
   rules the premise true or false, supplies missing evidence, or alters the warrant verdict. Any
   output that adjudicates a flagged premise as true or false fails the Firewall check.
6. **Register confirmation before calibration.** A generative run records writer confirmation,
   consequence context, and the exact cash-out inventory in Argument_State §1. Silent inference is
   a QA failure. Intake-declared high stakes forces `register=asserted`.
7. **Stance verdicts classify moves, never claims.** `earned` is not evidence that a claim is true;
   `unearned` is not evidence that it is false. Calibration occurs at Triage before the Deficit Lock,
   and every joined cash-out (assertion or prescription) remains at asserted burden. The shape gate validates recorded
   verdicts/effects and supplied cash-out joins; the auditor still owns completeness because an
   omitted optional join or undeclared stance cannot be inferred mechanically from prose location.

---

*The nonfiction argument path has always been part of APODICTIC. This skill makes it named,
explicit, and bounded — so it can be selected, tested, and extended without touching the fiction path.*
