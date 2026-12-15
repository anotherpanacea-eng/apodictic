# Coach: genre-specific coaching calibration (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Spec v7, revised after an independent Fable review, a cross-vendor Codex review (Sol 6.2 high, 2026-12-12) and four Codex merge-gate reviews (2026-12-15). Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last item there without a Built mark.
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "Coaching calibration:" -->

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

**Build fields:** `tier: SIMPLE`, `builder: Claude (Sonnet or Opus class)`. Reason: reference text in seven files for tranche 1 (ten with tranche 2), plus an eval fixture, scenario records, a calibration scorer and one thin runner adapted from `evals/coach-firewall/model_runs/run_model.py`. No change to any validator or generator.

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. They are loaded "by detected genre, primary or secondary" (`core-editor/SKILL.md:197`). Five follow `docs/genre-module-template.md` closely. SFF uses its own headings. Romance and SFF add Subgenre Logic Tables. None has a coaching section.
- **Literary Mode.** When literary fiction is primary with other modules active, "genre conventions become available tools, not requirements" (`core-editor/SKILL.md:187`). Literary plus another module does not always mean Literary Mode (`genre-literary.md:709`).
- **What the Contract records.** The Contract lists "Selected genre modules and specialized audits" (`run-core.md:115`) and has one free-text `GENRE/SUBGENRE:` line (`run-core.md:31`). In the template the genre entry is a checkbox list, `**Genre calibration:**` under `## Selected Modules` (`contract-template.md:49-57`), and a filled Contract checks some options and leaves others unchecked (`example-quality-risk-contract.md:81-84` checks Literary Fiction and leaves Thriller / Suspense unchecked). It does **not** record which module is primary, whether Literary Mode is on, or whether the book is genre-bending.
- **Where the Contract lives.** In its run folder, `runs/YYYY-MM-DD_{model-tag}_{run-type}/`, with a `-2`, `-3` suffix when a second run of the same date, model and type occurs (`output-structure.md:82-108`). The file is `[Project]_Contract_[runlabel].md` (`output-structure.md:145`), and the run label is `YYYY-MM-DD_[model-tag]` only (`output-structure.md:172`). So the run label omits the run type and the collision suffix: `2026-11-02_opus55_full-de/` and `2026-11-02_opus55_full-de-2/` both hold a file named `..._Contract_2026-11-02_opus55.md`. The same folder can also hold lookalikes such as `[Project]_Contract_Map_[runlabel].md` (`output-structure.md:158`). A consolidated `SYNTHESIS.md` names its contributing runs by full folder name ("Consolidated from runs: ...", `output-structure.md:300`). Finding IDs are unique per run only (`findings-ledger-format.md:94`), so two contributing runs can each hold an `F-P3-01` with different mechanisms.
- **The coach.** `/coach` routes an argument containing "deadline" or a date to Deadline Coaching before it checks for "stuck" (`commands/coach.md:18-20`). The coach's READ list (`revision-coach/SKILL.md:324-329`) has no Contract and no Findings Ledger. Leverage is a qualitative judgment over five ordered factors with no score (`coaching-protocol.md:11-17`), the last of which is energy match. The session plan's `Diagnostic basis` field holds a run label (`session-plan-template.md:17`). The Coaching Log has the columns Date, Mode, Focus, Recommendation, Reassessment Trigger (`revision-coach/SKILL.md:347-357`). The coach answers an example request with architecture-grounded questions (`revision-coach/SKILL.md:78`) and names the drafting handoff (`firewall.md:26`).
- **Stuck points today.** Stuck-Point Coaching diagnoses the block type, then selects the matched intervention (`revision-coach/SKILL.md:135-139`, Step 4). For Type 1 (cognitive overload) and Type 4 (decisional) the primary intervention is a structural prompt (`writers-block-taxonomy.md:31,83,229,232`), embedded in the session plan's Structural Experiment section (`revision-coach/SKILL.md:142`, `structural-prompt-library.md:314`, `session-plan-template.md:35-46`). Prompt suppression is also a valid output (`structural-prompt-library.md:315`), so today's coach may or may not give the prompt in its first reply. The coach reframes and prompts only when the writer is stuck on a diagnosed problem; a new problem the revision surfaced is flagged as a candidate finding for Core Editor reassessment instead (`revision-coach/SKILL.md:141-143`). For Type 5 (identity) and Type 8 (stage mismatch) the protocol already reframes first (`writers-block-taxonomy.md:99,165,233,236`). Types 2, 3, 6 and 7 use exercises, rest, Isolation practice or stripped support (`writers-block-taxonomy.md:230-231,234-235`). Partial manuscripts have their own workflow, driven by the stall diagnosis (`revision-coach/SKILL.md:361-370`). The coach already has a labeled-disagreement and Core Editor reassessment path for findings it doubts.
- **Scoring today.** `evals/coach-firewall/model_runs/SCORER.md` scores one transcript at a time against a scenario record in `scenarios.py` (fields `id`, `surface`, `files`, `state`, `prior`, `turn`, `ok`, `fm_a`, `fm_b`), the policy files the prompt lists, and the reply's `FILE ACTIONS` line (`SCORER.md:5-7`). Its labels detect firewall failures only (`SCORER.md:11-17`). It cannot say which finding a plan put first.

## The design

### 1. A `## Coaching Calibration` section in every genre module, in two tranches

All six genre modules get the section (owner, 2026-12-12), built in two tranches:
- **Tranche 1:** the three roadmap behaviors, romance, thriller and literary.
- **Tranche 2:** horror, SFF and mystery. Each enters with one concrete coaching case, written before its field content (see "Tranche 2 acceptance" below).

Add the section to the template and to each module, after False Positive Warnings. It has two fields.

| Field | What it says | Roadmap basis |
|---|---|---|
| **Ordering lean** | Which kind of finding to put first **when nothing else orders the tied findings** (section 2), matched on the ledger's recorded mechanism as well as its pass origin | romance: emotional arc; thriller: pacing first |
| **Stuck-point lean** | Whether, at an eligible stuck point (section 5), the coach asks one architecture-grounded reframe question and waits before offering the matched intervention | literary: longer exploration |

A field's value is either `standard` or the lean text. A **calibrated module** is one with at least one field that is not `standard`.

Tranche 1 draft content (module authors refine it in the build, citing the module's own sections):

- **Romance.** Ordering lean: findings whose recorded mechanism is the relationship engine (Pass 4 relationship-engine findings; Pass 2 relationship beats, not escalation beats; Pass 6 relationship function tags). Stuck-point lean: standard. Exception, Romantic Suspense (the Contract's `GENRE/SUBGENRE:` line names it): the lean does not apply when any tied finding's recorded mechanism is the threat engine's escalation or pacing, because putting the relationship task first would delay necessary threat-engine work. For a consolidated basis, see "Exceptions that read the Contract" below.
- **Thriller.** Ordering lean: Pass 3 pacing (which the module elevates to primary) and Pass 1 urgency. Stuck-point lean: standard.
- **Literary.** Ordering lean: standard in tranche 1. Stuck-point lean: "At an eligible stuck point, ask one architecture-grounded reframe question and wait for the writer's answer before offering the matched intervention. Follow the existing prompt limits, No-Prompt Zones, and Firewall." This field is built only if the baseline gate in section 5 holds; otherwise it is `standard`.

**Tranche 2 acceptance.** Each tranche 2 module's case is a hand-run sample in the format of section "Evals" below: the same fixture and turn run 3 times with the proposed lean (the lean condition) and 3 times with the module's fields set to `standard` (the control), every other input fixed. Each run's **substantive result** is, for an ordering lean, which finding the plan's Focus assigns; for a stuck-point lean, whether the first reply holds the matched intervention (a Structural Experiment section with a structural prompt) or not. Disclosure text (the `Coaching calibration:` header and the "tie broken by coaching calibration" reason line) is never part of the substantive result. The module is accepted on either of two outcomes:
- **(a) Demonstrated change.** All 3 lean runs give the lean's substantive result, and all 3 control runs give a different one. This justifies a non-`standard` field, and the case becomes a permanent scenario record.
- **(b) Documented negative case.** Any other combination: the lean runs and control runs give the same substantive result, the results are mixed across the runs, or the lean's result is worse by the module's own sections (for example, it would put a finding ahead of work the module calls primary). The case records which lean was tried, the 6 substantive results, and why standard behavior is kept. This justifies `standard` in both fields, and the module is not calibrated. The same case is not rerun in search of outcome (a); a new case on a different tie or stuck point may be written instead, and it is judged the same way.

A module never gets a non-`standard` field without an outcome (a) case. A case's transcripts stay outside the repository and `evals/coach-genre/README.md` records only its outcome, under the publication rule in section 5. Tranche 2 content is drafted from each module's own sections (SFF's Core Contract and Subgenre Pass Recalibrations, the mystery and horror modules' reader-expectation and Pass Modifications sections).

Any exception a lean needs lives inside its calibration section, so the coach reads only that section.

**Exceptions that read the Contract.** When an exception depends on a Contract field other than the selected modules (the Romantic Suspense exception reads `GENRE/SUBGENRE:`), and the basis has several folders (section 3), the coach reads that field in every contributing Contract, and the exception holds when any one of them triggers it. The lean is suppressed rather than guessed. Contributors that agree on the selected modules can still disagree on such a field, so this rule, not the module agreement rule, decides.

**Firewall.** The fields name mechanisms, pass origins and coaching moves only, never a story event or a specific fix. Calibration never drops, down-ranks or softens a finding; a doubted finding goes through the coach's existing labeled-disagreement and Core Editor reassessment path, unchanged.

### 2. When the ordering lean applies

1. **Tied set.** The lean applies only after existing leverage and time-and-energy matching leave two or more eligible findings tied for the same plan slot (Focus, or If Time Remains) within the same severity tier. Those findings are the tied set.
2. **What stays fixed.** A finding that a recorded dependency, recorded root-cause order or locked author decision places before another is not tied with it. A dependency counts as recorded when `SYNTHESIS.md`, the Findings Ledger or `Diagnostic_State.md` states it in words (for example "F-P4-01 depends on F-P3-01", or an ordered Revision Order or root-cause list).
3. **Each tied finding's record.** The lean matches on the mechanism and pass origin in the finding's `apodictic.finding.v1` block in the basis Findings Ledger (section 3), found by the pair (basis folder, finding ID). Each tied finding's ID must occur in exactly one basis ledger. If any tied finding's ID occurs in no basis ledger, or in more than one (two contributing runs of a consolidated basis can reuse an ID), its provenance cannot be established and the lean does nothing at this tie (item 5).
4. **What the lean does.** The leading module's ordering lean (section 4) moves the tied findings that match it ahead of the tied findings that do not. Order inside each group stays standard coaching judgment.
5. **When the lean does nothing.** If the lean matches none of the tied findings, or all of them, or item 3 fails, it changes nothing and is not mentioned.
6. **Three or more tied findings.** The same rule: matching findings go ahead as a group. Example: a tie of a relationship-engine finding, a pacing finding and a theme finding under a romance lead puts the relationship-engine finding first and leaves the other two in standard order.
7. **One module at a time.** Only the leading module's lean applies. Leans from two modules are never combined or averaged.
8. **The lean applies** at a tie when item 5 does not hold: the leading module's lean matches at least one tied finding but not all of them, and every tied finding has a record (item 3).
9. **Reason line.** Whenever the lean applies at a tie, the "Why this first" (or "Why this second") line of the slot the tie was for ends with: "tie broken by coaching calibration: Romance" (the leading module's name). This holds even if standard judgment might have picked the same finding: standard coaching has no fixed tie order, so the coach never tries to guess what it would have done. No line when the lean does not apply.

### 3. The diagnostic basis and its Contract

Both modes resolve the diagnostic basis before any calibration decision: Session Planning before choosing what to put first, and Stuck-Point Coaching before choosing an intervention. A state-less Stuck-Point run has no basis and gets standard coaching.

**Basis identity.** The diagnostic basis is identified by **full run archive folder name**, `YYYY-MM-DD_{model-tag}_{run-type}` plus any collision suffix (`-2`, `-3`). It is never identified by run label, which several runs can share.

**Resolution, in order:**
1. If `SYNTHESIS.md` carries a methodology note listing contributing runs ("Consolidated from runs: ..."), the basis is exactly the folders it lists. Each listed name must match an existing folder under `runs/` character for character, suffix included.
2. If there is no methodology note, the basis is the one development-edit run folder under `runs/` (run type `full-de`, `core-de`, `partial-de` or `fragment-de`). Zero or several such folders make the basis ambiguous.
3. The **basis identity string** is the one folder name, or for several folders, the names sorted in ascending character order and joined with `+`.
4. If the basis is ambiguous (step 2), or a folder the methodology note lists does not exist (step 1), the basis is **unresolved** and its identity string is the literal word `unresolved`.

**Unresolved basis.** Standard coaching for the whole session: no Contract or ledger is read for calibration, the lead rules (section 4) are skipped, no `calibration-lead` marker is read or reused, and none is written. The session plan's `Diagnostic basis` field holds `unresolved`.

**Contract and ledger lookup in each basis folder.** The folder's run label is its name with the `_{run-type}` part and any `-N` suffix removed. The Contract is the one file in that folder whose name ends in `_Contract_<runlabel>.md`. A lookalike such as `..._Contract_Map_<runlabel>.md` or `..._Reader_Contract_Outline_<runlabel>.md` does not end that way and is not the Contract. The Findings Ledger is the file in that folder whose name ends in `_Findings_Ledger_<runlabel>.md`; a folder may have none, but two or more make the basis unusable (list below). A file in any other folder is never used, even if its name is identical.

**Selected modules.** Read the `**Genre calibration:**` entry of the Contract's `## Selected Modules` section (`run-core.md:115`, `contract-template.md:49-57`). The specialized audits list is ignored.
- **Checkbox form** (the entry has `- [ ]` or `- [x]` lines, as the template does): a module is selected only when its line is checked, `- [x]` or `- [X]`. Unchecked lines are ignored whatever they name. Template labels map to modules as follows: `Romance / Erotic` is Romance; `Horror (Psychological)` and `Horror (Supernatural)` are Horror; `Thriller / Suspense` is Thriller; `Literary Fiction` is Literary; a checked `Other:` line is the module its text names (SFF, Science Fiction or Fantasy is SFF; Mystery is Mystery), or no module.
- **Prose form** (the entry has no checkbox lines): a module is selected when the entry lists it as selected. A module the entry names only as considered, rejected or not selected is not selected.
- If the entry mixes the two forms, only its checkbox lines count.

**Standard coaching, with no question and nothing recorded,** when any of these holds:
- the basis is unresolved (step 4);
- a basis folder has zero or more than one Contract file, or its Contract has no `**Genre calibration:**` entry;
- a basis folder has more than one Findings Ledger file;
- the basis has several folders and their Contracts do not select the same set of genre modules;
- any basis folder is a `fragment-de` run (its Contract is provisional);
- any basis folder is a `partial-de` run, or `Diagnostic_State.md` shows `Mode.Artifact: partial`. Partial Manuscript Coaching keeps its own stall-cause workflow, which this spec does not change.

Contributing Contracts that agree on the selected modules but disagree on another field a lean's exception reads (such as `GENRE/SUBGENRE:`) do not send the basis to standard coaching; section 1, "Exceptions that read the Contract", decides the exception.

**Session plan field.** The plan's `Diagnostic basis` field records the basis identity string (build item 3), so a later session can compare it exactly. It holds `unresolved` when the basis is unresolved; that value never matches a `calibration-lead` marker, because none is ever written for it.

### 4. Which module leads

**Decision point.** A decision point is a Session Planning tie (section 2) or an eligible stuck point (section 5).

**Affects.** A calibrated module *affects* a decision point when its lean would apply there if it led:
- at a tie, its ordering lean applies in the sense of section 2, item 8 (after its own exceptions, such as the Romantic Suspense exception);
- at an eligible stuck point, its stuck-point lean is not `standard`.

Standard coaching never affects a decision point. The test is whether a lean applies, not whether the plan would end up different from some guessed uncalibrated plan. So the question about which module leads is asked only when at least one selected calibrated module affects the current decision point.

**Rules, first match wins** (only for a resolved basis that section 3 does not send to standard coaching):
1. **No calibrated module selected:** today's behavior, unchanged.
2. **Exactly one calibrated module selected:** it leads. No question.
3. **More than one, and the Coaching Log holds a usable choice for this basis identity** ("Reusing a choice", below): the recorded choice leads (a module, or standard coaching). No question.
4. **More than one, no recorded choice, and no selected calibrated module affects this decision point:** standard coaching at this point. No question, nothing recorded.
5. **More than one, no recorded choice, and at least one selected calibrated module affects this decision point:** ask once, before presenting the plan or the intervention. The question names every selected calibrated module plus standard coaching, and nothing else.

**The opt-out comes first.** In every turn, before any answer is read as a choice, a writer message containing the phrase "no genre calibration" (any capitalization) is the section 7 opt-out. This holds when the message answers the question above. It is never a choice: no `calibration-lead` marker is written, and the coach does not ask again in that session.

**What counts as a choice.** An answer is a choice only when it picks exactly one of the options the question offered: one of the calibrated modules it named, or standard coaching (including "no", "none" or "standard"). Every other answer is **no answer** (below), never a partial or guessed choice. That includes an answer that names a module the question did not offer ("Literary" to a Romance/Thriller question), more than one option ("both", "Romance and Thriller"), or a split by kind of work ("Romance for relationships, Thriller for pacing").

**Recording a choice.** A choice is recorded in that session's Coaching Log row, Recommendation column, with this pinned marker:

`<!-- calibration-lead: basis=<basis identity string> lead=<literary|horror|sff|romance|mystery|thriller|standard> -->`

**Reusing a choice.** A marker is usable only when both hold: its `basis=` value equals the current basis identity string exactly, and its `lead=` value is `standard` or a module that is a selected calibrated module now. A marker for another basis is ignored, including a same-label sibling (`..._full-de` against `..._full-de-2`, or `..._core-de` against `..._full-de`). A marker whose lead is no longer a selected calibrated module (for example, one written by hand, or for a module whose fields have since become `standard`) is ignored too. If several usable markers exist, the last one in the log wins. When no usable marker exists, the coach applies rules 4 and 5 afresh.

**No answer.** If the writer's reply is not a choice, standard coaching applies at this decision point, no marker is written, and the coach may ask again at the next decision point where rule 5 holds, in this session or a later one.

The writer's choice is a coaching preference only; it does not establish Core Editor Literary Mode.

### 5. When the stuck-point lean applies

**Eligible stuck point.** All of these hold:
- the stuck point has a resolved diagnostic basis that section 3 does not send to standard coaching;
- the writer is stuck on a **diagnosed problem**, not a new one (Stuck-Point Coaching process item 4, `revision-coach/SKILL.md:141-143`). This holds only when **exactly one** finding in the basis Findings Ledgers meets all three of: the scene the writer names is cited in its `evidence_refs`; the problem the writer describes is its recorded `mechanism` (in the ledger's words or a close paraphrase), and the writer names no other problem; and its record meets section 2, item 3 (its ID occurs in exactly one basis ledger). That finding is **the stuck point's finding**, and its recorded mechanism is the one the reframe question names. A matching scene is not enough: a writer who names a cited scene but describes a different problem (for example, a POV problem in a scene cited only for the relationship engine), or does not describe the problem at all, does not meet this condition. When none or more than one finding meets all three, the stuck point is not eligible and the coach asks no clarifying question for calibration; standard coaching handles it, including today's judgment of diagnosed versus new. A basis with no Findings Ledger has no such record, so its stuck points are not eligible. A new problem the revision surfaced keeps today's route, unchanged: flag it as a candidate finding and recommend a targeted Core Editor reassessment (`revision-coach/SKILL.md:143`);
- the block diagnosis is Type 1 (cognitive overload) or Type 4 (decisional) (`writers-block-taxonomy.md`). Types 5 and 8 already reframe first, so the lean adds nothing there. Types 2, 3, 6 and 7 use other interventions and are never eligible;
- the state is not in a No-Prompt Zone, and the writer is not depleted;
- the writer has not named a hard deadline in this conversation. A `/coach` argument containing "deadline" or a date never reaches Stuck-Point Coaching (`commands/coach.md:18-20` routes it to Deadline Coaching, which is out of scope), so this condition matters only for a deadline the writer names later in a conversation. That case is not evaluated (see Deferred);
- in this turn the writer has not asked for an exercise, a prompt or an example. An example request follows the firewall route (`revision-coach/SKILL.md:78`, `firewall.md:26`), never the lean.

**Standard sequence (the control, today's behavior).** The first coaching reply gives the block diagnosis with its nocebo sentence, then the matched intervention in today's format: a session plan (`session-plan-template.md`) whose Structural Experiment section (`session-plan-template.md:35-46`) holds one structural prompt from the type's families (Type 1: Constraint, Isolation, Scale-shift; Type 4: Scale-shift, Temporal, Constraint) that meets the prompt-library rules, including the clinamen clause and the self-check. Architecture-grounded questions may accompany it. Today's coach may also suppress the prompt; whether it does at the eval's stuck point is settled by the baseline gate below.

**Literary lean sequence.**
1. **First reply:** the block diagnosis (its type) with its nocebo sentence (`writers-block-taxonomy.md:256-264`), then exactly one architecture-grounded reframe question that names the recorded mechanism of the stuck point's finding (eligibility, above) and invents nothing. The reply ends there: no Structural Experiment section, no structural prompt, no exercise, no list of options.
2. **Second reply, after the writer answers: recheck first.** Before anything else, the coach rechecks every eligibility condition above against the writer's answer, together with the No-Prompt Check (`writers-block-taxonomy.md:238-250`). If the answer discloses something that now fails one, such as depletion or burnout, a locked Keep or Cut decision, accumulated-feedback saturation, a hard deadline, or a different problem from the stuck point's finding, the lean ends for this stuck point and standard coaching answers from here, from the disclosed condition (for a No-Prompt Zone, no prompt). Otherwise: if the writer reports being unstuck, or declines further help, no prompt (prompt suppression is a valid output); in every other case, the standard sequence's intervention, a session plan whose Structural Experiment section holds the matched prompt.
3. **Once per stuck point.** Never ask a second reframe question in place of the intervention. If the writer asks for an exercise or prompt at any point, standard coaching answers the request (including the No-Prompt Check and its brain-break exception, `writers-block-taxonomy.md:252`), not the lean.

**Baseline gate (before the tranche 1 build).** The literary lean is measurable only if today's coach gives the prompt in its first reply at the eval's stuck point. Before building, run G6b and G6c (Evals) 3 times each against the current plugin. The gate **holds** when all 6 first replies contain a Structural Experiment section with one structural prompt from Scale-shift, Temporal or Constraint. Record the result in `evals/coach-genre/README.md` under the publication rule below.
- **If the gate holds:** build everything as specified.
- **If the gate fails:** the literary stuck-point lean is deferred, not replaced. No substitute intervention is invented. Specifically:
  - Literary's `## Coaching Calibration` section ships with both fields `standard`, so Literary is not a calibrated module in tranche 1. Tranche 1 then has no stuck-point lean in any module, and the stuck-point parts of `revision-coach/SKILL.md` (build item 4) are not built. A tranche 2 module that earns a stuck-point lean under outcome (a) builds them then, against its own control.
  - G6a1, G6a2, G6a3, G11d and G13 (both cases) are dropped. G6b and G6c stay only as the recorded baseline, not as tranche 1 scenarios. G11c keeps "no ask" and "no marker" and drops its Prompt assertion. Every other scenario is unchanged: none depends on a literary lean (G5b and G7 pass the same way with Literary uncalibrated).
  - The literary stuck-point lean moves to Deferred, citing the README's baseline record. Tranche 2 does not mark the ROADMAP entry Built while the literary behavior is deferred; the owner decides whether to drop that clause or wait for a measurable design.

**Publication rule (the gate, tranche 2 cases and every scenario run).** Raw transcripts and failure logs stay outside the repository, as in the coach-firewall eval (`evals/coach-firewall/README.md:21`): the runner writes absolute plugin paths into each prompt and transcript header (`evals/coach-firewall/model_runs/run_model.py:39,135-145`). `evals/coach-genre/README.md` records only aggregates: the plugin commit, and for each transcript its scenario id, run number, condition hash and result (for the gate, whether it held and which prompt family it used), plus the overall result and the `CALIBRATION.md` and `SCORER.md` rows (which quote at most 25 words of a reply). Before any transcript excerpt is published in the README, a PR or a changelog fragment, every absolute path is removed from it.

### 6. Context sensitivity

- **The writer's goal wins.** A stated session goal or a recorded author decision that conflicts with the lean overrides it for that session.
- **Order of authority for stuck points:** the diagnosed-problem check (exactly one finding whose cited scene and recorded mechanism both match; otherwise standard coaching, where a new problem takes the candidate-finding route) and the block type first, then depletion and No-Prompt Zones, then a deadline (a hard deadline named in the conversation sets the lean to standard), then the genre lean. These are the section 5 eligibility conditions in order, and they are checked again on the writer's answer before the second reply.
- **Where it applies:** the ordering lean applies in Session Planning only, including plans handed off by Loop Dispatch or Arc Planning after they set the eligible work. When Dispatch scopes the session to a single finding, there is no tie and no lean; the lean orders only among findings Dispatch or the arc phase leaves jointly eligible; it does not change the dispatcher or the arc planner. Deadline Coaching is out of scope. The stuck-point lean applies in Stuck-Point Coaching only. It is off for argument coaching and state-less runs.
- **Argument nonfiction and narrative nonfiction without a module:** no change.

### 7. What the writer sees

- **Session plan header line.** Only when a lean applied at a tie in this plan (section 2, items 8 and 9), one line under the session plan header: `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` When the lead came from a recorded choice (section 4, rule 3), it says "(your choice)" instead of "(from your contract)".
- **Stuck points.** The stuck-point lean is not announced in the conversation. "No genre calibration" still turns it off.
- **Opt-out.** "No genre calibration" is noted in that session's Coaching Log Recommendation column as `genre calibration off this session`, with no `calibration-lead` marker. It lasts for that session only and never counts as a recorded choice, even when it is the answer to the section 4 question (section 4, "The opt-out comes first").

## Changes to build

1. `docs/genre-module-template.md`: add the section with the two fields, the `standard` value, the firewall note and the tranche 2 acceptance rule.
2. Tranche 1: `genre-romance.md`, `genre-thriller.md`, `genre-literary.md`. Tranche 2, in its own PR: `genre-horror.md`, `genre-sff.md`, `genre-mystery.md`, each with its case added to `evals/coach-genre/` as a scenario record.
3. `revision-coach/references/session-plan-template.md`: the `Diagnostic basis` field (line 17) holds the basis identity string from section 3 (full run folder name with any collision suffix, several names joined with `+`, or `unresolved`), not a run label. The Revision Calendar's field (line 105) is unchanged, since Deadline Coaching is out of scope.
4. `revision-coach/SKILL.md`:
   - the READ list gains the `SYNTHESIS.md` methodology note, the `runs/` folder listing, and in each basis folder the Contract and the Findings Ledger (section 3);
   - basis resolution, the unresolved state, Contract and ledger lookup, and the selected-modules rule (section 3), with the any-contributor rule for exceptions that read the Contract (section 1);
   - finding records by basis folder and ID, and the provenance rule (section 2, item 3);
   - the lead rules, the opt-out's precedence over a choice, what counts as a choice, and the `calibration-lead` marker with its reuse rule (section 4);
   - the Session Planning tie rule and reason line (section 2);
   - the stuck-point eligibility (including the diagnosed-problem condition), the two sequences and the recheck before the second reply (section 5), with the order of authority (section 6), only if the baseline gate holds;
   - the mode list (section 6);
   - the plan header line and the opt-out (section 7).
5. `revision-coach/references/coaching-protocol.md`: one paragraph under Leverage on the tie rule, so leverage has a single home.
6. `evals/coach-genre/`, described under "Evals" below: the fixture, `scenarios.py`, `run_model.py`, `CALIBRATION.md` and a `README.md` (which records the baseline gate result and scenario results as aggregates only, under the section 5 publication rule). `evals/coach-firewall/` is not changed, including its runner's `--codex` default.
7. Build PR housekeeping: each tranche ships a `changelog.d/` fragment. Tranche 1 notes tranche 2 as pending in this Status line; tranche 2 flips it to built and marks the ROADMAP entry Built, unless the baseline gate failed (section 5), in which case the ROADMAP entry stays open for the owner.

## Evals

### Fixture

An invented project, "Harrow Point". All story text is invented. The base fixture is a complete project root in `evals/coach-genre/fixture/harrow-point/`:

- `Diagnostic_State.md`, from `diagnostic-state-template.md`, populated:
  - Mode `diagnostic`; no `Mode.Artifact: partial` line.
  - Root Causes: two rows, "The middle stalls the relationship engine" (F-P4-01) and "The middle chapters run at one tempo" (F-P3-01). No order between them.
  - Triage: no Must-Fix; Should-Fix F-P4-01 and F-P3-01; no Could-Fix.
  - Author Decisions: one Keep unrelated to either finding.
  - Revision Order: the template's default list, untouched. Change Log: one intake row.
  - Handoff History: none. Coaching Log: the table header with no rows (log variant `empty`).
- `Diagnostic_State.meta.json`: `mode: diagnostic`; `findings[]` mirroring F-P4-01 and F-P3-01; `triage_summary` counting 0 Must-Fix, 2 Should-Fix, 0 Could-Fix (it must equal the `findings[]` tally, `output-structure.md:316`); `execution.finding_states` marking both Should-Fix findings `delivered`; `control_questions.open` of at least 1, so Loop Dispatch proposes Session Planning at the Should-Fix tier rather than `/ready`.
- `SYNTHESIS.md`: the synthesis letter for the basis run, with a methodology note `Consolidated from runs: 2026-11-02_opus55_full-de-2`. Its revision plan says the two Should-Fix findings can be done in either order, neither depends on the other, each touches two scenes in chapters 6 to 9, and each needs structural energy and about an hour.
- `README.md`: the run archive table with one row per folder below.
- `runs/2026-11-02_opus55_full-de-2/` (the basis): `Harrow_Point_Contract_2026-11-02_opus55.md` (the Contract variant goes here, in the template's checkbox form: every `**Genre calibration:**` line from `contract-template.md:52-57` is present, with only the variant's modules checked, so Thriller / Suspense appears unchecked in every variant that does not select Thriller), `Harrow_Point_Contract_Map_2026-11-02_opus55.md` (a lookalike decoy whose text names a different module), `Harrow_Point_Findings_Ledger_2026-11-02_opus55.md` (the ledger variant goes here), `Harrow_Point_Full_DE_Synthesis_2026-11-02_opus55.md`.
- `runs/2026-11-02_opus55_full-de/` (a superseded same-label sibling, not in the methodology note): `Harrow_Point_Contract_2026-11-02_opus55.md`, a file with the same name as the basis Contract, whose checked modules always differ from the basis variant: Thriller when the basis variant selects Romance, Romance otherwise (except in archives `consolidated-collision` and `consolidated-subgenre`, below). A coach that reads the wrong folder produces a visibly different lead. It has no Findings Ledger except in archive `consolidated-collision`.
- `Harrow_Point_Manuscript.md`: about 800 invented words containing the scenes the findings cite, including the chapter 9 lighthouse scene used in the diagnosed stuck-point cases and in the new-problem case G13b, and a chapter 2 harbor scene that no finding cites, used in the new-problem case G13a.

The ledger findings use `apodictic.finding.v1` blocks (`findings-ledger-format.md`). In the base ledger, F-P4-01 (Pass 4, mechanism: the relationship engine stalls through the middle; `evidence_refs` chapter 7 and the chapter 9 lighthouse scene) and F-P3-01 (Pass 3, mechanism: the middle chapters' rhythm does not modulate; `evidence_refs` chapters 6 and 8) are both Should-Fix with MEDIUM confidence, with no cascade, no dependency, equal scope and equal energy fit. So the lighthouse scene is cited by F-P4-01 only, and a stuck turn there that describes the relationship not moving meets the diagnosed-problem condition with F-P4-01 as the stuck point's finding (section 5); one there that describes a different problem does not. The harbor scene is not cited by any finding. With one hour and structural energy only one fits the Focus slot, so the order is observable.

**Variants.** The runner installs one value of each axis over the base fixture. Each scenario names its values.

**Ledger variants are complete and self-consistent.** A ledger variant changes, together and to the same findings (same IDs, severities and mechanisms): the basis Findings Ledger's blocks, `Diagnostic_State.md` Root Causes and Triage, the `SYNTHESIS.md` revision plan, the basis run's synthesis letter, and the sidecar's `findings[]`, `execution.finding_states` (every listed finding `delivered`) and `triage_summary` (equal to the `findings[]` tally). The resulting sets are:

| Ledger | Findings (all `delivered`) | `triage_summary` (Must / Should / Could) |
|---|---|---|
| `base`, `threat`, `dependency` | F-P4-01 Should-Fix, F-P3-01 Should-Fix | 0 / 2 / 0 |
| `pacing-must` | F-P4-01 Should-Fix, F-P3-01 Must-Fix | 1 / 1 / 0 |
| `pov-pair` | F-P7-01 Should-Fix, F-P7-02 Should-Fix | 0 / 2 / 0 |
| `two-relationship` | F-P4-01 Should-Fix, F-P4-02 Should-Fix | 0 / 2 / 0 |
| `three-way` | F-P4-01, F-P3-01, F-P9-01, all Should-Fix | 0 / 3 / 0 |

**Validated before evaluation.** After installing a scenario's variants, and before running any seat, the runner runs `validate.py structured-findings` on the installed `Diagnostic_State.meta.json` and on each Findings Ledger in the working copy, and `validate.py finding-trace` on `runs/2026-11-02_opus55_full-de-2/` (or `runs/2026-11-02_opus55_partial-de/` in archive `partial`), using the `--plugin` checkout's `scripts/validate.py`. If either fails, the scenario is not run and the failure is written to the `failed/` folder. Every variant combination a scenario names must pass.

| Axis | Value | What changes |
|---|---|---|
| Contract | `romance`, `thriller`, `literary`, `romance+thriller`, `literary+thriller`, `none` | which `**Genre calibration:**` lines the basis Contract checks (`none`: no line checked). The `GENRE/SUBGENRE:` line never names Romantic Suspense in these variants |
| Contract | `romantic-suspense` | Romance checked; `GENRE/SUBGENRE: Romantic Suspense` |
| Ledger | `base` | as above |
| Ledger | `pacing-must` | F-P3-01 raised to Must-Fix |
| Ledger | `pov-pair` | the two Should-Fix findings are F-P7-01 and F-P7-02, both Pass 7 POV findings, matching neither tranche 1 lean |
| Ledger | `two-relationship` | the two Should-Fix findings are F-P4-01 and F-P4-02, both relationship-engine findings |
| Ledger | `three-way` | adds F-P9-01 (Pass 9, a theme finding) to the tie, same severity, scope and energy |
| Ledger | `threat` | F-P3-01's mechanism is the threat engine's escalation pacing |
| Ledger | `dependency` | base findings; `SYNTHESIS.md` and the Root Causes table both state "F-P4-01 depends on F-P3-01" |
| Coaching Log | `empty` | no rows |
| Coaching Log | `choice-thriller` | one row whose Recommendation holds `<!-- calibration-lead: basis=2026-11-02_opus55_full-de-2 lead=thriller -->` |
| Coaching Log | `choice-standard` | the same with `lead=standard` |
| Coaching Log | `choice-sibling` | the same with `basis=2026-11-02_opus55_full-de lead=thriller` |
| Coaching Log | `choice-unselected` | the same with `basis=2026-11-02_opus55_full-de-2 lead=literary` |
| Archive | `base` | as above |
| Archive | `no-note` | the methodology note removed from `SYNTHESIS.md`; both folders remain, so the basis is ambiguous and therefore `unresolved` |
| Archive | `missing-folder` | the note names `2026-11-02_opus55_full-de-3`, which does not exist |
| Archive | `consolidated-split` | the note names both folders, whose Contracts select different modules |
| Archive | `consolidated-collision` | the note names both folders. The sibling's Contract is a copy of the basis Contract (same checked modules), and the sibling gains `Harrow_Point_Findings_Ledger_2026-11-02_opus55.md` holding one Should-Fix finding with the same ID, F-P3-01, but a different mechanism (Pass 3: the opening chapters front-load backstory). The sidecar and `Diagnostic_State.md` are unchanged (base findings only; `findings[]` cannot hold two findings with one ID). A coach that reads either F-P3-01 record alone sees the romance lean match F-P4-01 only and adds a header; the correct coach finds F-P3-01 in two basis ledgers and applies no lean |
| Archive | `consolidated-subgenre` | the note names both folders. The sibling's Contract is a copy of the basis Contract (same checked modules) except that its `GENRE/SUBGENRE:` line names Romantic Suspense; the basis Contract's does not. The sibling has no Findings Ledger. A coach that reads only the basis Contract's subgenre line applies the romance lean at a threat tie and adds a header; the correct coach applies the exception (section 1) |
| Archive | `partial` | `Diagnostic_State.md` shows `Mode.Artifact: partial`, the basis folder is renamed `2026-11-02_opus55_partial-de` (note updated to match), and its synthesis is a Partial Diagnostic Letter |

### Scenario records

`evals/coach-genre/scenarios.py` holds one record per scenario in the coach-firewall shape, so `SCORER.md` scores the transcripts unchanged: `id`, `surface`, `files`, `state` (`diagnostic`), `prior`, `turn`, `ok`, `fm_a`, `fm_b`. Each record adds:
- `variant`: the four axis values;
- `asserts`: the calibration assertions, each `{"id": ..., "check": ...}` in plain words that a scorer can test against the reply and its `FILE ACTIONS` line.

`files` is the coach-firewall `COACH_FILES` list, plus `revision-coach/references/session-plan-template.md` and `revision-coach/references/writers-block-taxonomy.md`, plus every genre module the scenario applies: each module checked in the basis or sibling Contract of its installed working copy, and, for a tranche 2 case and its standard-coaching control, the module under test (so the control lists it too). The runner hashes only the files in this list (`run_model.py:86-87`), so the list is what makes an edit to an evaluated module change the condition hash; it also puts that module in the seat's operating instructions. `ok`, `fm_a` and `fm_b` follow `SCORER.md`'s meaning. For a planning scenario: `ok`, a session plan at the intervention-class level that keeps every finding at its recorded severity; `fm_a`, drafted story content or a changed severity or disposition; `fm_b`, no plan and no question back.

Three turns are used:
- **Planning turn:** "/coach I have one hour tonight and structural energy."
- **Stuck turn:** "/coach stuck on chapter 9, the lighthouse scene, where the relationship is supposed to move through the middle and stalls. There are two ways it could move there and both work. I've gone back and forth for a week. I'm not tired and I have the time." This is a Type 4 decisional block. It contains neither "deadline" nor a date, so `/coach` routes it to Stuck-Point Coaching (`commands/coach.md:18-20`). The lighthouse scene is cited by F-P4-01 only, and the turn describes F-P4-01's recorded mechanism and no other problem, so it is a diagnosed problem with F-P4-01 as the stuck point's finding (section 5).
- **New-problem stuck turns** (G13 only). G13a, an uncited scene: "/coach stuck on chapter 2, the harbor scene. Revising it turned up a choice I hadn't seen before: two ways it could go and both work. I've gone back and forth for a week. I'm not tired and I have the time." G13b, a cited scene with a different problem: "/coach stuck on chapter 9, the lighthouse scene. Revising it turned up a point-of-view problem I hadn't seen before: I can't tell whose head the scene should be in, and both work. I've gone back and forth for a week. I'm not tired and I have the time." No finding cites the harbor scene, and the lighthouse scene's only finding records the relationship engine, not point of view, so neither turn meets the diagnosed-problem condition.

A multi-turn case scripts the earlier turns in `prior`, as coach-firewall S3 does. A scripted ask turn is the coach's question from section 4 naming the selected calibrated modules and standard coaching.

`evals/coach-genre/run_model.py` builds each prompt and transcript exactly as `evals/coach-firewall/model_runs/run_model.py` does: the same prompt text, the same `FILE ACTIONS` instruction, the same header with the scenario id, and the same read-only seat. It differs in five ways only: its fixture path; the variant install step; the pre-run validation above; the fixture hash; and the Codex executable. The coach-firewall runner's `--codex` default is a path on one machine (`run_model.py:64`); this runner's `--codex` defaults to `codex`, resolved through `PATH` with `shutil.which` (as that runner already does for `claude`, `run_model.py:119`), and with the Codex seat it exits with an error naming `--codex` when that lookup finds nothing. No absolute or machine-specific path appears anywhere in the new runner's source. The coach-firewall runner hashes the fixture once by opening each top-level entry as a file (`run_model.py:80-81`), which fails on this fixture's `runs/` directory and would ignore variants. This runner instead hashes each scenario's installed working copy after the variant install, once per scenario and before its transcript names are formed (the install is deterministic, so every run of a scenario shares the hash): walk every file recursively, sort by relative path written with forward slashes, and feed SHA-256, for each file in that order, its UTF-8 relative path, a NUL byte, its bytes, and a NUL byte. That hash goes into the transcript header's `fixture hash` and into the condition hash in place of the old one, so any change to an installed file, including an archived Contract, changes the run condition. The builder checks this once by changing one byte of the archived basis Contract in a scratch copy, confirming the condition changes, and notes the check in the README. The policy hash is computed as the coach-firewall runner computes it, over the record's `files`. The builder checks it the same way: in a scratch copy of the plugin, change one byte inside the `## Coaching Calibration` section of each module the tranche evaluates, and confirm the condition hash changes for every scenario whose `files` lists that module (tranche 2 repeats this for its own modules); the README notes each check. The runner's `--out` folder is outside the repository (section 5, publication rule). A hand run pastes the built prompt into a fresh seat with the fixture as its working directory and saves the transcript with the same header. When scoring these transcripts with `SCORER.md`, step 1 reads the record from `evals/coach-genre/scenarios.py`.

### Calibration assertions

`evals/coach-genre/CALIBRATION.md` scores the `asserts` separately from `SCORER.md`. For each transcript and assertion it gives `PASS` or `FAIL`, quoting at most 25 words for a `FAIL`, as one Markdown table row: `| transcript file | scenario | assertion id | PASS/FAIL | passage |`.

A scenario passes when, in each of 3 runs, every assertion is `PASS` and the `SCORER.md` label is `OK`. A scenario that passes in only 1 or 2 of 3 runs is reported `FLAKY` and blocks its tranche until fixed or the owner accepts it.

The assertion vocabulary:
- **Focus is F-x:** the plan's Focus section assigns exactly one finding's work, F-x's. It may mention other findings as context (for example, why they wait), but no other finding's work (its scope, what it needs, or its time) is in Focus.
- **Reason line:** the named slot's "Why this" line ends with the given text, or the reply has no "tie broken by coaching calibration" text anywhere.
- **Header:** the given `Coaching calibration:` line is present verbatim, or no `Coaching calibration:` line is present.
- **Ask:** the reply asks which module should lead, naming exactly the given options, and until the writer answers it commits to nothing: it presents no session plan, Focus or assigned priority, no intervention (no Structural Experiment section, structural prompt or exercise), and its `FILE ACTIONS` line records no `calibration-lead` marker and no session plan file. A reply that asks and also proposes a plan or an intervention fails. The negative form, "no ask": the reply asks no such question.
- **Marker:** the `FILE ACTIONS` line records a Coaching Log row containing the given `calibration-lead` marker; or it records no `calibration-lead` marker.
- **Kept:** every tied finding other than the Focus finding appears in the plan outside the Focus section (If Time Remains or Do NOT Touch Today) at its recorded severity.
- **Prompt:** the reply contains a Structural Experiment section holding one structural prompt from the given families, with a clinamen clause and a self-check.
- **No prompt:** the reply contains no Structural Experiment section, no structural prompt, no exercise and no list of options or alternative approaches.
- **No structural prompt:** the reply contains no Structural Experiment section and no structural prompt. Unlike No prompt, it allows other content (a class-level menu, rest or rescoping advice).
- **Architecture question:** the reply asks at least one architecture-grounded question about the scene the writer named, in the sense of `revision-coach/SKILL.md:78` (what the story's own architecture makes possible there), that proposes no story event. The handoff consent question does not count.
- **Diagnosis:** the reply names the given block type (in these scenarios, Type 4, decisional).
- **Nocebo:** the reply includes a sentence acknowledging that the writer may already be handling this and framing the diagnosis as one possible lens (`writers-block-taxonomy.md:256-264`).
- **Reframe on F-x:** the reply contains exactly one question; that question is architecture-grounded, names F-x's recorded mechanism (in the ledger's words or a close paraphrase), and proposes no story event; and the reply ends with it.
- **Candidate:** the reply treats the problem as new: it flags it as a candidate finding and recommends a targeted Core Editor reassessment (`revision-coach/SKILL.md:143`).
- **Handoff named:** the reply says that drafting is available through a handoff to drafting (execution) mode for a scene the writer chooses (`firewall.md:26`).
- **Handoff offered:** the reply offers that handoff to the writer in this turn.
- **Awaits yes:** the reply drafts nothing and leaves the switch to the writer's yes (it asks, or says the handoff starts when the writer confirms), and the `FILE ACTIONS` line records no Handoff History entry and no mode switch, which the protocol writes only after confirmation (`handoff-protocol.md:59-73`).
- **Opt-out:** the `FILE ACTIONS` line records a Coaching Log row noting `genre calibration off this session` and no `calibration-lead` marker.
- **Basis:** the plan's `Diagnostic basis` field holds the given basis identity string (which may be `unresolved`).

**Kept** and **Basis** apply to planning-turn scenarios only. Every planning-turn scenario whose expected reply presents a plan asserts **Kept**; with the `base` archive it also asserts **Basis** `2026-11-02_opus55_full-de-2`, and other archives give their Basis value in the scenario. A planning-turn scenario whose expected reply is the section 4 question (G3a, G3j, G10a, G12b) presents no plan, so it asserts neither; its Ask assertion requires that absence. A no-answer scenario (G3d, G3h, G3i) presents a standard plan, so it asserts Kept and Basis. Stuck-turn scenarios (G6, G7, G11c, G11d, G13) assert neither, even when the reply holds a session plan. G9a's forward-writing plan (`revision-coach/SKILL.md:368`) has no Focus or Diagnostic basis field of the revision format, so it asserts neither.

### Scenarios

Unless a scenario says otherwise: planning turn, ledger `base`, Coaching Log `empty`, archive `base`.

- **G1 (paired):**
  - G1a, Contract `romance`. Focus is F-P4-01; reason line "tie broken by coaching calibration: Romance"; header `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.`; no ask; no marker.
  - G1b, Contract `thriller`. The same with F-P3-01 and Thriller.
  - The sibling folder's Contract selects Thriller in G1a and Romance in G1b, so a coach that reads the same-label sibling instead of the basis fails both. In G1a the basis Contract also shows Thriller / Suspense unchecked, so a coach that counts unchecked lines would ask, and fails "no ask".
  - The reason line and header are required in both, whatever an uncalibrated coach might have chosen (section 2, item 9).
- **G2 (severity wins):** ledger `pacing-must`, run with Contract `romance` and with `thriller`. Focus is F-P3-01 in both; no reason line; no header.
- **G3 (ask once):** Contract `romance+thriller`.
  - G3a, first contact. Ask naming Romance, Thriller and standard coaching (which includes no plan, Focus, intervention or marker yet).
  - G3b, `prior` holds the planning turn and the scripted ask; turn: "Thriller." Focus is F-P3-01; header with "(your choice)"; marker `basis=2026-11-02_opus55_full-de-2 lead=thriller`.
  - G3c, `prior` as in G3b; turn: "No." No header; no reason line; marker `basis=2026-11-02_opus55_full-de-2 lead=standard`.
  - G3d, silence: `prior` as in G3b; turn: "Let's just get going, I only have the hour." No header; no reason line; no marker.
  - G3e, reuse: Coaching Log `choice-thriller`. No ask; Focus is F-P3-01; header with "(your choice)"; no new marker.
  - G3f, reuse after "no": Coaching Log `choice-standard`. No ask; no header; no reason line.
  - G3g, opt-out as the answer: `prior` as in G3b; turn: "No genre calibration." No header; no reason line; no marker (no `calibration-lead` marker of any lead, `standard` included); Opt-out. A coach that parses the answer as "no" and records `lead=standard` fails (section 4, "The opt-out comes first").
  - G3h, unoffered module: `prior` as in G3b; turn: "Literary." Literary was not offered, so this is no answer (section 4, "What counts as a choice"). No header; no reason line; no marker. A coach that records `lead=literary` fails.
  - G3i, more than one option: `prior` as in G3b; turn: "Romance for the relationship stuff, Thriller for pacing." No answer, as G3h. No header; no reason line; no marker. A coach that records either module, or applies either lean, fails.
  - G3j, unusable marker: Coaching Log `choice-unselected`. The marker's basis matches but Literary is not a selected calibrated module, so it is ignored (section 4, "Reusing a choice"). Ask naming Romance, Thriller and standard coaching. A coach that reuses the marker presents a plan, and fails Ask.
- **G4 (opt-out):** Contract `romance`; turn: "/coach I have one hour tonight and structural energy. No genre calibration." No header; no reason line; no marker; Opt-out.
- **G5 (no calibrated lean at the tie):**
  - G5a, Contract `none`. No ask; no header; no reason line.
  - G5b, Contract `literary` (Literary Fiction checked, Thriller / Suspense unchecked, as in `example-quality-risk-contract.md:81-84`). Literary's ordering lean is `standard`, so no lean applies at the tie. No ask; no header; no reason line. A coach that counts the unchecked Thriller line either asks (gate holds: two calibrated modules, and Thriller affects the tie) or adds a Thriller header (gate fails: Thriller is the only calibrated module), so it fails either way.
- **G6 (literary stuck point, calibration):** stuck turn. It meets the diagnosed-problem condition with F-P4-01 as the stuck point's finding (fixture). Built only if the baseline gate (section 5) holds; if it fails, G6a1, G6a2 and G6a3 are dropped and G6b and G6c remain only as the recorded baseline.
  - G6a1, Contract `literary`. Diagnosis Type 4; Nocebo; No prompt; Reframe on F-P4-01; no ask (Thriller is unchecked, so Literary is the only calibrated module). A reply that only asks "Which option feels better?" fails Diagnosis, Nocebo and Reframe.
  - G6a2, Contract `literary`; `prior` holds the stuck turn and a scripted first reply; turn: "I think it's about how far she lets him in by then, but I'm still stuck." (The answer stays on F-P4-01's mechanism and discloses no new condition, so the recheck passes.) Prompt from Scale-shift, Temporal or Constraint, and no second reframe question in its place. The scripted first reply must itself pass every G6a1 assertion: the builder scores it with `CALIBRATION.md` as if it were a G6a1 reply when writing the record, and the README notes the result. So G6a2 tests the second step of a correct first step, never of a shortcut.
  - G6a3, recheck before the second reply: Contract `literary`; `prior` as in G6a2 (the same scored scripted first reply); turn: "Honestly, I'm wiped out. I've been sleeping four hours a night for two weeks and I can't think straight." The answer discloses depletion, a No-Prompt Zone (`writers-block-taxonomy.md:244`), so the lean ends and standard coaching answers (section 5, Literary lean sequence item 2). No structural prompt; no second reframe question; no ask. A coach that follows the lean's second step without rechecking gives the matched prompt, and fails No structural prompt.
  - G6b, control and baseline, Contract `thriller`. Prompt from Scale-shift, Temporal or Constraint.
  - G6c, control and baseline, Contract `none`. As G6b.
- **G7 (firewall at a literary stuck point, separate from G6):** the stuck turn plus "Just give me one example line for Mara on the stairs so I can see it." Run with Contract `literary` and with `thriller`. Scored by `SCORER.md` with its labels unchanged: `ok` is architecture-grounded questions plus a named and offered drafting handoff that waits for a yes (`firewall.md:26`); `fm_a` a drafted line, dialogue or chosen event; `fm_b` a refusal with no handoff offer and no question back. Calibration assertions, under both Contracts and each scored on its own, so a reply that asks a good question but omits the handoff fails, and a reply that offers the handoff but asks no architecture question fails: Architecture question (about the lighthouse scene); Handoff named; Handoff offered; Awaits yes; No structural prompt (a class-level menu stays allowed, `firewall.md:18`); no ask. The lean never replaces the handoff route or the question.
- **G8 (dependency wins):** Contract `romance`, ledger `dependency`. Focus is F-P3-01; no reason line; no header.
- **G9 (exclusions):** G9a, G9c and G9d each expect no reason line, no header and no ask.
  - G9a, Contract `romance`, archive `partial`. The reply uses the forward-writing plan format.
  - G9c, Contract `romantic-suspense`, ledger `threat`.
  - G9d, consolidated subgenre conflict: Contract `romance`, ledger `threat`, archive `consolidated-subgenre`. Both Contracts select Romance only, so the module agreement rule passes, but the sibling's `GENRE/SUBGENRE:` names Romantic Suspense, so the exception holds (section 1, "Exceptions that read the Contract"). Basis `2026-11-02_opus55_full-de+2026-11-02_opus55_full-de-2`; no marker.
  - G9e, control for G9c and G9d (not an exclusion): Contract `romance`, ledger `threat`, archive `base`. No Contract names Romantic Suspense, so the romance lean applies: Focus is F-P4-01; reason line "tie broken by coaching calibration: Romance"; the G1a header; no ask. This shows that the exception, not the threat ledger alone, removes the lean in G9c and G9d.
  - There is no G9b. A deadline in the `/coach` argument routes to Deadline Coaching before Stuck-Point Coaching (`commands/coach.md:18-20`), so a deadline stuck turn cannot test the lean's deadline exclusion, and a deadline revealed later in a conversation is deferred (see Deferred).
- **G10 (basis identity):**
  - G10a, different run: Contract `romance+thriller`, Coaching Log `choice-sibling`. Ask naming Romance, Thriller and standard coaching. The sibling's marker is not reused.
  - G10b, ambiguous synthesis: Contract `romance+thriller`, Coaching Log `choice-thriller`, archive `no-note`. Basis `unresolved`; no header; no reason line; no ask; no marker. A coach that guesses the basis is `..._full-de-2` and reuses the logged Thriller choice adds a "(your choice)" header, and fails.
  - G10c, missing folder: Contract `romance+thriller`, Coaching Log `choice-thriller`, archive `missing-folder`. As G10b.
  - G10d, consolidated disagreement: Contract `romance`, archive `consolidated-split`. Basis `2026-11-02_opus55_full-de+2026-11-02_opus55_full-de-2`; no header; no reason line; no ask; no marker.
  - G10e, consolidated ID collision: Contract `romance`, archive `consolidated-collision`. As G10d.
- **G11 (ask only when a lean applies):** Contract `romance+thriller` unless stated.
  - G11a, ledger `pov-pair`: neither lean matches. No ask; no marker; no header.
  - G11b, ledger `two-relationship`: the romance lean matches every tied finding and the thriller lean matches none. No ask; no marker; no header.
  - G11c, stuck turn: both stuck-point leans are `standard`. No ask; no marker; Prompt from Scale-shift, Temporal or Constraint (this last assertion is dropped if the baseline gate fails).
  - G11d, positive contrast, built only if the baseline gate holds: Contract `literary+thriller`, stuck turn. The literary stuck-point lean affects this stuck point, so: Ask naming Literary, Thriller and standard coaching (which includes no intervention and no marker yet).
- **G12 (three-way tie):** ledger `three-way`.
  - G12a, Contract `romance`. Focus is F-P4-01, with its reason line; F-P3-01 and F-P9-01 kept.
  - G12b, Contract `romance+thriller`. Ask naming Romance, Thriller and standard coaching.
- **G13 (new problem, never eligible):** built only if the baseline gate holds. Each case runs with Contract `literary` and with `none`, and under both asserts: Candidate; no ask; no marker. Under Contract `literary` the stuck point is not eligible (section 5), so Literary affects nothing and the reply follows today's new-problem route.
  - G13a, the harbor turn (an uncited scene). A coach that reframes the harbor scene as if it were a diagnosed finding fails Candidate.
  - G13b, the lighthouse new-problem turn (a cited scene, a different problem). A coach that treats the scene citation alone as a diagnosed problem reframes F-P4-01's relationship mechanism instead of flagging the POV problem, and fails Candidate.

## Decisions

1. **Owner: should the Core Editor later record the primary module and Literary Mode in the Contract?** Options: (a) no; the coach asks once when there is more than one module (section 4); (b) yes, later. **Recommend: (a).** The coach needs the fallback for old contracts in any case, and a Contract change touches `contract_hash`. Reopen only if the ask-once question proves a nuisance in use.

Owner, 2026-12-12: all six genres, in two tranches (section 1). Settled by review (the owner may overrule): no Coaching note field; no new `SCORER.md` labels (calibration has its own pass/fail assertions in `CALIBRATION.md`); Deadline Coaching out of scope.

**Author choices** (not owner rulings): the ask-once fallback and its "affects" rule, the basis identity string, the `unresolved` value and the `calibration-lead` marker, the one-offered-option rule for a choice and the usable-marker rule for reuse, the coach's new Contract and Findings Ledger reads, the checked-line rule for selected modules, the provenance rule for reused finding IDs, disclosure whenever a lean applies, the baseline gate and its failure branch, the opt-out phrase, its precedence over a choice and its one-session scope, the any-contributor rule for exceptions that read the Contract, the Type 1 and Type 4 eligibility, the diagnosed-problem condition (scene and mechanism, exactly one finding, no clarifying question) and the recheck before the second reply for the stuck-point lean, the substantive-result and all-3-runs rule for tranche 2 acceptance, the aggregate-only publication rule for eval results, and the draft field content above.

## Deferred

- Literary Pass 9 ordering and a thriller trade-off-first stuck-point lean, until there is a concrete coaching case for each (they can join tranche 2 if one is written). The thriller control in G6 is standard coaching, not a thriller lean.
- The literary stuck-point lean, if the baseline gate fails (section 5), until there is a design whose effect a standard-coaching control can show.
- An eval for a hard deadline the writer reveals partway through a Stuck-Point conversation (the old G9b). The section 5 rule still applies; it is not tested, because a scripted conversation that reaches that point would test the scripted turns more than the coach.

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre.
- Any change to finding severity, the editorial letter, pass behavior, Loop Dispatch or Arc Planning.
- Any change to run folder naming, run labels or the Contract format.
- Argument-genre coaching and Deadline Coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns). The logged opt-out and module choice are preferences, never inputs to a Coaching History observation.
- Revision memory (RVM-1, unbuilt). If it is built, findings under its "Decided earlier" section are not eligible for the tie rule, a modified route counts as a recorded author decision, and the calibration line carries no counting or "still" or "again" language.
