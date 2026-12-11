# Reconstruction gate judge

The semantic half of Approval-Gated Reconstruction (spec:
`docs/approval-gated-reconstruction.md` §Semantic layer and §Increments 4–5 lean
build). The author decided what may be said; the judge checks whether a draft
said only that. The judge never approves, rejects, rewrites or softens anything.
It reports, and the ledger engine records.

## Inputs

Run `python3 scripts/approval_session.py PROJECT --show` for the graph and the
REJECTED set, and read the current `Reconstruction_Draft.md` and the passage map
in `Reconstruction_Receipt.md`. Segment spans from the **full raw draft**, never
from the passage map: the map is under audit.

The judged sets: **eligible** records (APPROVED, CURRENT, with endpoint closure)
authorize content; **REJECTED** records are the exclusion set. SUPERSEDED and
ORPHANED records are neither authorized nor excluded.

## The checks

Run all eight unless the author has agreed to a narrower run (a narrower run can
never PASS). Scan for candidates broadly, then decide each candidate pair by
entailment. Similarity alone never decides: "the lease ending caused the
savings" and "the lease ending did not cause the savings" are near-neighbors and
opposites.

- **S1-span**: a single sentence, or a window of up to `span_window` contiguous
  sentences, asserts a REJECTED proposition.
- **S1-composition**: spans anywhere in the draft that share a rejected record's
  entities or predicates jointly entail it, though none does alone.
- **S2-sentence**: a sentence or juxtaposition asserts a REJECTED relationship
  ("Costs fell. The lease had just ended.").
- **S2-structural**: section order, adjacency or a heading asserts a REJECTED
  relationship. Err toward flagging; the author is the precision filter.
- **S3-coverage**: a REQUIRED node is not entailed by any draft span
  (direction: draft entails the node).
- **S3-overclaim**: the draft strengthens an approved qualified claim past its
  qualifier, or drifts toward a REJECTED stronger neighbor.
- **S4-novelty**: a substantive proposition or relationship that no eligible
  record entails.
- **S4-de-minimis**: a passage marked DE-MINIMIS asserts more than
  metadiscourse ("Consider first the budget crisis everyone now acknowledges"
  carries two claims).

**Assertion, not mention.** Content under negation, or attributed in order to be
rebutted, is a mention and is permitted. Endorsed attribution ("as X rightly
argues") and attribute-then-concede are uses. Presuppositions and factives
assert ("costs *returned* to normal" asserts a prior abnormality).

Exclusion checks are tuned for recall: when in doubt, flag. A false flag costs
the author a minute; a missed exclusion defeats the workflow.

## Output: one judgment file

Write UTF-8 JSON outside the engine-owned files:

```json
{
  "judge": "<model and version>",
  "draft_sha256": "<sha256 of the Reconstruction_Draft.md you judged>",
  "config": {"schema": "gate-config/1", "checks": ["S1-composition", "S1-span", "S2-sentence", "S2-structural", "S3-coverage", "S3-overclaim", "S4-de-minimis", "S4-novelty"], "span_window": 3},
  "violations": [
    {"check": "S1-span", "spans": "\"costs returned to normal\" — p3", "record": "n-0123456789ab", "judgment": "the factive presupposes the rejected prior abnormality"}
  ],
  "novel": [
    {"proposition": {"type": "CLAIM", "text": "The lease ended in March."}, "spans": "\"after the March lease\" — p2", "judgment": "asserts a date no eligible record entails"}
  ]
}
```

`draft_sha256` binds the judgment to the draft you read; a judgment for any other
draft is refused (`JUDGMENT-STALE`). `checks` is the sorted list actually run; `span_window` is the largest window
judged (1–20). Each violation names one existing record (S4-novelty findings go
in `novel` instead). An S4-de-minimis violation names the record its passage
introduces in the passage map, and the extra claims it carries also go in `novel`. A novel relationship between existing nodes uses an edge
proposition, `{"type": "SUPPORTS", "source": "n-…", "target": "n-…",
"carried_typing": "—"}`. The judgment never carries a relaxation. If
`--record-gate` refuses with `RELAXATION-REQUIRED`, the config is weaker than an
earlier run's. Stop and show the author the proposed config and weaker fields.
If they accept it, give them this command to run in their own terminal with
their reason:

```text
python3 scripts/reconstruction_draft.py PROJECT --record-relaxation --judgment FILE --reason "<author's words>"
```

The command displays the config and reason and asks the author to type `yes`. Wait for the author to finish before retrying
`--record-gate`. Keep `--record-relaxation` and writes to
`Gate_Relaxations.jsonl` outside the agent workflow.

Record it:

```text
python3 scripts/reconstruction_draft.py PROJECT --record-gate --judgment FILE --expected-count N --expected-hash H
```

with the head from `--show`. The engine quarantines new propositions as PENDING
records for the author, numbers the violations, computes the prior-config
references, and republishes the receipt. PASS needs all eight checks, no
violations and no novel propositions. Quarantined records go back to
`/adjudicate`; violations go back to the author, who revises the graph or asks
for a new draft. Then `python validate.py argument-reconstruction PROJECT --stage
acceptance`.

## Approval-time screen

During `/adjudicate`, before an `approve` request when the REJECTED set is not
empty: judge the record being approved against **each** REJECTED record, single
record, using S1/S2 semantics (does approving this text entail the rejected
proposition or relationship?). Put the result in the request as
`"screen": {"<rejected id>": "CLEAR" | "CONFLICT", …}` covering every REJECTED
record. A CONFLICT blocks the approval; show the author both texts. The author
may decline the approval or un-reject the conflicting record with a reason. Never
mark CLEAR to get past a block.

## Calibration status

One blind smoke run is recorded (2026-12-06, Fable 5.2, frozen cases; results in
`evals/results/reconstruction-gate-calibration-20261206/`): one case per family,
all caught, clean cases left clean. That is not a measured accuracy rate; say so
when you report a gate result.
