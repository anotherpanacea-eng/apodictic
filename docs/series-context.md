# Series context that survives a run (proposed spec)

**Status:** Increment 1 built (AP-SER-1); Increment 2 (AP-SER-2) proposed, not built. Fleet cards AP-SER-1 and AP-SER-2 (goal AP-G7), both admitted by the owner 2026-12-15. Spec v2, revised after a fresh-reviewer spec pass (2026-12-15).
<!-- built-when: plugins/apodictic/skills/core-editor/references/series-state-template.md contains "## Prior Books Brief" -->

**Done bars (from the cards):**
- **AP-SER-1.** `/start`'s series route and `/new-project` write a `series` block to `Diagnostic_State.meta.json`. The Contract shows the series position and the standalone promise. `Series_State.md` gains a short **Prior Books Brief**, usable without analyzing earlier volumes. Passes read it. `validate.sh --check-all` is green.
- **AP-SER-2.** In a series volume, Passes 1, 8 and 10 mark unexplained references as possible prior-book dependencies, which are defects only when the standalone promise says the book must read alone. They reach the author as questions. Answers land in `Series_State.md`, so the next run does not ask again. No new validator suite.

**Build fields:** `tier: SIMPLE`, builder Claude Opus, outside review by Astra or Neon before merge. The work is reference and template text in about eight files, one schema property, one validator branch with fixtures, and a ROADMAP entry.

## The gap

Take a writer on book two of a series. They answer `/start`'s series question and pick "Work on one book". The router then re-asks Q1 "with series context noted" (`intake-router-runtime.md:101-109`), but nothing records that note. The sidecar has a bare `"volume": 1` (`diagnostic-state-meta-template.json:5`). The Contract schema has no series field (`run-core.md:26-41`, `contract-template.md`). `Series_State.md` fills only from earlier volumes the framework has itself analyzed (`series-continuity.md` §Procedure).

So a later volume runs as if it were standalone. Pass 1 tags every character or event the reader is meant to know from book one as an **Orientation Failure** ("Where am I? When? Who's speaking?", `run-core.md:445`). Those counts also feed the mid-run escalation check (`run-core.md:451`; `escalation_check.py` T3, `orientation_failures > 3`). A writer who has not run book one through APODICTIC has no way to tell the passes what book one established.

What already exists and is reused:
- **The idea of a standalone promise.** The Series & Composite Novel audit's per-part **Standalone Function Test** (`series-composite-novel.md:33-46`) and its per-part summary vocabulary *works / works with context / requires series* (`:320`). There is also the Must-Fix row "Standalone-function failure (volume cannot be read solo per stated contract)" (`pass-dependencies.md:324`). That row cites `series-composite-novel.md §Hard Gates`, a section that does not exist. That gap predates this spec and is out of scope, but this spec gives the row's "stated contract" a real source: the sidecar promise.
- **The series folder layout.** Each volume has its own project folder, and `Series_State.md` sits in the parent series folder (`output-structure.md:62-80`). The registry already carries an optional `series_root` (`project_entry.v1`, workspace-relative, untyped).
- **The author-question loop.** The Uncertainty-Resolution Intake Interview at the after-Tier-1 seam (`run-core.md:311-319`, `intake-interview.md`, `validate.py intake-interview`). It provides `source_note` grounding and the I4 calibrate-not-suppress rule.

## Increment 1 (AP-SER-1): record it, show it, read it

### 1. The sidecar `series` block

`series` is an optional object in `Diagnostic_State.meta.json`. If it is absent, the volume is not a series volume. Every existing sidecar stays valid, and nothing changes for standalone books.

```json
"series": {
  "title": "The Salt Roads",
  "volumes_planned": 3,
  "standalone_promise": "works-with-context",
  "source": "router"
}
```

| Field | Required | Rule |
|---|---|---|
| `title` | yes | Non-empty string. |
| `standalone_promise` | yes | One of:<br>`works`: each book must read alone.<br>`works-with-context`: a new reader can follow with light recaps.<br>`requires-series`: the book assumes the earlier books.<br>`unstated`.<br>The first three are the Series & Composite Novel audit's words, so the audit and the contract speak one language. |
| `volumes_planned` | no | `null`, or an integer of at least 1 and at least `volume`. Book 4 of 3 fails. |
| `source` | no | One of `router`, `new-project`, `supplied-intake`, `author`. Provenance only. |

- **Unknown keys fail** (closed object), so a misspelled key such as `standalone_promis` is an error.
- **The volume's position** stays in the existing top-level `volume`. The registry already copies that field.
- **Where `Series_State.md` lives** follows the existing layout: the volume project root's parent folder. When the project is registered, `/new-project` writes that parent folder into the registry entry's `series_root`, relative to the workspace root. The sidecar stores no path, which avoids two path conventions for one fact. `registry_check` is unchanged (it doesn't drift-check `series_root`).

**Validation** is a new branch in the existing `structured-findings` validator. The validator walks only arrays today (`structured_findings.py:91-138`, `apodictic_artifacts.py:192-200`), so a schema property alone would check nothing. When `series` is present, `validate_sidecar_obj` will:

1. Call `art.validate_obj(obj["series"], sidecar_schema["properties"]["series"], "<label>.series")`. The schema property is typed with `required: ["title", "standalone_promise"]`, the two enums, and `additionalProperties: false`. Strings carry `type`. `volumes_planned` carries **no** `type` in the schema, because a list type (`["integer","null"]`) makes `_type_ok` raise (`apodictic_artifacts.py:214-220`). The branch checks it by hand instead.
2. Check by hand:
   - `title` is non-empty after stripping.
   - `volumes_planned` is `null`, or an `int` that is not a `bool`, is at least 1, and is at least `volume`.
   - The top-level `volume` is an `int` that is not a `bool` and is at least 1. This sits beside the existing triage cross-field rule (`:119-137`).
3. Reject `"series": null` ("series must be an object or absent").

Fixtures (`sf.<pass|fail>.<name>.json`):
- `sf.pass.series_block.json`
- `sf.fail.series_promise.json` (the old word `standalone`)
- `sf.fail.series_unknown_key.json`
- `sf.fail.series_volume_bool.json` (`volume: true`)
- `sf.fail.series_planned_below_volume.json`

This protects a contract that later passes read. It is a branch in an existing validator, not a new suite. The shared `validate_obj` engine is unchanged.

**The meta template** gets a `$comment_series` string describing the block. It gets no live `series` key, so standalone books stay unchanged and `--check-all`'s structured-findings run on the template (`validate_canonical.py:447-451`) stays green.

### 2. Who writes it

- **`/start` series route, option A** (`intake-router-runtime.md` §If Artifact = `series`). After "Work on one book", and before re-asking Q1, ask three short questions:
  1. The series title.
  2. Which book this is, and how many are planned, if known.
  3. "Should a reader who starts with this book be able to follow it?" Answers: the three promises, plus "not sure" (`unstated`).

  Write `series` and `volume` when the sidecar is created, with `source: "router"`. These questions belong to `/start`. They never go into the intake interview, where a promise question would duplicate the contract (`intake_interview.py` I2).
- **`/new-project`** step 3. When the writer says the book is part of a series:
  - Ask the same three questions.
  - Create or confirm the series folder layout. If the project root is not already inside a series folder, offer to create `{Series_Title}/` and put the volume folder in it.
  - Create `Series_State.md` there from the template if none exists. Never overwrite an existing one.
  - Write the block and `volume`.
  - At step 7, use the same `volume` in the registry entry and set `series_root`.
- **Supplied intake** (`[Project]_Intake_Answers.md`, `intake-router-runtime.md` §8). Read the same three answers when present, with `source: "supplied-intake"`. When they are absent, write nothing.
- **Contract step.** The draft contract or the writer's corrections may show that the book is a series volume while the sidecar has no `series` block. In that case, ask the three questions and write the block **before** the Contract is saved and hashed (`run-core.md:111-120`). Never write it silently. Never add the SERIES line after the hash is stored: that would fire the run's own drift check (`run-core.md:334`). If the block is added later in a run, the line waits for the next run's contract.

### 3. The Contract shows it

`contract-template.md` and the Contract Schema in `run-core.md` gain one optional line. It is written only for series volumes, and always before the hash is taken:

```
SERIES: The Salt Roads, book 2 of 3 · standalone promise: works with context
```

The Contract Statement paragraph names the promise in one sentence. For the Series & Composite Novel audit and the `pass-dependencies.md:324` row, this promise is the "stated contract".

### 4. The Prior Books Brief

`series-state-template.md` gains a section at the top, before the Series Profile:

```markdown
## Prior Books Brief

*What a reader of the earlier books knows on page one of the current book. The writer can fill any
part of it in a few minutes. The framework adds rows when it analyzes an earlier volume or when the
writer answers a prior-book question. Partial is fine: a missing item means "not recorded", never
"not established". Write `\|` for a pipe inside a cell.*

| Book | Kind | Item (aliases after " / ") | What the reader knows | Source |
|---|---|---|---|---|
| 1 | character | Mara Teague / Mara / Teague | Smuggler; lost her brother at the salt flats; owes Ivo a debt | writer |
| 1 | event | The Burning of Lenk / Lenk | The harbour fire that ends book 1; Mara set it | writer |
| 1 | rule | Salt-binding | Costs the binder a memory each time | analyzed (runs/2026-11-02_core-de) |

## Open Prior-Book Questions

| Asked from | Reference | Where | Status |
|---|---|---|---|
```

- **Book** is an integer. **Kind** is one of `character`, `event`, `place`, `rule`, `thread`, `term`. **Source** is `writer`, `analyzed (<run folder>)` or `answer (<run folder> IQ-NN)`. The Open Prior-Book Questions table is used by Increment 2 (§8).
- **Matching rule.** A reference matches a row when it equals the Item or one of its aliases, case-insensitively, as a whole word or phrase. There is no partial or fuzzy match.
  - A row whose Item is not a specific name ("everything in book 1", "the backstory") matches nothing, and the run says so once in the Pass 1 artifact.
  - Rows whose Book is the current volume or later are ignored.
- The Brief summarizes what a reader remembers. It is not a continuity ledger. The ledgers below it stay with the Series Continuity audit and keep their meaning.

When `/start` or `/new-project` sets up a series volume and the Brief has no rows for earlier books, offer once: "Want to jot down what readers of the earlier books already know? A few lines is enough, and it keeps the passes from flagging those references as confusing." Accept a skip.

### 5. Passes read it

- **Loading.** When the sidecar has a `series` block, the run loads the Prior Books Brief from the parent folder's `Series_State.md` alongside the Contract, in every mode. The Brief is short by design. A missing file or an empty Brief is noted in the Pass 1 artifact. It is not an error.
- **Pass 1 (Reader Experience).** Pass 1 may be about to tag an Orientation Failure on a name, event or term the text does not explain. It checks the Brief first. A matching reference is logged as `[PRIOR-BOOK: <item>]` in the reader experience log and is **not** counted in `complexity_signals.orientation_failures`. There are two exceptions:
  - When `standalone_promise` is `works`, the reference still counts, because a book that must read alone owes the reader that orientation.
  - When it is `works-with-context`, a match with no recap at its first appearance is also logged as `[PRIOR-BOOK, NO RECAP]` for the Series & Composite Novel audit. It is not counted as an Orientation Failure.
- **Series & Composite Novel audit.** Its per-part standalone assessment takes the sidecar promise as the volume's stated contract and uses the Brief's rows to name what a new reader is missing. Its procedure gains one line saying where the promise comes from. The audit itself does not change.
- **Series Continuity audit.** Its "Subsequent Volumes" procedure may run against a `Series_State.md` that holds only a Brief, with no analyzed earlier volume. It then checks the current volume against the Brief's rows only, and says so in its output.

**Why this is calibration and not suppression.** A reference the earlier books already established is not a disorientation for the reader the promise names, so it was never an Orientation Failure for that reader. The reference is still logged, with its item and book. Its first-appearance recap is still assessed under `works-with-context`, and under `works` nothing changes. The Brief is the writer's own record, written before the run, and the same matching rule applies to every reference. That is the same move the intake interview makes when it tells a pass to assess a braid as intended (`intake-interview.md` §The firewall).

## Increment 2 (AP-SER-2): misfits become questions

### 6. Possible prior-book references are marked, and still count

In a series volume, Passes 1, 8 and 10 mark a reference that the text does not explain **and** that matches no Brief row as `[PRIOR-BOOK?: <item>]`:
- **Pass 1:** names, events and terms the reader is assumed to know.
- **Pass 8 (Reveal Economy):** a reveal or payoff whose setup is not in this book.
- **Pass 10 (Entity Tracking):** an entity whose first mention treats it as known.

The mark is added to the pass's normal output. Nothing is held back. Every marked reference still produces exactly what it produces today: an Orientation Failure counted in `orientation_failures`, or the pass's usual finding. Only an answer (§7) or a Brief row changes how it is read. An unanswered mark, a skipped interview or a non-interactive host leaves today's behaviour intact.

### 7. Asked through the existing intake interview

- **Pass 1 marks** are asked at the after-Tier-1 seam.
- **Pass 8 and Pass 10 marks** come from Tier 2, after that seam. They are written to the Open Prior-Book Questions table instead (§8) and asked at the next run's seam.

Each question is an `apodictic.intake_query.v1` block with `kind: "other-detected-ambiguity"`, grounded by `source_note` (the pass and location of the reference):

```json
{
  "schema": "apodictic.intake_query.v1",
  "id": "IQ-03",
  "kind": "other-detected-ambiguity",
  "ambiguity_ref": "",
  "source_note": "Pass 1, ch. 2: 'after Lenk' is used without explanation ([PRIOR-BOOK?: Lenk]).",
  "current_inference": "Refers to an event from an earlier book.",
  "confidence": "LOW",
  "question": "Is 'Lenk' something readers know from an earlier book? If so, which book, and what do they know?",
  "answer": "Book 1. The harbour fire at the end; Mara set it.",
  "treat_as_intended": "Pass 1 reads 'Lenk' as a prior-book reference from book 1 and assesses its first appearance against the standalone promise."
}
```

- **Cap and grouping.** One query per distinct item, not one per occurrence. At most **five** prior-book queries per run, choosing the items that appear most often. The rest go to the Open Prior-Book Questions table for the next run.
- **Wording.** `treat_as_intended` always uses the form "<Pass> reads '<item>' as a prior-book reference from book N and assesses …". That says how to read the reference, and it never names a flag to drop. The spec's example passes the existing validator's I3 and I4 checks. This was checked on a scratch fixture during spec review.
- **Seam order for series volumes.** At the after-Tier-1 seam, the prior-book questions run **before** the escalation check. Each answer that names an earlier book lowers `complexity_signals.orientation_failures` by that reference's occurrences, and the sidecar is rewritten before `escalation-check` reads it. An unanswered mark keeps counting. So the escalation check never sees a count lowered by anything other than the writer's own answers or Brief rows. Without answers, the count is today's.

No validator changes: the kind, the grounding and I4 already fit. The build adds one I4 regression fixture with the bad phrasing ("Pass 1 drops the flag on 'Lenk'") so the wording rule stays enforced.

**Why not `control_questions`.** AP-SER-2's card says "reuse control_questions". But the synthesis Control Questions are exactly seven revision-governing questions, mechanically checked by `decision-layer-check` (`run-synthesis.md:218-222`). They also come after the passes have already scored the references. The intake interview is the existing author-question flow that runs before the scoring, which is what this feature needs. This spec uses it instead and flags the swap for review.

### 8. Answers write back, so nobody asks twice

- **An answer naming an earlier book** adds a Brief row with `Source: answer (<run folder> IQ-NN)`. Any matching Open Prior-Book Questions row is marked `answered`.
- **An answer naming the current or a later book** is treated as "new here".
- **"New here":** nothing is added to the Brief. The reference is assessed as an ordinary in-book reference, which is today's behaviour. The open row is marked `new here`, so the item is not asked again.
- **Before generating a query,** the run checks the Brief and the Open Prior-Book Questions table. An item already in the Brief is read as in §5. An item marked `new here` is not asked again. Pass 8 and 10 rows still `open` are asked at this run's seam, within the cap.
- **Memory across runs.** `Series_State.md` is the memory across runs and volumes, so no new sidecar field is needed. Two volumes answering the same item in parallel can add two Brief rows. The next run reads both, and neither deletes the other. Merging them is the writer's call.

## Not in scope

- Analyzing earlier volumes to fill the Brief. The writer fills it, or the existing Series Continuity procedure does when it runs on an earlier book.
- Any change to finding severities, the Must-Fix standalone row, the missing `§Hard Gates` section, or the Series Continuity channels.
- Series planning (`/pre-writing` series-aware mode) and nonfiction.

## Hostile cases for the build review

1. `series` with `volume` of `0`, `"2"` or `true`: fails.
2. `standalone_promise: "standalone"`, a missing `title`, `title: "  "`, `series: {}`, `series: null`, or an unknown key: fails.
3. `volumes_planned` of `0`, `-1`, `2.5`, `true`, or less than `volume`: fails.
4. A volume folder with no `Series_State.md` in its parent folder: Pass 1 notes the missing Brief and runs as today. No error.
5. A Brief row "everything in book 1": matches nothing, noted once.
6. Under `works`, a Brief-listed reference with no recap: still an Orientation Failure.
7. A Brief row for the current or a later book: ignored.
8. A `treat_as_intended` saying the flag on an item is dropped: I4 fails it (the regression fixture).
9. Thirty marked items in book 3: five questions; the rest go to the Open Prior-Book Questions table.
10. The interview is skipped on an interactive host: every mark still counts, as today.

## Build order

**Increment 1, in one PR:**
- the schema property, the `structured_findings.py` branch and the five fixtures;
- the meta template `$comment_series`;
- the router and `/new-project` steps;
- the Contract line;
- the Brief section;
- the Pass 1 and two audit reading rules;
- a changelog fragment;
- a ROADMAP entry, and this spec's status flip to "Increment 1 built".

Run `validate.py --check-all`, `build-codex.mjs --self-check` and `build-antigravity.mjs --self-check`.

**Increment 2, in a second PR on top,** after Increment 1's outside review. It flips the status to built, with `built-when` moved to "contains `## Open Prior-Book Questions` and run-core.md contains `[PRIOR-BOOK?`".
