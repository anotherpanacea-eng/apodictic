# Protocol: the same book five times

Written 2026-12-22, before any recall probe or run. Later changes go under Amendments, dated, and never rewrite what is above them. This public copy differs from the working copy only in small wording: a name, script references and a note about where the working copy came from.

## Question
If APODICTIC reads the same novel five separate times, does it report the same problems, at the same severity?

## Books
- Two obscure public-domain novels, originally in English, about 40k and 80k words (each within 15%: 34-46k and 68-92k). Unaltered text, never a version with planted defects.
- Strip title, author, Project Gutenberg header and footer, and notes. Keep chapter headings. Neutral filename. Record source URL, word count, SHA-256.
- Candidates come from the Project Gutenberg catalogue: English prose fiction, one author born 1835-1885, not juvenile, not short stories, shuffled with a fixed seed. The first that fits the length, is a single continuous novel and passes the probe is used.
- Recall probe, claude-opus-5-6, no tools, fresh context each: (a) from title and author, give plot, main characters and ending; (b) from 300 unattributed words of the middle, name the book. Reject if (b) is right, or if (a) gets the ending right or three or more specific plot facts. Answers are saved.

## Runs
- Five per book. Each is a new `claude -p` process with its own new, empty project folder holding only the manuscript and the intake file.
- claude-opus-5-6, effort high, plugin at apodictic commit 0ea090043dd1a7728b377bba5d0939539db8f09b, Full DE, goal repair, single-agent mode; the counter-check and the evidence spot-check each in their own subagent.
- No web, connectors, user memory, user settings or sight of another run. Same prompt and intake bytes for all five runs of a book. The intake gives only form, broad genre, goal and mode (docs/supplied-intake.md).
- Log model id, tokens, wall time and hashes.
- Rerun only a run that crashed or has no final letter, and log it. Never replace a complete run because of what it says.
- The first run on the shorter book is checked before the rest start: finished with a letter, right model, asked nothing, stayed isolated. If the setup must change after it, log an amendment and do not count that run.

## Findings
- The unit is a finding with a severity in the run's final Findings Ledger / Deficit Lock as delivered in the letter. Must-Fix, Should-Fix and Could-Fix are the plugin's own labels. Extraction is mechanical where the structured blocks allow it; every hand decision is logged.
- The first-named problem is the first problem in the letter's "What Needs Work" order.

## Matching
- Two findings match only when they name the same underlying problem in the same story element, so that one revision would resolve both. Unsure is no match, and is marked unsure.
- claude-fable-5-2 does two separate matching passes, shuffled differently. It sees only finding text and location: no severity, pass, run number or id, and nothing about the purpose or the number of runs.
- The first pass is primary. Agreement between the two is reported.

## Measures, per book and together
1. For each Must-Fix finding, the average share of the other four runs that list it as Must-Fix, then at any severity.
2. Per-finding count out of five, with severities.
3. Share of matched pairs whose severity differs.
4. Return rate by originating pass, with counts.
5. Whether the first-named problem agrees between runs.
If a book yields fewer than three distinct Must-Fix findings, say so and lead with measure 5.

## Limits
- Pause and ask the owner before total tokens pass 8 million. Counted: uncached input + cache writes + output, over all models and subagents, probes and matching included. Cache reads are logged separately and not counted; the "low millions" estimate behind the limit came from a figure that also left them out.
- The result covers two books and one model.

## Amendments
**2026-12-22, after run short-1 and before any other run.** No change to the run setup, so short-1 counts. Details the protocol left open, fixed now:
- Findings are the structured finding blocks in the final ledger, with the severity the letter's calibration block says was delivered. The first-named problem is the first finding cited under "What Needs Work".
- The matcher sorts all of a book's findings into groups; two findings match when they share a group. If one run has two findings in a group, the run counts once, at the higher severity. "Other four runs" shares are counted that way.
- The severity-difference share is over pairs of matched findings from different runs.
- Noted, not changed: Claude Code compacts a session's context at about 380,000 tokens by default, although the model allows a million. short-1 compacted five times. An ordinary user gets the same behaviour, so the default stays for all runs.
- Runs are paused until the owner sets a new token limit: short-1 used 2.49M counted tokens, and 8M would not cover the test.

**2026-12-22, 7:28 AM ET, before run short-2.** The owner raised the limit to 35 million counted tokens in total, run short-1 included ("All ten runs, limit 35M"). Order: short 2-5, then long. After long-1 the total is projected from its real cost; if that passes 35M, pause and report before starting more.
Housekeeping, same day: each finished run's folder is moved out of the shared parent, so a later run cannot come across it. Nothing a run is given has changed.
- 2026-12-22, 8:59 AM ET, after all five short runs finished and before any long run: every long run gets its own empty temp folder (the short runs shared the user's temp folder; a check of every temp path they touched shows each run wrote its own files before reading them and none read another run's). Long runs are started from a Windows scheduled task so they outlive the controlling session. Model, prompt, plugin, effort and tools are unchanged. The controlling session ended at about 8:34 AM ET during short-4 and short-5; both ran to normal completion and no run was lost.
- 2026-12-22, 9:01 AM ET, before any matching pass: the matcher sees each finding's one-sentence problem statement and its chapter numbers in one common format. The first draft also showed the ledger heading above each finding and the raw citations, but the runs format those differently (two runs use a generic section heading), which would have shown the matcher which notes came from the same run.
- 2026-12-22, 11:15 AM ET: long-5 saved a second, consolidated summary of its findings beside the full ledger. The full ledger is the source, as for every other run. That second file stopped the extractor, so the longer book's first two matching passes ran on an old file with only runs 1 to 3. They were set aside unscored and both passes were run again on all five runs.
- Noted: long-4 used three subagents, not two; the extra one helped with the counter-check. The run is complete and counts.
- 2026-12-22, about 11:25 AM ET: no severity, group or match was changed by hand. The groups holding a Must-Fix finding were read against the finding texts for both books. Counted tokens in total, with probes and the set-aside matching passes: 23.9 million of the 35 million limit.
- 2026-12-22, about 11:30 AM ET, after a fresh reviewer checked the package against the raw runs: the result page now also gives the return rate for all findings, the severity difference for pairs with a Must-Fix, and the number of audits each run chose. One finding (short-5, F-P1-01) was withdrawn in its letter but recorded there as Could-Fix; it stays counted, since the rule takes the recorded severity, and the page says so.
