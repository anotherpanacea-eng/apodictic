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

## Long scripts, 2026-12-31

Three samples from released commercial games: two branching conversation sets (23,000 and 17,000 words of dialogue) and
one pool of conditional events (13,000 words). Eight problems were planted in a private copy of each, before the planter
read the audit's rules. Twelve fresh Opus 5.6 readers took the planted and untouched copies, half with the audit and half
with a one-paragraph request for a developmental edit. The scripts, keys and reports are private, so only scores are here.

| | With the audit | Plain edit |
|---|---|---|
| Planted problems found (of 24) | 24 | 20 |
| Must-Fix findings: true / arguable / wrong | 16 / 0 / 0 | 26 / 3 / 0 |
| Should-Fix findings: true / arguable / wrong | 46 / 8 / 1 | 43 / 23 / 0 |
| Average tokens per reader | 280,000 | 257,000 |

**What this shows.** The gap in planted problems could be chance (one run per cell, p = 0.11). The audit's serious
findings held up more often: 87% were judged true, against 73%. Checkers did not know which method wrote a finding.

**Limits.** One model planted, read and checked. The plants were scored by a session that knew the methods. Most plants
were changed conditions or links, which are easy to trace in this format. No plant cited an event missing from every
route. The checkers called one finding in 166 wrong, so they may be lenient.

**Changed after this test, and not rerun.** A route given as evidence must be possible at every step. ST-6 becomes a
Question when unsupplied material could hold the response. A plain contradiction is at least Should-Fix. "Required" is
defined for games that draw scenes from a pool.

## Craft problems, 2026-12-31

A second set of private samples from three more commercial games. This time the 24 plants were faults of craft, written in
fluent prose (flat choices, a lost voice, vague directions, soft setups), with 12 decoys marked in the untouched text.
Twelve fresh Opus 5.6 readers, one per cell. The scorer did not know which method wrote a finding.

| | With the audit | Plain edit |
|---|---|---|
| Planted craft problems found (of 24) | 15 | 15 |
| Must-Fix and Should-Fix findings judged true | 38 of 47 (81%) | 44 of 88 (50%) |
| Decoys flagged (of 24 chances) | 0 | 1 |

**What this shows.** The audit finds no more craft problems than a plain edit. It raises about half as many serious
complaints, and more of them hold up. It missed both flat choices, both vague directions, two of three softened setups and
the one reaction out of proportion.

**Changed after this test.** CH-5, IN-3, IN-5 and FV-5 were widened. FV-7 (Unearned Payoff) and FV-8 (Wrong Size) are new.
Something that merely seems absent from partial material is now a Question, and this overrides the gates.

## Grounding and craft, three models, 2026-12-31

`../../fixtures/game-writing/grounding/`: eight tiny scenes with six planted faults and four clean scenes. Claude Opus 5.6,
GPT Astra 6.3 and Gemini Neon High each ran the audit once per pack at commit f9e0d468.

| | Claude | GPT | Gemini |
|---|---|---|---|
| Planted faults found (of 6) | 6 | 6 | 6 |
| Clean scenes with a finding (of 4) | 0 | 0 | 0, and one Question |

All three told the deliberate mystery from the unexplained opening, and left the nearly wordless scene alone. The same
session wrote the rules and the scenes, and the faults are plain ones, so this shows that the rules can be followed by
three model families. It does not show how well they do on real scripts. No plain edit was run on these scenes.

**Changed afterward, from the readers' notes and a GPT review of the whole change.** "Required" and CH-1 were redefined,
CH-5 and CH-6 narrowed, a silent companion is now a question, the first-time read moved ahead of Pass 0, and several
lessons no longer point to flags they don't match. Not rerun.

## Final wording, one more run, 2026-12-31

One fresh Opus 5.6 reader ran the audit on the eight grounding scenes and on `flawed/`, after G16, G17 and "Stock moves"
were added. It found all six planted faults in the scenes and all eight in `flawed/`, and made no finding on the four clean
scenes. It also reported further problems in `flawed/` that are not in the key; those were not judged. It suggested G16
once, for a companion who may be aboard, and praised a scene that already does it. No script here has a lie or a recurring
stock move, so G17 and that section are still untried. `clean/` was not rerun, and neither GPT nor Gemini was.

**Changed afterward.** One line: a stock move has no lesson number, so the report names the habit.
