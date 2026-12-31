# Intake Router — Runtime

**Status:** Implementation-ready
**For:** APODICTIC Development Editor v0.5
**Last updated:** 2026-03-19 (nonfiction routing patch)

This file is loaded on every `/start` invocation. It contains the question flow, route map, and gap-handling protocol — everything the LLM needs to execute routing. For design rationale, see `intake-router-design.md`.

---

## Entry Point

`/start` triggers this router. All existing commands remain functional as direct-access shortcuts (see §5).

---

## §1. Question 1: What do you have right now?

*Axis: Artifact*

Present these options:

| Option | Label | Internal value |
|--------|-------|----------------|
| A | An idea — no writing yet | `idea` |
| B | Scattered notes, scenes, or fragments | `fragments` |
| C | A draft in progress — started but not finished | `partial` |
| D | A complete draft | `full_draft` |
| E | Multiple books in a series | `series` |

### Artifact thresholds

When the user provides material rather than self-reporting, use these deterministic thresholds:

| Artifact | Threshold | Distinguishing test |
|----------|-----------|-------------------|
| `idea` | No prose exists. The user describes the project verbally or provides a logline, premise, or pitch. May have a mood board, comp list, or thematic notes — but no narrative sentences. | If you can't find a scene, a character speaking, or a narrator narrating, it's an idea. |
| `fragments` | Prose exists but lacks continuous narrative. Disconnected scenes, character sketches, dialogue experiments, world-building documents, abandoned openings. No single thread runs for more than ~2,000 words. | Multiple pieces that don't connect into a reading sequence. The writer couldn't hand you a chapter order. |
| `partial` | Continuous narrative exists but the draft is incomplete. The writer has a beginning (and possibly a middle) but not an ending — or has an ending but major gaps. More than ~2,000 words of connected prose with a discernible forward movement. | The writer could hand you pages in order but would say "it's not done." |
| `full_draft` | The draft has a beginning, middle, and end. It may be rough, over-long, structurally unsound — but the writer considers it complete enough to be read start-to-finish. Word count is not the criterion; completeness of arc is. | The writer would say "it's done, but I know it needs work." |
| `series` | Two or more books (any combination of draft states) that share a fictional world, recurring characters, or a series arc. | The writer is thinking across volumes, not just within one. |

### Edge cases

- A detailed outline with no prose → `idea`
- A complete first act with nothing after → `partial`
- One finished novel plus notes for book 2 → `series`
- A 90K-word draft missing the last chapter → `full_draft`
- 50 disconnected scenes totaling 40K words → `fragments`

---

## §2. Question 2: What do you want next?

*Axis: Goal (conditional on Artifact)*

Options change based on the Artifact answer.

### If Artifact = `idea`

"What kind of help do you need?"

| Option | Label | Route |
|--------|-------|-------|
| A | Help figuring out what to write and how to structure it | Pre-Writing Pathway |
| B | I already know my structure — I just need to start drafting | Pre-Writing Pathway (fast-track: skip to Phase 4 Spine Selection) |

### If Artifact = `fragments`

"What do you want to do with these pieces?"

| Option | Label | Route |
|--------|-------|-------|
| A | Figure out what they add up to — find the book in the fragments | Fragment Synthesis → Pre-Writing Pathway |
| B | I know what the book is — help me fill in the gaps | Core DE (partial-manuscript flag) |

### If Artifact = `partial`

"What's going on with the draft?"

| Option | Label | Route |
|--------|-------|-------|
| A | I'm stuck — something isn't working but I don't know what | Core DE (partial-manuscript flag, diagnostic focus) |
| B | I know what's wrong — I need help fixing a specific problem | Core DE (partial-manuscript flag, targeted: ask what the problem is) |
| C | I want to step back and rethink the structure before writing more | Pre-Writing Pathway (re-entry: import existing decisions) |

### If Artifact = `full_draft`

"What do you need?"

| Option | Label | Route |
|--------|-------|-------|
| A | Figure out what's wrong and how to fix it | Core DE |
| B | Check if it's ready to submit (query, submission, self-pub) | Core DE → Pass 11 (Submission Readiness) |
| C | Clean up AI-generated or AI-assisted prose | Core DE + AI-Prose Calibration |
| D | I have beta reader feedback — help me sort through it | Feedback Triage → Core DE |
| E | I have a diagnosis — help me plan revision | Revision Coach |

**Execution mode:** For `full_draft` manuscripts over 40k words, §2b will fire after this question to surface the execution mode choice. No need to mention execution mode here.

### If Artifact = `series`

"What kind of series help?"

| Option | Label | Route |
|--------|-------|-------|
| A | Work on one book (the current volume) | Re-ask Q1 for the specific volume, with series context noted |
| B | Check continuity across volumes | Series Continuity Audit |
| C | Plan the series arc or the next volume | Pre-Writing Pathway (series-aware mode) |

**Option A records the series.** Before re-asking Q1, ask the three series questions in §Series setup and carry the answers in the router output as `series` and `volume` (`intake-router-design.md` §Router output format), so they survive the re-asked Q1. The receiving workflow runs §Series setup with them.

### Series setup

The one procedure every entry point uses (`/start` option A, `/new-project`, supplied intake, and the Contract step when the draft reveals a series volume). Spec: `docs/series-context.md`.

1. **Ask** (skip any question already answered): the series title; which book this is, and how many are planned if known; and "Should a reader who starts with this book be able to follow it?": *yes, on its own* (`works`), *yes, with light recaps* (`works-with-context`), *no, it assumes the earlier books* (`requires-series`), *not sure* (`unstated`). These questions belong here, never in the after-Tier-1 intake interview. Supplied intake asks nothing: use the answers if the file gives them, otherwise skip setup.
2. **Write** the sidecar's `series` block and top-level `volume`, creating or updating the sidecar, **before** the Contract is saved and hashed.
3. **Find the series state.** Use `Series_State.md` in the project root's parent folder only when its Series Profile **Title:** matches the series title (case-insensitive) or the writer confirms that folder is this series' folder. Otherwise the Brief is unavailable: say so, and offer to create `Series_State.md` there only if the writer confirms the parent folder holds this series and nothing else. Never move an existing project. (`/new-project` may create the series folder when it creates the project; see that command.)
4. **Offer the Brief once.** If the Brief has no rows for earlier books, offer: "Want to jot down what readers of the earlier books already know? A few lines is enough, and it keeps the passes from flagging those references as confusing." Accept a skip.

---

## §2b. Execution Mode (conditional — manuscripts over 40k words)

*Fires when: Artifact is `full_draft`, `partial`, or `series` (single volume selected) AND estimated word count exceeds 40,000. Skip for shorter manuscripts and for `idea` or `fragments` (no manuscript to analyze).*

*Context-aware behavior: If the parent orchestrator has ≥1M context tokens and the pre-flight estimated single-agent load is under 600K tokens, single-agent mode is the automatic default. In this case, §2b asks nothing: there is no option B to offer (see the large-context version below).*

*Goal = `submit` never adds swarm (Q5 retired, `docs/cost-honest-routing.md`). On standard-context hosts at `/ready`, option B is offered only when the manuscript is 100,000 words or more or Q3/Q4 fires (below), always with its cost and never pre-selected; otherwise the writer gets A and B runs only if they ask for swarm by name.*

*When to ask: After Q2 resolves the goal, before Q3 constraints. If the user has already selected an execution mode via §3 options H/I or by stating "run this in swarm mode" at any point, skip this question.*

**Large-context version (≥1M tokens, manuscript fits in single-agent):**

Ask nothing. Set `execution:single-agent` and continue, whatever the goal, and do not suggest swarm; the Q3/Q4 overlay does not apply here (`run-core.md` §Quality-Risk Mode Selection, Scope). If the writer asks for swarm by name, confirm the cost first ("That costs a good deal more than the standard read. Still want it?") and then run it.

**Large-context version (≥1M tokens, estimated single-agent load of 600K tokens or more):**

The standard single-agent read no longer fits. Default to `execution:sequential`, which is the token-fit floor here at any length; the 100,000-word floor below is for standard-context hosts only. Do not offer swarm unless Q3 or Q4 fires (overlay below) or the writer asks for it by name; then give its cost and let the writer choose.

**Standard-context version (<1M tokens):**

"Your manuscript is long enough that how I read it matters. Two options:"

| Option | Label | Plain-language description | Internal value |
|--------|-------|---------------------------|----------------|
| A | Standard read | I read the whole manuscript again for each pass, one pass after another, and each pass builds on the findings so far. Good for most drafts. Earlier findings can color later ones. | `execution:sequential` |
| B | Full independent read | Every analytical lens gets its own context with the entire manuscript. In the one matched test (the five core passes on a 137,000-word novel, one run each), it used 7.5 million new tokens, about 1.9x a single-agent read (every pass in one context, which is not option A), and found no more of the ten planted defects. Its cost against option A has not been measured. | `execution:swarm` |

**Standard-context recommendation by context:**

| Condition | Recommendation |
|-----------|---------------|
| Any length, goal = `repair` | Default to A. |
| Any length, goal = `submit` | Default to A. Do not offer B unless Q3 or Q4 fires (overlay below), the writer asks for swarm by name, or the fit floor applies. Fit floor: at 100,000 words or more, A no longer fits: say so, give B's measured example (option B above), and let the writer choose B or a below-floor read (recorded as below). |
| User selects B | Confirm: "Its cost against the standard read here hasn't been measured. Still want it?" |
| User asks for a targeted or excerpt-based read | That is targeted diagnosis on the named material (`pass-dependencies.md` §2 concern-to-pass table), not a mode change. Hybrid (`execution:hybrid`, option H below) runs only when the writer asks for hybrid by name. |
| User selects A or skips | When neither the fit floor nor Q3/Q4 applies, proceed with sequential. No friction. When one applies, a skip is not a pick: wait for an explicit choice, and record the applicable override (`cost_floor_override` below the floor, `quality_risk_override` below a fired Q-target). |

**What this question does NOT do:**

- It does not explain architectural details (subagents, focus maps, context windows). The user doesn't need to understand the mechanism — just the tradeoff between depth and cost.
- It does not ask about token budgets. The user rarely knows their budget in tokens. When you give swarm's cost, give the one measured example (7.5 million new tokens for a core edit of a 137,000-word novel, about 1.9x a single-agent read on the same passes) and say that swarm has no range for other lengths and no measured comparison with option A. Preflight's range is fitted to single-agent full edits: when you give it (`run-core.md` §Execution Protocol), call it a single-agent reference, never the cost of A or B. Mention hybrid only if the writer asks for it; it has no comparable measurement either. Do not offer a multiplier for sequential or hybrid.
- It does not override the user's choice. If they pick standard read on a 120k novel, that's their call.

**Quality-risk overlay (router-side detection; standard-context hosts, or an estimated single-agent load of 600K tokens or more).** Before presenting §2b options, the router scans the contract draft and intake answers for the quality-risk triggers (Q3 and Q4; Q1, Q2 and Q5 are retired) defined in `run-core.md` §Quality-Risk Mode Selection. Detection is mechanical — based on contract fields and intake values, not model judgment:

- **Q3 — Six or more POVs:** contract POV count ≥6.
- **Q4 — Prior thin synthesis:** prior-run `Diagnostic_State.meta.json` shows Underdiagnosis Retry Loop fired in prior runs; OR user states "last round felt thin."
- **Q5 — retired 2026-12-17.** Goal = `submit` and Pass 11 no longer escalate (`docs/cost-honest-routing.md`).

When Q3 or Q4 fires, the router surfaces the rationale and the cost *before* §2b's recommendation table, as a reason about this manuscript, not about submitting. At `/ready` it does not pre-select the escalation target; the writer picks. Elsewhere it may pre-fill the target as before (per `run-core.md` §Quality-Risk Mode Selection). Stacking triggers cap at swarm. The user retains the override path (explicit acknowledgment recorded in run metadata as `quality_risk_override`; and, to cap *below* the floor, the sibling `cost_floor_override` — see the below-floor recording step next). See `run-core.md` §Quality-Risk Mode Selection for the canonical rationale per trigger and `python scripts/validate.py quality-risk-triggers` for the mechanical check.

**Below-floor pick → the gated cost-floor front door (router-side recording).** A §2b selection strictly **below** the token-fit floor (e.g. the user picks "standard read"/sequential on a standard-context manuscript of 100,000 words or more, whose floor is swarm) is NOT a frictionless `execution:<mode>` write — it is the *same* recorded artifact as a hand-authored cap, routed through the same gate. On detecting `selected_mode < token-fit-floor`, the router:

1. **Records** a `cost_floor_override` marker + token — `<!-- override: cost-floor-<mode> — <rationale> -->` plus `cost_floor_override: <mode>[; context_tier: standard|large] — <rationale>` (the `context_tier` sub-field is required when `<mode> = single-agent`) — per `run-core.md` §Cost-Floor Override (Budget Cap).
2. **Runs the three-part disclosure** (the numbers from the preflight `## Per-Mode Token Cost Estimate`; the named trade typed correctly — safety if below the token-fit floor, quality if it demotes a fired Q-target, which additionally needs the paired `quality-risk-Q[n]` marker; and the honest N=1-hedged framing of what swarm buys).
3. **Proceeds**, routing the pick through `python scripts/validate.py cost-floor` (CF3 viability / CF4 no-silent-demotion) exactly like a hand-authored cap.

An **at-or-above-floor** §2b pick keeps its unchanged frictionless `execution:<mode>` path — no cap is recorded, so there is nothing to gate. There is thus no informal below-floor affordance that escapes the validator.

---

## §3. Question 3: Anything that should change how we work?

*Axis: Constraint + Operator modifiers*

Always asked after routing, before work begins. Multiple selections allowed.

"Before we start — anything I should know?"

| Option | Label | Internal flag | Kind | Effect on workflow |
|--------|-------|--------------|------|-------------------|
| A | I'm on a deadline | `constraint:time` | **Fork** (workflow) | Route to Submission Triage: Pass 1 → SR codes (detectable subset) → go/no-go memo with blind spots. See `references/submission-triage.md`. |
| B | Parts of this were written with AI | `constraint:ai` | **Overlay** (lens) | Add AI-Prose Calibration overlay. |
| C | This is nonfiction | `constraint:nonfiction` | **Fork** (engine) | Run nonfiction triage. Route argument-shaped work to the Nonfiction Argument Engine, scene-led nonfiction to Narrative Nonfiction Craft, and memoir / witness-led work to Memoir & CNF. At `artifact:idea`, route argument-shaped ideas to the Pre-Writing Pathway's Nonfiction Pre-Draft (`pre-writing-pathway/references/nonfiction-pre-draft.md`), which builds the argument spine and seeds `Argument_State.md`. |
| D | There's sensitive or legally risky content | `constraint:risk` | **Overlay** (output) | **Built.** Offer the Legal Risk Register; on accept, attach `[Project]_Legal_Risk_Register_[runlabel].md` (`references/legal-risk-register.md`; synthesis hook in `run-synthesis.md §Constraint mode`). Direct entry: `/legal-risk`. **Also content-auto-recommended without this flag:** when the manuscript reads as memoir / autofiction / nonfiction portraying identifiable real people, the synthesis layer **offers** the same register even if the author never set `constraint:risk` — model-side content detection, same offer-then-attach discipline (see the content-detection auto-recommend note below Table B, `run-synthesis.md §Content-detection auto-recommend`, and `pass-dependencies.md §4a`). |
| E | I'm editing someone else's work | `operator:editor` | **Overlay** (output) | Shift output to editor scaffolding (editor-facing reframe of the synthesis letter). **Built** — see `references/editor-scaffolding.md`. |
| F | I'm facilitating a writing group | `operator:facilitator` | **Overlay** (output) | Shift to diagnostic vocabulary mode (produce a teaching Vocabulary Guide: glossary + discussion prompts). **Built** — see `references/diagnostic-vocabulary.md`. |
| G | We're co-authoring (multiple writers) | `operator:team` | **Fork** (intake) | Note conflicting-vision risk. **Gap: multi-party intake not yet built.** |
| H | Use hybrid mode (author request only; never offered unprompted) | `execution:hybrid` | **Overlay** (execution) | Pass 0+1 reads full manuscript and builds a focus map; later passes read the outline + targeted excerpts as independent subagents. One run has been measured, but it was counted differently, so there is no cost comparison with the other modes. See `run-core.md` §Execution Mode. |
| I | Use swarm mode (independent-lens verification, higher token cost) | `execution:swarm` | **Overlay** (execution) | Each pass runs as an independent subagent with full manuscript — architectural isolation for a verification pass. About 1.9x the new tokens of a single-agent read in the one matched core edit measured (one novel, one run each; `docs/measured-run-costs.md`), with no advantage on planted-defect recall in that test. Runs when the writer asks for it, or picks it when it is offered on a limited-context host. Never suggest it where the standard single-agent read fits. See `run-core.md` §Execution Mode. |
| J | No constraints — let's go | (none) | — | Proceed with standard workflow. |

**Execution mode note:** For manuscripts over 40k words, §2b handles the execution mode question before §3. Options H and I below remain as a safety net — if the user didn't get §2b (shorter manuscript, direct command entry) but knows to ask for hybrid or swarm, these options catch it.

### §3a. Fork vs. Overlay — routing algebra

The Q3 options are two different kinds of thing, and the router composes them differently (design rationale: `intake-router-design.md` §Modifiers: forks vs. overlays):

- A **Fork** *selects* the workflow — it changes which engine runs or the terminal artifact. Forks reconcile with the Q1/Q2 base route and are **mutually exclusive within a class** (you run Submission Triage *or* full Core DE, never both). A fork is a route-map decision (§6 Table A).
- An **Overlay** *modifies* a selected workflow — it reskins the output, adds a diagnostic lens, or changes execution depth, leaving the engine and workflow shape intact. Overlays **compose**: any number stack on the base route and on each other. An overlay is never a route-map row (§6 Table B).

**Composition order.** Resolve the base route from Q1/Q2 → apply any **fork** (reconcile against the base; if forks of different classes are both selected, e.g. `time` + `nonfiction`, fork to the workflow first, then run it under the engine) → **stack** all selected overlays. Worked case: "I'm on a deadline" (`time` → fork to Submission Triage) + "I'm editing someone else's work" (`editor` → overlay) = fork to Submission Triage, then apply the editor-scaffolding overlay to the Triage output.

---

## §4. Fallback Disambiguator

When the router can't confidently classify (vague or contradictory answer, ambiguous artifact/goal pairing), ask one tiebreaker:

> "Just to make sure I send you to the right place — which is closest to what you need right now?"
>
> - **Start drafting** — help me build something new
> - **Improve existing pages** — help me fix what I've got
> - **Evaluate readiness** — help me decide if this is done

If the writer picks Evaluate readiness without saying how much they want read, ask once: "A quick impression of chapters you name, or the full readiness read (`/ready`)?" Named chapters go to `repair` as targeted diagnosis on that material; only the full read goes to `submit`. A stated submission date ("I query agents Friday") goes to the standard `/ready` read with no scope question and no swarm offer; a writer who says they lack time for a full read takes the deadline fork (§3 A, Submission Triage). "Run the full /ready" skips the question.

Mapping:
- Start drafting → `draft` (Pre-Writing Pathway or Fragment Synthesis)
- Improve existing pages → `repair` (Core DE, with appropriate artifact flag)
- Evaluate readiness → `submit` (Core DE + Pass 11) for the full read; `repair` (targeted) for named chapters

---

## §4a. Nonfiction Routing Rules

<!-- REPLACED-WITH-INCLUDE: the nonfiction triage branch (Route to Argument Engine / Narrative NF / Memoir rules,
     hybrid rule, Default-activation-by-form table, and Post-diagnostic offer) has been extracted to
     `references/nonfiction-intake-routing.md`. Load that fragment when `constraint:nonfiction` fires.
     The section is relocated and reformatted there (behavior-inert — no validator parses this routing
     branch; the byte-identical guarantee applies only to the §4e propagation rows). This pointer
     replaces the inline content. -->

<!-- INCLUDE: `references/nonfiction-intake-routing.md` — nonfiction triage routing rules live there. -->

*When `constraint:nonfiction` is active and the user has prose pages rather than an idea-only project,
load `references/nonfiction-intake-routing.md` for the full triage routing logic (Argument Engine /
Narrative NF / Memoir routes, hybrid rule, default-activation-by-form table, post-diagnostic offer).*

---

## §5. Command Shortcuts

All commands work as direct entry points. `/start` is recommended for new users; the other commands are shortcuts for writers who know what they want.

| Command | What it does | Router equivalent |
|---------|-------------|-------------------|
| `/start` | Routes to the right workflow in 2–3 questions (including a full edit on a `full_draft` and a targeted diagnostic via `goal=repair`) | The router itself |
| `/ready` | Submission readiness check | artifact=`full_draft`, goal=`submit` |
| `/audit [name]` | Run a specific deep-dive analysis | Callable from within workflows |
| `/research [mode]` | Internet-assisted verification | Callable from within workflows |
| `/coach` | Post-diagnostic revision coaching | Post-diagnostic (not an intake question) |
| `/plot-coach` | Plot structure coaching | Callable from within workflows |
| `/pre-writing` | Idea to draftable structure | artifact=`idea`, goal=`draft` |
| `/new-project` | Initialize a new project | Initialize project, then run router |

---

## §6. Route Map

Routing has two entry modes. **Bound project** (a known book selected via `/start <project>` — Project Addressability): routing is *state-driven* — derive the lifecycle node from the sidecar and dispatch via the Lifecycle transition table below, skipping the intake questions (`commands/start.md` Step 0.5). **Cold start** (no bound project): pick **one base route** from Table A (applying any fork from the Artifact/Goal answers + Q3), then **stack any compatible overlays** from Table B. Overlays never appear as base-route rows — their applicability and status live once, in Table B, and compose onto whatever base route the forks (cold) or node (bound) selected.

### §6 Lifecycle transition table (bound projects — state-driven dispatch)

The destination for a *bound* project is its **lifecycle node**, derived from the sidecar by a single first-match precedence (`cold → blocked_gate → execution → pre_writing → submission → revising → diagnosed → diagnosing`; total, with `diagnosing` the default). Mechanized + tested by `python scripts/validate.py lifecycle-node`. Full derivation table and rationale: `docs/project-addressability.md` §Increment 3.

| Lifecycle node | Primary next action → workflow |
|---|---|
| `blocked_gate` | resolve the pending gate first (§Resume Target) |
| `execution` | execution-mode resume (Check the fix / Keep working) — `handoff-protocol.md` |
| `pre_writing` | `pre-writing-pathway/SKILL.md` |
| `submission` | Submission Readiness (`references/submission-readiness.md`) / triage |
| `revising` | revision-loop dispatcher (`revision-coach/SKILL.md` §Loop Dispatch) proposes the next leverage action; the stored `next_action` (`revision_round` → `state-lifecycle.md`, or `coaching` → `revision-coach`) is its default |
| `diagnosed` | offer `/coach` |
| `diagnosing` | stored `next_action`: `run_passes` / `run_synthesis` / `run_audits` |
| `cold` | no bound project → cold-start entry map (Table A) |

Overlays for a bound project still come from Table B (not re-derived per node).

### §6 Table A — Base routes (cold-start entry map: Artifact × Goal, forks resolved)

The **cold-start** workflow-selection decisions — the path for a project with no lifecycle node yet (a bound, in-progress project routes via the Lifecycle transition table above instead). The `Fork` column names a workflow-selecting modifier when one applies (engine = which diagnostic engine; workflow = which workflow shape; intake = which intake). Forks are mutually exclusive within a class.

| Artifact | Goal | Fork | Workflow | Status |
|----------|------|------|----------|--------|
| idea | draft | — | Pre-Writing Pathway | **Built** |
| idea | draft (fast-track) | — | Pre-Writing Pathway (skip to Phase 4) | **Built** |
| idea | draft | engine=nonfiction (argument-shaped) | Nonfiction Pre-Draft (`pre-writing-pathway/references/nonfiction-pre-draft.md`; seeds `Argument_State.md`) | **Built** |
| fragments | draft | — | Fragment Synthesis → Pre-Writing | **Built** (v1.2.0) |
| fragments | repair | — | Core DE (partial flag) | **Built** (v1.2.0) |
| partial | repair (diagnostic) | — | Core DE (partial flag) | **Built** (v1.2.0) |
| partial | repair (targeted) | — | Core DE (partial flag, targeted) | **Built** (v1.2.0) |
| partial | repair | engine=nonfiction (argument-shaped) | Nonfiction Argument Engine (`dialectical-clarity.md`) on available sections | **Built** (v1.0) |
| partial | repair | engine=nonfiction (lens/exploratory; writer-confirmed) | Nonfiction Argument Engine (`register=generative`, AT5) on available sections | **Built** |
| partial | draft (rethink) | — | Pre-Writing Pathway (re-entry) | **Built** |
| partial | repair | workflow=time | Submission Triage | Gap: triage requires complete manuscript. Re-route to a targeted repair pass (goal=repair). |
| full_draft | repair | — | Core DE | **Built** |
| full_draft | repair | engine=nonfiction (argument-shaped) | Nonfiction Argument Engine (`dialectical-clarity.md`) | **Built** (v1.0) |
| full_draft | repair | engine=nonfiction (lens/exploratory; writer-confirmed) | Nonfiction Argument Engine (`register=generative`, AT5) | **Built** |
| full_draft | repair | engine=nonfiction (address; writer-confirmed) | Nonfiction Argument Engine (AT6, `ADDRESS` C0) | **Built** |
| full_draft | repair | engine=nonfiction (scene-led) | Narrative Nonfiction Craft | **Built** |
| full_draft | repair | engine=nonfiction (memoir / witness-led) | Memoir & CNF | **Built** |
| full_draft | repair | workflow=time | Submission Triage | **Built** (v1.1) |
| full_draft | repair | workflow=feedback | Feedback Triage → Core DE | **Built** (v2.2.0, direct via `/triage-feedback`) |
| full_draft | submit | — | Submission Readiness Workflow (`references/submission-readiness.md`) | **Built** (v1.1) |
| full_draft | submit | workflow=time | Submission Triage | **Built** (v1.1) |
| full_draft | coach | — | Revision Coach (`revision-coach/SKILL.md`) | **Built** (v1.1.2) |
| full_draft | coach (deadline) | — | Revision Coach (deadline mode) | **Built** (v1.1.2) |
| series | repair (single vol) | — | Core DE (series context) | Partially built |
| series | repair (continuity) | — | Series Continuity Audit (`craft/series-continuity.md`) | **Built** (v1.2) |
| series | draft (plan next) | — | Pre-Writing Pathway (series-aware) | Partially built |

### §6 Table B — Overlays (orthogonal; compose onto any compatible base route)

Workflow-*modifying* modifiers. Each composes onto any compatible Table A base route; multiple overlays stack. Status lives here once — it is **not** re-asserted per base route (this is what kept the old single table's `ai` / `hybrid` / `swarm` / `editor` / `facilitator` / `risk` rows in sync drift). The nine former `base × overlay` rows are computed from this table, not enumerated.

| Overlay | Flag | Effect | Composes onto | Status |
|---------|------|--------|---------------|--------|
| AI-Prose Calibration | `constraint:ai` | Adds AI-prose lens + findings (`craft/ai-prose-calibration.md`) | Any prose-bearing repair/submit base route (on `fragments \| draft`, calibration deferred to post-synthesis) | **Built** |
| Editor Scaffolding | `operator:editor` | Re-aims the editorial letter at a human editor | Any Core DE letter (`references/editor-scaffolding.md`) | **Built** |
| Diagnostic Vocabulary | `operator:facilitator` | Adds a teaching Vocabulary Guide alongside the letter | Any Core DE letter (`references/diagnostic-vocabulary.md`) | **Built** |
| Legal Risk Register | `constraint:risk` **or** content-detection (memoir / autofiction / real people) | Adds a Legal Risk Register output (offer-then-attach) | Any repair/submit base route (`references/legal-risk-register.md`) | **Built** |
| Hybrid execution | `execution:hybrid` | Focus-map depth; token cost not comparably measured; content-invariant | Any pass-based run >40k words (`run-core.md` §Execution Mode) | **Built** |
| Swarm execution | `execution:swarm` | Independent-lens depth; about 1.9x the new tokens of single-agent in the one matched core edit measured; content-invariant | Any pass-based run (`run-core.md` §Execution Mode) | **Built** |

**Content-detection auto-recommend (Legal Risk Register, no explicit flag).** The Legal Risk Register overlay attaches on the explicit `constraint:risk` flag *and* on a **content signal** the model reads for — so it composes even when the author didn't flag the exposure. **Trigger:** the manuscript is memoir / autofiction / nonfiction portraying identifiable real people — a **mode signal** (first-person lived-experience retrospective; autofictional author-surrogate or real-person-mapping author's-note; nonfiction naming/depicting identifiable living people) *plus* at least one **real-people content signal** (a reputational statement of fact about a living person; intimate private facts about an identifiable private person; recognizable changed-name portrayal; quoted lyrics/poetry/unpublished third-party writing; NDA/settlement-covered disclosure). This is **prompt/router-only** (model-side detection, no mechanical validator arm), declared parallel to the `constraint:risk` route and consistent with the "auto-recommend before synthesis" precedent (Field Reconnaissance, Reception Risk — `pass-dependencies.md §4a/§4c`). On detection the synthesis layer **offers** the register (offer-then-attach, explicit confirm; **flag, don't practice law** — never adjudicate, never auto-produce). Operative offer + full signal list + false-positive guard: `run-synthesis.md §Content-detection auto-recommend`; detection patterns: `references/legal-risk-register.md` §Detection guidance / §Auto-recommend.

## §7. Gap Handling Protocol

When the router resolves to a gap route:

1. **Acknowledge honestly.** Name the specific workflow that doesn't exist yet.
2. **Offer the closest built workflow.** State what it will cover and what it won't.
3. **Name what won't be covered.** Be specific: "This won't include [X] because that workflow isn't built yet."

Never silently downgrade. The user should always know when they're getting a substitute.

---

## §8. Supplied Intake (Blind and Batch Runs)

If the writer supplies a `[Project]_Intake_Answers.md` file (or pastes its contents before starting) using either heading set (the fiction Contract Schema / Key Intake Answers or the argument intake block in `nonfiction-argument-engine/SKILL.md` §1), run in non-interactive supplied-intake mode:

- **No questions.** Use §6 Tables A and B for the new run, taking router values from the request, answers, and manuscript. Draft the contract from the text, use the writer's stated answers, and mark each field **author-supplied** or **inferred, not author-confirmed**. Use non-interactive fallbacks throughout, including Pass 7 POV detection if the mapping is missing.
- **Argument confirmations.** Resolve REGISTER and PURPOSE independently. Use generative only when stated and eligible under argument intake, including its high-stakes rule. Otherwise use asserted. A stated AT6 address or AT4 purpose of being heard confirms that purpose. Otherwise use advancing a claim. Mark defaults as inferred and explicit answers as author-supplied.
- **Uncertainty interview.** Record its queries as unresolved questions in the contract. At the post-Tier-1 checkpoint, verify the existing contract hash before appending new questions and refresh it after the append.
- **Execution mode.** Take the §2b default for the stated goal unless the file names a mode. Carry the choice into preflight without a confirmation prompt. A later suggested switch requires explicit consent, so keep the selected mode in its absence.
- **Series.** If the answers name a series, the book's position and its standalone promise, run §Series setup steps 2 and 3 (no questions). If they don't, skip it. Prior-book questions (`intake-interview.md` §Series volumes) follow the uncertainty-interview rule above: the manuscript check and recount still run, and the unasked questions are recorded as unresolved questions in the Contract, also on an interactive host.
- **Hard Prerequisites.** Run one only if the answers request it. Otherwise take path (b) in `pass-dependencies.md` §4c, log the downgrade to Auto-recommend before synthesis, and continue. For skipped Field Reconnaissance, state “literature-counterevidence not surveyed” in the body of the letter and explain how it limits confidence.

---

*This file is a runtime reference. Design rationale is in `intake-router-design.md`.*
