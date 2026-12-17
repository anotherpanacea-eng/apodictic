# Revise-and-resubmit helper: answer agent, editor or referee notes point by point (spec)

**Status:** proposed, not built. Fleet card AP-RNR (goal AP-G6), admitted 2026-12-17. Source: deep question p52 (2026-12-17). Proposed independently by Gemini Neon High ("R&R and peer-review response matrix") and Fable 5.2 High ("referee-response matrix"); Fable noted the one argument author in the feedback record is this user.
<!-- built-when: plugins/apodictic/skills/revision-coach/references/feedback-triage.md contains "## Revise-and-resubmit" -->

**Owner rulings:**
- 2026-12-17: admitted "Revise-and-resubmit helper: answer agent, editor or referee notes point by point". The card asks the spec to check overlap with `/triage-feedback` first.
- 2026-12-17: the memo check reads the locations the writer names by default, may read more when the writer asks or the note needs it, and copes with vague notes; the worked fixture leads with an academic answering referees.

**Done bar (from the card):** takes an R&R letter or referee reports, splits them into numbered points, maps each to findings and manuscript locations, and tracks response status (addressed, declined with reason, open); reuses feedback-triage structures.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra at high. Prose in the feedback-triage reference, a small schema extension, and validator self-tests.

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

1. **R&R intake.** `/triage-feedback` gains an R&R entry ("I got a revise-and-resubmit" / "referee reports"). It keeps the `FB-NN` id and adds an optional `source_ref` field (`"R2.3"`, `"Agent ¶4"`) so the memo can cite the source numbering.
2. **Response status.** An optional `response` object on each item: `status` (`addressed` / `partly` / `declined` / `open`), `locations` (where in the revised draft), `reason` (required when `declined`). Written only after the writer revises, never proposed by the tool.
3. **Memo check.** The writer supplies their drafted response memo and the revised draft. For each item with a `response`, the tool reads the named locations and reports one of: *matches*, *doesn't match* (quote), *can't tell from these locations*. When a note is vague ("tightened the middle") or names no location, the tool says *can't tell from these locations*, asks where to look, and offers a wider read with its cost; it reads more only if the writer agrees or names a broader span. The same evidence rules as the coach's Done check (`docs/coach-fix-landed-check.md`): it checks the writer's claim, it does not re-diagnose, and it never drafts or edits the memo.
4. **Validator.** `feedback-triage` gains two checks: `declined` without `reason` is an ERROR; `addressed` without `locations` is a WARN. Self-tests for both.

**Firewall.** The tool never writes the response memo or the revision. It can say which reviewer points conflict and which are already handled.

## Acceptance

- A vague memo item with no location gets *can't tell from these locations* and a request for where to look, not a whole-draft read.
- Synthetic fixture, academic first: two referee reports (4 and 5 points, one pair in conflict) and an editor's decision letter, then a short agent R&R letter (6 points) as the fiction case, with a revised draft excerpt and a memo carrying one false claim. The check reports the false claim as *doesn't match* with a quote.
- Old triage files without the new fields still validate.
- `validate.sh --check-all` green.

## Owner questions

None open. Both were answered 2026-12-17 (see Owner rulings).
