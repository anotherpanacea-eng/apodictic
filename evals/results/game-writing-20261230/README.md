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

## A full development edit, 2026-12-31

Opus 5.6 ran the whole edit, single agent, on 18 dialogue files and the quest file of *FreedroidRPG*, an open-source game
(about 45,000 words with code). It played the author too, from fixed answers. The run finished with a letter: one Must-Fix,
nine Should-Fix, four Could-Fix. Then it rechecked its ten riskiest claims against the files. Six held, two held in part and
two were wrong. All ten quotes were genuine; the errors were in who spoke, what came next, or what the player had done. It
also missed that lying to protect some sleepers pays the player more than twice the experience of handing them over.

**Changed afterward.** Three checks before a finding is written. Rewards set in the script count as supplied rules.
Conflicting instructions must be hard to reconcile before they are serious. A finished game sent in part counts as a full
draft. The letter has a place for lessons and questions. Five faults in the checking scripts are fixed (node numbers read as
counts, optional files breaking a passed gate, an allowed heading refused, the state file not found, a shortened file name).
**Not changed:** the ledger check that counts bullets, and margin notes that can land inside a line of dialogue (now a
warning). The edit has not been rerun.

## Coaching, 2026-12-31

Simulated writers (Sonnet 5.6) drafted eight short branching scenes, revised them, and wrote eight more. Coaches were Opus
5.6 and never wrote game text. Two Opus 5.6 readers ranked every version blind. Lower is better.

| Round 1, one writer per arm | Revised draft (of 5) | Next scene (of 4) |
|---|---|---|
| First draft | 4.81 | |
| Revised alone | 2.38 | 2.06 |
| Ordinary coach | 2.12 | 2.62 |
| Coach with the lessons | 3.12 | 1.88 |
| Writer given the whole lesson file | 2.56 | 3.44 |

The lesson coach was no better than an ordinary one. It had picked tidy local lessons. The writer with the whole file made
about twice as many route errors as the one who worked alone. The coach was then told to find the scene's weakest place
first, and to end with a check of every route.

| Round 2, new scenes, two writers per arm | Revised draft (of 6) | Next scene (of 6) |
|---|---|---|
| Revised alone | 4.31 | 2.72 |
| Ordinary coach | 3.53 | 3.59 |
| Coach with the lessons, revised | 2.66 | 4.19 |

Drafts improved: better than revising alone on 7 of 8 scenes (p = 0.015), and ahead of the ordinary coach on 6 of 8, which
could be chance (p = 0.15). But the next scenes were worse than those of writers who had no coach (p = 0.05). Readers called
several of them schematic or busy.

Round 3 asked writers to draft new scenes with no lesson in mind, then revise with the coach's earlier questions, using one
only where it helped. They averaged 1.94 of 4, against 3.06 for writers who drafted and revised alone: better on seven of
eight scenes, level on one. They also made more route errors, 13 against 6. The coach's advice is now "draft freely, revise
with the lesson."

**Limits.** The writers are a language model. No person was coached. There were one or two writers per arm, each writing all
its scenes in one sitting, so the p-values, which treat scenes as independent, are too kind. Writers in round 3 who had the
coach's messages also had more to read. Readers were the same model as the coaches.

## Reading scene by scene, 2026-12-31

An earlier round found 15 of 24 planted craft faults, the same as a plain edit. The readers had gone through each script
once. Given only the scene, the same model found six of the nine missed faults. The new Step 5 came from that: five questions
for each scene that matters, then two lists across the script. It was chosen on two practice scripts and run once on story
arcs from three other commercial games, with 26 planted faults, 13 traps and three fresh Opus 5.6 readers per method and
script. Scoring was blind to method.

| | Audit, new Step 5 | Audit before it | Plain edit, told to read twice | Plain edit |
|---|---|---|---|---|
| Faults found (of 78 chances) | 65 (83%) | 59 (76%) | 53 (68%) | 49 (63%) |
| Serious findings per reader | 8.9 | 7.3 | 16.0 | 10.4 |
| Of those, judged true | 50% | 53% | 48% | 50% |
| Traps hit | 0 | 0 | 1 | 0 |
| Tokens per reader | 103,000 | 102,000 | 146,000 | 77,000 |

It beats a plain edit (p = 0.02). Its lead over the earlier audit (p = 0.30) and over two plain readings (p = 0.12) could be
chance. The clearest gain is in flat choices: 10 of 12, against 6 and 3. The list of payoffs brought no gain.

**An earlier claim did not repeat.** In the two older tests, more of the audit's serious findings were judged true than a
plain edit's (87% against 73%, 81% against 50%). Here all methods were level at about half, with roughly 40% arguable.

**Limits.** One model family planted, read and judged. One judge decided which findings were true. Most readers did not reopen
scenes, as Step 5 tells them to, so the gain seems to come from the questions.

## Handing readers one scene at a time, 2026-12-31

Not adopted. One reader listed the scenes, fresh readers took up to three each, two more made the whole-script lists, and a
last one merged and checked. This was compared with the single-reader audit on three new story arcs from commercial games,
with 36 planted faults, 13 traps and three runs per method and script. Scoring was blind, with two truth judges. The rule,
set before planting, asked for a gain of at least 10 points that was unlikely to be chance.

| | One scene at a time | Same, without the "Owed" list | Single reader |
|---|---|---|---|
| Faults found (of 108 chances) | 71 (66%) | 66 (61%) | 63 (58%) |
| Serious findings both judges call true | 40% | 40% | 38% |
| Serious findings a judge calls wrong | 7% | 6% | 14% |
| Traps hit (of 39) | 1 | 1 | 1 |
| Tokens per script | 344,000 | about 287,000 | 98,000 |

The gain could be chance (p = 0.43). Three single readings of a script cost less than one of these and found 75% of the
faults between them, before the work of merging three reports. The audit now offers repeat readings when an author wants a
thorough check, and tells the reader to reopen the script at each finding. That second change is borrowed from the last
reader's check, which may explain the fewer wrong findings. It is untested in a single reading.

The "Owed" list accounts for 5 of the 71 finds, 4 of them weakened setups. It stays, since it costs a few lines.

**Limits.** Three scripts. The judges differ widely: one calls 43% of serious findings true, the other 73%. These faults were
chosen to be harder than those above, so the two tables can't be compared.

## Having a fresh reader check the findings, 2026-12-31

Adopted, in a form that sorts findings and deletes none. Three arcs from *Planescape: Torment*, *Siege of Dragonspear* and
*Mass Effect 2* held 29 planted faults and 11 traps. Each round used nine audit reports, three per script. "True" means two
blind judges both said so. The rule for each round was written before it.

**Round 1, a check that may drop or soften findings: rejected.** It could lose no more than 4 points of faults found.

| | Audit | Fresh reader checks | Same reader checks |
|---|---|---|---|
| Planted faults found (of 87 chances) | 62 (71%) | 48 (55%) | 53 (61%) |
| Serious findings judged true | 38% | 72% | 68% |

**Round 2, a check that only marks them confirmed or doubtful: passed,** on nine new reports.

| | All serious findings | Confirmed by a fresh reader | Confirmed by the same reader |
|---|---|---|---|
| Findings | 134 | 54 | 74 |
| Judged true | 43 (32%) | 40 (74%) | 39 (53%) |
| Called wrong by a judge | 19 | 1 | 8 |
| True findings marked doubtful | | 3 of 43 | 4 of 43 |
| New tokens per report | 106,000 | +99,000 | +166,000 |

All nine reports improved. The doubtful list still needs reading: about 40% of the planted faults the audit caught were in it.
Among findings that were not planted, the share judged true rose from 8 of 76 to 6 of 19.

**The 74% came from a stricter prompt than the audit's wording.** With the audit's own words, the confirmed list was 48% true on
these same reports. The next section has the test of those words on new scripts.

**Limits.** Round 2 reused round 1's scripts, and the sorting idea came from round 1's failure. Claude did all the reading and
judging, and shares the habit of excusing a muted reaction. Percentages depend on the judges: a third called 65% of all
serious findings true. With any of the three, the confirmed list was at least 31 points better. The audit still found only 2
to 4 of 15 flat menus.

## The same check on new scripts, 2027-01-01

Kept, as a modest help. Two unused arcs, from *Disco Elysium* and *Mass Effect: Andromeda*, held 32 planted faults and 10
traps. Twelve audits were each checked twice, with the audit's own words. The rule asked for a rise of at least 10 points on
both scripts.

| Judged true by both judges | All serious findings | Confirmed | Rise |
|---|---|---|---|
| First batch, *Disco Elysium* | 12 of 31 (39%) | 12 of 25 (48%) | 9.3, short |
| First batch, *Andromeda* | 14 of 44 (32%) | 14 of 32 (44%) | 11.9 |
| Second batch, *Disco Elysium* | 14 of 30 (47%) | 57% | 10.5 |
| Second batch, *Andromeda* | 7 of 40 (18%) | 30% | 12.9 |

The instructions for the first batch could have led auditors to skip a step, so they were corrected and six new audits run,
after the first result was known. Treat the pass as borderline. All twelve reports improved, and only 1 of 94 true findings was
marked doubtful. The stricter prompt reached 56% and 51% here, against 53% and 39%, and marked 13 of 94 true findings doubtful,
so the wording stays. If a finding also counts as sound when it points at a planted fault, the whole list is 77% sound and the
confirmed list 80%, so by that measure the check adds almost nothing.

**What the audit misses.** Flat menus: 13 of 54 found. Each option reads well and has its own reply, but all take the same side.
Three rewordings were tried on practice scripts and none helped. Vague directions were mostly found, 47 of 54.

**Limits.** Two scripts, one model family, judges who differ, and single runs of a check that varied by up to 20 points.

## The development edit again, 2026-12-31

A fresh Opus 5.6 ran the same edit with the changes above and the new Step 5. Both letter gates cleared, after three
refusals over how citations are written. It rechecked 20 claims, including every Must-Fix and Should-Fix finding: 17 held,
three held in part and were corrected, none failed. The first run's recheck was of its ten riskiest claims, so the two are
not a strict comparison. Each run checked its own work, with no second reader. Step 5 added several findings the earlier
steps had not, two or three of them Should-Fix. The two letters agree on the hidden killings, and otherwise chose partly
different problems.

**Changed afterward.** How to write citations so the checks can match them, which lines to count when choosing scenes, no
standing recommendation of prose audits for games, and a jargon warning that fired on hidden markers. **Left:** the preflight
script takes only a single file, and the general intake files still describe any partial submission as an unfinished draft.
