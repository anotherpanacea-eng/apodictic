### Coach: Done check

Momentum Tracking now checks each focus the writer worked on against the session plan's own done condition. The writer gives their call first; the coach's read is optional, bounded by that condition, and never re-diagnoses or suggests a fix. Argument plans get a reader read from a frontier-class model for reader-response conditions. Ten new coach-firewall scenarios (S12 to S21) and an FM-A4 scorer label. Spec: `docs/coach-fix-landed-check.md`.

### Argument runs: no fiction framing in pass headers or intake

Pass headers on an argument-shaped run use a new Argument Question column in `pass-dependencies.md` §3 ("Does the reader keep hold of the claim?" in place of "Does the pacing hold?"); `pass-header` accepts either. Argument runs ask the argument intake block instead of the fiction intake questions, the Dialectical Clarity kernel has a stated time and record, and it is listed among the auto-run audits.

### Fixes from the acceptance runs

- `/start` resume: the draft check finds the run folder by `last_session.run_folder` (new), records a writer's choice to finish on the snapshot (`draft_source`), and replaces the resume prompt instead of stacking on it. `contract-check` no longer says the writer's contract changed when it found another run's contract.
- Feedback triage: a validated item that contradicts a finding sets `maps_to`, stays `monitor` until the author answers, and declining only a reader's suggestion is `monitor`, not `decline`.
- Red Team: a triggered hard gate adds one Must-Fix finding on C0 and leaves each ranking row's tier as ranked.
- Six spec Status lines record their acceptance results.
