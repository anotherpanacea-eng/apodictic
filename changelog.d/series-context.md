### Series context survives a run

- A volume of a series now records its series in the sidecar: an optional `series` block (title, standalone promise `works` / `works-with-context` / `requires-series` / `unstated`, planned volumes) beside the existing `volume`. `/start`'s series route (option A), `/new-project` and supplied intake write it; the Contract step writes it before the Contract is hashed when the draft reveals a series volume.
- Contracts for series volumes carry a `SERIES:` line naming the book's position and its standalone promise, which is now the "stated contract" for the Series & Composite Novel audit.
- `Series_State.md` opens with a **Prior Books Brief**: what readers of the earlier books already know, fillable by the writer without analyzing those books. Pass 1 checks it before tagging an Orientation Failure; a listed reference is logged as `[PRIOR-BOOK]` and not counted, except under the `works` promise. Series Continuity can run against a Brief-only state file.
- `structured-findings` validates the `series` block (closed object, enums, non-empty title, `volumes_planned` null or at least `volume`, integer `volume` of at least 1), with five new fixtures.
