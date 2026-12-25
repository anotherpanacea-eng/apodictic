---
description: Recommended entry point for fiction or argument-shaped nonfiction — asks 2-3 questions (zero for a resumed project) and routes you to the right workflow
---

# /start — Intake Router + Resume Gate

The recommended entry point for APODICTIC. On a **cold start** it routes users in 2-3 questions using the four-axis model (Artifact x Goal x Operator x Constraint). For a **bound project** (`/start <project>`) it is state-driven (Step 0.5): it derives the project's lifecycle node and resumes via a two-option prompt — zero intake questions. A mode-aware resume check runs before routing.

**Blind or batch runs:** Put `[Project]_Intake_Answers.md` in the project root or paste the answers before starting. Bind the supplied project as in Step 0. For this new run, skip the resume and router prompts and go directly to routing (step 8) under `../skills/core-editor/references/intake-router-runtime.md` §8. The run asks nothing and marks what it inferred.

## Required skills

Load `../skills/core-editor/SKILL.md` first (thin orchestrator). Do NOT preload companion skills.

## Required references

- `../skills/core-editor/references/intake-router-runtime.md` — runtime router spec
- `../skills/core-editor/references/handoff-protocol.md` — execution-mode resume behavior

## Procedure

### Step 0 — Project binding (runs before the resume gate)

`/start` is project-aware. Binding sets the **active project output context** (per `../skills/core-editor/references/output-structure.md`) to a specific project's root and loads its `Diagnostic_State.md` + `Diagnostic_State.meta.json`, so the resume gate below operates on a *chosen* book rather than whatever folder is underfoot. The registry is the workspace-relative `.apodictic/registry.json` (see `/projects` and `docs/project-addressability.md`).

- **`/start <project>`** — resolve `<project>` against the registry by `id` or title (fuzzy match). If it resolves, bind it. If `<project>` is a filesystem path to a project root, register-then-bind it. If nothing resolves, say so and fall through to cold-start intake.
- **`/start` (no argument)** — locate the workspace registry by walking up from cwd for a `.apodictic/` dir, then branch on registry size:
  - **0 projects** (or no workspace) → cold start: proceed to the resume gate / intake exactly as today.
  - **exactly 1 project** → bind it, then continue to the resume gate.
  - **more than 1** → list projects (title, where each stands, last-touched — the `/projects` view) and ask which to bind; then continue.
- **Cold start is unchanged.** When no project is bound, the resume gate and the full intake router run exactly as before — binding only *adds* the ability to select an existing book; it never gates a new one.

After binding, continue to **Step 0.5** (state-driven dispatch). On cold start, skip to the resume gate (step 1) / full intake.

### Step 0.5 — State-driven dispatch (bound projects; before the resume gate)

For a **bound** project, routing is driven by the project's state, not by re-asking intake. This promotes the `next_action` dispatch (see §Resume Target) from a resume *exception* to the *primary* path:

1. **Contract-hash precondition (scoped).** If the sidecar carries a non-empty `contract_hash`, verify it before any zero-question dispatch: locate the contract in the sidecar's `last_session.run_folder` (older sidecars without it: the newest `runs/*/[Project]_Contract_*.md`) and run `python ../scripts/validate.py contract-check <contract_file> <contract_hash>`. On mismatch (the contract changed since intake, or a newer run's contract was found), do **not** silently resume — fall to a confirming re-ground or full intake. A pre-contract sidecar (`pre_writing`, or a fresh `diagnosing` with `contract_hash: ""`) has no hash and **skips** this check.
2. **Derive the lifecycle node.** Run `python ../scripts/validate.py lifecycle-node <project-root>/Diagnostic_State.meta.json [run_folder]`, or derive inline by the precedence (first match wins): `cold → blocked_gate → execution → pre_writing → diagnosing (a run has begun and has no letter yet) → submission → revising → diagnosed → diagnosing`.
2b. **Draft check before resuming passes.** When the node is `diagnosing`, or `execution` with a pass in the contract's pass list that has no artifact in the run folder yet, and the writer supplied the draft this session: (a) **find the run folder.** Use the sidecar's `last_session.run_folder` when present. Otherwise take the folders matching `runs/<last_session.runlabel>_*`; if more than one matches, the draft cannot be bound to a run, so treat it as "no way to compare" below. (b) If that folder holds `[Project]_Manuscript_Snapshot_[runlabel].md`, build the draft's text exactly as `run-core.md` builds a snapshot (pastes merged, file text extracted, LF-normalized, single trailing newline) and compare it byte-for-byte with the snapshot using a shell or Python compare. Same → continue to the step-3 prompt as today. Different → this two-option prompt **replaces** the step-3 prompt: **Finish <runlabel> on its snapshot** (the remaining passes read the snapshot, as below) or **Start a new run on the revised draft** (fresh snapshot in a new run folder; on the same day and model the folder takes the `-2` suffix from `output-structure.md`, and the runlabel stays the same). No snapshot, no draft, or no way to compare → say in one line that the draft was not checked, then continue; never claim a comparison that did not run. **The snapshot is the run's manuscript.** Whenever the run folder holds its snapshot, every remaining pass of that run, in this session or a later one, is dispatched with the snapshot in place of "the full manuscript", whether or not the writer supplied a draft. The comparison only decides whether to start a new run, so no choice needs to be stored. When a contract-hash mismatch sends the run to a confirming re-ground, the re-ground shows the writer the contract it found (run folder and goal) and asks whether to keep it or re-run intake; the draft check then runs only if the writer keeps it and resumes. At `revising`/`diagnosed` the round-trip offer below already handles a revised draft.
2c. **Returning after a long break.** Unless the node is `diagnosing` (an unfinished run rests on no finished diagnosis), read the `returning-writer check` line that step 2's command prints; if step 2 was worked out inline, work this out by hand as that section describes. When it says **WHICH RUN**, or the writer picks a different run, run the command again with the right folder. When it says **DUE** or **ASK WHEN**, run `../skills/core-editor/references/state-lifecycle.md` §Returning-Writer Check. At `blocked_gate`, resolve the gate first; at `execution`, run it only when the writer goes back to diagnostic work. Go on to step 3 only when it says **Resume**, and follow what it says to leave out; its other results replace the step-3 prompt. Age never sends the writer to a full re-read.
3. **Dispatch by node** — present a **two-option** prompt, never a bare yes/no:
   - **Resume here** → load the workflow for the node (via §Resume Target / the `next_action` table); artifact and goal are read from the contract + sidecar, so Q1/Q2 are skipped.
   - **Start fresh (full intake)** → drop to the intake router (step 2+), for when the writer's intent changed (a new task on an old book).

   | Node | Resume-here dispatch |
   |---|---|
   | `blocked_gate` | resolve the pending gate first (§Resume Target "Resolve a pending gate first") |
   | `execution` | the execution-mode resume gate below (Check the fix / Keep working) |
   | `pre_writing` | load `../skills/pre-writing-pathway/SKILL.md` |
   | `submission` | the readiness assessment on file: show its verdict and what it left open, and go on from there. A new assessment (`../skills/core-editor/references/submission-readiness.md`) reads the whole draft again, so start one only on the writer's separate yes; triage stays available |
   | `revising` | the revision-loop dispatcher — `../skills/revision-coach/SKILL.md` §Loop Dispatch ("What now?") proposes the next leverage action from the finding lifecycle; the stored `next_action` (`revision_round`/`coaching`) is its default. **Before entering Loop Dispatch**, check round-trip eligibility and, when eligible, add the round-trip resume offer — see the round-trip note below |
   | `diagnosed` | offer `/coach`; **also** offer *"regenerate the marked-up copy from this run?"* — see note below; **also** offer *"regenerate the reader-contract reverse outline from this run?"* — see note below; **also** add the round-trip resume offer when eligible — see the round-trip note below |
   | `diagnosing` | the stored `next_action` (`run_passes` / `run_synthesis` / `run_audits`) |
   | `cold` | no bound project — run the resume gate / full intake below |

   **`diagnosed` — Annotated-Manuscript re-generation (no new command).** The `diagnosed` node means a synthesis/editorial letter exists. Surface a *sibling* offer alongside `/coach` — *"regenerate the marked-up copy from this run?"* — **only when** the resolved run folder (the one passed as `lifecycle-node <sidecar> [run_folder]`) holds a `*_…_DE_Synthesis_*` letter **and no** `*_Annotated_Manuscript_*.md`. The condition is this **no-annotated-copy glob, not** a `next_action` value (do not invent one). On **yes**, run the generation chain in `../skills/core-editor/references/run-synthesis.md §Annotated Manuscript + Crosslinked Letter` (build → A1–A6 → render → X1–X4, staged in a temp copy). If that run folder has **no** snapshot (a pre-wiring run), re-snapshot the manuscript first; if the manuscript isn't available, say so rather than guessing. If **several** diagnosed runs lack an annotated copy, list them and let the author pick — never annotate an unnamed run silently.

   **`diagnosed` — Reader-Contract Reverse Outline re-generation (no new command).** A second *sibling* offer alongside `/coach`, on the same terms as the Annotated-Manuscript one — *"regenerate the reader-contract reverse outline from this run?"* — **only when** the resolved run folder holds a `*_…_DE_Synthesis_*` letter, a `*_Pass0_Reverse_Outline_*`, and a `*_Contract_*` **and no** `*_Reader_Contract_Outline_*.md`. The condition is this **no-outline glob (plus the three input globs), not** a `next_action` value (do not invent one). On **yes**, run the generation chain in `../skills/core-editor/references/run-synthesis.md §Reader-Contract Reverse Outline` (author the Contract Map → `reader_contract_outline.py build` R7-gates it → project the outline → `python validate.py reader-contract-outline` R1–R7, staged in a temp copy). **Map state at regeneration (explicit branch):** if the run folder already holds a `*_Contract_Map_*` whose `inputs.*_sha256` **match** the run folder's Pass 0 / Contract / Ledger, **reuse it frozen** (the rebuild is byte-identical); if the Map is **absent** (a pre-wiring run), **re-author + re-gate** it before rebuilding; if the Map is present but **stale** (any input hash mismatch), **fail loud** — name the drifted input and stop, never silently re-author over a frozen Map (the stale-`sha256` rule from the Annotation Manifest). If any of the three inputs is missing on an explicit regeneration request, **fail loud** — name the absent input, write nothing. If **several** diagnosed runs qualify, list them and let the author pick — never regenerate against an unnamed run silently.

   **`revising`/`diagnosed` — Round-trip resume (no new command).** The built round-trip revision loop (`state-lifecycle.md` §Round-Trip Re-Anchoring) surfaces here as a one-click resume. **Eligibility (mechanical, no new state):** `python3` is available (`command -v python3`) **and** a prior run folder under the project root holds a `*_Annotation_Manifest_*.md` (the `annotation_manifest._MANIFEST_GLOB`; an emitted `*_Reanchored_Manifest_*` is excluded by name, so a carried-over manifest never masquerades as a prior diagnosis). If **several** run folders qualify, list them and let the author pick (the multiple-runs rule above) — never diff against an unnamed run silently. When eligible, the node prompt becomes (two-option discipline, never a bare yes/no): **"Returning with a revised draft?"** → the round-trip chain — `../skills/core-editor/references/state-lifecycle.md` §Round-Trip Re-Anchoring, run in order: the §When to Reset check **first** (a rewrite routes to fresh full analysis, not the round-trip), then new run folder + snapshot → `reanchor` classify → `emit -o <new_run_folder>` (**exit (a) — carry-only**: the writer may stop with the revision-aware marked-up copy; nothing touches finding state), optionally targeted re-diagnosis → `regression-diff` + `crossref` → step 4 **Disposition & round-close** (**exit (b)**). **"Continuing to work the plan?"** (at `revising`) → §Loop Dispatch exactly as today, the stored `next_action` its default; at `diagnosed` the existing `/coach` + sibling offers stand. The condition is this **manifest glob, not** a `next_action` value (do not invent one). When ineligible — no prior annotated run, or no `python3` — the row behaves exactly as today (the manual Revision Round Protocol remains the documented path). **Disposition display:** at these nodes the resume summary also names any **active finding dispositions** of the draft the diagnosis is about (its `dispositions` in `execution.finding_marks`, markers that name it as fallback; active = not superseded by `revised` — `state-lifecycle.md` §Finding Dispositions), e.g. *"2 declined, 1 deferred — trigger 'beta reads back' not yet fired"* — display only; the round-trip proposal step never proposes `declined`/`deferred` (author-initiated only). When the project root holds a `*_Revision_Memory.jsonl`, add the memory line and the "See what memory holds?" offer from `../skills/core-editor/references/revision-memory-protocol.md` § At /start.

4. A bound project's **overlays** (`ai`, `editor`, …) still come from the Q3 / §6 Table B layer, not from the node.

The execution-mode resume gate (step 1) remains the detailed handler for the `execution` node; cold start runs the full router unchanged.

1. **Resume gate (runs before Q1):**
   - Check for existing state in the active project output context. The active project output context is the project root folder (see `../skills/core-editor/references/output-structure.md` §Folder Architecture), not the plugin repo. Reuse an existing project root when one is already in use. For legacy projects that used an `Outputs/` sibling, treat that folder as the project root.
   - **State detection priority:** Check for `Diagnostic_State.meta.json` first (machine-readable sidecar). If it exists, read it for fast structured routing. If only `Diagnostic_State.md` exists (no sidecar — expected for projects created before v1.7), fall back to parsing the markdown directly: read the Mode section, scan Session History for session count, and check whether Root Causes or Control Questions are populated. This fallback path does not require `state_lines`, `revision_progress`, or `next_action` — present what's available and skip what isn't.
   - **If state exists and mode is `execution`**, do NOT run router questions yet. Present:
     - **Check the fix** — reload editor mode and run re-entry delta check on active scene (from sidecar's `active_scene_scope`, or from the markdown's `Active scene scope` field)
     - **Keep working** — stay in execution mode on current scene
     - Before either choice leads back to diagnostic work, §5b runs the returning-writer check
     - **Start fresh** — continue to full intake router
   - **If state exists and mode is `diagnostic`**, present a summary of available state. When the sidecar is available, include: session count, root cause count, revision progress, and the resume target. When falling back to markdown-only, include whatever is parseable (root cause count, pass completion status). Then offer:
     - **Continue** — resume the next logical step (see §Resume Target below). First run `../skills/core-editor/references/state-lifecycle.md` §Returning-Writer Check, with or without a sidecar. When it is due, continue only when it says **Resume**. Skip it when step 2c already ran
     - **Start fresh** — continue to full intake router
   - **State gardening check (sidecar only):** If `state_lines` > 500, run state gardening before proceeding (see `../skills/core-editor/references/state-lifecycle.md` §State Gardening Protocol). If 300-500, advise the user that gardening is available. Skip this check when falling back to markdown-only (gardening requires the sidecar to track line counts).
   - Route by user choice:
     - Check the fix -> follow `../skills/core-editor/references/handoff-protocol.md` §5b re-entry procedure
     - Keep working -> remain in execution mode, stop `/start` flow
     - Continue -> load the workflow for the resume target
     - Start fresh -> continue to step 2

### Resume Target

**Runner state (preferred when present).** If the sidecar carries an `execution` block (written by `python scripts/validate.py gate` — Runner-Governed Execution), resume from it. With `state_version >= 2`, `execution.gate_events[]` is the canonical append-only gate log and the rest of the block is a recomputable resume pointer: `execution.phase` is the **gate frontier** (the last gate that cleanly cleared) and `execution.allowed_next` lists the authorized next phases. Load the workflow for the current/next phase via the dispatch table below — the phase keys are the same `next_action` values.

- **Resolve a pending gate first.** If `execution.pending_gate` is present, that gate's latest event is not a clearing pass — resolve **it** (not `execution.phase`) before advancing. If its latest event is `mechanical-passed`, confirm the attested checklist with `python validate.py gate --attest <pending_gate> <run_folder>`; otherwise re-run `python validate.py gate <pending_gate> <run_folder>` (resolving the WARN/ERROR). An empty `execution.allowed_next` always co-occurs with a `pending_gate`.
- **Per-gate status**, when needed, is the latest `gate_events[]` entry for that gate (fold the log); you may also run `python validate.py gate-state <sidecar>` to validate the log and confirm the pointer matches the fold (on drift, the log wins).
- **Legacy fallback.** A sidecar with `state_version` absent/`1` (no `gate_events`) uses the deprecated `execution.gates` map: a phase recorded `blocked`/`pass-with-warn`, or an empty `allowed_next`, means re-run `python validate.py gate <phase> <run_folder>` first.

Fall back to `next_action` (below) when there is no `execution` block (pre-runner projects).

The sidecar's `next_action` field uses an enumerated dispatch key (not free text) to identify the workflow to load on resume. Valid values:

| `next_action` value | Loads | When set |
|---|---|---|
| `pre_writing` | `../skills/pre-writing-pathway/SKILL.md` | Pre-writing project (minimal sidecar); no diagnostic run yet — resume the pathway |
| `run_passes` | `run-core.md` | After intake, before passes begin |
| `run_synthesis` | `run-synthesis.md` | After all passes complete, before synthesis |
| `run_spot_check` | `run-synthesis.md` | After synthesis, before evidence spot-check |
| `deliver` | (none — present editorial letter) | After spot-check complete |
| `revision_round` | `state-lifecycle.md` | After editorial letter delivered, author returns with revised draft |
| `run_audits` | `specialized-audits/SKILL.md` | After core passes, before deferred audits |
| `coaching` | `revision-coach/SKILL.md` | After editorial letter, author requests coaching |
| `handoff_reentry` | `handoff-protocol.md` | After execution mode, author says "back to editor" |

When the sidecar does not exist (markdown fallback), determine the resume target by inspecting the state: if passes are listed but no editorial letter artifact exists, resume target is `run_synthesis`; if an editorial letter exists but no revision round has run, resume target is `revision_round` or `coaching` (ask the user which). If state is ambiguous, ask the user.

The `next_action` field also accepts a human-readable `description` subfield for display purposes (e.g., `"description": "resume Tier 2 passes — Pass 5 next"`), but routing uses only the enumerated key.

2. Read `../skills/core-editor/references/intake-router-runtime.md` in full.
3. Ask **Question 1** (Artifact): "What do you have right now?" using runtime options.
4. If user provides material instead of self-reporting, classify with runtime artifact thresholds.
5. Ask **Question 2** (Goal): use the conditional option set for the selected artifact.
6. Ask **Question 3** (Constraint/Operator modifiers): "Before we start - anything I should know?"
7. If artifact/goal pairing is ambiguous, apply the runtime fallback disambiguator.
8. Route to the target workflow per the runtime route map.
9. Load the routed target only now:
   - Pre-writing route -> load `../skills/pre-writing-pathway/SKILL.md`
   - Development edit route -> load `../skills/core-editor/references/run-core.md`
   - Submission readiness route -> load `../skills/core-editor/references/submission-readiness.md`
   - Submission triage route -> load `../skills/core-editor/references/submission-triage.md`
   - Audit route -> load `../skills/specialized-audits/SKILL.md`
   - Plot coaching route -> load `../skills/plot-architecture/SKILL.md`
   - Argument-shaped nonfiction (op-ed, policy brief, testimony, academic argument, open letter, white paper, legal brief, regulatory comment, expert affidavit; router resolves `constraint=nonfiction` + a persuasive-argument form) -> load `../skills/nonfiction-argument-engine/SKILL.md`, which layers the argument cluster onto the development-edit or pre-writing route
10. If route target is a gap, execute the runtime gap-handling protocol (acknowledge, offer closest, name missing coverage).
11. Pass router output (`artifact`, `goal`, `concern`, `base_route`, `forks`, `overlays`, `gap_flags`, and `series` / `volume` when the series route asked them) to the routed workflow intake and skip redundant questions. (Output contract: `../skills/core-editor/references/intake-router-design.md` §Router output format.)

## Output location

No direct output. `/start` routes into the selected workflow, which writes run artifacts into `runs/` and updates rolling state at the project root per `../skills/core-editor/references/output-structure.md` §Folder Architecture. Never write to the plugin repo.
