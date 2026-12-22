# Retest of three fixed audits, 2026-12-22

An earlier test planted flaws in short passages. Character Architecture, Scene Turn and SFF Worldbuilding often noticed
the flaw and excused it as deliberate. Each got one added check. This is the retest on new passages.

**Result.** Character Architecture and Scene Turn meet the bar set in advance. SFF Worldbuilding does not: it improved a
little, and on the harder passage it still accepts a price that is never paid.

## Final wording (round 2, six runs per cell)

| Audit | Flaw found, old text | Flaw found, new text | False alarms on clean twins, new text |
| --- | --- | --- | --- |
| Character Architecture | 1/6 (1 partly) | 5/6, all Must-Fix | 0/6 |
| Scene Turn | 2/6 (3 partly), both Could-Fix | 6/6, all Should-Fix | 0/6 (1 coded a mild conflict on the scene, with no finding) |
| SFF Worldbuilding | 3/6 | 4/6 | 0/6 |

No clean-twin run made an invented or overstated Must-Fix or Should-Fix finding.

## First wording (round 1)

None of the three met the bar. Character found the flaw in 2/6 (old text 0/6). Scene Turn found it in 4/6 (old 3/6). SFF
found it in 6/6 (old 6/6, two of them only Could-Fix) but raised it on 2/6 clean twins, over a loose end in backstory.
Round 1 showed how the new checks were being passed too easily, and each was reworded once:

- Character: pressure the character had already resisted counted as a cause. Now the report must say what is new.
- Scene Turn: a later echo of the scene counted as a use. Now the later event must depend on it.
- SFF: loose ends in backstory are Could-Fix at most.

## Method

- Each round used two new pairs per audit, a flawed passage and its clean twin, written by Opus 5.6 from the old audit
  text. In one pair of each two, the clean twin is sound for a quiet reason, to tempt an audit that flags too readily.
- Sonnet 5.6 ran each audit in a fresh context, three times per passage: new text on both twins, old text on the flawed
  one. That is 54 runs a round, 108 in all.
- Fable 5.2 scored them without being told which twin or which audit text it had. The new text leaves visible headings
  in a report, so scorers could have noticed two kinds of report.
- The bar, written before any run: found in at least 5 of 6 at Should-Fix or higher, better than the old text, and at
  most 1 of 6 clean runs with the flaw or an invented or overstated serious finding. Round 2 was declared the last
  revision before it ran.

## Limits

Two passages per audit per round, all short, all written, run and scored by Claude models. The old text did better on
some new passages than in the earlier test, so passages differ in difficulty. The old text was not rerun on the clean
twins here. The new checks have not been tried on a whole book, where listing every scene or every use of a power costs
more and may produce more findings.

`SCORES.json` has every score; `passages/` has the twelve pairs and their keys (`pair-3` and `pair-4` are round 1,
`pair-5` and `pair-6` are round 2).
