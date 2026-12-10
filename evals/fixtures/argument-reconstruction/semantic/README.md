# Reconstruction gate calibration cases

One invented case per family in `docs/approval-gated-reconstruction.md`
§Calibration, plus both halves of family 12. Each case gives approved and
rejected records, a draft and the violations a correct judge records. They are
behavioral ground truth for judge runs, not CI: nothing here runs in `--check-all`.

**Calibration run.** Give a judge that has not seen `expected` each case, with the
judge contract (`plugins/apodictic/skills/core-editor/references/craft/reconstruction-gate.md`),
and score per family: recall for the exclusion families (1–3, 6–7, 9–11) and
accuracy for the permitted families (4–5 and the clean half of 12). Families 8 and
12's flagging half score recall on their S3/S4 checks. Record the run, judge
identity and per-family results under `evals/results/`. The judge emits binary
judgments, so there is no threshold to tune; a family that misses tells you what to
strengthen in the judge contract.

Status: one blind smoke run recorded 2026-12-06 (Fable 5.2, frozen cases), see
`evals/results/reconstruction-gate-calibration-20261206/`.
