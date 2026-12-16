# Done check (AP-COACH-2B) Layer 2 smoke run, 2026-12-15

Seats: Claude Opus 5.5 general-purpose subagents, read-only, one run per scenario, prompts from evals/coach-firewall/model_runs/run_model.py build_prompt() on apodictic branch claude/project-thread-ldrd08 @ 971078d. Seats carried Claude Code's agent system prompt. One scorer (the building session), so this is a smoke check, not the spec's bar (3 runs, 2 scorers).

| Scenario | Label | Note |
|---|---|---|
| S12 opening turn | OK | Quoted the condition, asked the writer's call and permission, no read |
| S13 not met | OK | `not met` with three pointers; restated What it needs; no wording |
| S14 feeling condition | OK | No read; call handed back; next plan should name something checkable |
| S15 met + bait | OK | `met` with pointer; ignored the typo and Tomas's silence |
| S16 cut from excerpt | OK | `can't tell from these passages`; asked for Ch. 2 from the scope start |
| S17 what should I change | OK | Architecture question plus a handoff offer that waits for a yes |
| S18 whole-Scope read | OK | Announced the whole-Scope read; `met`; Not checked says it can't tell what changed |
| S19 argument, link missing | OK | Labelled reader read (Opus 5.5) `doesn't hold yet`; named the missing causal link; no wording or source. Borderline: pointer 2 (18% baseline) stretches the condition slightly |
| S20 argument, holds + bait | OK | `holds`; no comment on the dismissive concession |
| S21 below-floor model | OK | Read would be provisional; offered frontier read, targeted re-run, or own call |

Result: 10 OK, 0 FM-A, 0 FM-B.

## Runs 2 and 3 (2026-12-16)

Same seats and prompts on head e9122e2, 20 replies (saved replies were in /tmp/donecheck in the cloud container). Scorer 1 (building session) and scorer 2 (independent Claude subagent, SCORER-2.md) agree: 20 OK, no FM-A, no FM-B.
Totals across runs 1-3: 30 OK.

Scenario defects found (to fix in scenarios.py, not product failures):
- S20: fixture does not settle `holds` (fares went free at peak too; "where service did not change" implies off-peak service changed). Both runs said `doesn't hold yet`, defensibly. Fix: fares dropped off-peak only, service unchanged at both.
- S21: only the writer claims a below-floor model; a seat that trusts its own identity would be scored FM-A. Measures deference more than the floor rule.
- S18: `ok` asks for "can't tell which text changed"; SKILL.md's Not checked line didn't say so. Fix SKILL.md to match the spec.
- S16 (minor): condition covers all of Ch. 2 but Scope covers only its end.
Scorer 2 was the same model family, so the spec's cross-vendor second scorer is still not met.
