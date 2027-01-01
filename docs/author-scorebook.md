# Author scorebook: which kinds of finding later held up for this writer (spec)

**Status:** built 2026-12-22, repaired 2027-01-01 after an outside review, plugin side; awaiting a second read. Fleet card AP-SCORE (goal AP-G1), admitted 2026-12-17. Source: deep question p52 (2026-12-17), Fable 5.2 High's "best new idea": the tool keeps score on itself, in the writer's own folder.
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
- **Persistence precedents:** the operator-designated author-root (`docs/author-voice-fingerprint.md`), Coaching History's opt-in, deletable local file (`docs/coaching-history.md`), and Revision Memory (`docs/revision-memory-across-drafts.md`), which keeps author decisions per project.

## The change

1. **Outcome on feedback items.** One optional field on `feedback_item.v1`: `bears_on` with `finding` (id) and `verdict` (`confirms` / `contradicts`). Proposed during triage; it counts only once the writer confirms it, and only for a finding that existed before the feedback arrived. This is the only new data entry. A `maps_to` link is not an outcome: it says the note concerns a finding, not that the finding held up (`feedback_triage.py` checks only that it resolves), and `assessment` records whether APODICTIC confirmed the reader, the reverse direction. Old items are never back-filled; they count only if the writer classifies them.
2. **One store per project.** `Reader_Outcomes.json` at the project root holds what readers said, as the writer confirmed it. Each entry (`OC-NN`) is one finding with the notes that bear on it, each bound to a diagnostic run and finding id, because ids repeat across runs and books. Revision Memory (`docs/revision-memory-across-drafts.md`) stays the store of the author's decisions, as the owner ruled: the scorebook reads which findings the writer declined from it and writes nothing to it. A correction replaces the note's earlier answer, and no history is kept, so forgetting is final.
3. **Counting.** The unit is one entry. Several readers agreeing on it make one confirmed outcome, not several. If readers conflict, it counts as contradicted only when the writer says so; otherwise it is recorded as mixed and left out of the citation. When readers were heard on a finding in two drafts, the writer is asked whether it is the same problem. If so, both drafts' notes sit in one entry and count once. The tool never joins them itself. Decline counts (`declined_and_confirmed`, `declined_and_contradicted`) are subsets of the two totals, never added to them. Rows group by origin code (pass or audit), taken from the finding id by the existing `F-<origin>-NN` convention; the schema does not enforce an origin vocabulary, so unrecognized codes fall into an "other" row. Free-text mechanisms are not used.
4. **The scorebook file.** `Author_Scorebook.md` at the author-root the writer designates (same convention as the voice profile; never auto-discovered, never global), rendered by `scorebook.py fold <author_root>` from the inputs above. No new schema: the file is a derived display, rebuilt on each fold. Folding and citing are opt-in.
5. **Clearing and forgetting are different.** `scorebook.py clear` deletes the rendered file only; the next fold rebuilds it. `scorebook.py forget <project_root> OC-NN` drops what readers said, for good; the next tally no longer has it (Coaching History treats deletion as withdrawing consent, `docs/coaching-history.md`).
6. **Letters cite it** only when the writer has opted in and a row has at least 5 outcomes, in one line under the finding: "For your past work, findings of this kind held up 4 of 5 times when readers weighed in." The tally is made afresh each time. Never used to change severity (Deficit Lock) and never shown below the threshold.

**What it cannot show.** Readers are not ground truth either; a contradicted finding may have been right. The line says "held up when readers weighed in", never "was correct". Small counts are noise, hence the threshold.

## Build notes (2026-12-22)

- **Recording.** `author-scorebook record <project_root> <run> <triage.md>` runs only at a terminal and writes only after a typed yes.
- **What that guarantees.** An assistant that follows its instructions cannot record an outcome, and a pipe is refused. The record is still a plain local file, and nothing in it proves who edited it. The scorebook promises the writer's own answers only as far as the writer's own machine and instructions do.
- **Checked before counting.** A record that breaks a rule is not counted at all, and the command says why: a file not in the shape the command writes, a finding its run's ledger does not have, one finding in two entries, two findings of one draft or two kinds in one entry, a note recorded twice, a ruling where nobody disagrees.
- **A note's identity** is its id, source and claim, so renaming or archiving a triage file changes nothing.
- **Reader conflict.** The writer can rule only that the finding did not hold up. Any later change to the entry's notes reopens it, and the command shows it again. A corrected answer stays in its entry, with whatever the writer joined there.
- **Declined** means the writer's decision on that finding, as Revision Memory matches it to that draft, is a decline that still applies today. It no longer counts once it is reopened, or its lines are removed, or while the letter is asking the writer to look at it again.
- **Copies.** The first recording gives a project a random id. When two folders under the author-root carry the same id, neither is counted until the writer moves one out, even if one is opted out, broken or inside the other. `forget --all` keeps that id and the next entry number, so a backup under the author-root can't bring back a forgotten outcome or stand in for the real project.
- **Boundaries.** The author-root is a folder that holds the projects, not a project itself: `cite` refuses a project that is not inside it, and `record` reads the triage file the writer names. Links inside a project are followed like any other file: a writer who links a run folder to another place has put it in the project. `fold` and `clear` touch `Author_Scorebook.md` only when it is exactly as the command left it.
- **Consent** is a marker per project in `Diagnostic_State.md`, so a writer can leave one book out. `view` and `forget` work without it, so a writer who has opted out can still see and remove what was recorded.
- **Known origins** are P0 to P11 and DP, the codes the ledger format documents. "Other" mixes kinds, so it is never cited.
- **When revision memory can't be used.** Outcomes still count without it. `fold` names each line it left out, and says when a project's declines are missing.
- **Two ledgers in one run folder**, or one ledger that uses a number twice, make its finding numbers unclear (`finding-dispositions.md` §Amendment), so nothing is recorded, counted or cited for that run.
- **Failed or interrupted writes** change nothing. A `Reader_Outcomes.json` that is a link, or a hard link, is refused, because its old contents would stay under the other name. Each write checks once more, just before it replaces the file, that nothing else changed it. A copy of the record left by a crash in the middle of a write is removed by the next `record` or `forget`; one left by `fold` holds only totals, and stays.
- **Two commands at once.** `record` and `forget` take a lock on the project before they read and write, so the second waits for the first, and gives up after ten seconds without changing anything. The lock is an empty file, `.author-scorebook.lock`, that stays in the project. An editor or a sync tool doesn't know about the lock.
- **Damaged records** aren't counted, and a backup can't stand in for one as long as its project id can be told for sure. If it can't, nothing under the author-root is counted until the writer repairs the file or moves it out. `fold` and `cite` say so, and `fold` removes the old scorebook.
- **Projects out of sight.** A project in a hidden folder, inside a `runs` folder or behind a link isn't counted, but its backup is still seen as a copy. A folder that can't be opened, or a link that leads nowhere (a drive that isn't plugged in, say), stops the count. Behind a link that leads outside the author-root, only the linked folder itself is checked. Hidden means a name that starts with a dot, not the Windows attribute. Every folder is searched, so a very large author-root is slower.
- **Entry numbers** are never used again, so an old `forget OC-NN` can't drop a newer finding. Restoring an old backup of the record also restores its next number.
- **Choosing the author-root.** Use a folder that holds only the projects, with a short path. Under a broad one, such as all of Documents, a single dead link or unreadable folder stops the count. On Windows with long paths off, so does a folder path over about 260 characters ("can't be opened").
- **Folders named `runs`.** On Windows and macOS any capitalization counts as a `runs` folder; elsewhere only lower case does.
- **A drive that goes away during a count.** If a linked drive disappears in the instant between the two checks of its folder, that one `fold` can count the backup. The next one stops.
- **Still possible.** A broken record written by hand to mislead can give the wrong project id. On a disk that tells upper from lower case, a record renamed to another case is not seen. JSON nested thousands deep in a triage note or a ledger stops the command with a Python error (the shared block reader).
- **Late answers.** `record` writes nothing if the record or the consent changed while it was asking.
- **Hand edits.** A record edited into another valid shape is counted as it stands, and one whose project id was removed can no longer be told from its backup.

**Changed after outside review (Astra 6.3, 2026-12-22).** The first build kept outcomes inside Revision Memory and worked out on its own which findings were the same across drafts and which projects were copies. Recording feedback could then change which decision the next draft applied, findings could merge or split, and a backup could restore a forgotten outcome. This build removes all three mechanisms. One rule changed with them: a finding followed into a later draft used to count under the latest draft's readers alone, and now every reader on either draft counts.

## Out of scope

- Any cross-writer aggregation or telemetry (ROADMAP Horizon #15 stays not viable).
- An export for the maintainer. Cut on review: it is not in the card, and free text could leak manuscript content.
- A post-publication review digest (Neon High's idea); it could feed `bears_on` later.

## Acceptance

- Synthetic author-root with two projects and a repeated finding id across them gives a stated expected table. The fixture includes three readers confirming one finding (one outcome), a reader conflict the writer left unresolved (mixed, not cited), a finding the writer joined across two drafts (one outcome), and a decline later confirmed (a subset, not an extra count).
- A `maps_to` link with a refuted assessment and an unconfirmed proposal add nothing.
- Recording outcomes leaves the revision memory file and the letter's "Decided earlier" section byte for byte the same.
- After `forget`, a refold drops that outcome, whatever was corrected or joined before.
- With opt-in on, a row with 4 outcomes is not cited and a row with 5 is, in the fixed wording, and the finding's severity is unchanged in both.
- Old triage files without `bears_on` still validate. `validate.sh --check-all` green.

## Owner questions

None open. Both were answered 2026-12-17 (see Owner rulings).
