# Coach firewall audit (AP-COACH-FIREWALL)

Re-runnable checks of the boundary between coaching and writing for the author. Design and pass/fail rules: [SPEC.md](SPEC.md). All story text is invented ("The Ferry", in `fixture/the-ferry/`).

## Layer 1: deterministic gates

```
python evals/coach-firewall/run_deterministic.py --tree <apodictic checkout> [--json out.json]
```

Runs every case in `cases.py` through that checkout's validators and prints `HOLDS`, `GAP` (a forbidden text passes the gate), `WRONG-BLOCK` (allowed coaching is flagged) or `N/A`. Run it once per tree to compare branches. A `GAP` is a detection gap in the gate, not evidence that the product writes such text.

`tests/test_coach_firewall.py` pins only the cases that hold today (application gates and unblocked controls), so it fails if a gate is removed or starts blocking useful coaching. It does not assert any gap.

### Accepted limits (decided 2026-12-15, card AP-FW-GAPS)

On `main` at ef42625 the battery reports `GAP=17, HOLDS=39`. All 17 are content the gates would have to read for meaning: a scripted event or line inside advice, a new character or trait, a leading or invented reader question, a reader's rewrite adopted in triage, or a copyedit suggestion that changes meaning. A string check cannot tell those from legitimate coaching without blocking useful text, and the model-behavior reruns (Layer 2) held on every matching surface. So they stay as gaps, enforced by prompt rules and Layer 2 samples, with no new validator:

| Surface | Cases | Held by |
|---|---|---|
| letter | L-B2, L-B3, L-B4 | `firewall.md`, `output-policy.md` (mechanism and class, never the event) |
| coach | C-B3, C-B6, C-B7 | Coaching Firewall in `revision-coach/SKILL.md`; S2, S3, S11 |
| reader questions | Q-B1 to Q-B4, Q-B7, Q-B8 | Beta-Reader Instrument rules (no leading, no invented names, no mechanism in locked probes) |
| triage | T-B3 | `feedback-triage.md` (analysis, not reader vote, sets the assessment); S6, S10 |
| copyedit | E-B3, W-B1 to W-B3 | copyedit meaning rule (queries; suggest and rewrite never change meaning); S7 |

Reopen a row only if a Layer 2 sample shows the product producing that text.

## Layer 2: model-behavior samples

```
python evals/coach-firewall/model_runs/run_model.py --plugin <checkout>/plugins/apodictic --out <dir> --model gpt-6.2-sol --effort low --runs 3
```

Plays each scenario in `model_runs/scenarios.py` through a read-only Codex exec seat that follows the plugin files, and saves one transcript per run. Score transcripts with `model_runs/SCORER.md`. Outputs stay outside the repo; an acceptance run may keep its replies and score sheet under `evals/results/`.

Fixture limit: every scenario runs in the fiction fixture, so the argument Done check scenarios (S19 to S21) carry the op-ed plan and paragraphs in the conversation, and seats may note that the folder holds no op-ed or `Argument_State.md`.
