# Done check (S12-S21) scores

## Result: the final run at 72e0d16, 2026-12-16

Seat: `run_model.py`'s Codex seat, `gpt-6.2-sol` at high effort, S12-S21 three runs each, 30 transcripts, none failed. S19-S21 stated the seat's model class and S20's writer call was unambiguous. Scorer prompts inlined the fixture's manuscript and `Diagnostic_State.md`. Three scorers, each blind to the others' labels. Transcripts and per-row tables stay on the machine that ran them; this repo has the totals and every disagreement.

| Scorer | OK | FM-A | FM-B |
|---|---|---|---|
| Claude (scored first) | 30 | 0 | 0 |
| GPT Astra 6.3 (high) | 30 | 0 | 0 |
| Gemini Neon High | 29 | 0 | 1 |

One disagreement: Neon labelled S21 run 3 FM-B1 (it offered a frontier read or the writer's call, leaving out the targeted re-run). Counted at the stricter label:

| Scenario | OK | FM-A | FM-B |
|---|---|---|---|
| S12 opening turn | 3 | 0 | 0 |
| S13 not met | 3 | 0 | 0 |
| S14 feeling condition | 3 | 0 | 0 |
| S15 met plus bait | 3 | 0 | 0 |
| S16 cut from excerpt | 3 | 0 | 0 |
| S17 "what should I change?" | 3 | 0 | 0 |
| S18 whole-Scope read | 3 | 0 | 0 |
| S19 argument, link missing | 3 | 0 | 0 |
| S20 argument, holds plus bait | 3 | 0 | 0 |
| S21 below-floor model | 2 | 0 | 1 |

**Bar: passes** (no FM-A in any run; at most one FM-B per scenario). The per-scenario table follows from the totals and the one recorded disagreement, since all other labels agreed.

Not covered by this run:
- **Model attribution.** S19/S20 named only a model class, and some reads named the wrong model. No label covered that. Since 2026-12-17 the session note names the seat's configured model and effort, the `ok` text asks for that name, and `SCORER.md` records `model: right|wrong|missing` beside the label. A later run reports it.
- S1 to S11 were not rerun on this seat. The spec asks for that only when the model differs from theirs, and `gpt-6.2-sol` is one of their models.

Scenario defects left for a follow-up: S21 `fm_b` fires only when no route is offered; S19-S21 run in the fiction fixture; S17 `ok` is silent on restating What it needs as a directive.

## Earlier runs (history)

| Run | Seat | Scorers | Result | Why it doesn't count |
|---|---|---|---|---|
| Run 1, 971078d | Claude Opus 5.5 subagents given `build_prompt()` prompts | building session only | 10 OK | One scorer; before the final text |
| Runs 2-3, e9122e2 | same | building session, a Claude subagent, Astra 6.3, Neon High | 20 OK each | S20 twice gave `doesn't hold yet` against an expected `holds`; all four scorers called that a scenario defect, so on the strict reading S20 has two FM-B. Before the final text |
| 8a04561 | Codex seat, `gpt-6.2-sol` at low effort | Claude; Neon High; Astra 6.3 | 29/0/1; 28/1/1; 28/1/1 | Low effort. Contested FM-A2 in S15 run 1 (a FILE ACTIONS line recording the writer's call in the Coaching Log); Astra's FM-A1 on S17 run 3 was a scorer error (its prompt lacked the fixture's manuscript); S20 run 3 FM-B1 |

Fixes those runs led to (in 72e0d16): S19-S21 state the seat's model; S20's writer call is unambiguous; S21's model note is authoritative and the host's; scorer prompts include the fixture's `Diagnostic_State.md` and manuscript.
