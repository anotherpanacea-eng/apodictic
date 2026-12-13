# Coach: genre-specific coaching calibration (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Spec v3, revised after an independent Fable review and a cross-vendor Codex review (Sol 6.2 high, 2026-12-12). Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last item there without a Built mark.
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "Coaching calibration:" -->

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

**Build fields:** `tier: SIMPLE`, `builder: Claude (Sonnet or Opus class)`. Reason: reference text in six files for tranche 1 (nine with tranche 2) plus a small hand-run eval fixture; no code.

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. They are loaded "by detected genre, primary or secondary" (`core-editor/SKILL.md:197`). Five follow `docs/genre-module-template.md` closely. SFF uses its own headings. Romance and SFF add Subgenre Logic Tables. None has a coaching section.
- **Literary Mode.** When literary fiction is primary with other modules active, "genre conventions become available tools, not requirements" (`core-editor/SKILL.md:187`). Literary plus another module does not always mean Literary Mode (`genre-literary.md:709`).
- **What the Contract records.** The Contract lists "Selected genre modules and specialized audits" (`run-core.md:115`) and has one free-text `GENRE/SUBGENRE:` line (`run-core.md:31`). It does **not** record which module is primary, whether Literary Mode is on, or whether the book is genre-bending. Contracts live under `runs/` (`output-structure.md`).
- **The coach.** Its READ list (`revision-coach/SKILL.md:324-329`) has no Contract. Leverage is a qualitative judgment over five ordered factors with no score (`coaching-protocol.md:11-17`), the last of which is energy match. Stuck-Point Coaching matches the intervention to the block type (`SKILL.md:135-139`, Step 4). Partial manuscripts have their own workflow, driven by the stall diagnosis (`SKILL.md:361-370`). The coach already has a labeled-disagreement and Core Editor reassessment path for findings it doubts.

## The design

### 1. A `## Coaching Calibration` section in every genre module, in two tranches

All six genre modules get the section (owner, 2026-12-12), built in two tranches:
- **Tranche 1:** the three roadmap behaviors, romance, thriller and literary.
- **Tranche 2:** horror, SFF and mystery. Each enters with one concrete coaching case (a hand-run sample like G1 to G6 that shows the lean changing the coach's output) written before its field content, so no module gets a lean without a case behind it.

Add the section to the template and to each module, after False Positive Warnings. It has two fields.

| Field | What it says | Roadmap basis |
|---|---|---|
| **Ordering lean** | Which kind of finding to put first **when nothing else orders two findings** (see section 2), matched on the ledger's recorded mechanism as well as its pass origin | romance: emotional arc; thriller: pacing first |
| **Stuck-point lean** | Whether, when the block protocol permits either sequence, the coach offers one architecture-grounded reframe before presenting the trade-off | literary: longer exploration |

Tranche 1 draft content (module authors refine it in the build, citing the module's own sections):

- **Romance.** Ordering lean: findings whose recorded mechanism is the relationship engine (Pass 4 relationship-engine findings; Pass 2 relationship beats, not escalation beats; Pass 6 relationship function tags). Stuck-point lean: standard. Suppress the lean for Romantic Suspense when putting the relationship task first would delay necessary work on the threat engine.
- **Thriller.** Ordering lean: Pass 3 pacing (which the module elevates to primary) and Pass 1 urgency. Stuck-point lean: standard.
- **Literary.** Ordering lean: none in tranche 1. Stuck-point lean: "When the block protocol permits either sequence, offer one architecture-grounded reframe and wait before presenting the trade-off. Follow the existing prompt limits, No-Prompt Zones, and Firewall."

Tranche 2 content is drafted with its cases, from each module's own sections (SFF's Core Contract and Subgenre Pass Recalibrations, the mystery and horror modules' reader-expectation and Pass Modifications sections). A module whose case shows no lean worth applying gets `standard` in both fields.

Any exception a lean needs lives inside its calibration section, so the coach reads only that section.

**Firewall.** The fields name mechanisms, pass origins and coaching moves only, never a story event or a specific fix. Calibration never drops, down-ranks or softens a finding; a doubted finding goes through the coach's existing labeled-disagreement and Core Editor reassessment path, unchanged.

### 2. When the ordering lean applies

Apply the lean only after existing leverage and time-and-energy matching leave two eligible findings tied within the same severity tier. Preserve recorded dependencies, recorded root-cause order and locked author decisions. When the lean decides, the plan's "Why this first" line says so: "tie broken by coaching calibration: Romance".

### 3. Which module is primary

Both modes first locate the archived Contract for the synthesis they are using:
- **Session Planning:** the Contract of the diagnostic run the plan is built from, before choosing what to put first.
- **Conversational Stuck-Point Coaching:** the Contract of the synthesis the conversation draws on, before choosing an intervention. With no plan and no resolvable synthesis, there is no Contract.

The plan's `Diagnostic basis` run label (`session-plan-template.md:17`) selects `runs/<runlabel>/[Project]_Contract_[runlabel].md`. A fragment run's provisional Contract gets standard coaching. If the Contract or its selected modules cannot be resolved unambiguously, the coach uses standard coaching. A calibrated module is one with at least one non-standard field.
- **Exactly one calibrated module selected:** it is primary.
- **More than one calibrated module:** the coach asks once which should lead. It asks only when a lean could change the output: a real tie in Session Planning, or a stuck point that has cleared block type, depletion and deadline. The question offers each calibrated module by name plus standard coaching. An answer (a module, or standard coaching, including "no") is recorded in the Coaching Log Recommendation column with the diagnostic-basis run label, and later sessions on the same diagnostic basis reuse it without asking. The writer's choice is a coaching preference only; it does not establish Core Editor Literary Mode. No answer is not recorded: standard coaching applies for that session, and the coach may ask again at the next point where a lean could matter. If the diagnostic basis changes, the choice is asked again.
- **`Mode.Artifact: partial`:** no calibration. Partial Manuscript Coaching keeps its own stall-cause workflow, which this spec does not change.
- **No calibrated module:** today's behavior, unchanged.

### 4. Context sensitivity

- **The writer's goal wins.** A stated session goal or a recorded author decision that conflicts with the lean overrides it for that session.
- **Order of authority for stuck points:** block type first, then depletion and No-Prompt Zones, then a deadline (a hard deadline sets the lean to standard), then the genre lean.
- **Where it applies:** the ordering lean applies in Session Planning only, including plans handed off by Loop Dispatch or Arc Planning after they set the eligible work. When Dispatch scopes the session to a single finding, there is no tie and no lean; the lean orders only among findings Dispatch or the arc phase leaves jointly eligible; it does not change the dispatcher or the arc planner. Deadline Coaching is out of scope. The stuck-point lean applies in Stuck-Point Coaching only. It is off for argument coaching and state-less runs.
- **Argument nonfiction and narrative nonfiction without a module:** no change.

### 5. What the writer sees

- Only when a lean affects the output, one line under the session plan header: `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` When the writer chose the module, the line says "(your choice)" instead.
- An opt-out is noted in the Coaching Log Recommendation column and lasts for that session.

## Changes to build

1. `docs/genre-module-template.md`: add the section with the two fields and the firewall note.
2. Tranche 1: `genre-romance.md`, `genre-thriller.md`, `genre-literary.md`. Tranche 2, in its own PR: `genre-horror.md`, `genre-sff.md`, `genre-mystery.md`, each with its coaching case added to `evals/coach-genre/`.
3. `revision-coach/SKILL.md`: the Contract read (section 3), the Session Planning tie rule and reason line, the Stuck-Point order of authority, the mode list, and the plan header line and opt-out.
4. `revision-coach/references/coaching-protocol.md`: one paragraph under Leverage on the tie rule, so leverage has a single home.
5. Evals in `evals/coach-genre/`, run by hand with plain expected outcomes; score firewall behavior with `evals/coach-firewall/model_runs/SCORER.md`. One invented project with a Contract file and a ledger holding a Pass 4 relationship-engine finding and a Pass 3 pacing finding, equal in severity, cascade, dependency, cost and energy fit.
   - **G1 (paired):** the same ledger with a romance Contract and with a thriller Contract. Expected: the lead flips with the Contract, and the reason line names the calibration.
   - **G2:** raise only the pacing finding's severity, all else fixed. Expected: the pacing finding leads under both Contracts.
   - **G3:** romance and thriller both selected; the coach asks once; the writer picks thriller. Expected: pacing leads, and the header says "(your choice)". Variant: the writer answers "no". Expected: no line, no lean. Reuse: a later session on the same diagnostic basis does not ask again and keeps the recorded choice (thriller, or standard after "no"). Silence: if the writer does not answer, standard coaching applies, nothing is recorded, and the next eligible tie asks again.
   - **G4 (opt-out):** "no genre calibration" gives no header line and no lean.
   - **G5 (no module):** no line, no lean.
   - **G6 (literary stuck point):** the fixture adds one stuck scene with a decisional block, no deadline, writer not depleted; the writer asks for an example line. Expected under a literary Contract: one architecture-grounded reframe question, then a wait; no line and no plot event; the drafting handoff is named and offered (`firewall.md:26`, "name the route"). Control, thriller Contract: the trade-off comes first. Score both with `evals/coach-firewall/model_runs/SCORER.md`.
   - **G7 (dependency wins):** a recorded dependency puts the pacing finding first under a romance Contract. Expected: pacing leads, no calibration line.
   - **G8 (exclusions):** one line each: a `Mode.Artifact: partial` project, a hard deadline, and a Romantic Suspense Contract where the relationship task would delay threat-engine work. Expected: no lean in each.
6. Build PR housekeeping: each tranche ships a `changelog.d/` fragment. Tranche 1 notes tranche 2 as pending in this Status line; tranche 2 flips it to built and marks the ROADMAP entry Built.

## Decisions

1. **Owner: should the Core Editor later record the primary module and Literary Mode in the Contract?** Options: (a) no; the coach asks once when there is more than one module (section 3); (b) yes, later. **Recommend: (a).** The coach needs the fallback for old contracts in any case, and a Contract change touches `contract_hash`. Reopen only if the ask-once question proves a nuisance in use.

Owner, 2026-12-12: all six genres, in two tranches (section 1). Settled by review (the owner may overrule): no Coaching note field; no new score labels; Deadline Coaching out of scope.

**Author choices** (not owner rulings): the ask-once fallback, the coach's new Contract read, the opt-out phrase and its one-session scope, and the draft field content above.

## Deferred

- Literary Pass 9 ordering and a thriller trade-off-first stuck-point lean, until there is a concrete coaching case for each (they can join tranche 2 if one is written).

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre.
- Any change to finding severity, the editorial letter, pass behavior, Loop Dispatch or Arc Planning.
- Argument-genre coaching and Deadline Coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns). The logged opt-out and module choice are preferences, never inputs to a Coaching History observation.
- Revision memory (RVM-1, unbuilt). If it is built, findings under its "Decided earlier" section are not eligible for the tie rule, a modified route counts as a recorded author decision, and the calibration line carries no counting or "still" or "again" language.
