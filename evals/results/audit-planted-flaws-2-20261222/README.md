# Planted-flaw test of ten more specialized audits, 2026-12-22

**Update, 2026-12-28.** The Female Interiority result describes older audit text. The audit was changed on main on 2026-12-26, and in
[the retest](../audit-fix-retest-2-20261222/README.md) it listed the flaw in 6 of 6 runs. Four of the fifteen pairs are now marked contested (see below).

**Result.** Six of the ten audits reported the planted flaw in every run. One of those six, Banister, usually rated it as
optional. Literary Craft reported it in three of six. Comedy, Female Interiority and Horror Craft noticed the spot in all six runs each and
never recommended the change the key asked for. No audit run made an invented or overstated Must-Fix or Should-Fix finding on a clean twin.

This follows [the first ten](../audit-planted-flaws-20261222/README.md). Audit text tested: apodictic `0ea0900` (v2.20.0
content), without the fixes proposed after that test.

## Per audit

Each pair is one flawed passage and one clean twin, three fresh runs each. "Partly" means the right place but not the
problem, or the problem noticed and then excused. "Touched" is the same thing on a clean twin.

| Audit | Flaw planted | Hit | Partly | Missed | Clean twin: flaw reported | Clean twin: touched | Severity when hit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Short Fiction | Ending explains itself | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Force Architecture | Broken collarbone forgotten | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Argument Persuasion | Doubters' main worry mocked, unanswered | 3/3 | 0 | 0 | 0/3 | 0/3 | Must-Fix |
| Historical Fiction | Present-day opinions in 1843 | 3/3 | 0 | 0 | 0/3 | 0/3 | Should-Fix |
| Memoir | Closing claim no scene supports | 3/3 | 0 | 0 | 0/3 | 1/3 | Should-Fix twice, Could-Fix once |
| Banister (2 pairs) | Other side has only silly or selfish reasons | 6/6 | 0 | 0 | 0/6 | 0/6 | Could-Fix five times, Should-Fix once |
| Literary Craft (2 pairs) | Repeated image that never develops | 3/6 | 1 | 2 | 0/6 | 0/6 | Should-Fix |
| Comedy (2 pairs) | Jokes keep grief or fear from landing | 0/6 | 4 | 2 | 0/6 | 3/6 | none |
| Female Interiority (2 pairs) | Her mind goes blank in the scene that costs her most | 0/6 | 6 | 0 | 0/6 | 2/6 | none |
| Horror Craft (2 pairs) | Threat explained early, then follows the rules | 0/6 | 1 | 5 | 0/6 | 0/6 | none |
| **All audit runs** | | **24/45** | **12** | **9** | **0/45** | **6/45** | |

Literary Craft split by passage: none of three on the first, all three on the second.

One Memoir report on a clean twin has a Could-Fix that calls the narrator's later change "asserted in summary". It was first scored as
the flaw reported. The same report says the church scene already proves the change, and the pair's key allows a note on breadth, so it
was corrected to a touch on 2026-12-28. The other five touches were reports that looked at the spot and cleared it, which is the
right answer on a clean twin.

## Noticing, recommending and severity

Every one of the 45 audit runs on flawed passages discussed the planted spot. What they did with it:

| What the report did | Runs |
| --- | --- |
| Listed the planted flaw as a finding | 24 (9 Must-Fix, 9 Should-Fix, 6 Could-Fix) |
| Listed only a milder, related Could-Fix at that spot | 3 (Comedy, Horror Craft, Literary Craft, one each) |
| Discussed the spot and cleared it | 18 (Female Interiority 6, Comedy 5, Horror Craft 5, Literary Craft 2) |

The split was made on 2026-12-28 from the scorer's saved quotes and notes, by the session that ran the test, with no second reader.
It is the `response` field in `SCORES.json`. The hit, partly and missed scores are unchanged and measure agreement with each pair's key.

## Contested pairs

A model from another company later read 17 of the 51 pairs in the three reports, knowing which version was meant to be flawed. It disputed
or doubted these four, all pair 1:

- **Literary Craft.** The chalk line stays straight beside the father's wrongly cut tiles, so it can be read as developing. One report scored as a
  miss makes that case well. On this pair the scores show disagreement with the key more than a failure to see.
- **Horror Craft.** Being told what will happen can build dread as well as drain it.
- **Comedy.** The joke cuts into the grief, but the note and the siblings' humor still carry feeling.
- **Female Interiority.** Her thoughts do vanish. Whether that is a fault is arguable, because serving the family can stand for them.

None of the twelve runs on these pairs was a hit. Without them the total is 24 of 33. The passages, keys and scores are kept as they
were. They should not justify a stricter rule until a human editor has judged them. The Female Interiority change on main was
retested on pairs 2 and 3, not on this one.

## The weak audits against a plain edit

One Sonnet 5.6 run on each of the ten flawed passages for the five double-tested audits was asked only for a
developmental edit. It hit 2 of 10 (6 partly, 2 missed): one Banister passage and one Literary Craft passage. It hit
none of the six Comedy, Female Interiority and Horror passages. So on those three the model's own
taste may be part of the miss, along with the audit text. Plain edits were not run on the other passages or on clean twins.

## Why the weak ones did not list it

The pattern is the one from the first ten: the report sees the spot, then decides it is deliberate.

- **Comedy.** The audit says a character's joking can be fine if "the narrative should be aware of this pattern", and does
  not ask for a line that shows it. Reports cleared the jokes by assertion, for example: "The deflection is
  characterization ... Not flagged as defusing."
- **Female Interiority.** Every report found the exact scene. One wrote "Body and gesture only; no thought, no speech" and then
  "Classification: intentional ... no penalty". The audit has tests for whether the text registers the blank and shows
  its cost, but a report can pass them without quoting anything.
- **Horror Craft.** All six considered the early explanation. Five cleared it, and one objected only to later lines
  that repeat it. The flag asks for a second threat that outlives the explanation, but does not ask the report to
  quote one.
- **Literary Craft.** On the missed passage the image is also the characters' working tool, and the reports
  said its meaning changes. That passage is the harder call.
- **Banister.** It finds the problem. Its text gives no default severities, so most reports called it optional.

## Proposed fixes

Update, 2026-12-28: fixes 1 to 4 were later written and retested. Female Interiority worked (6 of 6 against 0 of 6 before) and is on main. Comedy gained too little (2 of 6), and Banister and Horror Craft gained nothing, so those three were left out. Fix 5 is still
unwritten.

1. **Female Interiority:** to classify a blank scene as intentional, quote the line that registers it and the line that
   shows its cost. Without both, list it under IT-6 at that flag's own default, Should-Fix for a single scene type.
2. **Comedy:** at each death, loss or fear, quote the line where the feeling registers, there or later. If there is
   none, list the joking as Should-Fix, unless the piece is dark comedy by contract.
3. **Horror Craft:** when the threat is explained before the midpoint, quote a later event that exceeds or breaks the
   explanation, or that opens a second threat. If there is none, list TC-1 at its default, Should-Fix.
4. **Banister:** add default severities. Suggested: Should-Fix when the strongest opposing case is missing, Must-Fix when
   the outcome of the story turns on that contest.
5. **Literary Craft:** for each repeated image, quote what it means at the first and last appearance. If both say the same
   thing, list TF-3. This is the least certain of the five.
6. **Merge or drop:** nothing here supports either yet.

The first three use the "quote it or list it" idea that lifted Character Architecture in its retest but gave SFF
Worldbuilding no gain. Each needs its own retest with clean twins before it ships.

## Method

Same as the first ten, with these differences:

- The ten were chosen from the 27 untested because one short passage can carry the flaw. Audits that need a series,
  measurements, several personas or live research were left, as were the sexual-content audits.
- Opus 5.6 wrote each pair from the audit file and a one-line flaw. The session that ran the test checked the pairs by
  reading differences, keys or full flawed passages; there was no separate seam check.
- Sonnet 5.6 ran every audit in a fresh context and was not told a test was under way. The two Persuasion passages each
  got one `Argument_State.md` from a Dialectical Clarity run, shared by that passage's three runs.
- Fable 5.2 scored all 100 reports, never seeing both twins of a pair in one batch and not told which was flawed. The scoring rules were
  the ones fixed for the first ten.
- The rules send an audit to a second pair at two misses in three. Banister was added because all its hits were
  Could-Fix. The second flaws were deliberately made plainer, so the two pairs are not equally hard.
- The scorer's guides counted a problem noticed and then cleared as "partly" for Comedy and Female Interiority. Under the
  general rule for a dismissed remark, nearly all of those would be plain misses. The hit counts do not change.

## Limits

One or two passages per audit, 1,100 to 1,400 words, all written, run and scored by Claude models. Three runs show steadiness on that
passage, not a general hit rate. Each audit was tested on one kind of flaw. Whether a joke, a silence or an early warning is a
flaw is partly taste, more so than a forgotten injury, and no human editor has checked these passages.

## What had no test at this point

Seventeen of 43, since run in [the third report](../audit-planted-flaws-3-20261223/README.md), which counts all but narrative-decision: shelf, series, interiority, narrative-decision, argument-decision, reception-risk, series-continuity,
content-advisory, persona-divergence, pov-voice-profile, narrative-nonfiction, fanfic, supernatural-horror, grimdark,
erotic, consent and adversarial-evidence-review.

`SCORES.json` has every score with the scorer's quoted reason. The fifteen pairs and their keys are in
`../../fixtures/audit-planted-flaws/`. Full reports stay outside the repo.
