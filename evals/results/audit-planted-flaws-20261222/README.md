# Planted-flaw test of ten specialized audits, 2026-12-22

**Update, 2026-12-28.** Two results here describe older audit text. Character Architecture and Scene Turn were changed on main on
2026-12-26, and in [the retest](../audit-fix-retest-20261222/README.md) they listed the flaw in 5 of 6 and 6 of 6 runs. The SFF Worldbuilding
fix gained nothing and was withdrawn, so its result still stands.

**Result.** Seven of the ten audits reported the planted flaw in every run or nearly every run. Character Architecture saw the
reversal in all six runs and cleared it each time. SFF Worldbuilding cleared the flaw in three of six, and Scene Turn named it in only two of six.
No audit run reported the planted flaw in a clean twin, and none made an invented or overstated Must-Fix or Should-Fix
finding on a clean twin.

Audit text tested: apodictic `0ea0900` (v2.20.0 content).

## Per audit

Each pair is one flawed passage and one clean twin, three fresh runs each. "Partly" means the right place but not the
problem. "Touched" means a clean-twin report made a milder or different point near the same spot; the scoring rule
fixed in advance counts that as a possible false alarm, and all of them are listed below.

| Audit | Flaw planted | Hit | Partly | Missed | Clean twin: flaw reported | Clean twin: touched | Severity when hit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Stakes System | Threatened loss never arrives | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Decision Pressure (2 pairs) | Easier way out never considered | 6/6 | 0 | 0 | 0/6 | 3/6 | Must-Fix |
| Emotional Craft | Biggest moment is stock feeling | 3/3 | 0 | 0 | 0/3 | 1/3 | Must-Fix |
| Mystery/Thriller | Deciding clue withheld until the end | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Argument Evidence | Volunteer survey used for a whole city | 3/3 | 0 | 0 | 0/3 | 1/3 | Must-Fix |
| Compression | Scene retells what we just watched | 3/3 | 0 | 0 | 0/3 | 1/3 | Should-Fix |
| Argument Red Team | Cheaper rival plan ignored | 2/3 | 1 | 0 | 0/3 | 1/3 | Must-Fix, Should-Fix |
| SFF Worldbuilding (2 pairs) | Price of magic never paid | 3/6 | 0 | 3 | 0/6 | 0/6 | Must-Fix once, Could-Fix twice |
| Scene Turn (2 pairs) | Scene changes nothing | 2/6 | 3 | 1 | 0/6 | 0/6 | Could-Fix |
| Character Architecture (2 pairs) | Reversal with no cause | 0/6 | 0 | 6 | 0/6 | 0/6 | none |
| **All audit runs** | | **28/42** | **4** | **10** | **0/42** | **7/42** | |

The seven clean-twin touches: three Decision Pressure runs asked, as Could-Fix, why the heaters were not fetched in the
afternoon; one Emotional Craft run called the moment over-explained; one Argument Evidence run raised non-response at
Could-Fix; one Red Team run named a different missing rival, which the scorer found fair; one Compression run noted a
one-line recap and cleared it.

## Noticing, recommending and severity

A run that is not a hit was seldom blind to the spot. Of the 42 audit runs on flawed passages:

| What the report did | Runs |
| --- | --- |
| Listed the planted flaw as a finding | 28 (20 Must-Fix, 4 Should-Fix, 4 Could-Fix) |
| Listed only a milder, related Could-Fix at that spot | 2 (Scene Turn) |
| Discussed the spot and cleared it | 11 (Character 6, SFF 3, Scene Turn 2) |
| Never mentioned it | 1 (Red Team) |

The split was made on 2026-12-28 from the scorer's saved quotes and notes, by the session that ran the test, with no second reader.
It is the `response` field in `SCORES.json`. The hit, partly and missed scores are unchanged and measure agreement with each pair's key.

## The same passages with no audit

One Sonnet 5.6 run per passage was asked only for a developmental edit. It hit 10 of 14 flawed passages (2 partly, 2
missed), against 28 of 42 for the audits. It caught both SFF flaws. It also made an overstated Must-Fix or Should-Fix
finding on 6 of 14 clean twins, against 0 of 42 for the audits. On these passages the audits' advantage was restraint;
they did not find more. With one plain run per passage this is a hint, not a measurement.

## Why the three weak audits did not list it

- **Character Architecture.** The reports saw the reversal and talked themselves out of it. One says "no thought of hers
  explains it" and then lists it as a point to confirm, "not a defect". The Personality Transplant check asks for an
  "intervening cause" but does not require the report to quote one, so a satisfying arc shape was accepted in its place.
- **SFF Worldbuilding.** All three misses marked the magic's price "Load-Bearing" because the rule was stated and matters to
  the plot. Two then praised its absence in use as "restraint". Nothing in the audit requires checking each use of a priced power for the price.
- **Scene Turn.** One report said the scene had "no comparable change of plan or constraint" and still filed no finding,
  citing the instruction to classify vignettes and not condemn them. Others kept it at Could-Fix or passed it.

## Suggested changes

Written before the retests. See the update at the top for what came of 1 to 3.

1. Fix Character Architecture: for any reversal of an established trait, quote the earlier line that causes it. If none
   can be quoted, list it as a finding.
2. Fix SFF Worldbuilding: add a ledger check that lists every use of a priced power and quotes the price paid.
3. Fix Scene Turn: a scene with no change that the next scene uses is at least Should-Fix, unless the writer has said it
   is an interlude.
4. Merge or drop: nothing here supports either yet.

## Method

- Opus 5.6 wrote the pairs from the audit file and a one-line flaw. A separate Opus 5.6 reader checked the first ten
  pairs for seams (two small ones were fixed) but knew where each pair differed. The four second pairs were checked by
  the session that ran the test, by reading the differences.
- Sonnet 5.6 ran every audit in a fresh context with the shared audit contract, the family file, the audit and one
  passage. It was not told a test was under way. Argument audits also got an `Argument_State.md` produced from that
  passage by a Sonnet 5.6 Dialectical Clarity run, one per passage, so their three runs share that input.
- Fable 5.2 scored all 112 reports. A scorer never saw both twins of a pair and was not told whether a passage was flawed.
- The scoring rules were fixed before any report was read. They called an audit weak at two misses in three, or two clean-twin
  touches in three, and required a second pair first. That sent Character, SFF and Decision Pressure to a second pair;
  Scene Turn was added because its hits were only Could-Fix.
- Two instructions to the scorer conflicted. The general rule counts a remark the report itself dismisses as a miss;
  the Scene Turn key counts passing the scene "with no concern" as "partly". One flawed Scene Turn run was scored by
  the key. By the general rule Scene Turn would be 2 hit, 2 partly, 2 missed. The Compression touch above is the same
  kind of case and would drop out.

## Limits

One or two passages per audit, all short, all written and judged by Claude models. Three runs on one passage show
steadiness on that passage, not a general hit rate. Each audit was tested on one kind of flaw out of many it covers, and
audits built for whole books were run on short pieces. Only audits with weak or borderline first results got a second
pair, so the others rest on one. Isolation was by instruction, not by a locked file system.

## What still had no test at this point

The catalog has 38 audits and 5 argument companions, 43 in all. Before this run six had a recorded test: AI-prose,
cozy, philosophical, queer romance, Dialectical Clarity, and the AGD Move Audit (agreement only). The intake note's "41
of 48" counted files by name and included support files; the real figure was 37 of 43. After this run it is 27:
shelf, series, interiority, female-interiority, literary-craft, banister, narrative-decision, argument-decision, force,
short, reception-risk, series-continuity, content-advisory, persona-divergence, pov-voice-profile, comedy, historical,
memoir, narrative-nonfiction, fanfic, horror-craft, supernatural-horror, grimdark, erotic, consent, argument-persuasion
and adversarial-evidence-review.

`SCORES.json` has every score with the scorer's quoted reason. Full reports stay outside the repo.
