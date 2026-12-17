# Revise-and-resubmit helper: answer agent, editor or referee notes point by point (spec)

**Status:** built 2026-12-17 (this PR). Fleet card AP-RNR (goal AP-G6), admitted 2026-12-17. Source: deep question p52 (2026-12-17). Proposed independently by Gemini Neon High ("R&R and peer-review response matrix") and Fable 5.2 High ("referee-response matrix"); Fable noted the one argument author in the feedback record is this user.
<!-- built-when: plugins/apodictic/skills/revision-coach/references/feedback-triage.md contains "## Revise-and-resubmit" (location hint; acceptance below decides) -->

**Owner rulings:**
- 2026-12-17: admitted "Revise-and-resubmit helper: answer agent, editor or referee notes point by point". The card asks the spec to check overlap with `/triage-feedback` first.
- 2026-12-17: the memo check reads the locations the writer names by default, may read more when the writer asks or the note needs it, and copes with vague notes; the worked fixture leads with an academic answering referees.

**Done bar (from the card):** takes an R&R letter or referee reports, splits them into numbered points, maps each to findings and manuscript locations, and tracks response status (addressed, declined with reason, open); reuses feedback-triage structures.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra at high. Prose in the feedback-triage reference, four optional schema fields, and two checks in the existing validator.

## Overlap with `/triage-feedback` (checked)

`/triage-feedback` already does most of the first half (`docs/feedback-triage.md`):
- Each note becomes an `apodictic.feedback_item.v1` block with `id` (`FB-NN`), `source`, `claim`, `assessment` (validated / partly-validated / refuted / unverifiable / pending), `triage` (act-now / act-later / monitor / decline), `conflicts_with`, `evidence_refs`, `disposition`, and an optional `maps_to` finding id cross-checked against the ledger (E5, W4).
- So splitting notes, mapping them to findings, flagging conflicts between reviewers and deciding what to act on are built.

**What is missing for an R&R:**
1. **Response status after revision.** Triage records an intent (`act-now`, `decline`). An R&R needs the outcome per point: addressed (where), partly addressed, declined (with the reason the writer will give), open. `docs/feedback-triage.md` already lists a `feedback_states` lifecycle as deferred "until the workflow has run on real returns".
2. **A response memo checked against the revision.** The writer drafts the letter back to the agent, editor or journal. Neon High's idea: verify that each claim in the memo ("I cut the Ch. 1 backstory", "I qualified the causal claim in §4") is true of the revised draft.
3. **Numbering that follows the source.** Referee reports are cited as "R2.3". Triage ids are `FB-NN`.

So this is an extension of `/triage-feedback`, not a new command (consistent with AP-CMD).

## The change

1. **R&R intake.** `/triage-feedback` gains an R&R entry ("I got a revise-and-resubmit" / "referee reports"). It keeps the `FB-NN` id and adds `source_ref` (`"R2.3"`, `"Agent ¶4"`), required in R&R mode. In R&R mode the triage rule "group near-duplicate notes under one item" (`revision-coach/references/feedback-triage.md:33`) does not merge items: every source point keeps its own item, because each one needs its own answer. `conflicts_with` stays reserved for points that contradict each other; points that merely overlap share a `maps_to` finding or say so in the claim. Each item records the original manuscript location and finding id where they can be found; where they cannot, the item says so.
2. **Response fields, flat.** Three optional fields on each item: `response_status` (`addressed` / `partly` / `declined` / `open`), `response_locations` (where in the revised draft), `response_reason` (the reason the writer will give for a decline). Flat fields, because the artifact checker does not enforce enums inside nested objects (`apodictic_artifacts.py:223-263`). In R&R mode an item with no `response_status` counts as open, so a new letter starts as a full open list. The writer's decisions are recorded when made, including a decline with no revision. The tool never proposes a status.
3. **Coming back to it.** The writer resumes the active triage file for that letter. Completed triage is archived unchanged (`commands/triage-feedback.md:24-27`); an R&R in progress is not archived until every point has a status, and a later round copies the open items into a new working file, leaving the archive as it was, and also copies every item reachable from an open item through `conflicts_with`, following the chain to its end, so no reference dangles (E3).
4. **Memo check (optional, on request).** When the writer supplies a drafted response memo and revised passages, the tool checks the memo's checkable claims against the locations named. It reports *matches*, *doesn't match* (quote) or *can't tell from these locations*. Claims of absence ("I removed every mention") get *can't tell* unless the writer supplies the whole span. Claims of change ("I moved the reveal earlier", "I cut the backstory") need the before and after passages; with only the revised text, the answer is *can't tell*. A vague note ("tightened the middle") gets *can't tell*, a question about where to look, and an offer of a wider read with its cost; it reads more only if the writer agrees. It checks the writer's claim, does not re-diagnose, and never drafts or edits the memo.
5. **Validator.** The existing `feedback-triage` validator gains two checks: `declined` without `response_reason` is an ERROR; `addressed` or `partly` without `response_locations` is a WARN. One self-test case covers both, plus `partly`. The feedback-item schema is closed, so `source_ref` and the three response fields are added to it; AP-SCORE adds `bears_on` to the same schema, and each build keeps the other's fields.

**Firewall.** The tool never writes the response memo or the revision. It can say which reviewer points conflict and which are already handled. An addressed reviewer request is not evidence that an earlier finding was right; AP-SCORE counts only outcomes the writer confirms.

## Acceptance

- Synthetic fixture, academic first: two referee reports (4 and 5 points, one pair in conflict, one near-duplicate pair) and an editor's decision letter, then a short agent R&R letter (6 points) as the fiction case. All 15 source points survive as separate items, including the near-duplicates.
- A point declined with no revision is recorded with its reason; an item with no status reads as open.
- Optional memo check on the same fixture: one false claim is reported as *doesn't match* with a quote; a vague item with no location gets *can't tell from these locations* and a question, not a whole-draft read.
- Old triage files without the new fields still validate.
- `validate.sh --check-all` green.

## Owner questions

None open. Both were answered 2026-12-17 (see Owner rulings).
