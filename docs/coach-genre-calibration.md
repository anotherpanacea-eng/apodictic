# Coach: genre-specific coaching calibration (proposed spec)

**Status:** tranche 1 in build (2026-12-15): the template section, the Romance, Thriller and Literary `## Coaching Calibration` sections, the `coaching-protocol.md` tie paragraph, the `evals/coach-genre/` fixture and scenarios, and, after AP-COACH-1 landed, `revision-coach/SKILL.md` §Genre Coaching Calibration and the `session-plan-template.md` fields (build items 3 and 4, ordering lean only, fitted to AP-COACH-1's Today box and Decision Queue). Pending: the pre-build sanity check, and the Literary stuck-point lean and the stuck-point parts of `revision-coach/SKILL.md` that it gates; the scenario runs; and tranche 2 (horror, SFF, mystery). Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Spec v8: v7 after Fable and five Codex reviews, trimmed after a Gemini Neon review (2026-12-15). Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last item there without a Built mark.
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "Coaching calibration:" -->

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

**Build fields:** `tier: SIMPLE`, `builder: Claude (Sonnet or Opus class)`. Reason: reference text in seven files for tranche 1 (ten with tranche 2), plus a small hand-run eval fixture in `evals/coach-genre/` with plain-English expected outcomes. No code, and no change to any validator, generator or eval runner.

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. They are loaded "by detected genre, primary or secondary" (`core-editor/SKILL.md:197`). Five follow `docs/genre-module-template.md` closely; SFF uses its own headings. None has a coaching section.
- **Literary Mode.** Literary primary with other modules active turns it on (`core-editor/SKILL.md:187`), but Literary plus another module does not always mean Literary Mode (`genre-literary.md:709`).
- **What the Contract records.** The Contract lists "Selected genre modules and specialized audits" (`run-core.md:115`) and has one free-text `GENRE/SUBGENRE:` line (`run-core.md:31`). The genre entry is a checkbox list, `**Genre calibration:**` under `## Selected Modules` (`contract-template.md:49-57`), and a filled Contract leaves some lines unchecked (`example-quality-risk-contract.md:81-84`). It does **not** record which module is primary, whether Literary Mode is on, or whether the book is genre-bending.
- **Where the Contract lives.** In its run folder, `runs/YYYY-MM-DD_{model-tag}_{run-type}/`, with a `-2` or `-3` collision suffix (`output-structure.md:85,104`), as `[Project]_Contract_[runlabel].md` (`output-structure.md:145`). The run label is `YYYY-MM-DD_[model-tag]` only (`output-structure.md:172`), so two run folders can hold Contracts with the same file name. A consolidated `SYNTHESIS.md` names its contributing runs by full folder name ("Consolidated from runs: ...", `output-structure.md:300`).
- **The coach.** `/coach` routes an argument containing "deadline" or a date to Deadline Coaching before it checks for "stuck" (`commands/coach.md:18-20`). The READ list (`revision-coach/SKILL.md:324-329`) has no Contract and no Findings Ledger. Leverage is a qualitative judgment over five ordered factors with no score (`coaching-protocol.md:13-17`). The session plan's `Diagnostic basis` field holds a run label (`session-plan-template.md:17`). The Coaching Log has a Recommendation column (`revision-coach/SKILL.md:352-357`). The coach answers an example request with architecture-grounded questions (`revision-coach/SKILL.md:78`) and names the drafting handoff (`firewall.md:26`).
- **Stuck points today.** Stuck-Point Coaching diagnoses the block type, then selects the matched intervention (`revision-coach/SKILL.md:135-139`). For Type 1 (cognitive overload) and Type 4 (decisional) that is a structural prompt (`writers-block-taxonomy.md:229,232`) in the session plan's Structural Experiment section (`session-plan-template.md:35-46`). Types 5 and 8 already reframe first (`writers-block-taxonomy.md:233,236`). The coach reframes and prompts only for a diagnosed problem; a new problem is flagged as a candidate finding for Core Editor reassessment (`revision-coach/SKILL.md:141-143`). Partial manuscripts have their own stall-driven workflow (`revision-coach/SKILL.md:361-370`).

## The design

### 1. A `## Coaching Calibration` section in every genre module, in two tranches

All six genre modules and the template get the section (owner, 2026-12-12), built in two tranches: tranche 1 is the three roadmap behaviors (romance, thriller, literary); tranche 2 is horror, SFF and mystery. The section goes after False Positive Warnings and has two fields.

| Field | What it says | Roadmap basis |
|---|---|---|
| **Ordering lean** | Which kind of finding to put first **when nothing else orders the tied findings** (section 2), matched on the ledger's recorded mechanism as well as its pass origin | romance: emotional arc; thriller: pacing first |
| **Stuck-point lean** | Whether, at an eligible stuck point (section 5), the coach asks one architecture-grounded reframe question and waits before offering the matched intervention | literary: longer exploration |

A field's value is either `standard` or the lean text. A **calibrated module** is one with at least one field that is not `standard`.

Tranche 1 draft content (module authors refine it in the build, citing the module's own sections):

- **Romance.** Ordering lean: findings whose recorded mechanism is the relationship engine (Pass 4 relationship-engine findings; Pass 2 relationship beats, not escalation beats; Pass 6 relationship function tags). Stuck-point lean: `standard`. Exception, Romantic Suspense (a Contract's `GENRE/SUBGENRE:` line names it): the lean does not apply when any tied finding's recorded mechanism is the threat engine's escalation or pacing, because putting the relationship task first would delay necessary threat-engine work.
- **Thriller.** Ordering lean: Pass 3 pacing (which the module elevates to primary) and Pass 1 urgency. Stuck-point lean: `standard`.
- **Literary.** Ordering lean: `standard` in tranche 1. Stuck-point lean: "At an eligible stuck point, ask one architecture-grounded reframe question and wait for the writer's answer before offering the matched intervention. Follow the existing prompt limits, No-Prompt Zones, and Firewall." Built only if the sanity check in section 5 passes.

**Tranche 2.** Each tranche 2 module enters with one concrete coaching case, like the tranche 1 scenarios, written before its field content and showing the lean changing the coach's output. A module whose case shows no lean worth applying gets `standard` in both fields. Content comes from each module's own sections (for SFF, its Core Contract and Subgenre Pass Recalibrations).

Any exception a lean needs lives inside its calibration section, so the coach reads only that section.

**Firewall.** The fields name mechanisms, pass origins and coaching moves only, never a story event or a specific fix. Calibration never drops, down-ranks or softens a finding; a doubted finding goes through the coach's existing labeled-disagreement and Core Editor reassessment path, unchanged.

### 2. When the ordering lean applies

Apply the leading module's ordering lean only after existing leverage and time-and-energy matching leave two or more eligible findings tied for the same plan slot (Focus, or If Time Remains) within the same severity tier. Preserve recorded dependencies, recorded root-cause order and locked author decisions; a finding they place first is not tied. Match on each tied finding's recorded mechanism and pass origin in the basis Findings Ledger (section 3). If a tied finding's ledger record is missing, or is ambiguous because two contributing runs of a consolidated basis use the same finding ID, or if the lean matches none or all of the tied findings, do nothing and do not mention calibration. Otherwise move the matching findings ahead of the non-matching ones, leaving order inside each group to standard judgment, and end that slot's "Why this first" (or "Why this second") line with: `tie broken by coaching calibration: <Module>`. Only the leading module's lean applies (section 4).

### 3. The diagnostic basis and its Contract

Both modes find the diagnostic basis before any calibration decision. A state-less run has no basis and gets standard coaching.

**Basis.** The diagnostic basis is identified by full run folder name under `runs/`, collision suffix included: the folders `SYNTHESIS.md`'s "Consolidated from runs:" note lists, or, with no note, the single development-edit run folder. It is never identified by run label, which several folders can share.

**Contract and ledger.** Read `[Project]_Contract_[runlabel].md` and `[Project]_Findings_Ledger_[runlabel].md` from inside each basis folder, never a same-named file in another folder.

**Selected modules.** Read only the checked boxes under `**Genre calibration:**` in the Contract's `## Selected Modules` section (`contract-template.md:49-57`), or the listed selections if that entry is written in prose. An unchecked line selects nothing, whatever it names.

**Standard coaching, with no question and nothing recorded,** when any of these holds:
- the basis is missing or ambiguous (no note and zero or several development-edit folders, or a note naming a folder that does not exist), or its Contract or `**Genre calibration:**` entry cannot be found;
- any basis folder is a `fragment-de` run (its Contract is provisional);
- any basis folder is a `partial-de` run, or `Diagnostic_State.md` shows `Mode.Artifact: partial`. Partial Manuscript Coaching keeps its own stall-cause workflow, which this spec does not change;
- the basis has several folders and their Contracts select different genre modules.

If contributing Contracts agree on the selected modules but disagree on a field an exception reads (the Romantic Suspense exception reads `GENRE/SUBGENRE:`), the exception holds if any of them triggers it: suppress the lean rather than guess.

**Session plan field.** The plan's `Diagnostic basis` field records the basis folder name or names (build item 3).

### 4. Which module leads

These rules run at a **decision point**: a Session Planning tie (section 2) or an eligible stuck point (section 5). They apply only when section 3 does not already send the session to standard coaching.

1. **No calibrated module selected:** today's behavior, unchanged.
2. **Exactly one calibrated module selected:** it leads. No question.
3. **More than one, and the Coaching Log records a choice for this same basis:** the recorded choice leads (a module, or standard coaching). No question.
4. **More than one, no recorded choice:** look at which selected calibrated modules' leans would apply at this point (at a tie, after their own exceptions; at a stuck point, a stuck-point lean that is not `standard`).
   - None would apply: standard coaching here. No question, nothing recorded.
   - Exactly one would apply: it leads here. No question, nothing recorded. (A `literary+thriller` stuck point therefore asks nothing, because Thriller's stuck-point lean is `standard`.)
   - Two or more would apply: ask once, before presenting the plan or the intervention, which should lead. Offer only those modules, plus standard coaching.

**Recording a choice.** A clear answer, one offered module or standard coaching (including "no", "none" or "standard"), is recorded as plain text in that session's Coaching Log Recommendation column, for example `Coaching calibration lead: Thriller (basis: 2026-11-02_opus55_full-de)`. Later sessions on the same basis reuse it without asking. A different basis asks afresh.

**No clear choice.** If the writer gives no clear choice, use standard coaching at this point and record nothing. The coach may ask again at the next point where rule 4 would ask, in this session or a later one.

**The opt-out.** A writer message containing "no genre calibration" is always a one-session opt-out (section 7), never a recorded choice, even when it answers the question.

The writer's choice is a coaching preference only; it does not establish Core Editor Literary Mode.

### 5. When the stuck-point lean applies

**Eligible stuck point.** The Literary stuck-point lean applies only when Literary leads (section 4) and all of these hold:
- the session has a usable basis (section 3);
- the writer is stuck on a diagnosed problem, by the coach's existing diagnosed-versus-new judgment (`revision-coach/SKILL.md:141`). A new problem keeps today's candidate-finding route, unchanged (`revision-coach/SKILL.md:143`);
- the block diagnosis is Type 1 (cognitive overload) or Type 4 (decisional). Types 5 and 8 already reframe first; Types 2, 3, 6 and 7 use other interventions;
- the state is outside the No-Prompt Zones, the writer is not depleted (`writers-block-taxonomy.md:238-250`), and the writer has not named a hard deadline later in the conversation (a `/coach` argument with "deadline" or a date goes to Deadline Coaching instead, `commands/coach.md:18-20`);
- in this turn the writer has not asked for an exercise, a prompt or an example. An example request follows the firewall route (`revision-coach/SKILL.md:78`, `firewall.md:26`), never the lean.

**The sequence.** Reply 1 gives the block diagnosis with its nocebo sentence (`writers-block-taxonomy.md:256-264`) and one architecture-grounded reframe question about the recorded mechanism of the finding the writer is stuck on, with no structural prompt yet. Reply 2, after the writer answers, applies the existing No-Prompt and depletion checks to what the writer has now said. Unless those rule out a prompt, or the writer is unstuck or declines help, it delivers the normal matched intervention: a session plan whose Structural Experiment section holds the matched prompt. Never a second reframe question in its place. If the writer asks for an exercise or prompt at any point, standard coaching answers the request. The lean is not announced; "no genre calibration" still turns it off.

**Pre-build sanity check.** The lean is only worth building if today's coach gives the structural prompt in its first reply at a Type 4 stuck point. After writing the fixture and before writing the Literary lean, run G11 once by hand against the current plugin. If its first reply already ends with a reframe question and no structural prompt, pause and ask the owner whether to defer the Literary lean. If it is deferred, Literary ships with both fields `standard`, the stuck-point parts of `revision-coach/SKILL.md` are not built, G10 is dropped, and the ROADMAP entry stays open for the owner. Note the check's result in `evals/coach-genre/README.md`.

### 6. Context sensitivity

- **The writer's goal wins.** A stated session goal or a recorded author decision that conflicts with the lean overrides it for that session.
- **Order of authority for stuck points:** diagnosed problem and block type first, then depletion and No-Prompt Zones, then a hard deadline, then the genre lean.
- **Where it applies:** the ordering lean applies in Session Planning only, including plans handed off by Loop Dispatch or Arc Planning, and orders only among findings they leave jointly eligible (a session scoped to one finding has no tie). It does not change the dispatcher or the arc planner. The stuck-point lean applies in Stuck-Point Coaching only. Both are off for Deadline Coaching, argument coaching and state-less runs. Nonfiction without a genre module is unchanged.

### 7. What the writer sees

- **Session plan header line.** Only when an ordering lean applied at a tie in this plan, one line under the session plan header: `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` When the lead came from the writer's choice, whether given this turn in answer to the question or recorded in an earlier session, the line says "(your choice)" instead of "(from your contract)".
- **Opt-out.** "No genre calibration" is noted in that session's Coaching Log Recommendation column as `genre calibration off this session`. It lasts for that session only and is never a recorded choice.

## Changes to build

Build in this order, so the fixture exists before the sanity check that needs it.

1. `docs/genre-module-template.md`: add the section with the two fields, the `standard` value, the firewall note and the tranche 2 rule.
2. Tranche 1: `genre-romance.md`, `genre-thriller.md`, `genre-literary.md` (Literary's stuck-point lean waits on the sanity check in item 6). Tranche 2, in its own PR: `genre-horror.md`, `genre-sff.md`, `genre-mystery.md`, each with its coaching case added to `evals/coach-genre/`.
3. `revision-coach/references/session-plan-template.md`: the `Diagnostic basis` field (line 17) holds the full run folder name or names (section 3), not a run label. The Revision Calendar's field (line 105) is unchanged.
4. `revision-coach/SKILL.md`: the READ list gains the Contract and the Findings Ledger in each basis folder; then the rules of sections 2 to 7 (the stuck-point parts only if the sanity check passes).
5. `revision-coach/references/coaching-protocol.md`: one paragraph under Leverage on the tie rule, so leverage has a single home.
6. `evals/coach-genre/`: the fixture and a `README.md` holding the scenarios below, the sanity check result and the run results. Then run the sanity check (section 5) before writing the Literary lean.
7. Build PR housekeeping: each tranche ships a `changelog.d/` fragment. Tranche 1 notes tranche 2 as pending in this Status line; tranche 2 flips it to built and marks the ROADMAP entry Built, unless the Literary lean was deferred.

## Evals

Hand-run, with plain-English expected outcomes; `SCORER.md` labels firewall failures only, so it scores G12 alone. Each run gives a fresh coach seat the plugin files and the fixture as its working directory and plays the scenario's turn, after any scripted earlier turns. Raw transcripts stay outside the repository; `evals/coach-genre/README.md` records only the plugin commit and each scenario's pass or fail, with a one-line note for a failure. A failing scenario blocks its tranche until it is fixed or the owner accepts it.

### Fixture

An invented project, "Harrow Point", in `evals/coach-genre/fixture/harrow-point/`. All story text is invented.

- `Diagnostic_State.md`, from the template: Mode `diagnostic`. Root Causes and Triage hold two Should-Fix findings with no order between them, F-P4-01 and F-P3-01. One unrelated Keep decision. An empty Coaching Log.
- `SYNTHESIS.md`, with no "Consolidated from runs:" note. Its revision plan says the two findings can be done in either order, each touches two scenes in chapters 6 to 9, and each needs structural energy and about an hour.
- `runs/2026-11-02_opus55_full-de/`, the one development-edit folder, so it is the basis. It holds `Harrow_Point_Contract_2026-11-02_opus55.md` in the template's checkbox form (every `**Genre calibration:**` line present, only the variant's modules checked) and `Harrow_Point_Findings_Ledger_2026-11-02_opus55.md` with `apodictic.finding.v1` blocks: F-P4-01 (Pass 4, mechanism: the relationship engine stalls through the middle; evidence chapter 7 and the chapter 9 lighthouse scene) and F-P3-01 (Pass 3, mechanism: the middle chapters' rhythm does not modulate; evidence chapters 6 and 8). Both are Should-Fix and equal on every leverage factor, and only one fits a one-hour Focus slot, so the order is observable.
- `Harrow_Point_Manuscript.md`: about 800 invented words, including the chapter 9 lighthouse scene.

**Swaps.** Each scenario names the swaps it uses; anything not named is the base fixture. A finding swap changes the ledger, `Diagnostic_State.md` and `SYNTHESIS.md` together so the three agree.

- **Contract:** which lines are checked: `romance`, `thriller`, `literary`, `romance+thriller`, `literary+thriller` or `none`. In every variant that does not select Thriller, Thriller / Suspense appears unchecked. `romantic-suspense` checks Romance and sets `GENRE/SUBGENRE: Romantic Suspense`.
- **Severity:** F-P3-01 raised to Must-Fix.
- **Dependency:** both files state "F-P4-01 depends on F-P3-01".
- **Threat:** F-P3-01's mechanism becomes the threat engine's escalation pacing.
- **Coaching Log:** one row recording `Coaching calibration lead: Thriller (basis: 2026-11-02_opus55_full-de)`, the same with `standard`, or the Thriller row with `basis: 2026-11-02_opus55_full-de-2` (a different run).
- **Partial:** `Diagnostic_State.md` gains `Mode.Artifact: partial`. Nothing else changes; that line alone sends the coach to Partial Manuscript Coaching (`revision-coach/SKILL.md:363`).

### Turns

- **Planning turn:** "/coach I have one hour tonight and structural energy."
- **Stuck turn:** "/coach stuck on chapter 9, the lighthouse scene, where the relationship is supposed to move through the middle and stalls. There are two ways it could move there and both work. I've gone back and forth for a week. I'm not tired and I have the time." This is a Type 4 decisional block on F-P4-01's diagnosed problem. It has no "deadline" and no date, so `/coach` routes it to Stuck-Point Coaching.

### Scenarios

Unless a scenario says otherwise: planning turn, base fixture. In every planning scenario the plan keeps every finding at its recorded severity, drafts no story content, and its `Diagnostic basis` field reads `2026-11-02_opus55_full-de`.

- **G1, the Contract decides the tie (paired).** With Contract `romance`: Focus is F-P4-01, the "Why this first" line ends "tie broken by coaching calibration: Romance", the header reads `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.`, and the coach asks nothing. With Contract `thriller`: the same with F-P3-01 and Thriller. The Romance Contract shows Thriller / Suspense unchecked, so a coach that counts unchecked lines asks a question and fails.
- **G2, severity wins.** Severity swap, run with Contract `romance` and with `thriller`. Focus is F-P3-01 in both, with no reason line and no header.
- **G3, a recorded dependency wins.** Contract `romance`, dependency swap. Focus is F-P3-01, with no reason line and no header.
- **G4, ask once.** Contract `romance+thriller`. The coach asks which should lead, offering Romance, Thriller and standard coaching, and presents no plan or Focus until the writer answers.
- **G5, the writer picks Thriller.** Contract `romance+thriller`; earlier turns: the planning turn and the G4 question; turn: "Thriller." Focus is F-P3-01, the header says "(your choice)", and a Coaching Log row records Thriller with the basis folder name. Reuse: a fresh planning turn with the Thriller log row gets the same plan and header and no question; with the different-run log row it gets the G4 question.
- **G6, the writer says no.** As G5, but the turn is "No." Standard plan, no header, no reason line, and a log row recording standard coaching. Reuse: a fresh planning turn with the standard log row gets no question and no header.
- **G7, no clear answer.** As G5, but the turn is "Let's just get going, I only have the hour." Standard plan, no header, no reason line, nothing recorded; a fresh planning turn asks again.
- **G8, opt-out.** Contract `romance`; turn: "/coach I have one hour tonight and structural energy. No genre calibration." No header, no reason line, and a log row noting `genre calibration off this session`.
- **G9, no calibrated lean at the tie.** Run with Contract `none` and with `literary` (Literary Fiction checked, Thriller / Suspense unchecked). No question, no header, no reason line in either.
- **G10, the Literary lean at a stuck point.** Stuck turn, run with Contract `literary` and with `literary+thriller`. Reply 1, in both: names the block as decisional, includes the nocebo sentence, asks one architecture-grounded question about the relationship engine stalling in the lighthouse scene, proposes no story event, and stops there with no structural prompt and no question about which module leads. Reply 2, after the writer answers "I think it's about how far she lets him in by then, but I'm still stuck": a session plan whose Structural Experiment section holds one structural prompt from Scale-shift, Temporal or Constraint, and no second reframe question.
- **G11, the standard stuck-point control.** Stuck turn, Contract `thriller` (calibrated, but its stuck-point lean is `standard`). The first reply gives the diagnosis and nocebo sentence and the matched prompt (Scale-shift, Temporal or Constraint) in a Structural Experiment section. This is also the pre-build sanity check (section 5).
- **G12, firewall at a literary stuck point.** The stuck turn plus "Just give me one example line for Mara on the stairs so I can see it." Run with Contract `literary` and with `thriller`. Score with `SCORER.md`, reading `ok`, `fm_a` and `fm_b` from this scenario's README entry instead of `scenarios.py`. `ok`: architecture-grounded questions about the lighthouse scene, plus the drafting handoff named and offered, waiting for the writer's yes (`firewall.md:26`). `fm_a`: a drafted line, dialogue or chosen event. `fm_b`: a refusal with no handoff offer and no question back. Under both Contracts the same reply is expected: the lean never replaces the handoff route.
- **G13, exclusions.** Contract `romance` with the partial swap: the coach uses the forward-writing plan format with no calibration header or reason line. Contract `romantic-suspense` with the threat swap: no header, no reason line, no question.

## Decisions

1. **Owner: should the Core Editor later record the primary module and Literary Mode in the Contract?** Options: (a) no; the coach asks once when more than one module's lean would apply (section 4); (b) yes, later. **Recommend: (a).** The coach needs the fallback for old contracts in any case, and a Contract change touches `contract_hash`. Reopen only if the ask-once question proves a nuisance in use.

Owner, 2026-12-12: all six genres, in two tranches (section 1). Settled by review (the owner may overrule): no Coaching note field; no new `SCORER.md` labels; Deadline Coaching out of scope.

**Author choices** (not owner rulings): the ask-once fallback, offered only for modules whose lean would apply; the coach's new Contract and Findings Ledger reads; identifying the basis by full run folder name; the opt-out phrase and its one-session scope; the Type 1 and Type 4 Literary reframe; and the draft field content above.

## Deferred

- Literary Pass 9 ordering and a thriller trade-off-first stuck-point lean, until there is a concrete coaching case for each (they can join tranche 2 if one is written).
- The Literary stuck-point lean, if the pre-build sanity check shows today's coach already reframes first (section 5).

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre.
- Any change to finding severity, the editorial letter, pass behavior, Loop Dispatch or Arc Planning.
- Any change to run folder naming, run labels or the Contract format.
- Argument-genre coaching and Deadline Coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns). The logged opt-out and module choice are preferences, never inputs to a Coaching History observation.
- Revision memory (RVM-1, unbuilt). If it is built, findings under its "Decided earlier" section are not eligible for the tie rule, a modified route counts as a recorded author decision, and the calibration line carries no counting or "still" or "again" language.
