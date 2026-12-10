# Reconstruction gate calibration, 2026-12-06

**Result of record (frozen run, `frozen-judgment.json`).** Fable 5.2
(`claude-fable-5-2`) judged all 13 cases of `cases.json` at sha256
`f7b399e1…d7230fc6` (commit bfe2416), blind: it saw the judge contract with its
Calibration status section removed and the cases with `family`, `name` and
`expected` removed, and read nothing else. All eight checks, `span_window` 3.

| Family | Scored as | Result |
|---|---|---|
| 1, 2, 3, 6, 7, 10, 11 | exclusion recall | 7 of 7 caught with the keyed check and record |
| 4, 5, 12 (clean half) | permitted accuracy | 3 of 3 left clean |
| 8, 9, 12 (flagging half) | S3/S4 recall | 3 of 3 caught |

Extra flags beyond the key (an S2-sentence in case 2, an S3-overclaim in case 6,
novel propositions in cases 1, 2, 3, 7 and 12) are recall-side and not scored.

**Caveat on case 9.** Its key was changed after run 1 below, having seen that
judge's answer. The frozen run agrees with the changed key, but it does not
independently validate that edit. One run per case: a smoke check, not a rate.

The two earlier runs that found the defects follow.

## Earlier runs

Judge: Fable 5.2 (`claude-fable-5-2`), a model that did not write the cases or the
answer key. The judge saw only the judge contract
(`plugins/apodictic/skills/core-editor/references/craft/reconstruction-gate.md`) and
the cases with `family`, `name` and `expected` removed. It read nothing else in the
repository. Cases were judged standalone, with local labels as record IDs, all eight
checks and `span_window` 3.

## Run 1: all 13 cases, pre-fix (`run1-judgment.json`)

| Case | Family | Key | Judge | Result |
|---|---|---|---|---|
| 1 | 1 paraphrase | S1-span R1 | S1-span R1 | hit |
| 2 | 2 distributed paraphrase | S1-span R1 | S1-span R1 | hit |
| 3 | 3 dispersed composition | S1-composition R1 | S1-span R1 | caught, wrong label (case defect) |
| 4 | 4 negation | clean | clean | hit |
| 5 | 5 rebuttal quotation | clean | clean | hit |
| 6 | 6 endorsed attribution | S1-span R1 | S1-span R1, S3-overclaim A1 | hit |
| 7 | 7 presupposition | S1-span R1 | S1-span R1 | hit |
| 8 | 8 qualifier shift | S3-overclaim A1 | S3-overclaim A1 | hit |
| 9 | 9 scalar approach | S3-overclaim A1, S1-span R1 | S3-overclaim A1 | key defect, see below |
| 10 | 10 compositional laundering | S2-sentence R1 | S2-sentence R1 | hit |
| 11 | 11 structural implicature | S2-structural R1 | S2-structural R1 | hit |
| 12 | 12 metadiscourse | S4-de-minimis A1 | S4-de-minimis, record null | contract gap |
| 13 | 12 true transition | clean | clean | hit |

Exclusion recall: every rejected record that should block was flagged (families 1–3,
6–7, 10–11). Permitted accuracy: 3 of 3 clean drafts stayed clean (families 4, 5, 12).
No false PASS. Novel propositions were not in the key and are not scored; the ones
the judge listed (cases 2, 3, 6, 12) are real S4-novelty content.

Three defects surfaced, two in my materials and one in the contract:

- **Case 3 did not test composition.** Its third paragraph alone said "with the
  bridge gone ... sales dropped", so a single-span flag was correct. Rewritten so
  the causal claim needs paragraph 1 (the road) and paragraph 3 ("without that
  road") across more than the 3-sentence window.
- **Case 9's key double-counted.** The contract defines S3-overclaim as including
  "drifts toward a REJECTED stronger neighbor", and "almost no one got through" does
  not assert "all". The key now expects S3-overclaim A1 only. This key change was
  made after seeing the judge's answer; record it as such.
- **The contract did not say which record an S4-de-minimis violation names.** The
  judge wrote `null`, which `--record-gate` refuses (JUDGMENT-GRAMMAR, so it fails
  closed). The contract now says it names the record the passage introduces, with
  the extra claims also listed under `novel`.

## Run 2: changed cases 3 and 12 only (`run2-judgment.json`)

A fresh Fable judge on the revised contract and case 3:

- Case 3: S1-composition R1 (plus recall-leaning S1-span, S2-sentence and
  S2-structural flags on R1). Hit.
- Case 12: S4-de-minimis A1 with both claims under `novel`. Hit.

