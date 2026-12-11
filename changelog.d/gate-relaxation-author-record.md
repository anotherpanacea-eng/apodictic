### Argument Reconstruction — author-recorded gate relaxation

A weaker gate config now needs the author's own recorded sign-off. The judge's
JSON no longer carries `relaxation` (a judgment with one is refused), so the
agent running the gate cannot weaken it in the same step. The author's decision
is recorded with `reconstruction_draft.py --record-relaxation --judgment FILE
--reason TEXT` in the engine-owned `Gate_Relaxations.jsonl`, bound to the hash
of the exact config they accepted. `--record-gate` copies that entry into the
receipt, and Stage C reports `RELAXATION-UNRECORDED` for a receipt relaxation
with no matching entry. Receipts written before this change that carry a
relaxation must be re-recorded.
