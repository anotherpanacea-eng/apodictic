### Argument Reconstruction — author-recorded gate relaxation

A weaker gate config now needs the author's own recorded sign-off. The judge's
JSON no longer carries `relaxation` (a judgment with one is refused), so the
agent running the gate cannot weaken it in the same step. The author runs
`reconstruction_draft.py --record-relaxation --judgment FILE --reason TEXT` in
their own terminal and confirms the displayed config by typing `yes`. The decision goes into
the engine-owned `Gate_Relaxations.jsonl`. `--record-gate` copies that entry into
the receipt, and Stage C reports `RELAXATION-UNRECORDED` for a receipt relaxation
with no matching entry. The author can use the same command to confirm the
config and update affected receipts written before the log was introduced.
