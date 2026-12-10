### Counter-check cap after a weakened finding

- When the counter-check budget is used up and one of the checked findings comes back weakened, the run can now still disclose the remaining unchecked finding as over budget. The synthesis gate records which findings were eligible at lock, and the coverage check reads that record instead of today's confidence. Runs without that record keep the stricter rule.
