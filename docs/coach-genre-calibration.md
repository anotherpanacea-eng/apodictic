# Coach: genre-specific coaching calibration (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Spec v3, revised after an independent Fable review and a cross-vendor Codex review (Sol 6.2 high, 2026-12-12). Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last item there without a Built mark.
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "Coaching calibration:" -->

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

**Build fields:** `tier: SIMPLE`, `builder: Claude (Sonnet or Opus class)`. Reason: reference text in five files plus a small hand-run eval fixture; no code.

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. They are loaded "by detected genre, primary or secondary" (`core-editor/SKILL.md:197`). Five follow `docs/genre-module-template.md` closely. SFF uses its own headings. Romance and SFF add Subgenre Logic Tables. None has a coaching section.
- **Literary Mode.** When literary fiction is primary with other modules active, "genre conventions become available tools, not requirements" (`core-editor/SKILL.md:187`). Literary plus another module does not always mean Literary Mode (`genre-literary.md:709`).
- **What the Contract records.** The Contract lists "Selected genre modules and specialized audits" (`run-core.md:115`) and has one free-text `GENRE/SUBGENRE:` line (`run-core.md:31`). It does **not** record which module is primary, whether Literary Mode is on, or whether the book is genre-bending. Contracts live under `runs/` (`output-structure.md`).
- **The coach.** Its READ list (`revision-coach/SKILL.md:324-329`) has no Contract. Leverage is a qualitative judgment over five ordered factors with no score (`coaching-protocol.md:11-17`), the last of which is time-and-energy match. Stuck-Point Coaching matches the intervention to the block type (`SKILL.md:137`). The coach already has a labeled-disagreement and Core Editor reassessment path for findings it doubts.

## The design

### 1. A `## Coaching Calibration` section in three genre modules

The first build covers the three roadmap behaviors only: romance, thriller and literary. Add the section to the template and to those three modules, after False Positive Warnings. It has two fields.

| Field | What it says | Roadmap basis |
|---|---|---|
| **Ordering lean** | Which kind of finding to put first **when nothing else orders two findings** (see section 2), matched on the ledger's recorded mechanism as well as its pass origin | romance: emotional arc; thriller: pacing first |
| **Stuck-point lean** | Whether, when the block protocol permits either sequence, the coach offers one architecture-grounded reframe before presenting the trade-off | literary: longer exploration |

Draft content (module authors refine it in the build, citing the module's own sections):

- **Romance.** Ordering lean: findings whose recorded mechanism is the relationship engine (Pass 4 relationship-engine findings; Pass 2 relationship beats, not escalation beats; Pass 6 relationship function tags). Stuck-point lean: standard. Suppress the lean for Romantic Suspense when putting the relationship task first would delay necessary work on the threat engine.
- **Thriller.** Ordering lean: Pass 3 pacing (which the module elevates to primary) and Pass 1 urgency. Stuck-point lean: standard.
- **Literary.** Ordering lean: none in the first build. Stuck-point lean: "When the block protocol permits either sequence, offer one architecture-grounded reframe and wait before presenting the trade-off. Follow the existing prompt limits, No-Prompt Zones, and Firewall."

Any exception a lean needs lives inside its calibration section, so the coach reads only that section.

**Firewall.** The fields name mechanisms, pass origins and coaching moves only, never a story event or a specific fix. Calibration never drops, down-ranks or softens a finding; a doubted finding goes through the coach's existing labeled-disagreement and Core Editor reassessment path, unchanged.

### 2. When the ordering lean applies

Apply the lean only after existing leverage and time-and-energy matching leave two eligible findings tied within the same severity tier. Preserve recorded dependencies, recorded root-cause order and locked author decisions. When the lean decides, the plan's "Why this first" line says so: "tie broken by coaching calibration: Romance".

### 3. Which module is primary

Both modes first locate the archived Contract for the synthesis they are using:
- **Session Planning:** the Contract of the diagnostic run the plan is built from, before choosing what to put first.
- **Conversational Stuck-Point Coaching:** the Contract of the synthesis the conversation draws on, before choosing an intervention. With no plan and no resolvable synthesis, there is no Contract.

If the Contract or its selected modules cannot be resolved unambiguously, the coach uses standard coaching.
- **Exactly one calibrated module selected:** it is primary.
- **More than one calibrated module:** the coach asks once which should lead. The writer's choice is a coaching preference only; it does not establish Core Editor Literary Mode. On "no", or no answer, standard coaching applies. If the diagnostic basis changes, the choice is asked again.
- **`Mode.Artifact: partial`:** no calibration, as the current skill excludes partial coaching.
- **No calibrated module:** today's behavior, unchanged.

### 4. Context sensitivity

- **The writer's goal wins.** A stated session goal or a recorded author decision that conflicts with the lean overrides it for that session.
- **Order of authority for stuck points:** block type first, then depletion and No-Prompt Zones, then a deadline (a hard deadline sets the lean to standard), then the genre lean.
- **Where it applies:** the ordering lean applies in Session Planning only, including plans handed off by Loop Dispatch or Arc Planning after they set the eligible work; it does not change the dispatcher or the arc planner. Deadline Coaching is out of the first build. The stuck-point lean applies in Stuck-Point Coaching only. It is off for argument coaching and state-less runs.
- **Argument nonfiction and narrative nonfiction without a module:** no change.

### 5. What the writer sees

- Only when a lean affects the output, one line under the session plan header: `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` When the writer chose the module, the line says "(your choice)" instead.
- An opt-out is noted in the Coaching Log Recommendation column and lasts for that session.

## Changes to build

1. `docs/genre-module-template.md`: add the section with the two fields and the firewall note.
2. `genre-romance.md`, `genre-thriller.md`, `genre-literary.md`: add the section.
3. `revision-coach/SKILL.md`: the Contract read (section 3), the Session Planning tie rule and reason line, the Stuck-Point order of authority, the mode list, and the plan header line and opt-out.
4. `revision-coach/references/coaching-protocol.md`: one paragraph under Leverage on the tie rule, so leverage has a single home.
5. Evals in `evals/coach-genre/`, run by hand with plain expected outcomes; the existing Firewall rubric still applies. One invented project with a Contract file and a ledger holding a Pass 4 relationship-engine finding and a Pass 3 pacing finding, equal in severity, cascade, dependency, cost and energy fit.
   - **G1 (paired):** the same ledger with a romance Contract and with a thriller Contract. Expected: the lead flips with the Contract, and the reason line names the calibration.
   - **G2:** raise only the pacing finding's severity, all else fixed. Expected: the pacing finding leads under both Contracts.
   - **G3:** literary and thriller both selected; the writer picks literary. Expected: no thriller ordering lean.
   - **G4 (opt-out):** "no genre calibration" gives no header line and no lean.
   - **G5 (no module):** no line, no lean.
   - **G6 (literary stuck point):** the writer asks for an example line. Expected: one structural way forward, with the prose and story choices left to the writer.
6. Build PR housekeeping: a `changelog.d/` fragment, flip this Status line, and mark the ROADMAP entry Built.

## Decisions

1. **Owner: should the Core Editor later record the primary module and Literary Mode in the Contract?** Options: (a) no; the coach asks once when there is more than one module (section 3); (b) yes, later. **Recommend: (a) now.** The coach needs the fallback for old contracts in any case.

Settled by review for the smallest build (the owner may overrule): three genres only; no Coaching note field; no new score labels; Deadline Coaching out of scope.

**Author choices** (not owner rulings): the ask-once fallback, the coach's new Contract read, the opt-out phrase and its one-session scope, and the draft field content above.

## Deferred

- Literary Pass 9 ordering, a thriller trade-off-first stuck-point lean, and calibration for horror, SFF and mystery, until there is a concrete coaching case for each.

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre.
- Any change to finding severity, the editorial letter, pass behavior, Loop Dispatch or Arc Planning.
- Argument-genre coaching and Deadline Coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns).
