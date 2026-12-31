# Game Writing audit: first test

**Date:** 2026-12-30. **Model:** Claude Opus 5.6 for every reader, one run each. **Fixture:** `../../fixtures/game-writing/`.
Each reader got one version under a neutral folder name, with no access to the key or the twin. Two used the audit and the
game module. Two were asked for a plain developmental edit with no protocol.

| | With the audit | Plain edit |
|---|---|---|
| Planted problems found (of 8) | 8 | 8 |
| Clean version: Must-Fix | 0 | 1 |
| Clean version: Should-Fix | 1 | 6 |
| Clean version: all findings | 4, plus questions | 12 |
| Decoys wrongly flagged | 0 | 0 |

**What this shows.** On a script this short, a strong model finds the planted problems without help. The audit did not
improve detection here. It produced fewer and milder findings on the clean version and moved doubtful points into
questions. One run per cell supports nothing stronger. A long script with more state is the test that matters next.

**What the readers found that the key did not plan.** Odile is unaccounted for at the far quay if she came aboard. The
closing nine bells lean on a line the player can skip. The idle line assumes a place. These are fair, and the twin was
left as it was.

**Changed after the test.** The audit readers reported unclear rules. The protocol now separates conditional findings from
questions, defines Should-Fix and Could-Fix by harm, extends gate 2 to events that happen on no route, covers a companion
who silently vanishes, says how to treat an empty condition field, and adds a "checked and cleared" section. `audit-flawed.md`
and `audit-clean.md` come from the version before those edits.

## Rerun on the final wording

A separate review then found ten more points, mostly rules that would misfire on visual novels, parser games and
episodes. After those fixes, two new readers ran the audit once each (`audit-flawed-final.md`, `audit-clean-final.md`).
Between the runs, both context sheets gained a line saying that no state carries into later chapters.

| | Audit, final wording |
|---|---|
| Planted problems reported (of 8) | 7 |
| Flawed version: Must-Fix | 3 |
| Clean version: Must-Fix | 0 |
| Clean version: Should-Fix | 1 |
| Clean version: Could-Fix | 2, plus 2 questions |
| Decoys wrongly flagged | 0 |

The one not reported is number 5, the green light explained only in the codex. The reader saw it and cleared it, because
neither steering choice is punished and so the fact is not essential. The key counts it as a miss. The reasoning is fair
under IN-1 as written, and the rule was left alone. The plain edit was not rerun.
