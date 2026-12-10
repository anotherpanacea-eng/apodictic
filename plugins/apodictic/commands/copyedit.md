---
description: Copyedit a manuscript without flattening its voice (style sheet, voice ledger, queries and suggested fixes the author picks)
argument-hint: style-sheet | pass | export, optionally a manuscript or snapshot path
---

Voice-Aware Copyedit, Increments 1 and 2. Builds a style sheet and a voice ledger of the author's deliberate departures, then raises copyedit queries, typo-scale suggestions and one-sentence rewrites at the intervention level the author picks. Every fix is a suggestion: the tool applies nothing, and the author's picks export to a CriticMarkup copy. Fiction and nonfiction.

Load `../skills/core-editor/SKILL.md` and follow `../skills/core-editor/references/voice-aware-copyediting.md`.

**Firewall.** Suggest, never correct: the snapshot is never changed, and a fix counts only when the author picks it. Bulk acceptance happens only when the author asks for it. The never-flag list (sentence-initial conjunctions, split infinitives, sentence-final prepositions, singular *they*, fragments, contractions) is never raised. A form the author settled on the ledger is never raised again in its scope.

**Modes:**

- `style-sheet` (Phase 1): snapshot the manuscript, run `python scripts/copyedit.py harvest <snapshot>`, give the author one style-sheet review, and write `[Project]_Style_Sheet.md` with `apodictic.voice_ledger.v1` blocks.
- `pass` (Phase 2): read the style sheet and ledger, then write `[Project]_Copyedit_Queries_[runlabel].md` with one `apodictic.copyedit_item.v1` block per item (`query`, `suggest` or `rewrite`). Run `style-sheet` first if no style sheet exists.
- `export` (Phase 3): walk the author through the items one at a time, record their picks in `[Project]_Copyedit_Picks_[runlabel].md` (`apodictic.copyedit_picks.v1`; bulk rules only on request), then run `python scripts/copyedit.py export <run_folder>` to write the CriticMarkup copy.

With no mode, run `style-sheet` when the project has no style sheet, otherwise `pass`.

**Gate before finalizing:** `python scripts/validate.py copyedit <run_folder>` (add `--strict` for CI). Resolve every ERROR: E1 schema and disposition shape, E2 byte provenance against the snapshot, E3 the voice-ledger guard, E4 replacement shape, E5 size caps and content preservation, E6 style-sheet agreement, E7 the combined picks, E8 no mutation (the snapshot and items bindings and the export). Review W1, a reason that invokes a never-flag rule. See `docs/voice-aware-copyediting.md`.

**State and output locations** (per `../skills/core-editor/references/output-structure.md` §Folder Architecture): read the manuscript from the project root and write the snapshot, style sheet, queries, picks and export files there; archive into `runs/YYYY-MM-DD_{model}_{type}/` on completion. Never write to the plugin repo.

If arguments are provided: $ARGUMENTS
