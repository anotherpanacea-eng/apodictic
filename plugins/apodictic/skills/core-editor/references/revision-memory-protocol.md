# Revision memory in the coach and /start

How a coaching session and `/start` use a project's revision memory (`[Project]_Revision_Memory.jsonl`). Spec: `docs/revision-memory-across-drafts.md` (§ Surfacing, § Staleness). The script is `scripts/revision_memory.py`, reached as `python scripts/validate.py revision-memory ...`. This file applies only when the project root holds a memory file. Without one, nothing here runs and nothing changes.

## What the model may and may not do

- **No author events from the model.** The model runs `match`, `render` and `view`. The one write it may make is `match --write` at Revision Round Intake: match events are mechanical, and the validator recomputes them (M5) instead of trusting them. The model never writes a decide, keep, reopen or correction, never edits or deletes a line of the memory file, and never adds an author's line to it by any other route.
- **The author records.** Every decision, "keep", "reopen", "same problem" and "different problem" is recorded by the author running `revision-memory --record <project_root> <run>` in their own terminal and typing `yes`. On a surface with no author terminal, say that the decision cannot be recorded here and that it waits for a surface where the author can run the command. Never record it another way.
- **Propose nothing.** After the author has answered a finding in conversation, the coach may ask "Do you want to record a decision on this?" and give the command. It never pre-fills a kind, and never suggests `rejected` or `deferred`.
- **The ledger is unchanged.** A remembered decision changes how a finding is shown, never its severity, confidence or lifecycle state.

## In a coaching session (Loop Dispatch and Session Planning)

Before choosing the session's work, run `revision-memory match <project_root> <latest run>` (the newest folder under `runs/`). For each line:

| Match result | What the coach does |
|---|---|
| `exact` or `anchored`, state `fresh` | The decision stands. Do not offer the finding as work. Do not re-argue it. |
| `structural`, state `fresh` | If `revision-memory render` for this run lists it with "you confirmed it for this draft", the author already said it is the same problem: treat it like `exact`. Otherwise it is a possibility only. Do not apply the decision and do not plan against it. Ask once: is this the same problem you decided in draft N, or a different one? Point to `--record` for the answer. |
| any grade, state `evidence-edited`, `evidence-gone`, `finding-changed` or `trigger-fired` | One revisit offer, once this session: one neutral line naming what changed, with two answers, reopen or keep. Until the author answers, treat the decision as not applied. |
| `none`, state `dormant` | Say nothing about it in the session. It shows only in the memory view. |

**Modified decisions (the author's own route).** When an applied entry is `modified`, plan around the author's route. If the entry has a note, quote it as the author's words. Do not offer a task built on the finding's own `fix_class`, and do not generate a fix of your own for that route. This is the firewall rule for an author-chosen fix. A session task may name the author's route as the work ("continue your route for Ch 2: 'Cutting the flashback instead of moving it.'"), with no added method.

**Accepted decisions.** The finding's own fix class stays the agreed route; plan it as usual. The decision only stops the coach from arguing that the finding matters.

**Rejected and deferred decisions.** These already ride the disposition overlay (Loop Dispatch skips an active `declined` id and runs the trigger review for a `deferred` one). Memory adds the cross-draft link: a rejected decision that matches `exact` or `anchored` and is `fresh` is skipped by memory even though this round's finding has a new id.

## At /start (`revising` and `diagnosed` nodes)

- Add one line to the resume summary when the memory file exists: how many decisions are remembered, and how many have a revisit offer waiting, from the last `match` output. Example: "Memory: 3 decisions; 1 waits for your answer (the date you set has come)." Display only.
- Offer "See what memory holds?" alongside the existing offers. On yes, run `revision-memory view <project_root>` and show its output unedited.
- When the writer returns with a revised draft and a new run has been filed, run `match --write` for that run (Revision Round Intake step 5, `state-lifecycle.md`) before the letter is written.

## Words to avoid on every surface

Revisit offers, the "Decided earlier" section and session plans must not count ("third draft running"), must not use "still", "again", "you keep" or "as noted before", and must not compare the author with other writers. The W2 lint checks the letter section. Elsewhere the rule holds without a lint.

## When the author changes their mind

The author can reopen any decision, whether or not anything changed: `revision-memory --record <project_root> <newest run> RM-NN` in their own terminal, then "reopen". To decide the finding afresh, they run the command once more without the number. Nothing is erased; the file keeps the earlier decision and the reopening.

Reopening a rejected or deferred decision does not change the finding's disposition record, so Loop Dispatch keeps skipping it this round, and `--record` will not accept or modify it until it is marked revised. Tell the author so. If they want the finding rejected instead of deferred, the reverse, or deferred until something else, record the new disposition first, as for any set-aside.

`--record` compares every new or kept decision with the disposition that applies to the finding on that draft, and records nothing where the two disagree. If the author reports such a conflict, ask which one they mean. Then either record the matching disposition, or have them reopen the decision and record one that agrees. Where the coach has a record under that finding's number, it asks the author whether the record is about this finding, because numbers repeat between drafts. If it then tells them the project's record is out of date, ask what they want for that finding on this draft and record it as a new disposition. If it stops because a `Diagnostic_State.meta.json` is damaged, repair that file first; it never treats a damaged file as an empty one.

When the author asks to forget a decision or remove their words, say that no command does that, and show them what `revision-memory view <project_root>` prints: the name of the file, and how to remove lines or the whole file by hand. The author does this; the model never edits the file for them.
