# State Lifecycle & Revision Rounds

*Reference file for the APODICTIC Development Editor. Loaded by `/start` (resume gate), `/coach` (revision coaching), and revision round workflows.*
*See also: `handoff-protocol.md` for scene-level execution mode transitions.*

---

## State Gardening Protocol

Over multiple revision rounds, `Diagnostic_State.md` accumulates session history, handoff history, coaching log entries, and resolved material. Unchecked growth crowds active context and makes the resume gate slower. State gardening prevents this entropy.

### Trigger

State gardening runs at the resume gate in `/start`. The trigger is the `state_lines` field in `Diagnostic_State.meta.json` (updated by `python scripts/validate.py state-lines`).

| State Lines | Action |
|---|---|
| < 300 | No gardening needed |
| 300–500 | Advisory: "State file is growing. Consider archiving after this session." |
| > 500 | Required: run gardening before proceeding |

### Gardening Procedure

When gardening is required (or when the user accepts the advisory):

1. **Archive the full state.** Copy `Diagnostic_State.md` to `Diagnostic_State_Archive_[datetime].md` in the project root (same directory as the active state file), where `[datetime]` is ISO 8601 format truncated to minutes (e.g., `2026-04-01T14-30`). Use hyphens instead of colons for filesystem safety. This prevents collision if gardening runs twice on the same day. This is the permanent record — never modify archives.

2. **Compress completed sessions.** Replace each completed session entry in the Session History with a one-line summary:
   ```markdown
   ### Session [N] (archived)
   - [Date]: [Focus]. [Key outcome in one sentence]. Full record: Diagnostic_State_Archive_[datetime].md
   ```

3. **Compress resolved handoffs.** Replace each resolved handoff (Outcome = "resolved") with a one-line summary:
   ```markdown
   ### Handoff [N] (archived)
   - [Scene]: Resolved [date]. Full record: Diagnostic_State_Archive_[datetime].md
   ```
   Unresolved and partially-resolved handoffs remain in full.

4. **Archive resolved control questions.** Move questions with status "answered" to an "Archived Questions" subsection at the bottom of the Control Questions section. Keep only the question text and answer — drop the "why it matters" rationale. Open and deferred questions remain in full.

5. **Compress completed revision steps.** In the Revision Progress checklist, replace completed steps with:
   ```markdown
   1. [x] Contract drift (resolved Session 3)
   ```
   Remove the Change Log entries that correspond to archived sessions. Keep only entries from active (non-archived) sessions.

6. **Update the sidecar.** Set `state_lines` to the new line count. Update `session_count` and `handoff_count` if entries were archived.

7. **Verify.** The gardened state file should be < 300 lines. If it isn't, the manuscript may have unusually many active handoffs or unresolved questions — this is information, not a failure.

### What Gardening Preserves

- All unresolved material (open control questions, active handoffs, in-progress revision steps)
- The full Root Causes table (always active — never archived)
- The full Triage Summary (always active)
- The full Author Decisions section (always active — these are live revision commitments)
- **Active finding dispositions** — the declined/deferred markers and their reason lines (§Finding Dispositions): load-bearing state, never archived — they are what prevents re-flagging (same class as the Author Decisions section)
- All coaching log entries (append-only, not compressed — the revision coach depends on the full log; the disposition markers ride along)
- Every `returning-check` line, and the newest "Returning check still open" entry for each diagnosis, kept whole (§Returning-Writer Check)
- The current Mode section

### What Gardening Compresses

- Completed session history → one-line summaries with archive pointers
- Resolved handoff history → one-line summaries with archive pointers
- Answered control questions → question + answer only (rationale archived)
- Completed revision steps → checkbox + session reference
- **Superseded finding dispositions** (the id has reached `revised`) → the one-line archive form, like resolved handoffs:
  ```markdown
  - F-P5-01: declined session 12, later revised session 15. Full record: Diagnostic_State_Archive_[datetime].md
  ```
  Active dispositions are never compressed (see Preserves above). The sidecar record is untouched — JSON is not gardened; supersedence already handles precedence.
- Old change log entries → archived with their sessions

### Design Principle

State gardening is to `Diagnostic_State.md` what garbage collection is to a codebase: pay down entropy continuously in small increments rather than letting it compound. The archive preserves everything; the active state file keeps only what the system needs to make its next decision.

---

## Revision Round Protocol

When re-analyzing a manuscript after author revision, use this protocol instead of starting fresh.

### Revision Round Intake

Run §Returning-Writer Check first, unless it is what sent the writer here. Then, before running passes, gather:

1. **What changed?** — List major revisions since last analysis (structural changes, added/cut scenes, character modifications)
2. **Which flags were addressed?** — Mark which previous flags the author attempted to fix
3. **Which flags were declined or deferred?** — Read the engine record first: the earlier draft's dispositions in `execution.finding_marks` + the pinned disposition markers (§Finding Dispositions below) carry its set-aside decisions with reasons and triggers. They are about that draft's findings; the new draft's ledger numbers its own, so nothing there is set aside until the author says so for this draft. Ask the author only about gaps (a set-aside they mention that was never recorded), and record any new answer as a disposition, not a prose-only note
4. **New concerns?** — What does the author now suspect isn't working?
5. **Revision memory (when the project has one).** After this run's ledger and snapshot are filed under `runs/`, run `python scripts/validate.py revision-memory match <project_root> <run> --write` to grade each remembered decision against the new draft, then `revision-memory <project_root>` to check it. Matching only reads the ledger and snapshot; the letter shows the result through its "Decided earlier" subsection (`run-synthesis.md` §4). Only the author records decisions, with `revision-memory --record <project_root> <run>` in their own terminal (`docs/revision-memory-across-drafts.md`); the same step takes their "keep" or "reopen" on a revisit offer (or, with an `RM-NN` at the end, on any one decision) and their "same problem" or "different problem" on a match. `revision-memory view <project_root>` shows the writer everything memory holds. How the coach and `/start` use memory (revisit offers, the author's own route, what never to write): `revision-memory-protocol.md`.

### Revision Round Constraints

**DO NOT:**
- Re-flag issues the author explicitly declined to address (respect their choices — the declined set is the engine record, this draft's dispositions in `execution.finding_marks` + the markers that name this draft, §Finding Dispositions below. A finding in a new draft that looks like one they declined in an earlier draft is reported, with a line saying so and asking whether the decision still stands; this constraint is applied by the round *workflow* when composing the report — `regression-diff` stays evidence-only)
- Run full fresh analysis unless §When to Reset to Full Analysis calls for it
- Apply stricter standards to revised sections than to original analysis

**DO:**
- Focus analysis on changed material + ripple effects
- Check whether addressed flags are now resolved
- Track whether fixes created new problems
- Compare current state to previous Diagnostic State

### Revision Round Passes

**Targeted Pass Sequence:**
1. **Delta Scan:** Identify all changed sections (author-reported + text comparison if available)
2. **Ripple Check:** For each major change, trace downstream effects (Does cutting Chapter 3 break setup for Chapter 12?)
3. **Resolution Verification:** For each "addressed" flag, confirm fix landed (Did the added motivation scene actually establish motivation?)
4. **New Issue Detection:** Run standard passes ONLY on changed sections
5. **Integration Check:** Verify changed sections integrate with unchanged material

### Revision Round Output

**Revision Report** (not full diagnostic) — save as `[Project]_Revision_Report_[runlabel].md` at the run folder (the `revision_round` gate's `revision_report` artifact; the distinct name keeps it from colliding with the deadline-coaching `[Project]_Revision_Calendar_[runlabel].md`):
- Flags resolved: [list with verification notes]
- Flags still present: [list with updated evidence]
- New issues introduced: [list with locations]
- Ripple effects detected: [list with severity]
- Next priority: [single most important remaining issue]

If the returning-writer check led to this round, settle it once the report is filed (§Returning-Writer Check, "Once per return").

**Lifecycle advance.** For each finding the round confirms **resolved** (the *Flags resolved* list — **not** *Flags still present*), mark it resolved in the Revision Report with an explicit marker `<!-- resolved: <id> in: runs/<folder> -->`, where `<folder>` is the run folder whose ledger holds the finding (the marker counts for no other draft, and one without `in:` counts for none), then advance its **Finding Lifecycle ID** to `revised` (the third lifecycle state, `locked → delivered → revised`) by **one of two writers**, depending on whether the project is runner-governed:

- **Runner-governed project** (the sidecar carries an `execution.gate_events` log): clear the round through the gate — `python scripts/validate.py gate revision_round <run_folder>` then `python scripts/validate.py gate --attest revision_round <run_folder>`. The gate folds the resolved markers that name its own run folder into that draft's `execution.finding_marks["runs/<folder>"].states[<id>] = "revised"`, and lists every marker it left out with the reason: pass those lines on to the author. Writing the field by hand is **forbidden** for these projects — it would drift from the gate fold and fail `gate --check-state`'s `pointer == fold` invariant.
- **Non-runner-governed project** (no `gate_events`): write `execution.finding_marks["runs/<folder>"].states[<id>] = "revised"` **directly**, under the same draft the marker names — there is no gate log to fold and no `pointer == fold` invariant, so the direct write is correct and remains the path for the common case.

A finding under *Flags still present* / *New issues introduced* is named (bare) but carries **no** resolved marker, so it correctly stays `delivered`. A finding that **regresses** in a later round is **not** demoted in place (`revised` is terminal per ledger id; the fold is forward-only) — re-diagnosis (the `revision_round` gate's `allowed_next` is `run_synthesis`) gives it a fresh `F-…` id. `python scripts/validate.py finding-trace <run_folder>` then audits completion by ID — a finding marked resolved but left below `revised` in the sidecar is W3 (advisory; ERROR under `--strict`), and a finding the report **mentions as unresolved** while the sidecar marks it `revised` is E5. See `docs/finding-lifecycle-ids.md` §Increment 3 and `docs/revision-round-gate.md`.

### Finding Dispositions (`declined` / `deferred`) — the engine-level set-aside record

A finding the author deliberately sets aside is recorded as a **finding disposition** (`docs/finding-dispositions.md`) — an **overlay** on the lifecycle, never a fourth lifecycle state: a finding's state stays exactly `locked → delivered → revised`, and the disposition lives beside it. Both are kept **per draft**, in `execution.finding_marks["runs/<folder>"]`: `states` maps `F-id → state`, and `dispositions` maps `F-id → apodictic.finding_disposition.v1` record. Finding numbers restart with each draft, so a mark counts only for the same number on the same draft; a mark that names another draft, or no draft, counts for nothing and the finding stays open. A declined Must-Fix **remains** `delivered` — the diagnostic truth is untouched; only the author's decision about it is recorded.

**Durable markers (the canonical source; pinned grammar, sibling of `<!-- resolved: F-… in: runs/<folder> -->`):**

```
<!-- declined: F-P5-01 in: runs/<folder> — <one-line reason> -->
<!-- deferred: F-P5-01 in: runs/<folder> until: <trigger> — <one-line reason> -->
```

`in:` names the run folder whose Findings Ledger holds that number. Copy the folder's name from disk, and check that its ledger has the finding, before you write the marker: `disposition-check` reports a name with no ledger (DP2.7).

Marker homes (the home determines the record's `source`): the Coaching Log section of `Diagnostic_State.md` and the Revision Report → `source: author`; a triage-written marker homes in the `*_Feedback_Triage_*.md` artifact itself → `source: triage`. As with `revised`, the markers are canonical and the sidecar map is the mechanical mirror — consumers read the map when present and fall back to the markers.

**Two writers — the same dual-writer rule as `revised` above, exactly:**

- **Runner-governed project** (the sidecar carries `execution.gate_events`): hand-writing the fold-owned map is **forbidden**. Dispositions ride the gate log — the `revision_round` clear scans the run's disposition markers (Revision Report, `*_Feedback_Triage_*.md`, the project Coaching Log) and freezes each **full record** (reason, source, session, ts, trigger) into the clearing event's `disposition_deltas`, only from markers that name the run folder being cleared, so `execution.finding_marks` is fold-derived (last-event-wins per id) and `pointer == fold` holds by construction. Sidecar lag between a marker write and the next round clear is acceptable — consumers fall back to the markers.
- **Non-governed project** (no `gate_events` — the common case): the coach / triage workflow writes `execution.finding_marks["runs/<folder>"].dispositions[<id>] = {record}` **directly**, alongside the marker and under the draft the marker names, exactly as the direct `revised` write works. **Validate before writing:** the record must satisfy `apodictic.finding_disposition.v1` (closed-key) **plus** the trigger-iff-deferred conditional and a non-empty reason — the same record-shape gate the governed path gets from `gate --check-state`.

**Write preconditions (both writers):** a disposition may only be recorded for a finding whose lifecycle state is `delivered` (or `locked` on a non-governed project that never gated — degrade honestly). A finding in this draft's ledger with **no recorded state** under this draft, as in an older project, is open: read it as `delivered` when this draft's letter covers it, and as `locked` when it doesn't, so an author's yes to "does this still stand?" can be recorded. A runner-governed project records the state first: clear the `run_spot_check` gate for that run folder. Declining a finding that was never delivered is synthesis-softening, not an author decision. A disposition on a `revised` id is a no-op-with-warning (supersedence). **Never machine-proposed:** a disposition is an author decision the engine records — nothing auto-declines or auto-defers (the Firewall; the round-trip resume proposes `resolved` candidates only).

**Supersedence (normative):** a `revised` state supersedes a disposition of the same finding on the same draft. The record is **kept** (history); every consumer checks the state first. There is no deletion channel — a disposition is superseded by `revised` or overwritten by a newer disposition (last-write-wins per id), never removed. **Corroboration amendment (2026-07-02):** mechanically, a `revised` state supersedes only when a `<!-- resolved: F-<id> in: runs/<folder> -->` marker naming that draft corroborates it in a reachable completion artifact — `disposition-check` recomputes the exemption rather than trusting the sidecar field, and surfaces an uncorroborated `revised` as DP2.6 (`docs/disposition-supersedence-recompute.md`).

**What reads dispositions:** the coach's Loop Dispatch (skip declined / trigger-review deferred; `revision-coach/SKILL.md`), Revision Round Intake (above), `/ready`'s verdict caveat (`submission-readiness.md`), and the `disposition-check` validator (`python scripts/validate.py disposition-check <run_folder|sidecar> [assessment] [--strict]` — DP0 record shape, DP1 the declined/deferred-Must-Fix readiness caveat, DP2 no-laundering incl. the bidirectional marker/sidecar sync). **What deliberately does not:** every honesty gate — `softness-check`, `deficit-lock`, `severity-floor`, `structured-findings`, `finding-trace` E1–E3/W1, `regression-diff` — reads dispositions **nowhere**. A disposition is not an override marker (`<!-- override: softness-downgrade … -->` remains the only severity-relief channel), grants no relief in any honesty gate, and never decrements a count.

### Marks from before drafts were named

Older projects hold marks that say which number was fixed or set aside, but not on which draft: `execution.finding_states`, `execution.finding_dispositions`, and markers with no `in:`. Leave them where they are, never write to those two maps, and never decide anything from them. Every such finding is **open**, even in a project with only one draft.

`disposition-check <run_folder>` lists the ones whose number is in this draft's ledger. The first time you work with that draft, **ask the author once**, in one message: show each finding in its own words from **this** ledger (never the number alone), with what the old mark says and its reason, and ask which still stand for this draft. For each yes, write the mark again with its draft, by the ordinary path (§Finding Dispositions for declined or deferred; for "already fixed", the §Revision Round Output confirmation, never the old mark alone). A no, or no answer, leaves the finding open. Record in the Coaching Log that you asked and what they said, and don't ask again about that draft. Never carry a mark over on your own judgment, however alike two findings look.

`/ready` counts these findings as open: an old decline neither excuses a Must-Fix nor belongs on the declined line until the author renews it for this draft.

### Cross-Round Regression Check (on re-diagnosis)

When a revised draft is **re-diagnosed** into a new run folder (the `revision_round` gate's `allowed_next: run_synthesis` — a fresh ledger with renumbered `F-…` ids), run the cross-round regression diff before closing the round:

```
python scripts/validate.py regression-diff <prior_run_folder> <this_run_folder>
```

It heuristically matches this round's findings against the prior round's (same origin code + chapter token + ≥1 shared mechanism token — finding ids are per-run, so the match is a **candidate**, never an assertion) and surfaces two signals a single-round diagnosis structurally cannot: **W1 recurrence-candidate** — a finding the prior round marked `<!-- resolved: F-… -->` that re-appears, so the fix may not have held (it reverts to the prior round's severity once the editor confirms the match) — and **W2 new-in-quiet-chapter** — a finding in a chapter the prior round left quiet, i.e. candidate fix-induced breakage (clear a false positive with `<!-- override: regression-cleared <runlabel>:<chapter> — investigated, not fix-induced -->`). Both are advisory (re-diagnosing a *changed* manuscript legitimately drops, adds, and moves findings); `--strict` gates them at round close. Fold a confirmed recurrence into this round's ledger at the reverted severity, and record the regression candidates in the Revision Report (the validator prints to stdout — it writes no file). See `docs/draft-regression-testing.md`.

### Round-Trip Re-Anchoring (carry last round's margin notes onto the revised draft)

`regression-diff` works at the **finding** level. The complementary move at the **anchor/text** level — when the prior round produced an annotated copy (`*_Annotated_Manuscript_*` + its `*_Annotation_Manifest_*`, the Annotated-Manuscript deliverable) — is to **carry those margin notes onto the revised draft** *before* a re-diagnosis exists, so the writer opens their new draft already marked with which of last round's notes still apply, which moved, and which point at prose that's now gone. This is the round-trip the deliverable's one-run snapshot otherwise can't do; it makes the annotated copy revision-aware. Run it at **Revision Round Intake** (it needs only the prior run's manifest + the new draft — no new ledger), then cross-reference it against the regression diff at round-close. `/start` now surfaces this flow as the **round-trip resume offer** at the bound-project `revising` and `diagnosed` nodes (`commands/start.md` — the conditional-offer note; eligibility is the prior-manifest glob + `python3`, no new `next_action`).

Run §Returning-Writer Check first, unless it is what sent the writer here.

**The flow (four steps; pure projection — the model never re-authors a comment, and it proposes; the operator disposes):**

1. **Snapshot the revised draft** into the new run folder as `[Project]_Manuscript_Snapshot_[runlabel].md` — line endings → LF, a trailing newline ensured, no other change (the same intake-snapshot discipline as a fresh run; see `run-core.md` §Intake). This frozen copy is the line index the re-anchor resolves against.

2. **Classify, then emit the revision-aware marked-up copy.** First inspect the classification:

   ```
   python scripts/validate.py reanchor <prior_run_folder> <new_snapshot>
   ```

   It partitions every prior-round annotation into **held** (same locus), **moved** (`quote` only — verbatim+unique at a new offset), **vanished** (prose gone — a candidate the finding was addressed), **ambiguous** (now duplicated — re-anchor refused), and **not-re-anchorable** (`line-range` — bare line numbers carry no text to find). RA1–RA3 (the mechanical re-anchor contract) are hard; the `vanished` (W1) and `ambiguous`/`not-re-anchorable` (W2) signals are advisory. Then **emit** the artifacts — the re-anchored manifest plus the rendered annotated copy of the *revised* draft, held/moved only (each comment carried **byte-identical** from the prior manifest — relocate, never re-author):

   ```
   scripts/reanchor.py emit <prior_run_folder> <new_snapshot> [-o <run_folder>]
   ```

   It writes `[Project]_Reanchored_Manifest_[runlabel].md` + `[Project]_Reanchored_Annotated_Manuscript_[runlabel].md` (the `Reanchored_` infix keeps them distinct from a fresh-diagnosis `_Annotation_Manifest_` / `_Annotated_Manuscript_`, so a carried-over copy is never mistaken for a re-diagnosed one). `emit` **re-gates RA1–RA3 before writing** — it refuses to write an unverified re-anchor. The `vanished` / `ambiguous` / `not-re-anchorable` notes are **not** silently dropped: they stay in the `reanchor` report for editor placement (RA3 guarantees none is lost). If Python is unavailable, the reanchor check cannot run: report it unavailable and retain the prior manifest. Never re-author a comment to fit the new prose.

3. **Cross-reference anchor evidence against the regression diff (round-close).** Once the revised draft *is* re-diagnosed into the new run folder (so a fresh ledger exists), join the two diffs by `finding_id` — the only key they share:

   ```
   scripts/reanchor.py crossref <prior_run_folder> <new_snapshot> <this_run_folder>
   ```

   It corroborates the heuristic regression signal with anchor ground truth: a **vanished** anchor on a finding `regression-diff` classes **resolved-and-held** is two-source evidence the fix landed; a **held/moved** anchor (prose persists verbatim) on a **recurrence-candidate** is evidence the fix did *not* hold (the `crossref:contradicted-resolution` / `X1` signal — advisory, ERROR under `--strict`). Record the corroborations in the Revision Report beside the regression candidates. The validators stay strictly within their own evidence (anchor-level vs. finding-level); this join is the **orchestrator's** job by design (`docs/annotated-manuscript-reanchoring.md` §Q2), which is why it lives here in the round flow, not inside either validator.

4. **Disposition & round-close.** Present a **per-finding disposition table**: each prior-round finding with its anchor class, its regression class when a crossref join matched it (`none` otherwise — a carry-only round has no ledger yet and records at most `needs-placement` triage), and a **proposed** disposition. A `vanished` anchor or a `resolved-and-held` class is evidence *presented*, never a resolution *asserted* — the model proposes; the operator confirms or overrides **each row**. The record is orchestrator-written into the **new** run folder as `[Project]_Roundtrip_Disposition_[runlabel].md` (marker-based — the human table is presentation; the HTML-comment rows are the machine record):

   ```
   <!-- disposition: <finding_id> anchor=<held|moved|vanished|ambiguous|not-re-anchorable> regression=<persisted|resolved-and-held|recurrence-candidate|unexplained-drop|new|new-in-quiet-chapter|none> decision=<confirm-resolved|keep-open|needs-placement|declined|pending> -->
   ```

   The `compares: <prior runlabel> → <this runlabel>` header is **derived from the input paths, never hand-typed** (the validator recomputes it). **The confirmation token is hard-sequenced:** write `<!-- disposition-confirmed: operator <ISO-8601, minutes, hyphenated> -->` (e.g. `operator 2026-07-01T14-30`) **only after every row has been presented to the operator and confirmed — never alongside the table, never before it, never on a partially reviewed table.** This is a sequencing rule, not a soft checkpoint: no decision other than `pending` may exist on the record without the token (RT2). Then write `<!-- resolved: <id> in: runs/<prior run folder> -->` markers into the Revision Report **for `confirm-resolved` rows only** (these ids are the **prior** draft's, so the marker names that draft; the new draft's ledger may use the same number for another finding) — a resolved marker for any other row is the vanished-anchor auto-close the gate exists to prevent (RT3) — and gate the record:

   ```
   python scripts/validate.py roundtrip-disposition <prior_run_folder> <new_snapshot> <this_run_folder>
   ```

   RT1 recompute alignment / RT2 confirmation record present / RT3 confirmed-writes-only are hard; RT4 partition coverage (every recomputed prior finding must have a disposition row — a missing row is a finding silently omitted from round-close review, named by id) and W1 (rows still `pending`, or `confirm-resolved` rows not yet reflected as markers — work legitimately stages across sessions) are advisory, ERROR under `--strict` at round close. Lifecycle advancement then goes through the **existing two writers unchanged** (§Revision Round Output above): the `revision_round` gate (`gate` → `gate --attest`, where the operator personally attests **rev-a4** — every disposition was confirmed, no vanished-anchor auto-close) for runner-governed projects, the scoped direct write to the prior draft's `finding_marks` states for non-governed. The new run's gate leaves markers about the prior draft out of its own record and says so; that is right, because they stand as that draft's history and say nothing about the new ledger. This step adds **no third writer** — only a confirmation precondition upstream of both. **The model's proposed disposition is never `declined` (or a deferral)** — proposals draw on `confirm-resolved` / `keep-open` / `needs-placement` / `pending` only; `decision=declined` is an operator choice (author-initiated, the Firewall). When the operator chooses it, record the durable **engine disposition** (§Finding Dispositions above — the pinned marker + the dual-writer record); the roundtrip row is the per-round audit trail, the finding disposition is the cross-round record the coach and `/ready` read. `revised` stays terminal-per-id — a regressed finding gets a fresh id via re-diagnosis, never a demotion.

A `--check-all` chain gate (`round-trip glue chain`) exercises emit → A-gate the emitted copy → crossref end-to-end on the canonical fixture, and a sibling step gates the canonical disposition record (RT1–RT4, plus hostile token-stripped / unconfirmed-marker / omitted-row arms), so the flow is proven to compose, not just the individual validators. See `docs/annotated-manuscript-reanchoring.md`.

### When to Reset to Full Analysis

Abandon Revision Round Protocol and run fresh full analysis when:
- Structural changes exceed 40% of manuscript
- POV, tense, or timeline has changed
- Core contract has shifted
- Author reports "I basically rewrote it"

As soon as the writer says any of these, record the old diagnosis as outgrown, however recent it is and whether or not they want the new analysis now (§Returning-Writer Check, "Outgrown"). Nothing is planned from it after that.

**Age alone is never a reason to reset.** An old diagnosis gets the returning-writer check instead.

### Returning-Writer Check

This is the one check for every way back into a project whose finished diagnosis is more than 6 months old. Anything about to rely on that diagnosis runs this step first:

```
python scripts/validate.py lifecycle-node <project_root> [run_folder]
```

Give the run folder when the work rests on one particular diagnosis: the writer chose it, or it is the coach's diagnostic basis. Without one, the command takes the newest. If the choice changes, run it again. Read its `returning-writer check` line. It works with or without a sidecar, and it is the only place that decides:

- **not needed**: carry on.
- **DUE**: ask the questions below. Use only the run folder it names, with that folder's own contract and snapshot. When it says **outgrown**, don't ask them: see "Outgrown" below.
- **WHICH RUN**: the folder given was not found, or holds no letter. Nothing has been checked yet. Run it again with the right folder, or with none for the newest diagnosis.
- **ASK WHEN**: the diagnosis has no date. Look in Session History for the session that produced the letter and use its date. If none says so, ask the writer roughly when the letter was made. Never use a later date: not the last session's, a coaching session's, or the state file's own. If the answer is 6 months or less, record the line below with the letter's date in place of today's, and carry on. Otherwise, or if the writer doesn't know, ask the questions below.

With no Python, work out the same answer by hand, and still do it before relying on the diagnosis: the chosen folder, or the newest one under `runs/` that holds an editorial letter or synthesis (a synthesis read manifest is neither), dated by the folder's name; then any `returning-check` line about it in `Diagnostic_State.md`.

**A run still underway.** When a run has begun and has no letter yet, `lifecycle-node` says `diagnosing`, and `/start` goes to its interrupted-run handling. Finishing that run doesn't rest on the older diagnosis, so it needs no check. Coaching or anything else that does use the older letter checks that letter as usual.

**The ways back in, and where each one runs this:**

| Way back | Where it runs |
|---|---|
| `/start`, whether or not the project is bound or has a sidecar | `/start` step 2c, or its resume gate |
| `/coach`, `/triage-feedback`, `/reader-questions`, or asking for coaching in plain words | `revision-coach/SKILL.md` §Before Using a Diagnosis |
| "Back to editor", "check this fix", or `/start`'s "Check the fix" | `handoff-protocol.md` §5b |
| Asking for a revision round or the round-trip directly | §Revision Round Intake and §Round-Trip Re-Anchoring here |
| `/ready`, a new audit, or a new full run | Not needed: the writer has asked for a new read, and it reads the current draft |

A pending gate is still resolved first. A writer in execution mode who only wants to keep working on a scene is not stopped; the check runs when they go back to the editor.

**Once per return.** The `<!-- returning-check: ... -->` line means that this diagnosis needs no check for 6 months from its date, by any way back in. Write the one the command prints below the table in the Coaching Log of `Diagnostic_State.md`, but only:

- when the check ends in **Resume**
- when a revision round's report is filed, unless the round ended in a full analysis
- for a letter that turns out to be 6 months old or less, as under **ASK WHEN** above

**Outgrown.** When the goals have shifted or a reset trigger fires, add `<!-- returning-check: <run folder or SYNTHESIS.md> outgrown <today> -->` in the same place, even when the check wasn't due, and even when the writer declines the full analysis or stops there. It outranks the letter's age and any other line about that letter, and has no end date; a new letter takes over once it exists. On a later visit, say what the writer told you and ask in one question whether it is still so. If it is, the next step is the full analysis; a writer who doesn't want one yet can still update the contract. Delete the line, and run the command again, only when nothing that made the letter outgrown is still true: the goals are the old ones again and no reset trigger applies to the draft. If the writer has gone back on only one of them, keep it.

**When it ends any other way,** write no such dated line (an outgrown letter still gets its own): the writer stops early, declines the next step, or takes only the marked-up copy. Write an entry under Session History that starts "Returning check still open", with the diagnosis the command named (its run folder, or `SYNTHESIS.md`), the date, the writer's answers (including roughly when the letter was made, if they said), any question not yet answered, any step they agreed to, and how much of it is done. The check is still due next time. Use the newest such entry then if it names the same diagnosis, is newer than any line about it, and is no more than 6 months old: don't ask again what they answered. Compare the draft again, say what they answered, ask in one question whether it still holds, and ask about whatever has changed since or was never answered. Choose a row of the table only when both the draft and the goals are answered. Then go on from what is left of its next step: a writer who already has the marked-up copy is offered the rest of the round, not another copy.

**Declining the revision round.** When the draft changed, no trigger fired and the goals are still right, the writer can work from the old letter without the round. If they ask to, say in one line what may no longer fit, then go on as for **Resume** for this session. Leave the line out and add the choice to the entry. An outgrown letter can't be used this way.

1. **The draft.** Compare the draft with the snapshot the command names, built and compared as in `/start` step 2b (b). When they match, say so and ask only whether that file is the writer's latest draft. When they differ, say where. When there is no draft, or no snapshot in that folder, say in one line that the draft was not checked. Unless the match settled it, ask the writer: "Has the draft changed since that letter: not at all, in places, or mostly rewritten?" Never claim a comparison that did not run. If the draft changed in places, also ask what the triggers above need and the comparison can't show: whether the point of view, tense or timeline changed, and whether more than about 40% of the structure did.
2. **The goals.** Show that run's contract in a line or two: its goal and promise, and its intended reader if it names one. Ask: "It's been a while. Is this still what you want the book to do?" With no contract on file, ask what the book is meant to do now and whether that has changed.

| Draft | Goals | What happens next |
|---|---|---|
| Unchanged | Still right | **Resume** on the existing diagnosis, from the prompt this check interrupted. No pass runs again: for this return, leave out the round-trip and revision-round offers, and where the stored next step is `revision_round`, offer `coaching` instead. A project already at submission goes to the assessment on file, as below. |
| Changed, no trigger above fires | Still right | **Revision round**: the round-trip chain when the project is eligible for it, otherwise Revision Round Intake. |
| Changed, and a trigger above fires | Still right | **Full analysis** in a new run folder. |
| Any | Shifted | Update the contract with the writer, then **full analysis** in a new run folder. |

Only the first row goes back to the resume prompt. The others end it: name the row's next step, get the writer's yes, and start there, without offering "Resume" or "Continue" on the old diagnosis. A draft "mostly rewritten" is the "I basically rewrote it" trigger.

**Unchanged, at submission.** Show the readiness assessment on file: its verdict, its date, and what it left open. Pick up from there, with coaching on an open item, or the query and synopsis checks. Do not start the Submission Readiness Workflow, whose Phase 2 reads the whole draft again. If the writer wants a new assessment, say that it means a new full read and get a separate yes first. If the assessment itself can't be found, say so, and ask the same question.

Say when the diagnosis was made, and let the writer ask for a fresh full read if they want one. Never start one because of the date.
