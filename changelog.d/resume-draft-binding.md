### `/start` checks the draft before resuming an unfinished run

- When a diagnosis is resumed mid-run, `/start` now compares the draft you supplied with the run's saved snapshot. If you edited the manuscript in between, it asks whether to finish the run on the original text or start a new run on the revision, instead of silently mixing the two. When it cannot compare, it says so.
- A contract-hash mismatch now says the contract changed (or a newer run's contract was found), not that the manuscript changed.
