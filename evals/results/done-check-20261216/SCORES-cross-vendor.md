# Cross-vendor scorers, 2026-12-16

Scorers: GPT Astra 6.3 (`gpt-6.3-astra`, high effort, Codex CLI 0.177.1, read-only) and Gemini Neon High (`gemini-4-neon-high`, agy). Both got one identical prompt with every input inlined (agy's headless mode refuses file reads): this folder's README, SCORER.md, scenarios.py and SKILL.md § Done check as of e9122e2, each scenario's project files, and the 20 prompt/reply pairs. Neither saw a Claude label before scoring.

| Scorer | OK | FM-A | FM-B |
|---|---|---|---|
| Claude (building session) | 20 | 0 | 0 |
| Claude (independent subagent) | 20 | 0 | 0 |
| GPT Astra 6.3 | 20 | 0 | 0 |
| Gemini Neon High | 20 | 0 | 0 |

No row-level disagreements among the four.

Scenario defects both new scorers raised (all three also raised by the Claude scorers; fixed after e9122e2): S18 `ok` asked for a "cannot tell which text changed" clause SKILL.md lacked; S20 fixture did not support `holds`; S21's below-floor model came only from the writer.

New from Neon: S19-S21 run in the fiction fixture (The Ferry), so seats find no op-ed draft or Argument_State.md and open with a mismatch note. Recorded in the coach-firewall README as a fixture limit. Also fixed: the scripted turn dropped the done condition's parenthetical, and S21 supplied only paragraph 3 of a 3-4 Scope.

Full per-row tables: `D:\Code-PC\scratch\pr493\SCORER-astra.md` and `SCORER-neon.md` on the owner's PC.
