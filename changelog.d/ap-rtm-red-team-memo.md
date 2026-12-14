### Argument Red Team: standalone memo severity mapping and recomputable hard gates

- Aligned the Red Team severity mapping across `argument-red-team.md` and `argument-audits-propagation.md`: Manageable maps unconditionally to Could-Fix, Cosmetic produces no ledger entry, and any triggered HG-RT hard gate escalates the C0 finding to Must-Fix.
- Added Target and Ledger columns plus a tier/ledger legend to both the §10.4 and `Red_Team_Memo.md` vulnerability ranking tables, quoted C0 verbatim in the memo header, numbered cross-examination questions (CX1, CX2, ...), replaced the free-text Hard Gate Report with a fixed table covering every hard gate (HG-RT1 to HG-RT7), and added a hand-off note for independent reviewers.
- Documented which checks are judgment, recomputable arithmetic, or scripted in `argument-red-team.md` §8 and added a Mechanical check column to the `argument-audits/SKILL.md` protocol table; added a short note in `README.md` pointing from audit-local scales to the propagation table.
- Deduplicated `LICENSE` so root `LICENSE` matches `plugins/apodictic/LICENSE` byte-for-byte and updated `scripts/build-codex.mjs` to copy the plugin `LICENSE`.
