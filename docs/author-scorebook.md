# Author scorebook: which kinds of finding later held up for this writer (spec)

**Status:** proposed, not built. Fleet card AP-SCORE (goal AP-G1), admitted 2026-12-17. Source: deep question p52 (2026-12-17), Fable 5.2 High's "best new idea": the tool keeps score on itself, in the writer's own folder.
<!-- built-when: plugins/apodictic/scripts/scorebook.py exists (location hint; acceptance below decides) -->

**Owner rulings:**
- 2026-12-17: admitted "Per-author local scorebook: which kinds of finding readers later confirmed or contradicted".
- 2026-12-17: threshold of 5 outcomes confirmed.
- 2026-12-17: build after Revision Memory (`docs/revision-memory-across-drafts.md`) and read author decisions from its store.

**Done bar (from the card):** a local file per author records, by finding type, how often later reader or editor feedback confirmed or contradicted it; letters can cite that record; no telemetry, nothing leaves the machine.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra at high. One optional field, one small script that folds Revision Memory records, prose in triage and synthesis. The validation goal (AP-G1) asks for evidence; this card gathers it per writer without telemetry.

## Why

A writer reading a letter is asking "should I spend three months on this?" The tool already makes predictions (findings, readiness verdicts) and already meets outcomes (beta-reader notes through `/triage-feedback`, rejection letters through Shelf & Positioning Part 9 Rejection Forensics, the writer's own declines). Nothing tallies them. After two books a writer could see that, for them, reveal-timing findings held up four times in five and pacing findings once in four. That tells them which findings to trust, which no global benchmark can.

## What exists today (the inputs)

- **Feedback items** (`apodictic.feedback_item.v1`, `docs/feedback-triage.md`): each outside note has an `assessment` and an optional `maps_to` finding id, checked against the ledger. A `maps_to` link says a note concerns a finding; it does not say whether the finding held up, and nothing records that today.
- **Finding dispositions** (`docs/finding-dispositions.md`): `declined` and `deferred` with reasons, engine-level since 2026-07.
- **Findings** carry an origin (pass or audit code) and a mechanism, which give the "kind".
- **Rejection Forensics** (`genre-reader-audits/references/craft/shelf-positioning.md` Part 9) maps rejection phrases to structural flags and asks whether the audit predicted them.
- **Persistence precedents:** the operator-designated author-root (`docs/author-voice-fingerprint.md`), Coaching History's opt-in, deletable local file (`docs/coaching-history.md`), and the unbuilt Revision Memory (`docs/revision-memory-across-drafts.md`), which keeps author decisions per project.

## The change

1. **Outcome on feedback items.** One optional field on `feedback_item.v1`: `bears_on` with `finding` (id) and `verdict` (`confirms` / `contradicts`). Set only by the writer during triage (the tool may propose; the writer confirms), and only for a finding that existed before the feedback arrived. This is the only new data entry. A `maps_to` link is not an outcome: it says the note concerns a finding, not that the finding held up (`feedback_triage.py` checks only that it resolves), and `assessment` records whether APODICTIC confirmed the reader, the reverse direction. Old items are never back-filled; they count only if the writer classifies them.
2. **One shared store.** Outcomes are bound to project + diagnostic run + finding, because finding ids repeat across runs and books. They live in Revision Memory (`docs/revision-memory-across-drafts.md`) as the owner ruled. Its event vocabulary is closed and has no outcome today, so this card adds one event, `outcome`: written only by an author action when the writer confirms a `bears_on`, carrying the run, finding id, verdict and the feedback item id. Correcting it is a new `outcome` event that replaces the last; forgetting means the writer removing the decision's lines from Revision Memory by hand, since no command deletes them. The fold reads Revision Memory's records: `outcome` events for the verdicts, `decide` events for which findings the writer declined (the decline subsets), and `match` and `rebind` events for which later finding supersedes an earlier one (cross-run deduplication). It does not read triage or disposition files on its own. It ships after Revision Memory.
3. **Counting.** The unit is one prediction: one finding in one run. Several readers agreeing on it make one confirmed outcome, not several. If readers conflict on a finding, it counts as contradicted only when the writer says so; otherwise it is recorded as mixed and left out of the citation. A finding superseded in a later run counts once, under its latest outcome. Decline counts (`declined_then_confirmed`, `declined_then_contradicted`) are subsets of the two totals, never added to them. Rows group by origin code (pass or audit), taken from the finding id by the existing `F-<origin>-NN` convention; the schema does not enforce an origin vocabulary, so unrecognized codes fall into an "other" row. Free-text mechanisms are not used.
4. **The scorebook file.** `Author_Scorebook.md` at the author-root the writer designates (same convention as the voice profile; never auto-discovered, never global), rendered by `scorebook.py fold <author_root>` from the inputs above. No new schema: the file is a derived display, rebuilt on each fold. Folding and citing are opt-in.
5. **Clearing and forgetting are different.** `scorebook.py clear` deletes the rendered file only; the next fold rebuilds it. Forgetting a decision is done in Revision Memory (by hand; no command does it), after which the scorebook refolds before any letter cites it (Coaching History treats deletion as withdrawing consent, `docs/coaching-history.md`).
6. **Letters cite it** only when the writer has opted in and a row has at least 5 outcomes, in one line under the finding: "For your past work, findings of this kind held up 4 of 5 times when readers weighed in." The scorebook is refolded first. Never used to change severity (Deficit Lock) and never shown below the threshold.

**What it cannot show.** Readers are not ground truth either; a contradicted finding may have been right. The line says "held up when readers weighed in", never "was correct". Small counts are noise, hence the threshold.

## Out of scope

- Any cross-writer aggregation or telemetry (ROADMAP Horizon #15 stays not viable).
- An export for the maintainer. Cut on review: it is not in the card, and free text could leak manuscript content.
- A post-publication review digest (Neon High's idea); it could feed `bears_on` later.

## Acceptance

- Synthetic author-root with two projects and a repeated finding id across them, folded from Revision Memory records, gives a stated expected table. The fixture includes three readers confirming one finding (one outcome), a reader conflict the writer left unresolved (mixed, not cited), a superseded finding, and a decline later confirmed (a subset, not an extra count).
- A `maps_to` link with a refuted assessment and an unconfirmed proposal add nothing.
- After a decision is removed from Revision Memory, a refold drops that outcome.
- With opt-in on, a row with 4 outcomes is not cited and a row with 5 is, in the fixed wording, and the finding's severity is unchanged in both.
- Old triage files without `bears_on` still validate. `validate.sh --check-all` green.

## Owner questions

None open. Both were answered 2026-12-17 (see Owner rulings).
