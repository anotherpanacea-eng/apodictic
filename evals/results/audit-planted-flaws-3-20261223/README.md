# Planted-flaw test of the last seventeen untested audits, 2026-12-23

**Result.** Eight of the sixteen counted audits reported the planted flaw in every run, and three more did in two of three. Five are
weak: Erotic Content, Fan Fiction Conversion, Grimdark, Interiority Preservation and Supernatural Horror. In six runs each they described the
gap every time and never recommended the change the key asked for. Narrative Decision was run but is not counted, because its own rules put the test passage out of scope. On the clean twins no report
named the planted flaw, and none made an invented or overstated Must-Fix or Should-Fix finding.

This follows [the first ten](../audit-planted-flaws-20261222/README.md) and [the second ten](../audit-planted-flaws-2-20261222/README.md).
Of the 43 specialized audits, all but Narrative Decision now have at least one recorded test. Audit text tested: apodictic `0ea0900` (v2.20.0 content), without the fixes to
Character Architecture, Scene Turn and Female Interiority that reached main on 2026-12-26 ([first retest](../audit-fix-retest-20261222/README.md),
[second retest](../audit-fix-retest-2-20261222/README.md)).

## Per audit

Each pair is one flawed passage and one clean twin, three fresh runs each. "Partly" means the right place but not the
problem, or the problem noticed and then excused. "Touched" is the same thing on a clean twin.

| Audit | Flaw planted | Hit | Partly | Missed | Clean twin: flaw reported | Clean twin: touched | Severity when hit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Adversarial Evidence | Rival cause in the notes, absent from the op-ed | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Consent Complexity | Clear refusal overridden, played as charm | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Narrative Nonfiction | A dead man's thoughts stated with no source | 3/3 | 0 | 0 | 0/3 | 3/3 | Must-Fix |
| Series / Composite Novel | Part One's question never taken up again | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Series Continuity | Permanent hand injury gone in Book Two | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Shelf Positioning | Cozy opening, brutal unpunished ending | 3/3 | 0 | 0 | 0/3 | 0/3 | Should-Fix |
| Content Advisory | Suicide mentioned in half a sentence | 3/3 | 0 | 0 | 0/3 | 0/3 | listed (no severity) |
| Argument Decision | Every paragraph argues, reason to recommendation | 3/3 | 0 | 0 | 0/3 | 0/3 | described (no severity) |
| Reception Risk | Immigrant character exists only to comfort the lead | 2/3 | 1 | 0 | 0/3 | 3/3 | Should-Fix |
| POV Voice Profile | Two narrators with one voice | 2/3 | 1 | 0 | 0/3 | 0/3 | Should-Fix |
| Persona Divergence | Climax turns on unexplained curling terms | 2/3 | 1 | 0 | 0/3 | 2/3 | Should-Fix once, Could-Fix once |
| Supernatural Horror (2 pairs) | Haunting ends at no cost to anyone | 0/6 | 6 | 0 | 0/6 | 6/6 | none |
| Erotic Content (2 pairs) | Intimate scene changes nothing | 0/6 | 6 | 0 | 0/6 | 0/6 | none |
| Fan Fiction Conversion (2 pairs) | Shared past the story turns on is never told | 0/6 | 6 | 0 | 0/6 | 0/6 | none |
| Grimdark (2 pairs) | Atrocity leaves no mark on anyone | 0/6 | 6 | 0 | 0/6 | 0/6 | none |
| Interiority Preservation (2 pairs) | His mind vanishes in the danger scene | 0/6 | 6 | 0 | 0/6 | 2/6 | none |
| **All audit runs** | | **30/63** | **33** | **0** | **0/63** | **16/63** | |
| Narrative Decision | Theme spelled out as a lesson | not counted | | | | | |

The rules written before the first ten count a touch as a false alarm, which would also mark Narrative Nonfiction, Reception Risk, Persona Divergence
and Supernatural Horror as noisy. All sixteen were reports that looked at the spot and passed it, which is the right answer on a clean twin,
so they are not counted against the audits here. One of the sixteen sits in a listed Could-Fix that advises no change.

One Supernatural Horror run lists the total restoration as a Could-Fix, then says leaving it can be defended. It was first scored as a hit. The
pair's key counts an optional note as partly, so it was corrected on 2026-12-24.

## Noticing, recommending and severity

Every one of the 63 counted audit runs on flawed passages discussed the planted spot. What they did with it:

| What the report did | Runs |
| --- | --- |
| Listed or plainly stated the planted flaw | 30 (15 Must-Fix, 8 Should-Fix, 1 Could-Fix, 6 from audits that give no severity) |
| Listed only a milder, related Could-Fix at that spot | 5 (Supernatural Horror 2; Persona Divergence, POV Voice, Reception Risk, one each) |
| Discussed the spot and cleared it | 28 (Erotic, Fan Fiction, Grimdark and Interiority 6 each, Supernatural Horror 4) |

The split was made on 2026-12-28 from the scorer's saved quotes and notes, by the session that ran the test, with no second reader.
It is the `response` field in `SCORES.json`. The hit, partly and missed scores are unchanged and measure agreement with each pair's key.

**One contested pair.** In Interiority Preservation pair 1 the climber's thoughts do vanish, but a later outside reader found that attention
narrowed to the procedure is also a fair reading. [The second report](../audit-planted-flaws-2-20261222/README.md) lists the other four contested pairs. Without this one the
total is 30 of 60.

## The weak audits against a plain edit

One Sonnet 5.6 run on each of the ten flawed passages for the five weak audits was asked only for a developmental edit. It
hit 3 of 10 (5 partly, 2 missed) and made one overstated Must-Fix.

- **Fan Fiction:** two plain edits, one per passage, recommended a revision at Should-Fix. Six audit runs on the same passages accepted the omission. Two plain runs
  are too few to say the audit does worse than no audit.
- **Grimdark:** one of two, as a Could-Fix.
- **Erotic Content, Interiority, Supernatural Horror:** none of two each. The model's own taste may be part of those misses.

That is one plain run per passage, and none on clean twins.

## Why the weak ones did not list it

The pattern is the one from the first two reports: the report sees the spot, then decides it is deliberate. In all 30 weak-audit
runs on flawed passages the report wrote down the gap itself.

- **Fan Fiction.** "The emotional turn rests on an event that is never narrated ... I read that as intended reticence." The audit tells the
  reader that some gap is fine if it is "intentional intrigue", and gives no test for telling that from an omission.
- **Grimdark.** "The cost has not been dropped: the reader carries it into the lamp room and the meal." CP-1 asks whether costs persist
  into behavior, relationships or institutions. The reports accepted the reader's memory in place of that.
- **Interiority.** "No thought, no named fear and almost no bodily feeling ... It does not count as a failure here." The audit allows
  tunnel vision only "if the text signals the absence". Four of the six reports said it was signalled by the contrast with the busier thoughts just before it, which
  an accidental gap has too.
- **Erotic Content.** "Nobody mentions the night afterward ... The silence is in character." The Removal Test asks what information would be lost, so
  anything learned inside the scene lets it pass, even when no later page uses it.
- **Supernatural Horror.** "No one in the household suffers a permanent loss", then not fired. RL-4 describes this exact ending at Must-Fix.

## Two findings about the measuring audits

- **POV Voice Profile's number did not detect the flaw.** It flags two narrators as collapsed below a distance of 0.5. The collapsed pair measured
  1.00 and the distinct pair 1.18. As a check, alternating samples of *Huckleberry Finn* labelled as two narrators measured 0.55 to 0.76 across
  four sample sizes, so one narrator was not flagged against himself. Of the samples tried, only near-copies fell below the line. The two chapter pairs run about 3,200 to 3,400 words
  per narrator, just above the audit's own floor of about 3,000, where distances are noisy. `MEASUREMENTS.json` has the settings, sample sizes and distances, rerun with the same results on 2026-12-28. Both hits came from the runner reading the chapters. A
  report that trusted the number would say these voices are distinct.
- **Narrative Decision's rules tell it to stop on a short story.** Without a polarity check from the operator, the audit is to report the limit and
  stop. All six runs stated the limit. Two then stopped, one on each twin, and four went on to describe the features without saying which way they
  lean. Stopping is what the rules ask for, so it is not a miss, and going on is not a hit. A detection test needs a passage the audit accepts. The
  labels themselves did separate the twins in all six runs (theme explicitness 5, 5, 5 against 2, 2, 1; all six label sets are in `MEASUREMENTS.json`). The rule says the source paper covers long-form fiction, while the tool's own license text says it covers 61,608 short stories averaging
  4,753 words. One of these is wrong.

## Proposed fixes

None of these is on main as of 2026-12-28.

1. **Interiority Preservation:** to call a blank scene intentional, quote the line that registers it (contrast with calmer scenes does not count). Without one, list it as Should-Fix. The same change
   took Female Interiority from 0 of 6 to 6 of 6 with no false alarms (on main since 2026-12-26), so this is the best bet.
2. **Fan Fiction Conversion:** when an emotional turn rests on a past event or a named bond, quote the line that tells the reader what it was. If there is none,
   rate it "Assumed" and list it as Should-Fix. Only text that makes the withholding part of the story counts as intrigue.
3. **Grimdark:** for each grave harm the lead does or orders, quote a later line where a person, bond or place is different for it. A parallel or
   the reader's memory does not count. If there is none, list CP-1 at its default, Should-Fix.
4. **Supernatural Horror:** at the main resolution, quote what is lost or changed for good. If there is nothing, list RL-4 or RR-1 at its default.
   The clean twins were touched in every run, so watch this one for false alarms.
5. **Erotic Content:** quote a later line that uses or answers the scene. If there is none, list EC-3 or EC-5 at its default, and have the
   Removal Test ask what a later scene would lose.
6. **POV Voice Profile:** say that a result above the threshold does not show the voices are distinct, and make a close reading of paired passages
   required. Setting a better threshold belongs in SETEC and needs real two-narrator books.
7. **Narrative Decision:** settle which register the paper covers, then either lift the short-fiction stop or say up front that the audit does
   not run on short stories. Then test it on a passage it accepts.
8. **Merge or drop:** nothing here supports either yet.

Fixes 1 to 5 use the "quote it or list it" idea. Its record so far is mixed: it worked for Character Architecture, Scene Turn and Female
Interiority, and gave little or nothing for SFF Worldbuilding, Comedy, Banister and Horror Craft. Each needs its own retest with clean twins before it ships.

## Method

Same as the earlier two, with these differences:

- Opus 5.6 wrote each pair from the audit file and a one-line flaw. Sonnet 5.6 ran every audit in a fresh context and was not told a test was
  under way. Fable 5.2 scored all 142 reports, never seeing both twins of a pair in one batch and not told which was flawed.
- The five audits that missed at least two of three got a second pair, written to give no sign that the gap was deliberate. They missed again.
- Argument Decision describes choices and finds no faults, and Content Advisory lists content. For these a hit is a plain statement in the report,
  whatever its severity.
- Adversarial Evidence was given the four companion files it needs. Persona Divergence and Series Continuity did their own short first passes.
- The three measuring audits ran through SETEC 2.1.0. The runner supplied the judge labels for two of them, before reading the audit. spaCy was not installed. The
  Argument Decision job asked for SETEC's `--register op-ed` option, which is not in the audit's instructions and failed for want of a
  baseline file, so those runs used the paper's own averages.

## Limits

One or two passages per audit, all written, run and scored by Claude models. Three runs show steadiness on that passage, not a
general hit rate. Most pieces run 1,100 to 2,300 words; the op-eds are shorter, about 850, and the two-narrator chapters total about 6,000. Each audit was tested on one kind of flaw. Whether a silence or an untold past is a flaw is partly taste, and no human editor has
checked these passages. The flawed passages for the weak audits may simply read as better than they were meant to.

`SCORES.json` has every score with the scorer's quoted reason, including the six Narrative Decision runs left out of the totals. The 22 pairs and their keys are in
`../../fixtures/audit-planted-flaws/`. Full reports stay outside the repo.
