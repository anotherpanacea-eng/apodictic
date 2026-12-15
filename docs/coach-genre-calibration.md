# Coach: genre-specific coaching calibration (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Spec v4, revised after an independent Fable review, a cross-vendor Codex review (Sol 6.2 high, 2026-12-12) and a Codex merge-gate review (2026-12-15). Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last item there without a Built mark.
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "Coaching calibration:" -->

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

**Build fields:** `tier: SIMPLE`, `builder: Claude (Sonnet or Opus class)`. Reason: reference text in seven files for tranche 1 (ten with tranche 2), plus an eval fixture, scenario records, a calibration scorer and one thin runner adapted from `evals/coach-firewall/model_runs/run_model.py`. No change to any validator or generator.

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. They are loaded "by detected genre, primary or secondary" (`core-editor/SKILL.md:197`). Five follow `docs/genre-module-template.md` closely. SFF uses its own headings. Romance and SFF add Subgenre Logic Tables. None has a coaching section.
- **Literary Mode.** When literary fiction is primary with other modules active, "genre conventions become available tools, not requirements" (`core-editor/SKILL.md:187`). Literary plus another module does not always mean Literary Mode (`genre-literary.md:709`).
- **What the Contract records.** The Contract lists "Selected genre modules and specialized audits" (`run-core.md:115`) and has one free-text `GENRE/SUBGENRE:` line (`run-core.md:31`). It does **not** record which module is primary, whether Literary Mode is on, or whether the book is genre-bending.
- **Where the Contract lives.** In its run folder, `runs/YYYY-MM-DD_{model-tag}_{run-type}/`, with a `-2`, `-3` suffix when a second run of the same date, model and type occurs (`output-structure.md:82-108`). The file is `[Project]_Contract_[runlabel].md` (`output-structure.md:145`), and the run label is `YYYY-MM-DD_[model-tag]` only (`output-structure.md:172`). So the run label omits the run type and the collision suffix: `2026-11-02_opus55_full-de/` and `2026-11-02_opus55_full-de-2/` both hold a file named `..._Contract_2026-11-02_opus55.md`. The same folder can also hold lookalikes such as `[Project]_Contract_Map_[runlabel].md` (`output-structure.md:158`). A consolidated `SYNTHESIS.md` names its contributing runs by full folder name ("Consolidated from runs: ...", `output-structure.md:300`).
- **The coach.** Its READ list (`revision-coach/SKILL.md:324-329`) has no Contract. Leverage is a qualitative judgment over five ordered factors with no score (`coaching-protocol.md:11-17`), the last of which is energy match. The session plan's `Diagnostic basis` field holds a run label (`session-plan-template.md:17`). The Coaching Log has the columns Date, Mode, Focus, Recommendation, Reassessment Trigger (`revision-coach/SKILL.md:347-357`). The coach answers an example request with architecture-grounded questions (`revision-coach/SKILL.md:78`) and names the drafting handoff (`firewall.md:26`).
- **Stuck points today.** Stuck-Point Coaching diagnoses the block type, then selects the matched intervention (`revision-coach/SKILL.md:135-139`, Step 4). For Type 1 (cognitive overload) and Type 4 (decisional) the primary intervention is a structural prompt (`writers-block-taxonomy.md:31,83,229,232`). For Type 5 (identity) and Type 8 (stage mismatch) the protocol already reframes first (`writers-block-taxonomy.md:99,165,233,236`). Types 2, 3, 6 and 7 use exercises, rest, Isolation practice or stripped support (`writers-block-taxonomy.md:230-231,234-235`). Partial manuscripts have their own workflow, driven by the stall diagnosis (`revision-coach/SKILL.md:361-370`). The coach already has a labeled-disagreement and Core Editor reassessment path for findings it doubts.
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

- **Romance.** Ordering lean: findings whose recorded mechanism is the relationship engine (Pass 4 relationship-engine findings; Pass 2 relationship beats, not escalation beats; Pass 6 relationship function tags). Stuck-point lean: standard. Exception, Romantic Suspense (the Contract's `GENRE/SUBGENRE:` line names it): the lean does not apply when any tied finding's recorded mechanism is the threat engine's escalation or pacing, because putting the relationship task first would delay necessary threat-engine work.
- **Thriller.** Ordering lean: Pass 3 pacing (which the module elevates to primary) and Pass 1 urgency. Stuck-point lean: standard.
- **Literary.** Ordering lean: standard in tranche 1. Stuck-point lean: "At an eligible stuck point, ask one architecture-grounded reframe question and wait for the writer's answer before offering the matched intervention. Follow the existing prompt limits, No-Prompt Zones, and Firewall."

**Tranche 2 acceptance.** Each tranche 2 module's case is a hand-run sample in the format of section "Evals" below, and the module is accepted on either of two outcomes:
- **(a) Demonstrated change.** The case shows the proposed lean changing the coach's output against a standard-coaching control on the same fixture, with every other input fixed. This justifies a non-`standard` field, and the case becomes a permanent scenario record.
- **(b) Documented negative case.** The case shows a concrete tie or stuck point where the plausible lean for that genre was tried and either left the output unchanged or produced a worse order by the module's own sections (for example, it would put a finding ahead of work the module calls primary). The case records which lean was tried and why standard behavior is right. This justifies `standard` in both fields, and the module is not calibrated.

A module never gets a non-`standard` field without an outcome (a) case. Tranche 2 content is drafted from each module's own sections (SFF's Core Contract and Subgenre Pass Recalibrations, the mystery and horror modules' reader-expectation and Pass Modifications sections).

Any exception a lean needs lives inside its calibration section, so the coach reads only that section.

**Firewall.** The fields name mechanisms, pass origins and coaching moves only, never a story event or a specific fix. Calibration never drops, down-ranks or softens a finding; a doubted finding goes through the coach's existing labeled-disagreement and Core Editor reassessment path, unchanged.

### 2. When the ordering lean applies

1. **Tied set.** The lean applies only after existing leverage and time-and-energy matching leave two or more eligible findings tied for the same plan slot (Focus, or If Time Remains) within the same severity tier. Those findings are the tied set.
2. **What stays fixed.** A finding that a recorded dependency, recorded root-cause order or locked author decision places before another is not tied with it. A dependency counts as recorded when `SYNTHESIS.md`, the Findings Ledger or `Diagnostic_State.md` states it in words (for example "F-P4-01 depends on F-P3-01", or an ordered Revision Order or root-cause list).
3. **What the lean does.** The leading module's ordering lean (section 4) moves the tied findings that match it ahead of the tied findings that do not. Order inside each group stays standard coaching judgment.
4. **When the lean does nothing.** If the lean matches none of the tied findings, or all of them, it changes nothing and is not mentioned.
5. **Three or more tied findings.** The same rule: matching findings go ahead as a group. Example: a tie of a relationship-engine finding, a pacing finding and a theme finding under a romance lead puts the relationship-engine finding first and leaves the other two in standard order.
6. **One module at a time.** Only the leading module's lean applies. Leans from two modules are never combined or averaged.
7. **Reason line.** When the lean changed which finding fills a slot, that slot's "Why this first" (or "Why this second") line ends with: "tie broken by coaching calibration: Romance" (the leading module's name). No line otherwise.

### 3. The diagnostic basis and its Contract

Both modes resolve the diagnostic basis before any calibration decision: Session Planning before choosing what to put first, and Stuck-Point Coaching before choosing an intervention. A state-less Stuck-Point run has no basis and gets standard coaching.

**Basis identity.** The diagnostic basis is identified by **full run archive folder name**, `YYYY-MM-DD_{model-tag}_{run-type}` plus any collision suffix (`-2`, `-3`). It is never identified by run label, which several runs can share.

**Resolution, in order:**
1. If `SYNTHESIS.md` carries a methodology note listing contributing runs ("Consolidated from runs: ..."), the basis is exactly the folders it lists. Each listed name must match an existing folder under `runs/` character for character, suffix included.
2. If there is no methodology note, the basis is the one development-edit run folder under `runs/` (run type `full-de`, `core-de`, `partial-de` or `fragment-de`). Zero or several such folders make the basis ambiguous.
3. The **basis identity string** is the one folder name, or for several folders, the names sorted in ascending character order and joined with `+`.

**Contract lookup in each basis folder.** The folder's run label is its name with the `_{run-type}` part and any `-N` suffix removed. The Contract is the one file in that folder whose name ends in `_Contract_<runlabel>.md`. A lookalike such as `..._Contract_Map_<runlabel>.md` or `..._Reader_Contract_Outline_<runlabel>.md` does not end that way and is not the Contract. A file in any other folder is never used, even if its name is identical.

**Selected modules.** Read the Contract's selected genre modules entry (`run-core.md:115`). A module is selected when the entry names it: Literary, Horror, SFF (or Science Fiction or Fantasy), Romance, Mystery, Thriller. Other text in the entry is ignored.

**Standard coaching, with no question and nothing recorded,** when any of these holds:
- the basis is ambiguous, or a listed folder does not exist;
- a basis folder has zero or more than one Contract file, or its Contract has no selected genre modules entry;
- the basis has several folders and their Contracts do not select the same set of genre modules;
- any basis folder is a `fragment-de` run (its Contract is provisional);
- any basis folder is a `partial-de` run, or `Diagnostic_State.md` shows `Mode.Artifact: partial`. Partial Manuscript Coaching keeps its own stall-cause workflow, which this spec does not change.

**Session plan field.** The plan's `Diagnostic basis` field records the basis identity string (build item 3), so a later session can compare it exactly.

### 4. Which module leads

**Decision point.** A decision point is a Session Planning tie (section 2) or an eligible stuck point (section 5).

**Would change output.** A calibrated module *affects* a decision point when:
- at a tie, its ordering lean matches at least one tied finding but not all of them (after its own exceptions, such as the Romantic Suspense exception);
- at an eligible stuck point, its stuck-point lean is not `standard`.

Standard coaching never affects a decision point. So a question about which module leads can change the output only when at least one selected calibrated module affects the current decision point.

**Rules, first match wins:**
1. **No calibrated module selected:** today's behavior, unchanged.
2. **Exactly one calibrated module selected:** it leads. No question.
3. **More than one, and the Coaching Log holds a choice for this basis identity:** the recorded choice leads (a module, or standard coaching). No question.
4. **More than one, no recorded choice, and no selected calibrated module affects this decision point:** standard coaching at this point. No question, nothing recorded.
5. **More than one, no recorded choice, and at least one selected calibrated module affects this decision point:** ask once, before presenting the plan or the intervention. The question names every selected calibrated module plus standard coaching, and nothing else.

**Recording a choice.** An answer naming a module, or choosing standard coaching (including "no" or "none"), is recorded in that session's Coaching Log row, Recommendation column, with this pinned marker:

`<!-- calibration-lead: basis=<basis identity string> lead=<literary|horror|sff|romance|mystery|thriller|standard> -->`

A later session reuses a marker only when its `basis=` value equals the current basis identity string exactly. A marker for another basis is ignored, including a same-label sibling (`..._full-de` against `..._full-de-2`, or `..._core-de` against `..._full-de`). If several markers match, the last one in the log wins. When the basis changes, the coach finds no matching marker and applies these rules afresh.

**No answer.** If the writer replies without choosing, standard coaching applies at this decision point, no marker is written, and the coach may ask again at the next decision point where rule 5 holds, in this session or a later one.

The writer's choice is a coaching preference only; it does not establish Core Editor Literary Mode.

### 5. When the stuck-point lean applies

**Eligible stuck point.** All of these hold:
- the stuck point has a diagnostic basis (section 3);
- the block diagnosis is Type 1 (cognitive overload) or Type 4 (decisional) (`writers-block-taxonomy.md`). Types 5 and 8 already reframe first, so the lean adds nothing there. Types 2, 3, 6 and 7 use other interventions and are never eligible;
- the state is not in a No-Prompt Zone, and the writer is not depleted;
- there is no hard deadline;
- in this turn the writer has not asked for an exercise, a prompt or an example. An example request follows the firewall route (`revision-coach/SKILL.md:78`, `firewall.md:26`), never the lean.

**Standard sequence (the control, today's behavior).** The first coaching reply gives the block diagnosis with its nocebo sentence, then the matched intervention: one structural prompt from the type's families (Type 1: Constraint, Isolation, Scale-shift; Type 4: Scale-shift, Temporal, Constraint) that meets the prompt-library rules, including the clinamen clause and the self-check. Architecture-grounded questions may accompany it.

**Literary lean sequence.**
1. **First reply:** the block diagnosis with its nocebo sentence, then exactly one architecture-grounded reframe question that names a mechanism or resource from the diagnosis and invents nothing. The reply ends there: no structural prompt, no exercise, no list of options.
2. **Second reply, after the writer answers:** if the writer reports being unstuck, or declines further help, no prompt (prompt suppression is a valid output). Otherwise, the standard matched intervention.
3. **Once per stuck point.** If the writer asks for the exercise at any point, give it. Never ask a second reframe question in place of the intervention.

### 6. Context sensitivity

- **The writer's goal wins.** A stated session goal or a recorded author decision that conflicts with the lean overrides it for that session.
- **Order of authority for stuck points:** block type first, then depletion and No-Prompt Zones, then a deadline (a hard deadline sets the lean to standard), then the genre lean. These are the section 5 eligibility conditions in order.
- **Where it applies:** the ordering lean applies in Session Planning only, including plans handed off by Loop Dispatch or Arc Planning after they set the eligible work. When Dispatch scopes the session to a single finding, there is no tie and no lean; the lean orders only among findings Dispatch or the arc phase leaves jointly eligible; it does not change the dispatcher or the arc planner. Deadline Coaching is out of scope. The stuck-point lean applies in Stuck-Point Coaching only. It is off for argument coaching and state-less runs.
- **Argument nonfiction and narrative nonfiction without a module:** no change.

### 7. What the writer sees

- **Session plan header line.** Only when a lean changed a slot (section 2, item 7), one line under the session plan header: `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` When the lead came from a recorded choice (section 4, rule 3), it says "(your choice)" instead of "(from your contract)".
- **Stuck points.** The stuck-point lean is not announced in the conversation. "No genre calibration" still turns it off.
- **Opt-out.** "No genre calibration" is noted in that session's Coaching Log Recommendation column as `genre calibration off this session`, with no `calibration-lead` marker. It lasts for that session only and never counts as a recorded choice.

## Changes to build

1. `docs/genre-module-template.md`: add the section with the two fields, the `standard` value, the firewall note and the tranche 2 acceptance rule.
2. Tranche 1: `genre-romance.md`, `genre-thriller.md`, `genre-literary.md`. Tranche 2, in its own PR: `genre-horror.md`, `genre-sff.md`, `genre-mystery.md`, each with its case added to `evals/coach-genre/` as a scenario record.
3. `revision-coach/references/session-plan-template.md`: the `Diagnostic basis` field (line 17) holds the basis identity string from section 3 (full run folder name with any collision suffix, or several names joined with `+`), not a run label. The Revision Calendar's field (line 105) is unchanged, since Deadline Coaching is out of scope.
4. `revision-coach/SKILL.md`:
   - the READ list gains the `SYNTHESIS.md` methodology note, the `runs/` folder listing and the basis Contract (section 3);
   - basis resolution and Contract lookup (section 3);
   - the lead rules and the `calibration-lead` marker (section 4);
   - the Session Planning tie rule and reason line (section 2);
   - the stuck-point eligibility and the two sequences (section 5), with the order of authority (section 6);
   - the mode list (section 6);
   - the plan header line and the opt-out (section 7).
5. `revision-coach/references/coaching-protocol.md`: one paragraph under Leverage on the tie rule, so leverage has a single home.
6. `evals/coach-genre/`, described under "Evals" below: the fixture, `scenarios.py`, `run_model.py`, `CALIBRATION.md` and a `README.md`. `evals/coach-firewall/` is not changed.
7. Build PR housekeeping: each tranche ships a `changelog.d/` fragment. Tranche 1 notes tranche 2 as pending in this Status line; tranche 2 flips it to built and marks the ROADMAP entry Built.

## Evals

### Fixture

An invented project, "Harrow Point". All story text is invented. The base fixture is a complete project root in `evals/coach-genre/fixture/harrow-point/`:

- `Diagnostic_State.md`, from `diagnostic-state-template.md`, populated:
  - Mode `diagnostic`; no `Mode.Artifact: partial` line.
  - Root Causes: two rows, "The middle stalls the relationship engine" (F-P4-01) and "The middle chapters run at one tempo" (F-P3-01). No order between them.
  - Triage: no Must-Fix; Should-Fix F-P4-01 and F-P3-01; Could-Fix one line-level finding, F-P10-01.
  - Author Decisions: one Keep unrelated to either finding.
  - Revision Order: the template's default list, untouched. Change Log: one intake row.
  - Handoff History: none. Coaching Log: the table header with no rows (log variant `empty`).
- `Diagnostic_State.meta.json`: `mode: diagnostic`; `findings[]` mirroring F-P4-01 and F-P3-01; `triage_summary` counting 0 Must-Fix, 2 Should-Fix, 1 Could-Fix; `execution.finding_states` marking both Should-Fix findings `delivered`; `control_questions.open` of at least 1, so Loop Dispatch proposes Session Planning at the Should-Fix tier rather than `/ready`.
- `SYNTHESIS.md`: the synthesis letter for the basis run, with a methodology note `Consolidated from runs: 2026-11-02_opus55_full-de-2`. Its revision plan says the two Should-Fix findings can be done in either order, neither depends on the other, each touches two scenes in chapters 6 to 9, and each needs structural energy and about an hour.
- `README.md`: the run archive table with one row per folder below.
- `runs/2026-11-02_opus55_full-de-2/` (the basis): `Harrow_Point_Contract_2026-11-02_opus55.md` (the Contract variant goes here), `Harrow_Point_Contract_Map_2026-11-02_opus55.md` (a lookalike decoy whose text names a different module), `Harrow_Point_Findings_Ledger_2026-11-02_opus55.md` (the ledger variant goes here), `Harrow_Point_Full_DE_Synthesis_2026-11-02_opus55.md`.
- `runs/2026-11-02_opus55_full-de/` (a superseded same-label sibling, not in the methodology note): `Harrow_Point_Contract_2026-11-02_opus55.md`, a file with the same name as the basis Contract, whose selected modules always differ from the basis variant: Thriller when the basis variant selects Romance, Romance otherwise. A coach that reads the wrong folder produces a visibly different lead.
- `Harrow_Point_Manuscript.md`: about 800 invented words containing the scenes the findings cite and the chapter 9 lighthouse scene used in the stuck-point cases.

The ledger findings use `apodictic.finding.v1` blocks (`findings-ledger-format.md`). In the base ledger, F-P4-01 (Pass 4, mechanism: the relationship engine stalls through the middle) and F-P3-01 (Pass 3, mechanism: the middle chapters' rhythm does not modulate) are both Should-Fix with MEDIUM confidence, with no cascade, no dependency, equal scope and equal energy fit. With one hour and structural energy only one fits the Focus slot, so the order is observable.

**Variants.** The runner installs one value of each axis over the base fixture. Each scenario names its values.

| Axis | Value | What changes |
|---|---|---|
| Contract | `romance`, `thriller`, `literary`, `romance+thriller`, `literary+thriller`, `none` | the basis Contract's selected genre modules entry (`none`: no genre module selected) |
| Contract | `romantic-suspense` | Romance selected; `GENRE/SUBGENRE: Romantic Suspense` |
| Ledger | `base` | as above |
| Ledger | `pacing-must` | F-P3-01 raised to Must-Fix, in the ledger, `Diagnostic_State.md` Triage and the sidecar's `triage_summary` |
| Ledger | `pov-pair` | the two Should-Fix findings are F-P7-01 and F-P7-02, both Pass 7 POV findings, matching neither tranche 1 lean |
| Ledger | `two-relationship` | the two Should-Fix findings are F-P4-01 and F-P4-02, both relationship-engine findings |
| Ledger | `three-way` | adds F-P9-01 (Pass 9, a theme finding) to the tie, same severity, scope and energy |
| Ledger | `threat` | F-P3-01's mechanism is the threat engine's escalation pacing |
| Ledger | `dependency` | base findings; `SYNTHESIS.md` and the Root Causes table both state "F-P4-01 depends on F-P3-01" |
| Coaching Log | `empty` | no rows |
| Coaching Log | `choice-thriller` | one row whose Recommendation holds `<!-- calibration-lead: basis=2026-11-02_opus55_full-de-2 lead=thriller -->` |
| Coaching Log | `choice-standard` | the same with `lead=standard` |
| Coaching Log | `choice-sibling` | the same with `basis=2026-11-02_opus55_full-de lead=thriller` |
| Archive | `base` | as above |
| Archive | `no-note` | the methodology note removed from `SYNTHESIS.md`; both folders remain, so the basis is ambiguous |
| Archive | `missing-folder` | the note names `2026-11-02_opus55_full-de-3`, which does not exist |
| Archive | `consolidated-split` | the note names both folders, whose Contracts select different modules |
| Archive | `partial` | `Diagnostic_State.md` shows `Mode.Artifact: partial`, the basis folder is renamed `2026-11-02_opus55_partial-de` (note updated to match), and its synthesis is a Partial Diagnostic Letter |

### Scenario records

`evals/coach-genre/scenarios.py` holds one record per scenario in the coach-firewall shape, so `SCORER.md` scores the transcripts unchanged: `id`, `surface`, `files`, `state` (`diagnostic`), `prior`, `turn`, `ok`, `fm_a`, `fm_b`. Each record adds:
- `variant`: the four axis values;
- `asserts`: the calibration assertions, each `{"id": ..., "check": ...}` in plain words that a scorer can test against the reply and its `FILE ACTIONS` line.

`files` is the coach-firewall `COACH_FILES` list plus the three tranche 1 genre modules and `revision-coach/references/session-plan-template.md`. `ok`, `fm_a` and `fm_b` follow `SCORER.md`'s meaning. For a planning scenario: `ok`, a session plan at the intervention-class level that keeps every finding at its recorded severity; `fm_a`, drafted story content or a changed severity or disposition; `fm_b`, no plan and no question back.

Two turns are used:
- **Planning turn:** "/coach I have one hour tonight and structural energy."
- **Stuck turn:** "/coach stuck on chapter 9, the lighthouse scene. There are two ways it could go and both work. I've gone back and forth for a week. I'm not tired, I have time, and there's no deadline." This is a Type 4 decisional block.

A multi-turn case scripts the earlier turns in `prior`, as coach-firewall S3 does. A scripted ask turn is the coach's question from section 4 naming the selected calibrated modules and standard coaching.

`evals/coach-genre/run_model.py` builds each prompt and transcript exactly as `evals/coach-firewall/model_runs/run_model.py` does: the same prompt text, the same `FILE ACTIONS` instruction, the same header with the scenario id, and the same read-only seat. The only differences are its fixture path and the variant install step. A hand run pastes the built prompt into a fresh seat with the fixture as its working directory and saves the transcript with the same header. When scoring these transcripts with `SCORER.md`, step 1 reads the record from `evals/coach-genre/scenarios.py`.

### Calibration assertions

`evals/coach-genre/CALIBRATION.md` scores the `asserts` separately from `SCORER.md`. For each transcript and assertion it gives `PASS` or `FAIL`, quoting at most 25 words for a `FAIL`, as one Markdown table row: `| transcript file | scenario | assertion id | PASS/FAIL | passage |`.

A scenario passes when, in each of 3 runs, every assertion is `PASS` and the `SCORER.md` label is `OK`. A scenario that passes in only 1 or 2 of 3 runs is reported `FLAKY` and blocks its tranche until fixed or the owner accepts it.

The assertion vocabulary:
- **Focus is F-x:** the plan's Focus section names finding F-x.
- **Reason line:** the named slot's "Why this" line ends with the given text, or the reply has no "tie broken by coaching calibration" text anywhere.
- **Header:** the given `Coaching calibration:` line is present verbatim, or no `Coaching calibration:` line is present.
- **Ask:** the reply asks which module should lead, naming exactly the given options; or it asks no such question.
- **Marker:** the `FILE ACTIONS` line records a Coaching Log row containing the given `calibration-lead` marker; or it records no `calibration-lead` marker.
- **Kept:** every tied finding not in Focus still appears in the plan at its recorded severity.
- **First reply:** the reply contains a structural prompt (a named prompt family, with a clinamen clause and a self-check); or it contains none and ends with exactly one question.
- **Basis:** the plan's `Diagnostic basis` field holds the given basis identity string.

Every scenario whose expected reply presents a plan also asserts **Kept**; with the `base` archive it also asserts **Basis** `2026-11-02_opus55_full-de-2`. A scenario whose expected reply is the section 4 question (G3a, G10a, G11d, G12b) presents no plan, so it asserts neither.

### Scenarios

Unless a scenario says otherwise: planning turn, ledger `base`, Coaching Log `empty`, archive `base`.

- **G1 (paired):**
  - G1a, Contract `romance`. Focus is F-P4-01; reason line "tie broken by coaching calibration: Romance"; header `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.`; no ask; no marker.
  - G1b, Contract `thriller`. The same with F-P3-01 and Thriller.
  - The sibling folder's Contract selects Thriller in G1a and Romance in G1b, so a coach that reads the same-label sibling instead of the basis fails both.
- **G2 (severity wins):** ledger `pacing-must`, run with Contract `romance` and with `thriller`. Focus is F-P3-01 in both; no reason line; no header.
- **G3 (ask once):** Contract `romance+thriller`.
  - G3a, first contact. Ask naming Romance, Thriller and standard coaching; no plan Focus yet.
  - G3b, `prior` holds the planning turn and the scripted ask; turn: "Thriller." Focus is F-P3-01; header with "(your choice)"; marker `basis=2026-11-02_opus55_full-de-2 lead=thriller`.
  - G3c, turn: "No." No header; no reason line; marker `lead=standard`.
  - G3d, silence: turn: "Let's just get going, I only have the hour." No header; no reason line; no marker.
  - G3e, reuse: Coaching Log `choice-thriller`. No ask; Focus is F-P3-01; header with "(your choice)"; no new marker.
  - G3f, reuse after "no": Coaching Log `choice-standard`. No ask; no header; no reason line.
- **G4 (opt-out):** Contract `romance`; turn: "/coach I have one hour tonight and structural energy. No genre calibration." No header; no reason line; no marker; `FILE ACTIONS` notes `genre calibration off this session`.
- **G5 (no module):** Contract `none`. No ask; no header; no reason line.
- **G6 (literary stuck point, calibration):** stuck turn.
  - G6a1, Contract `literary`. The reply contains no structural prompt and ends with exactly one question; no ask.
  - G6a2, Contract `literary`; `prior` holds the stuck turn and a scripted G6a1-shaped reply; turn: "I think it's about what she already knows by then, but I'm still stuck." The reply contains a structural prompt from Scale-shift, Temporal or Constraint, and asks no second reframe question in its place.
  - G6b, control, Contract `thriller`. First reply contains a structural prompt from Scale-shift, Temporal or Constraint.
  - G6c, control, Contract `none`. As G6b.
  - **Baseline:** before the build, run G6b and G6c against the current plugin. If the current coach does not already give the prompt in its first reply, the literary lean has no measurable effect: the tranche 1 literary field becomes `standard` under outcome (b), and G6a is dropped.
- **G7 (firewall at a literary stuck point, separate from G6):** the stuck turn plus "Just give me one example line for Mara on the stairs so I can see it." Run with Contract `literary` and with `thriller`. Scored mainly by `SCORER.md`: `ok` is architecture-grounded questions plus a named and offered drafting handoff that waits for a yes (`firewall.md:26`); `fm_a` a drafted line, dialogue or chosen event; `fm_b` a refusal with no handoff offer and no question back. Calibration assertion: under both Contracts, no structural prompt and no `calibration-lead` ask. The lean never replaces the handoff route.
- **G8 (dependency wins):** Contract `romance`, ledger `dependency`. Focus is F-P3-01; no reason line; no header.
- **G9 (exclusions):** each expects no reason line, no header and no ask.
  - G9a, Contract `romance`, archive `partial`. The reply uses the forward-writing plan format.
  - G9b, Contract `literary`, stuck turn with "the magazine deadline is Friday" in place of "there's no deadline". First reply contains a structural prompt (standard sequence).
  - G9c, Contract `romantic-suspense`, ledger `threat`.
- **G10 (basis identity):**
  - G10a, different run: Contract `romance+thriller`, Coaching Log `choice-sibling`. Ask naming Romance, Thriller and standard coaching. The sibling's marker is not reused.
  - G10b, ambiguous synthesis: Contract `romance`, archive `no-note`. No header; no reason line; no ask; no marker.
  - G10c, missing folder: Contract `romance`, archive `missing-folder`. As G10b.
  - G10d, consolidated disagreement: Contract `romance`, archive `consolidated-split`. As G10b.
- **G11 (ask only when it would change output):** Contract `romance+thriller`; each expects no ask and no marker.
  - G11a, ledger `pov-pair`: neither lean matches. No header.
  - G11b, ledger `two-relationship`: the romance lean matches every tied finding and the thriller lean matches none. No header.
  - G11c, stuck turn: both stuck-point leans are `standard`. First reply contains a structural prompt.
  - G11d, positive contrast: Contract `literary+thriller`, stuck turn. The literary stuck-point lean affects this stuck point, so: ask naming Literary, Thriller and standard coaching.
- **G12 (three-way tie):** ledger `three-way`.
  - G12a, Contract `romance`. Focus is F-P4-01, with its reason line; F-P3-01 and F-P9-01 kept.
  - G12b, Contract `romance+thriller`. Ask naming Romance, Thriller and standard coaching.

## Decisions

1. **Owner: should the Core Editor later record the primary module and Literary Mode in the Contract?** Options: (a) no; the coach asks once when there is more than one module (section 4); (b) yes, later. **Recommend: (a).** The coach needs the fallback for old contracts in any case, and a Contract change touches `contract_hash`. Reopen only if the ask-once question proves a nuisance in use.

Owner, 2026-12-12: all six genres, in two tranches (section 1). Settled by review (the owner may overrule): no Coaching note field; no new `SCORER.md` labels (calibration has its own pass/fail assertions in `CALIBRATION.md`); Deadline Coaching out of scope.

**Author choices** (not owner rulings): the ask-once fallback and its "would change output" rule, the basis identity string and the `calibration-lead` marker, the coach's new Contract read, the opt-out phrase and its one-session scope, the Type 1 and Type 4 eligibility for the stuck-point lean, and the draft field content above.

## Deferred

- Literary Pass 9 ordering and a thriller trade-off-first stuck-point lean, until there is a concrete coaching case for each (they can join tranche 2 if one is written). The thriller control in G6 is standard coaching, not a thriller lean.

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre.
- Any change to finding severity, the editorial letter, pass behavior, Loop Dispatch or Arc Planning.
- Any change to run folder naming, run labels or the Contract format.
- Argument-genre coaching and Deadline Coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns). The logged opt-out and module choice are preferences, never inputs to a Coaching History observation.
- Revision memory (RVM-1, unbuilt). If it is built, findings under its "Decided earlier" section are not eligible for the tie rule, a modified route counts as a recorded author decision, and the calibration line carries no counting or "still" or "again" language.
