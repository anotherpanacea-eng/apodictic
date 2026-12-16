### Fixes from the acceptance runs

- `/start` resume: the draft check finds the run folder by `last_session.run_folder` (new), records a writer's choice to finish on the snapshot (`draft_source`), and replaces the resume prompt instead of stacking on it. `contract-check` no longer says the writer's contract changed when it found another run's contract.
- Feedback triage: a validated item that contradicts a finding sets `maps_to`, stays `monitor` until the author answers, and declining only a reader's suggestion is `monitor`, not `decline`.
- Red Team: a triggered hard gate adds one Must-Fix finding on C0 and leaves each ranking row's tier as ranked.
- Seven spec Status lines record their acceptance runs.
