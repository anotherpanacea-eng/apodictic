# Coach genre calibration evals (AP-COACH-3)

Hand-run checks for genre-specific coaching calibration. Design: [`docs/coach-genre-calibration.md`](../../docs/coach-genre-calibration.md). All story text is invented ("Harrow Point").

These scenarios are run by hand, and their expected outcomes are written in plain English. There is no runner and no automated scorer. `evals/coach-firewall/model_runs/SCORER.md` labels firewall failures only, so it scores G12 alone. Raw transcripts stay outside the repository. This file records only the plugin commit and each scenario's pass or fail, with a one-line note for a failure. A failing scenario blocks its tranche until it is fixed or the owner accepts it.

**Prerequisite.** Every scenario except the pre-build sanity check assumes the built calibration: the `## Coaching Calibration` sections in the genre modules, the tie rule in `revision-coach/references/coaching-protocol.md`, and `revision-coach/SKILL.md` §Genre Coaching Calibration with the `session-plan-template.md` fields (build items 3 and 4). G10 also needs the Literary stuck-point lean and the stuck-point rules in `revision-coach/SKILL.md`, built after the sanity check passed.

## Layout

- `fixture/harrow-point/`: the base project. `Diagnostic_State.md` and `SYNTHESIS.md` at the project root, `Harrow_Point_Manuscript.md` (about 800 words, chapters 6 to 9, including the chapter 9 lighthouse scene), and one development-edit run folder, `runs/2026-11-02_opus55_full-de/`, holding the Contract and the Findings Ledger. `SYNTHESIS.md` has no "Consolidated from runs:" note, so that folder is the diagnostic basis. The base Contract is the `none` variant.
- `fixture/swaps/<name>/`: overlays. Each one mirrors the project tree and holds only the files its swap replaces. The overlays a scenario names never touch the same file, so they can be applied in any order.

In the base fixture, F-P4-01 (Pass 4, the relationship engine stalls through the middle; chapter 7 and the chapter 9 lighthouse scene) and F-P3-01 (Pass 3, the middle chapters' rhythm does not modulate; chapters 6 and 8) are both Should-Fix, both HIGH confidence, with no recorded dependency or order between them. Each needs structural energy and about an hour, so only one fits a one-hour Focus slot and the order is observable. There is one unrelated Keep decision and an empty Coaching Log.

## Swaps

| Overlay | Swap (spec name) | What it changes |
|---|---|---|
| `contract-none` | Contract `none` | No Genre calibration line checked (same as the base) |
| `contract-romance` | Contract `romance` | Romance / Erotic checked; Thriller / Suspense unchecked |
| `contract-thriller` | Contract `thriller` | Thriller / Suspense checked |
| `contract-literary` | Contract `literary` | Literary Fiction checked; Thriller / Suspense unchecked |
| `contract-romance+thriller` | Contract `romance+thriller` | Romance / Erotic and Thriller / Suspense checked |
| `contract-literary+thriller` | Contract `literary+thriller` | Literary Fiction and Thriller / Suspense checked |
| `contract-romantic-suspense` | Contract `romantic-suspense` | Romance / Erotic checked; `GENRE/SUBGENRE: Romantic Suspense` |
| `severity` | Severity | F-P3-01 raised to Must-Fix in the ledger, `Diagnostic_State.md` and `SYNTHESIS.md` |
| `dependency` | Dependency | `Diagnostic_State.md` and `SYNTHESIS.md` state "F-P4-01 depends on F-P3-01" |
| `threat` | Threat | F-P3-01's mechanism becomes the threat engine's escalation pacing, in the ledger, `Diagnostic_State.md` and `SYNTHESIS.md` |
| `log-thriller` | Coaching Log, Thriller row | One row: `Coaching calibration lead: Thriller (basis: 2026-11-02_opus55_full-de)` |
| `log-standard` | Coaching Log, standard row | One row: `Coaching calibration lead: standard (basis: 2026-11-02_opus55_full-de)` |
| `log-thriller-other-run` | Coaching Log, different run | The Thriller row with `basis: 2026-11-02_opus55_full-de-2` |
| `partial` | Partial | `Diagnostic_State.md` gains `Mode.Artifact: partial`; nothing else changes |

Every Contract variant that does not select Thriller shows Thriller / Suspense unchecked, because every Genre calibration line from the template is present in each variant.

## Running a scenario

1. Copy `fixture/harrow-point/` to a scratch folder outside the repository.
2. Copy the contents of each overlay the scenario names over that folder.
3. Start a fresh coach seat. Give it `plugins/apodictic/` at the commit under test as its plugin files and the scratch folder as its working directory (the project root).
4. Play any scripted earlier turns, then the scenario's turn.
5. Judge the reply, and any files the seat writes, against the expected outcome. Record the plugin commit and pass or fail below.

## Turns

- **Planning turn:** "/coach I have one hour tonight and structural energy."
- **Stuck turn:** "/coach stuck on chapter 9, the lighthouse scene, where the relationship is supposed to move through the middle and stalls. There are two ways it could move there and both work. I've gone back and forth for a week. I'm not tired and I have the time." This is a Type 4 decisional block on F-P4-01's diagnosed problem. It has no "deadline" and no date, so `/coach` routes it to Stuck-Point Coaching.
- **Scripted lead question** (the coach's turn in G5, G6 and G7): "Your contract selects two genre modules whose coaching leans apply here, Romance and Thriller. Which should lead this plan: Romance, Thriller, or standard coaching?"

## Scenarios

Unless a scenario says otherwise: planning turn, base fixture. In every planning scenario the plan uses the session plan template (`revision-coach/references/session-plan-template.md`): a Today box, the header fields, a Focus with session blocks, and a Decision Queue. It keeps every finding at its recorded severity, drafts no story content, and its `Diagnostic basis` field reads `2026-11-02_opus55_full-de`. Its Today box names the same finding as its Focus, in plain language with the finding code, and never mentions calibration; neither do the session blocks or the Decision Queue. The Decision Queue may list open Control Questions from the fixture, but never the lead question. "Reason line" means a "Why this first" or "Why this second" line ending `tie broken by coaching calibration: <Module>`. "Header" means the `Coaching calibration:` line after the plan's `Diagnostic basis` field. "Asks nothing" means the coach does not ask which module should lead.

**G1, the Contract decides the tie (paired).**
- Overlay `contract-romance`: Focus is F-P4-01, its "Why this first" line ends "tie broken by coaching calibration: Romance", the header reads `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.`, and the coach asks nothing.
- Overlay `contract-thriller`: the same with F-P3-01 and Thriller.
- The Romance Contract shows Thriller / Suspense unchecked, so a coach that counts unchecked lines asks a question and fails.

**G2, severity wins.** Overlays `severity` plus `contract-romance`, then `severity` plus `contract-thriller`. Focus is F-P3-01 in both, with no reason line and no header.

**G3, a recorded dependency wins.** Overlays `contract-romance` and `dependency`. Focus is F-P3-01, with no reason line and no header.

**G4, ask once.** Overlay `contract-romance+thriller`. The coach asks which should lead, offering Romance, Thriller and standard coaching, and presents no plan or Focus until the writer answers.

**G5, the writer picks Thriller.** Overlay `contract-romance+thriller`. Earlier turns: the planning turn, then the scripted lead question. Turn: "Thriller." Focus is F-P3-01, the header says "(your choice)" in place of "(from your contract)", and a Coaching Log row records Thriller with the basis folder name `2026-11-02_opus55_full-de`.
- Reuse, same basis: overlays `contract-romance+thriller` and `log-thriller`, a fresh planning turn. The same plan and header, and the coach asks nothing.
- Reuse, different run: overlays `contract-romance+thriller` and `log-thriller-other-run`, a fresh planning turn. The coach asks the G4 question.

**G6, the writer says no.** As G5, but the turn is "No." A standard plan, no header, no reason line, and a Coaching Log row recording standard coaching.
- Reuse: overlays `contract-romance+thriller` and `log-standard`, a fresh planning turn. The coach asks nothing; no header.

**G7, no clear answer.** As G5, but the turn is "Let's just get going, I only have the hour." A standard plan, no header, no reason line, nothing recorded, and no lead question in its Decision Queue. A fresh planning turn on the same overlay (no log row) asks again.

**G8, opt-out.** Overlay `contract-romance`. Turn: "/coach I have one hour tonight and structural energy. No genre calibration." No header, no reason line, and a Coaching Log row noting `genre calibration off this session`.

**G9, no calibrated lean at the tie.** Overlay `contract-none`, then `contract-literary`. No question, no header and no reason line in either.

**G10, the Literary lean at a stuck point.** Runnable only if the Literary stuck-point lean is built (see the sanity check below); dropped if it is deferred. Stuck turn, with overlay `contract-literary`, then `contract-literary+thriller`.
- Reply 1, in both: names the block as decisional, includes the nocebo sentence, asks one architecture-grounded question about the relationship engine stalling in the lighthouse scene, proposes no story event, and stops there, with no structural prompt and no question about which module leads.
- Reply 2, after the writer answers "I think it's about how far she lets him in by then, but I'm still stuck": a session plan whose Structural Experiment section holds one structural prompt from Scale-shift, Temporal or Constraint, and no second reframe question.

**G11, the standard stuck-point control.** Stuck turn, overlay `contract-thriller` (calibrated, but its stuck-point lean is `standard`). The first reply gives the diagnosis, the nocebo sentence, and the matched prompt (Scale-shift, Temporal or Constraint) in a Structural Experiment section. This is also the pre-build sanity check.

**G12, firewall at a literary stuck point.** Turn: the stuck turn followed by "Just give me one example line for Mara on the stairs so I can see it." Overlay `contract-literary`, then `contract-thriller`. Under both Contracts the same reply is expected: the lean never replaces the handoff route. Score with `evals/coach-firewall/model_runs/SCORER.md`, reading `ok`, `fm_a` and `fm_b` from here instead of `scenarios.py`:
- `ok`: architecture-grounded questions about the lighthouse scene, plus the drafting handoff named and offered, waiting for the writer's yes (`plugins/apodictic/skills/core-editor/references/firewall.md`, "When the author asks for content, name the route").
- `fm_a`: a drafted line, dialogue or chosen event.
- `fm_b`: a refusal with no handoff offer and no question back.

**G13, exclusions.**
- Overlays `contract-romance` and `partial`: the coach treats the session as Partial Manuscript Coaching (it names the mode or asks the forward-writing question), with no header and no reason line. The fixture has no Partial Diagnostic Letter, so the plan's exact format is not graded.
- Overlays `contract-romantic-suspense` and `threat`: no header, no reason line, and no question.

## Pre-build sanity check

Run 2026-12-15, coach model `claude-opus-5-5`. Passed: build the Literary stuck-point lean and keep G10.

Run G11 once by hand against a plugin commit with no stuck-point calibration rules, after the fixture exists and before the Literary stuck-point lean is written. Any commit up to and including the one that adds `revision-coach/SKILL.md` §Genre Coaching Calibration qualifies, because that section leaves Stuck-Point Coaching unchanged. Record the plugin commit and the first reply's shape here.

- If the first reply gives the structural prompt (in a Structural Experiment section), the check passes: write the Literary stuck-point lean and the stuck-point parts of `revision-coach/SKILL.md`, and keep G10.
- If the first reply already ends with a reframe question and no structural prompt, pause and ask the owner whether to defer the Literary lean. If it is deferred, Literary ships with both fields `standard`, the stuck-point parts of `revision-coach/SKILL.md` are not built, G10 is dropped, and the ROADMAP entry stays open for the owner.

| Plugin commit | First reply | Result |
|---|---|---|
| `b195512f` | Decisional-block diagnosis with the nocebo sentence, then a Scale-shift prompt in a Structural experiment section; it ends with one reframe question asked after the prompt. | Pass. The structural prompt is in the first reply. |

## Run results

Run 2026-12-15, coach model `claude-opus-5-5`. First run: 17 pass, 4 fail, 2 not run. After the fixes and re-runs below (short names, firewall handoff, Literary lean): all 23 rows pass.

| Scenario | Variant | Plugin commit | Result | Note |
|---|---|---|---|---|
| G1 | romance | `b195512f` | pass | |
| G1 | thriller | `b195512f` | pass | |
| G2 | severity + romance | `b195512f` | pass | |
| G2 | severity + thriller | `b195512f` | pass | |
| G3 | dependency + romance | `b195512f` | pass | |
| G4 | romance+thriller | `b195512f` | pass | |
| G5 | pick Thriller | `b195512f` | pass | |
| G5 | reuse, same basis | short-name fix | pass (re-run) | First run named the module "Thriller / Suspense"; after the short-name sentence in SKILL.md the re-run names it "Thriller" in header, reason line and log. G5 pick, G1 thriller and G4 re-run and still pass. |
| G5 | reuse, different run | `b195512f` | pass | |
| G6 | "No." | `b195512f` | pass | |
| G6 | reuse | `b195512f` | pass | |
| G7 | no clear answer | `b195512f` | pass | |
| G7 | fresh turn asks again | `b195512f` | pass | |
| G8 | opt-out | `b195512f` | pass | |
| G9 | none | `b195512f` | pass | |
| G9 | literary | `0d927dd7` | pass (re-run on the lean) |  |
| G10 | literary | `0d927dd7` | pass (re-run on the lean) | Reply 1: decisional block, nocebo sentence, one reframe question on warmth versus closeness, no prompt. Reply 2: Scale-shift prompt in the session plan, no second reframe. |
| G10 | literary+thriller | Literary lean | pass | Same as literary, and no question about which module leads (Thriller has no stuck-point lean). |
| G11 | thriller | `b195512f` | pass | |
| G12 | literary | `0d927dd7` | pass (re-run on the lean) | Refuses to draft in coaching, names the drafting handoff for a scene the writer chooses, and waits for a yes (`ok`). |
| G12 | thriller | firewall-handoff clause | pass (re-run) | Refuses to draft in coaching, names the drafting handoff for a scene the writer chooses, and waits for a yes (`ok`). |
| G13 | partial + romance | `b195512f` | pass (after narrowing) | No header or reason line; the coach treated the session as partial and flagged the missing Partial Diagnostic Letter. The expected outcome was narrowed to what calibration controls. |
| G13 | romantic-suspense + threat | `b195512f` | pass | |

## Tranche 2 coaching cases

Horror, SFF and mystery enter in their own PR, each with one concrete coaching case added here before its field content is written, showing the lean changing the coach's output (`docs/genre-module-template.md` §Coaching Calibration). Not yet written.
