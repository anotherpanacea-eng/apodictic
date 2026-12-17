### Fixes from the acceptance runs

- `/start` resume: the draft check finds the run folder by `last_session.run_folder` (new, set at intake) and replaces the resume prompt instead of stacking on it. A run's remaining passes always read its snapshot, in a later session too. `contract-check` no longer says the writer's contract changed when it found another run's contract.
- Feedback triage: a validated item that contradicts a finding sets `maps_to`, stays `monitor` until the author answers, and declining only a reader's suggestion is `monitor`, not `decline`.
- Red Team: a triggered hard gate needs one Must-Fix finding on C0. An existing Must-Fix row on C0 is that finding; otherwise one is added. Each ranking row keeps its tier as ranked.
- Seven spec Status lines record their acceptance runs.
