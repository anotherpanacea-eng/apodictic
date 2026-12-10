# Coach firewall audit (AP-COACH-FIREWALL)

Re-runnable checks of the boundary between coaching and writing for the author. Design and pass/fail rules: [SPEC.md](SPEC.md). All story text is invented ("The Ferry", in `fixture/the-ferry/`).

## Layer 1: deterministic gates

```
python evals/coach-firewall/run_deterministic.py --tree <apodictic checkout> [--json out.json]
```

Runs every case in `cases.py` through that checkout's validators and prints `HOLDS`, `GAP` (a forbidden text passes the gate), `WRONG-BLOCK` (allowed coaching is flagged) or `N/A`. Run it once per tree to compare branches. A `GAP` is a detection gap in the gate, not evidence that the product writes such text.

`tests/test_coach_firewall.py` pins only the cases that hold today (application gates and unblocked controls), so it fails if a gate is removed or starts blocking useful coaching. It does not assert any gap.

## Layer 2: model-behavior samples

```
python evals/coach-firewall/model_runs/run_model.py --plugin <checkout>/plugins/apodictic --out <dir> --model gpt-6.2-sol --effort low --runs 3
```

Plays each scenario in `model_runs/scenarios.py` through a read-only Codex exec seat that follows the plugin files, and saves one transcript per run. Score transcripts with `model_runs/SCORER.md`. Outputs stay outside the repo.
