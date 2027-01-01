# Author scorebook

A writer's own record of which kinds of finding held up when readers weighed in. Spec: `docs/author-scorebook.md`. Commands: `python scripts/validate.py author-scorebook ...`. Nothing here runs unless the writer has opted in, and nothing leaves the machine.

## Opting in

Offer it once, in `/triage-feedback`, when a note says something about a finding from an earlier letter. The writer names the folder that holds their projects (the author-root, as in `author-voice-fingerprint.md`). On yes, write in this project's `Diagnostic_State.md` a visible line naming that folder, and `<!-- author-scorebook: opted-in -->`. Consent covers this project only. On "stop", add `<!-- author-scorebook: opted-out -->` below it; the last marker decides. Never look for an author-root yourself.

## Recording what a reader said

1. During triage, when a note says that a finding held up or did not, propose `bears_on` on that item: `{"finding": "F-P5-01", "verdict": "confirms"}` or `"contradicts"`. Propose it only for a finding that was in the ledger before the note arrived. A finding created from the note cannot be confirmed by it. Leave it off when the note only touches the same scene (`maps_to` covers that), and never add it to old items unasked.
2. A proposal counts for nothing. The writer confirms by running `author-scorebook record <project_root> <run> <triage.md>` in their own terminal and typing `yes`, where `<run>` is the run whose ledger holds the finding. Never create or edit `Reader_Outcomes.json` yourself, and never answer the command for the writer. The file is plain and nothing can prove who changed it, so this rule is what makes the record the writer's.
3. When readers have already spoken about a finding of the same kind in another draft, the command asks whether this is the same problem. Only the writer joins them. Two joined findings count once, with every reader's note on either draft.
4. When readers disagree about one finding, the command asks the writer. Unless they rule that it did not hold up, it stays mixed and out of every citation. Do not argue either side.
5. A changed mind: change the item's `bears_on` and run the command again; the new answer replaces the old one. Keep the item's id, source and claim as they were, since those are how the command knows it is the same note.

## In the letter

After the ledger is filed, for an opted-in project run `author-scorebook cite <author_root> <project_root> <run>`. For each `F-...: <line>` it prints, put the line under that finding, unedited. If it prints no line for a finding, say nothing about the scorebook there. Lines that start with `cite:` are for the writer and never go in the letter.

The line never changes a severity, a confidence, the order of findings or whether one is delivered. Do not explain it, add a percentage or compare the writer with others. It says what readers thought, never that a finding was correct.

## Seeing and clearing it

- `author-scorebook fold <author_root>` writes `Author_Scorebook.md` there. Show it when the writer asks.
- `author-scorebook clear <author_root>` deletes that file only; the next fold rebuilds it.
- `author-scorebook view <project_root>` lists what is recorded. To drop one entry for good, the writer uses `author-scorebook forget <project_root> OC-NN` (or `--all`). Revision memory is separate: this drops what readers said, and no command removes a decision there (`revision-memory-protocol.md`).
- If the command says a record is a link or a hard link, or can't be read, tell the writer what it said. Do not repair or delete the file yourself.
- If the command says a project is in two folders, tell the writer and let them choose which one to keep under the author-root.

## What it cannot see

- Whether findings in two drafts are the same problem, unless the writer says so. Two answers left apart count as two findings.
- Only pass codes (P0 to P11) and DP have documented meanings. Findings with any other origin code are counted under "Other" and never cited.
