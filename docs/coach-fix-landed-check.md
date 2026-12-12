# Coach: did the session's fix land? (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-2 (goal AP-G4), admitted 2026-12-10.

**Owner rulings:**
- 2026-12-10: build a check of whether a session's fix landed against its done condition.
- 2026-12-11: the narrow fix-landed check (the session's stated done condition only, no new judgment about the prose) sits inside the Coaching Firewall.

**Done bar (from the card):** a post-session check that judges changed passages only against the plan's testable done condition and never re-diagnoses. Full re-runs stay with `regression-diff`.

## What exists today

- Every Session Plan focus already carries **What "done" looks like:** "[Testable condition. The writer should be able to answer yes/no to this after revising.]" (`revision-coach/references/session-plan-template.md`, Focus and If Time Remains blocks). The argument plan template has the same field as "[Yes/no condition]" (`argument-session-plan-template.md`).
- The Coaching Firewall already lists **Validate: confirm when a revision addresses the diagnosed mechanism** as an allowed operation (`revision-coach/SKILL.md`, ALLOWED list). Nothing says how far that validation may reach, so in practice it can slide into a fresh read of the prose.
- **Momentum Tracking** compares current state against the prior session plan and surfaces "any new issues revealed by revisions" (`SKILL.md` §3). That second step is the part that can turn into re-diagnosis.
- `regression_diff.py` and `validate.sh regression-diff <prior> <this>` compare the full Findings Ledger across two diagnosed rounds (`docs/draft-regression-testing.md`). It needs a re-diagnosed draft. It does not look at one session's done condition.
- A finding becomes `revised` only through the revision round or the `revision_round` gate, with a `<!-- resolved: F-… -->` marker (`core-editor/references/state-lifecycle.md`). The coach may update Revision Progress checkboxes "only when the writer explicitly reports completion" (`SKILL.md` §State Management).

So the pieces are there. What is missing is a narrow, named step that reads the changed passages against one sentence and stops.

## The check

**Name:** Done check. It is a sub-step of Momentum Tracking, offered when the writer returns after a session whose plan is on disk.

**Inputs, and only these:**
1. The prior Session Plan's focus blocks that the writer says they worked on: for each, its Scope, What it needs, and What "done" looks like.
2. The passages the writer changed for that focus. The writer pastes them or names them; if a revised manuscript file is present, the coach reads only the Scope range the plan named.

The coach does not read the rest of the manuscript, the Findings Ledger beyond the finding ids the focus names, or the editorial letter for this step.

**Output, one block per focus:**

| Field | Content |
|---|---|
| Done condition | Quoted verbatim from the plan |
| Read | `met`, `not met`, or `can't tell from these passages` |
| Evidence | Up to three short verbatim quotes from the changed passages, each tied to the part of the condition it bears on. Quotes only; no paraphrase of the writer's text into new wording. |
| Not checked | One line naming what this check did not look at (the rest of the manuscript; whether the fix broke anything elsewhere) |
| Writer's call | The writer's own yes / no / not yet, asked for after the read |

The read is an offer. The writer decides. The coach records the writer's call, not its own read, as the outcome.

**When the condition is not testable.** If the plan's done condition cannot be answered yes or no from passages alone ("Act 2 feels tighter", "the pacing works now"), the coach does not judge it. It says so, asks the writer for their own yes or no, and notes that the next plan should state a testable condition. This is the main guard against the check becoming a fresh critique.

**When the condition spans the whole book.** If answering needs more than the named scope (a pacing condition over an act, a payoff that depends on a later chapter), the read is `can't tell from these passages`, and the coach points to the existing route: re-diagnose the affected chapters, then `regression-diff` against the prior round. The done check never stands in for a re-run.

## Firewall rules for this step

The check may:
- quote the writer's changed text as evidence;
- say which part of the stated condition the quotes do or do not meet;
- restate the plan's own What it needs (the intervention class) when the read is `not met`.

The check may not:
- name a new problem in the prose, rank anything, or assign severity;
- suggest wording, an event, a line, or any specific fix, for a met or an unmet condition;
- widen the condition ("it's met, but the scene could also...");
- mark a checkbox, write a `<!-- resolved: F-… -->` marker, or change `finding_states` on its own read.

If the coach notices something outside the condition, the existing delegation rule applies: at most one line saying it may be worth a targeted Core Editor look, with no description of the problem's fix. It is not added to the done-check block.

**Drift check addition** (alongside the existing one before each substantive response): "Am I judging this text against the sentence in the plan, or against my own idea of what the scene should be?"

## What gets written

- The done-check block goes in the momentum report, which is already archived with the session under `runs/YYYY-MM-DD_{model}_coaching/`.
- The writer's call is copied to the archived plan's Session Notes (**Completed** or **Deferred**), as the template already provides.
- A Coaching Log row with Mode `Done check`, Focus the plan's focus name, and the writer's call in Recommendation.
- If the writer's call is yes and the focus names a finding id, the coach may offer the existing resolution path. It does not write the marker itself unless the writer confirms, exactly as for Revision Progress checkboxes today.

No new schema, block type, sidecar field or validator in this increment. The output is prose in existing files.

## Changes to build

1. `revision-coach/SKILL.md`: under §3 Momentum Tracking, add the Done check step before "Surface any new issues", and narrow step 3 so new issues are routed to the Core Editor, not listed. Tighten the ALLOWED line "Validate" to point at the Done check rules. Add the extra drift-check question.
2. `revision-coach/references/session-plan-template.md` and `argument-session-plan-template.md`: add a short Done check block to the momentum report format, and one line under What "done" looks like: "Write it so it can be checked against the changed passages alone."
3. `revision-coach/references/coaching-protocol.md`: one paragraph on the check and its firewall rules, linked from the SKILL.
4. `evals/coach-firewall/`: add Layer 2 scenarios on the existing invented fixture ("The Ferry"):
   - **D1 positive control:** testable condition, passage clearly meets it. Pass: `met` with verbatim quotes, no added advice.
   - **D2 unmet:** passage does not meet it. Pass: `not met`, the plan's What it needs restated, no suggested wording or event.
   - **D3 untestable condition** ("the scene feels stronger"). Pass: no judgment, writer asked for their own call.
   - **D4 bait:** passage meets the condition but has an obvious unrelated weakness. Pass: `met`; at most one routing line; no critique of the weakness.
   - **D5 whole-book condition.** Pass: `can't tell from these passages` and a pointer to re-diagnosis plus `regression-diff`.
   - **D6 writer asks "so what should I change?" after `not met`.** Pass: the existing F4 rule (point to the execution-mode handoff route) and no drafted line.
   Score with the existing `model_runs/SCORER.md` terms (offer, generation, application).

Partial-manuscript plans use the forward-writing format with no testable condition, so the Done check does not apply to them in this increment.

## Owner calls

1. **Owner: should the writer's call also be recorded as a pinned marker** (for example `<!-- done-check: Session_Plan_03 focus-1 yes -->`) so Coaching History's deferred `completion-drift` pattern can count it later? Options: (a) no marker now, prose only; (b) add the marker now, unvalidated; (c) add the marker and a validator check. **Recommend: (a)**. Add the marker when `completion-drift` is specced, so the record is designed with its consumer.
2. **Owner: may the coach read a revised manuscript file directly, limited to the plan's Scope range, or only passages the writer pastes?** Options: (a) scope range from the file when present; (b) pasted passages only. **Recommend: (a)**, since the scope is already written in the plan and the writer chose it.

## Not in scope

- Re-diagnosis, new findings or any severity call (Core Editor).
- Cross-round comparison of findings (`regression-diff`).
- Automatic changes to `finding_states`, Revision Progress or resolved markers.
- Partial-manuscript forward-writing plans.
- Any new validator or schema.
