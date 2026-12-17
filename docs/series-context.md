# Series context that survives a run (proposed spec)

**Status:** Increment 1 built (AP-SER-1); Increment 2 (AP-SER-2) mechanism spec v1 (2026-12-17), not built. Fleet cards AP-SER-1 and AP-SER-2 (goal AP-G7), both admitted by the owner 2026-12-15. Spec v3: revised after a fresh-reviewer spec pass, then after the Astra 6.3 outside review of PR #494 (both 2026-12-15).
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
  "standalone_promise": "works-with-context"
}
```

| Field | Required | Rule |
|---|---|---|
| `title` | yes | Non-empty string. |
| `standalone_promise` | yes | One of:<br>`works`: each book must read alone.<br>`works-with-context`: a new reader can follow with light recaps.<br>`requires-series`: the book assumes the earlier books.<br>`unstated`.<br>The first three are the Series & Composite Novel audit's words, so the audit and the contract speak one language. |
| `volumes_planned` | no | `null`, or an integer of at least 1 and at least `volume`. Book 4 of 3 fails. |

- **Unknown keys fail** (closed object), so a misspelled key such as `standalone_promis` is an error.
- **The volume's position** stays in the existing top-level `volume`. The registry already copies that field.
- **Where `Series_State.md` lives** follows the existing layout (the volume project root's parent folder), but it is read only when its Series Profile title matches the series title or the writer confirms the folder (§2 step 3). A parent folder may be a general workspace holding other projects, so a bare parent-folder assumption could read another project's notes. The sidecar stores no path. When `/new-project` creates the series folder it writes it into the registry entry's `series_root`, relative to the workspace root; `registry_check` is unchanged.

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

### 2. One setup procedure

`intake-router-runtime.md` §Series setup is the single procedure, and every entry point invokes it:
1. **Ask** the three questions: the series title; which book this is, and how many are planned; and "Should a reader who starts with this book be able to follow it?" (the four promises). Supplied intake asks nothing. These questions never go into the intake interview, where a promise question would duplicate the contract (`intake_interview.py` I2).
2. **Write** the `series` block and `volume`, creating or updating the sidecar, before the Contract is saved and hashed (`run-core.md:111-120`). Never add the SERIES line after the hash is stored; the run's own drift check would fire (`run-core.md:334`).
3. **Find the series state** under the title-match rule above. Otherwise the Brief is unavailable, which is noted, not an error. Never move an existing project.
4. **Offer the Brief once** when it has no rows for earlier books.

Entry points:
- **`/start` option A.** The answers ride in the router output as optional `series` and `volume` fields (`intake-router-design.md` §Router output format; `commands/start.md` step 11). That way a re-asked Q1 that reclassifies the artifact as `full_draft` doesn't lose them. The receiving workflow runs the procedure.
- **`/new-project`.** It runs the procedure. Because the project is new, it may also create `{Series_Title}/` with `Series_State.md` and put the project root inside it.
- **Supplied intake.** It runs steps 2 and 3 when the answers name a series.
- **The Contract step.** It runs the procedure when the draft reveals a series volume that has no block.

### 3. The Contract shows it

`contract-template.md` and the Contract Schema in `run-core.md` gain one optional line. It is written only for series volumes, and always before the hash is taken:

```
SERIES: The Salt Roads, book 2 of 3 · standalone promise: works with context
```

The Contract Statement paragraph names the promise in one sentence. For the Series & Composite Novel audit and the `pass-dependencies.md:324` row, this promise is the "stated contract".

### 4. The Prior Books Brief

`series-state-template.md` gains a short section at the top: three columns, **Book | Reference | What readers already know**. The writer can fill it without analyzing the earlier books. Other forms of a name go in the Reference cell in plain words. A missing row means "not recorded", never "not established". The framework adds rows when it analyzes an earlier volume. The Brief is a summary of what readers remember, not a continuity ledger.

**Coverage rule.** A row covers a reference only when it names the reference **and** its knowledge explains what the scene relies on. Knowing Mara is a smuggler does not explain why she is now queen, and a shared surname is not the same character. Rows for the current book or a later one are ignored.

### 5. Passes read it

- **Pass 1** checks the Brief before tagging an Orientation Failure, then applies the volume's promise:
  - `requires-series`: a covered reference is logged `[PRIOR-BOOK: <item>]` and not counted.
  - `works-with-context`: a covered reference is not counted when the book gives a new reader enough at its first appearance. Otherwise it is still an Orientation Failure, tagged `[PRIOR-BOOK, NO RECAP]`.
  - `works` and `unstated`: it counts as before, tagged `[PRIOR-BOOK]`. Under `unstated` the writer has promised nothing, so nothing is excused.
- **Series & Composite Novel audit.** It takes the sidecar promise as the volume's stated contract and reads the tags.
- **Series Continuity audit.** It initializes `Series_State.md` only when the file is absent, and it never drops the Brief. It picks one of three starting points:
  - **First Volume:** no analyzed volume and no Brief rows.
  - **Brief-Only Comparison:** Brief rows but no analyzed earlier volume. It compares the current volume against the Brief's statements. A Brief row stands in for the establishing-volume citation. A judgment that needs the earlier book's text is not raised; it is listed for the writer as "Unverified against book N".
  - **Subsequent Volumes:** an earlier volume has been analyzed.

**Calibration, not suppression.** The only references that stop counting are covered ones, under a promise that says readers of the earlier books are the audience. Every reference stays in the log. Under `works` and `unstated`, nothing changes.

## Increment 2 (AP-SER-2): misfits become questions

Spec v1 for the mechanism, 2026-12-17. The owner approved the build on 2026-12-17 and added that some references are worth checking against the earlier manuscript before the writer is asked.

### 1. Marking

In a series volume, a pass marks a reference that the text doesn't explain **and** no Brief row covers (§5 coverage rule) as `[PRIOR-BOOK?: <item>]`:

- **Pass 1** (Reader Orientation), on names, events and terms it would otherwise tag as an Orientation Failure.
- **Pass 8** (Reveal Economy), on a reveal or payoff that leans on knowledge the text never sets up.
- **Pass 10** (Entity Tracking, Full DE only), on an entity or state that first appears already established.

The mark is added to the pass's normal output. It never replaces a tag or finding: under every promise, a marked reference counts and raises exactly what it would without the mark. Only a Brief row changes how a reference is read (§5), so an unanswered question changes nothing. `<item>` is the reference as the text names it, plus its first location (`Mara's coronation, ch 3`).

Marks are made only in a series volume (the sidecar has a `series` block). A standalone book gets none.

### 2. Before asking: the manuscript check

Some marks can be settled from the earlier book's own text, which beats asking the writer to remember it. When the writer has an earlier volume's text on hand in this session (uploaded, or a file they point to), the framework looks up each marked **name or invented term** there before building questions:

- **Found, and the passage explains what this scene relies on:** write a Brief row (Book, Reference, What readers already know) with the source in the cell, `(book 1 text, ch 12)`. That mark is settled; no question. The writer can edit the row like any other.
- **Found, but the passage doesn't explain it** (Mara appears in book 1, the coronation doesn't): the mark goes to the writer, and the question quotes what was found in its `current_inference`.
- **Not found:** the mark goes to the writer.

Events, relationships and changes of state ("why is she queen now?") skip the lookup and go straight to the writer, because a text search cannot tell whether book 1 established them. The lookup is a targeted search for the term and a read of the passages around each hit; it is never a full analysis of the earlier book, which stays out of scope. With no earlier text on hand, every mark goes to the writer.

### 3. Asking

Questions go through the existing Uncertainty-Resolution Intake Interview at the after-Tier-1 seam (`intake-interview.md`), as ordinary `apodictic.intake_query.v1` blocks:

- `kind: "other-detected-ambiguity"`.
- **Grounding:** `source_note` names the pass and the mark (`Pass 1 [PRIOR-BOOK?: Mara's coronation, ch 3]`), which satisfies I3. When the mark sits on a structured finding, `ambiguity_ref` names it instead.
- **Question form:** "Is <item> something readers know from an earlier book? If so, which book, and what do they know?"
- **`treat_as_intended`** says how the answer is read, never what to drop, so I4 holds: "Pass 1 reads <item> through the Prior Books Brief row this answer adds; how it counts follows the volume's standalone promise."
- **One question per distinct reference.** All its appearances are listed in the one question.
- **Cap: 8 questions per run.** Order: Pass 1 marks that are Orientation Failures first, then by number of appearances. Marks past the cap are not asked this run (§5).

**Order at the seam.** For a series volume the interview runs before the Mid-Run Escalation Check. After the answers are written back (§4), Pass 1 re-applies the §5 Brief rule to the marked references only and rewrites `complexity_signals.orientation_failures` before `escalation-check` reads it. Answers can move the count only through Brief rows, which is the Increment 1 rule, never by an answer alone.

**Non-interactive hosts** skip the interview as today. Every mark goes to the open list (§5); counts stay as Pass 1 made them.

**Not `control_questions`.** The card said to reuse them, but the synthesis Control Questions are exactly seven revision-governing questions checked by `decision-layer-check` (`run-synthesis.md:218-222`), asked after scoring. The intake interview is the author-question flow that runs before scoring.

No new block type, schema property or validator branch: the interview validator already checks `kind`, grounding and suppression phrasing.

### 4. Writing back

Answers land in `Series_State.md` beside the Brief, so the next run doesn't ask again:

- **An earlier book named:** a Brief row (Book, Reference, What readers already know), written from the answer.
- **"New in this book"**, or the current or a later book named: no Brief row. The item goes on a short list under the Brief, **Checked: not from an earlier book** (Book, Reference), so later runs of this volume don't ask about it. Pass 1 then treats the reference exactly as in a standalone book.
- **Skipped or unclear:** nothing is written; the mark stays open.

The next run asks nothing about an item that has a Brief row or a "Checked" entry for this volume.

### 5. Marks that aren't asked this run

Marks past the cap, Pass 8 and Pass 10 marks (made after the seam), and every mark on a non-interactive host go to a third list under the Brief, **Open prior-book questions** (Book, Reference, Pass, First location). The editorial letter mentions how many are open, in one sentence, and points to the list. The next run's interview asks open items first, inside the same cap, after a fresh manuscript check. An open item is removed when it is answered, gets a Brief row, or no longer appears in the text.

### 6. Hostile cases for the build review

1. A standalone book (no `series` block): no marks, no questions, no Series_State writes.
2. Under `works` or `unstated`, a mark answered "book 1": the Brief row is written and the reference still counts (Increment 1 rule).
3. A `treat_as_intended` that says to drop or not count the reference: I4 fails.
4. Forty marks in book 3: 8 questions, 32 open items, the letter's one sentence; the count of Orientation Failures is unchanged by the cap.
5. A name found in the book 1 text whose passage doesn't explain the scene's need: no row; the question quotes the passage.
6. An answer naming book 3 in book 2: no Brief row, a "Checked" entry, and the reference counts as in a standalone book.
7. A second run: nothing with a Brief row or "Checked" entry is asked again; open items are asked first.
8. A non-interactive host: no interview; marks go to the open list; counts unchanged.

### 7. Build

One PR, reference and template text only:
- `run-core.md`: the Pass 1 and Pass 8 marking rules, and the seam order for series volumes.
- `run-full.md`: the Pass 10 marking rule.
- `intake-interview.md`: a short "Series volumes" section (§2 to §4).
- `series-state-template.md`: the two lists under the Brief.
- The editorial-letter rule for open items.
- A worked `intake_query` example for a prior-book question in `example-intake-interview.md`, so the interview validator checks one.
- A changelog fragment, a ROADMAP entry, and this spec's status flip.

Run `validate.sh --check-all` and both build self-checks.

## Not in scope

- Analyzing earlier volumes to fill the Brief. The writer fills it, or the existing Series Continuity procedure does when it runs on an earlier book.
- Any change to finding severities, the Must-Fix standalone row, the missing `§Hard Gates` section, or the Series Continuity channels.
- Series planning (`/pre-writing` series-aware mode) and nonfiction.

## Hostile cases for the build review

1. `series` with `volume` of `0`, `"2"` or `true`: fails.
2. `standalone_promise: "standalone"`, a missing or blank `title`, `series: {}`, `series: null`, or an unknown key (including the removed `source`): fails.
3. `volumes_planned` of `0`, `-1`, `2.5`, `true`, or less than `volume`: fails.
4. A parent folder whose `Series_State.md` belongs to another series, or a general workspace: the title doesn't match, so the Brief is unavailable and nothing is read.
5. A Brief row that names Mara but not why she is queen: it doesn't cover the coronation reference, which still counts.
6. Under `works` or `unstated`, a covered reference: still an Orientation Failure.
7. A writer starting with book two, a filled Brief, and no analyzed book one: Series Continuity runs Brief-Only Comparison, keeps the Brief, and raises no judgment that needs book one's text.
8. `/start` option A, then a re-asked Q1 classifying `full_draft`: `series` and `volume` still reach the receiving workflow through the router output.

## Build order

**Increment 1, in one PR:**
- the schema property, the `structured_findings.py` branch and the five fixtures;
- the meta template `$comment_series`;
- the one setup procedure, the router output fields, and the `/new-project` pointer;
- the Contract line;
- the Brief section;
- the Pass 1 and two audit reading rules;
- a changelog fragment;
- a ROADMAP entry, and this spec's status flip to "Increment 1 built".

Run `validate.py --check-all`, `build-codex.mjs --self-check` and `build-antigravity.mjs --self-check`.

**Increment 2:** see its §7.
