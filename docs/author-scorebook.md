# Author scorebook: which kinds of finding later held up for this writer (spec)

**Status:** proposed, not built. Fleet card AP-SCORE (goal AP-G1), admitted 2026-12-17. Source: deep question p52 (2026-12-17), Fable 5.2 High's "best new idea": the tool keeps score on itself, in the writer's own folder.
<!-- built-when: plugins/apodictic/scripts/scorebook.py -->

**Owner rulings:**
- 2026-12-17: admitted "Per-author local scorebook: which kinds of finding readers later confirmed or contradicted".

**Done bar (from the card):** a local file per author records, by finding type, how often later reader or editor feedback confirmed or contradicted it; letters can cite that record; no telemetry, nothing leaves the machine.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra at high. One schema, one small script that folds existing artifacts, prose in triage and synthesis. The validation goal (AP-G1) asks for evidence; this card gathers it per writer without telemetry.

## Why

A writer reading a letter is asking "should I spend three months on this?" The tool already makes predictions (findings, readiness verdicts) and already meets outcomes (beta-reader notes through `/triage-feedback`, rejection letters through Shelf & Positioning Part 9 Rejection Forensics, the writer's own declines). Nothing tallies them. After two books a writer could see that, for them, reveal-timing findings held up four times in five and pacing findings once in four. That tells them which findings to trust, which no global benchmark can.

## What exists today (the inputs)

- **Feedback items** (`apodictic.feedback_item.v1`, `docs/feedback-triage.md`): each outside note has an `assessment` and an optional `maps_to` finding id, checked against the ledger. A reader note that `maps_to` a finding is a confirmation; a reader note that contradicts one is not yet recorded as such.
- **Finding dispositions** (`docs/finding-dispositions.md`): `declined` and `deferred` with reasons, engine-level since 2026-07.
- **Findings** carry an origin (pass or audit code) and a mechanism, which give the "kind".
- **Rejection Forensics** (`genre-reader-audits/references/craft/shelf-positioning.md` Part 9) maps rejection phrases to structural flags and asks whether the audit predicted them.
- **Persistence precedents:** the operator-designated author-root (`docs/author-voice-fingerprint.md`), Coaching History's opt-in, deletable local file (`docs/coaching-history.md`), and the unbuilt Revision Memory (`docs/revision-memory-across-drafts.md`), which keeps author decisions per project.

## The change

1. **Outcome on feedback items.** One optional field on `feedback_item.v1`: `bears_on` with `finding` (id) and `verdict` (`confirms` / `contradicts`). Set by the writer during triage (the tool may propose; the writer confirms). This is the only new data entry. Existing `maps_to` + `assessment: validated` counts as `confirms` without re-entry.
2. **The scorebook file.** `Author_Scorebook.md` at the author-root the writer designates (same convention as the voice profile; never auto-discovered, never global). One `apodictic.scorebook_row.v1` block per finding kind (origin code + mechanism family), with counts: `confirmed`, `contradicted`, `declined_then_confirmed`, `declined_then_contradicted`, and the projects and runs each count came from.
3. **`scorebook.py fold <author_root>`** rebuilds the file from the projects' triage artifacts and disposition records. The file is a cache: delete it and fold again. `scorebook.py delete` removes it (Coaching History precedent).
4. **Letters may cite it,** only when a row has at least 5 outcomes, in one line under the finding: "For your past work, findings of this kind held up 4 of 5 times when readers weighed in." Never used to change severity (Deficit Lock) and never shown below the threshold.
5. **Text-free export (opt-in).** `scorebook.py export` writes the counts with no project names, quotes or titles, for a writer who chooses to send them to the maintainer. Nothing is sent by the tool.

**What it cannot show.** Readers are not ground truth either; a contradicted finding may have been right. The line says "held up when readers weighed in", never "was correct". Small counts are noise, hence the threshold.

## Out of scope

- Any cross-writer aggregation or telemetry (ROADMAP Horizon #15 stays not viable).
- A post-publication review digest (Neon High's idea); it could feed `bears_on` later.

## Acceptance

- Synthetic author-root with two projects: four triage files and two disposition records fold to the expected counts; deleting and refolding gives the same file.
- A row with 4 outcomes is not cited in a letter; a row with 5 is, in the fixed wording.
- Export contains no string from any project file other than kind codes and counts.
- Old triage files without `bears_on` still validate. `validate.sh --check-all` green.

## Owner questions

1. **Threshold.** Cite a row at 5 outcomes (proposed), or higher?
2. **Order against Revision Memory.** Both read author decisions. Build this first (it needs only triage and dispositions), or wait for Revision Memory and share its store?
