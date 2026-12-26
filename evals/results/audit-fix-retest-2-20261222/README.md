# Retest of four more audit fixes, 2026-12-22

An earlier test planted flaws in short passages. Comedy, Female Interiority and Horror Craft noticed the flaw and
excused it as deliberate. Banister found it but usually called it optional. Each got one short added check, and this is
the retest.

**Result.** One fix works, and it is the only one in the audits: Female Interiority. Banister and Horror Craft did no
better with new text and were dropped. Comedy improved from none to two of six, too little to include.

## Scores

Flaw reported at Should-Fix or higher, six runs per cell (three on each of two passages).

| Audit | Old text | New text | New text, flaw reported on clean twins | In the audit now |
| --- | --- | --- | --- | --- |
| Female Interiority | 0/6 | 6/6 | 0/6 | Yes |
| Comedy | 0/6 | 2/6, both Must-Fix, both on one passage | 0/6 | No |
| Banister | 4/6 (2 more Could-Fix) | 4/6 (2 more only partly) | 0/6 | No |
| Horror Craft | 0/6 | 0/6 | 0/6 | No |

No new-text run on a clean twin made any Must-Fix or Should-Fix finding.

The bar was set before any run: at least 5 of 6, better than the old text, and at most 1 of 6 clean runs with the flaw
reported or an invented or overstated serious finding. Only Female Interiority meets it. The plan was to drop a fix that
did no better than the old text and to report one that was better but short of the bar. Comedy is the second kind. Leaving
it out was decided after the scores: two hits on one passage could be chance.

## Why the others failed

- **Horror Craft.** Reports did the check and passed it with small details. One said the early warning's "forecast-then-fulfilment
  shape is working and does not need more surprise added."
- **Comedy.** Reports quoted a line and called it the place where the fear or loss registers, though the
  flawed passages were written to have none. Whether such a line counts is partly taste.
- **Banister.** The old text already scored Should-Fix in all three runs on the new passage. On the older passage the new
  severity rule gave reports a reason to go lower, because they judged one objector's case serious.

## Method and limits

- Each audit used two pairs, a flawed passage and its clean twin. Pair 2 comes from the earlier test, and its reports
  helped shape the fixes. Pair 3 is new and is in `passages/`; its clean twin is sound for a quiet reason, to tempt an audit that
  flags too readily. On pair 3 alone, Female Interiority is 3/3 with the new text and 0/3 with the old.
- Opus 5.6 wrote the pairs, Sonnet 5.6 ran each audit in a fresh context, and Fable 5.2 scored without being told which
  twin or which audit text it had. The new check leaves visible wording in a report, so a scorer could have noticed two
  kinds.
- 60 new runs. The old-text scores for pair 2 are from the earlier test, scored in a separate batch.
- Each fix had one wording and no second round.
- In several Female Interiority hits the report also says the gap may be deliberate, and asks the writer. That is what the check
  tells it to do.
- Two short passages per audit, all written, run and scored by Claude models. No human editor has checked them. Not
  tested: long manuscripts, deliberate blank scenes that no line registers, and the one-line "ambiguous" case.
- On 2026-12-26 the audit gained two sentences saying that a scene cleared by its two quotes still counts in the
  manuscript-level pattern checks. The scores above predate them. No passage pair tests that case: every blank scene
  quoted and cleared, but the blanks falling only on her.

`SCORES.json` has all 60 scores with the scorer's quoted reason. Full reports stay outside the repo.
