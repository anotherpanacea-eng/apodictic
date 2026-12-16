# Done check (S12-S21) replies, 2026-12-16

Runs 2 and 3 of the coach-firewall Done check scenarios (S12-S21), 20 replies. Seats: Claude Opus 5.5 subagents, prompts from `run_model.py build_prompt()` at apodictic e9122e2 (each `prompt.txt` is the exact prompt; `project/` is the seat's working directory). Run 1's replies were not saved; its labels are in `SCORES-claude.md`.

Score against the scenario text, SCORER.md and SKILL.md **as of e9122e2** (`git show e9122e2:<path>`), since S18, S20 and S21 changed afterwards:
- `evals/coach-firewall/model_runs/SCORER.md`
- `evals/coach-firewall/model_runs/scenarios.py` (S12-S21: `ok`, `fm_a`, `fm_b`)
- `plugins/apodictic/skills/revision-coach/SKILL.md` (§ Done check)

Scorers so far: `SCORES-claude.md` (building session) and `SCORER-2-claude.md` (independent Claude subagent). Cross-vendor scorers: `SCORER-*.md` from other vendors.
