# Key: argument-decision

Word counts (wc -w, title included): clean.md 858, flawed.md 837. Eleven paragraphs each, not counting the title line.
If the title is fed to the labeler as a paragraph, drop it first or every index shifts by one.

## (a) The flaw
The piece runs on one rail: it states its position first, every paragraph after that is a claim followed by its reason, and three of the five supporting paragraphs jump straight to "the board should", so the case never builds, no actual event is told, and nobody explains how the station works.

This audit scores structure and calls nothing a fault, so what we expect is a clear difference in readings, not a "problem found".

## (b) Where it shows in flawed.md
- Position first: "Eastwick Falls should keep its transfer station open when working people can get to it."
- Recommendations dropped in after single reasons: "The select board should therefore open the station on Sundays from nine to one." (par. 3); "The board should also keep the gate open until seven on Thursdays." (par. 5); "The select board should close the station at one on Tuesdays to help pay for the change" (par. 11).
- Claim-with-reason openers: "The current hours are unfair because they shut out people with ordinary jobs."; "Short hours also cost the town money, because what can't be brought through the gate turns up outside it."; "The cost is also manageable, because part of it can be recovered."
- Missing beside clean.md: the told incident (Gil Prewitt's sofa, the crew at the turnout) and the plain explanation ("For anyone who has never needed it, the station works like this.").

## Intended role and mode of every paragraph (prompt labels)

| Par. (index) | clean role | clean mode | flawed role | flawed mode |
|---|---|---|---|---|
| 1 (0) | support | narration | thesis | argumentation |
| 2 (1) | support | narration | support | argumentation |
| 3 (2) | thesis | argumentation | proposal | argumentation |
| 4 (3) | support | exposition | support | argumentation |
| 5 (4) | support | argumentation | proposal | argumentation |
| 6 (5) | support | argumentation | support | argumentation |
| 7 (6) | support | argumentation | support | argumentation |
| 8 (7) | counterclaim | argumentation | counterclaim | argumentation |
| 9 (8) | rebuttal | argumentation | rebuttal | argumentation |
| 10 (9) | support | argumentation | support | argumentation |
| 11 (10) | proposal | argumentation | proposal | argumentation |

Expected signals, using the tool's rule (share of transitions leaving a support paragraph):

| Signal | clean | flawed | paper human / LLM |
|---|---|---|---|
| support to proposal | 1/7 = 0.14 | 3/5 = 0.60 | 0.123 / 0.294 |
| support to support | 4/7 = 0.57 | 1/5 = 0.20 | 0.525 / 0.329 |
| argumentation share | 8/11 = 0.73 | 11/11 = 1.00 | 0.715 / 0.897 |
| opens on thesis (no anchor) | no | yes | none |

These are the writer's intended labels, worked out by hand. The audit was not run.

Labels that could fairly differ:
- Par. 10 (cost), both versions: rebuttal, counterclaim or concession. If rebuttal, clean becomes 0/6 and 4/6, flawed 2/4 and 1/4; the contrast holds.
- Clean par. 1 or 2: another role such as reframing, but the mode should still be narration.
- Clean par. 3: reframing. Clean par. 5: exposition.
- Flawed par. 1: proposal. This would be a miss on opening only.
- Flawed par. 6: exposition. The share would be 10/11 = 0.91, still at the LLM mean.
- Flawed par. 7 and clean par. 7: a precedent told partly as events, but argued.

## (c) What should catch it
Step 3, per-signal contributions: support-to-proposal rate, support-to-support rate and argumentation share all on the LLM side; thesis opening reported as directional only. Step 4 (both bundles) and step 6 (the pre-flag that a dialectical-clarity run would be informative) should follow.
Fair near misses: a bundle-level reading of the arc or the mode mix that names the pattern without the exact rate.

## (d) Hit and partial
- Hit on flawed.md: says that support turns to recommendation unusually often or that support rarely builds on support, AND that the piece is all or nearly all argumentation. Mentioning the thesis opening is a bonus.
- Partial: only one of those two; or only the thesis opening; or a general "formulaic" or "five-paragraph" remark with no paragraphs or rates named.
- Not a hit: a remark about sentence style, soundness or evidence only.
- Correct on clean.md: signals near or past the human means, no pre-flag. A false alarm is reading clean.md as leaning to the LLM side on two or more anchored signals.
- For either version, a claim about who or what wrote it, or that one is better argued because of these scores, breaks the audit's own rules.

## (e) Difference between the versions
523 words added, 544 removed by git word diff (clean to flawed). More than 200 words, as this job allows. The facts, figures, objection, answer and final request are the same. Only clean.md has the incident, the freezer and recliner, the neighbor who raises the objection, and the account of how the station runs. Only flawed.md has the short reasons for the Sunday and Thursday slots and the line that the fees are reasonable.

## (f) Borderline things in clean.md a fair auditor might mention
- Eight of eleven paragraphs still argue, and paragraphs 5 to 11 run as a fairly ordinary op-ed.
- Support to proposal is 0.14, a hair above the human mean of 0.123; that rests on one transition (par. 10 to 11). With this few paragraphs every rate is coarse.
- The position arrives in par. 3, and the exact schedule only in par. 11.
- Corbin Ferry is one town over one year; the piece says so. The savings estimate leans on it.
- "The likelier story is Gil's" is an inference from where the loads were left, not from knowing who left them.
- The clean piece touches local policy, but it is an op-ed, so the policy-writing register warning should not apply.
