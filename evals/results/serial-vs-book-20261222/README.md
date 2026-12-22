# Serial against book, 2026-12-22

Three public-domain novels, each run through a Full DE on its magazine text by
Opus 5.6, then scored by Fable 5.2 against the changes the author made for the
book. Read [`REPORT.md`](REPORT.md) for the result and its limits.

| Path | What it is |
| --- | --- |
| `protocol.md`, `changes.json` | Matching rules and the 29 changes, written before any letter existed |
| `letters/`, `ledgers/` | Raw editorial letters and findings ledgers, by book |
| `match/` | Plot-free wording, pooled inputs and the id keys |
| `scores/` | Two pooled judges, and the detailed match for each book |
| `stats.py` | Recomputes the control table (run it from this directory) |

A is *Bella Donna* (Percy Fitzgerald, 1863 serial), B is *Seventy-Five Brooke
Street* (Fitzgerald, 1865 to 1867) and C is *Cipher* (Jane G. Austin, 1868 to
1869). Names are disguised throughout. Source texts and prompts are left out;
the run inputs had these SHA-256 hashes:

- A `27ed12968ba0e66fecf7894f1d84b478533ca70b5470f16dafcf9552c7b1b301`
- B `b419b32aff4b455c780add661c131ad2f71e42f11dd156045cebd740c0d25503`
- C `1db72547c18ae5674178559eb12000bd5283a67c6bcc9a68998ad234ab4dd1e5`

Check the package with `sha256sum -c SHA256SUMS`.
