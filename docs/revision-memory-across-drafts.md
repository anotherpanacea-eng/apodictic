# Revision memory across drafts: remember what the author decided (spec)

**Status:** **Increment 1 built 2026-12-17 (plugin side); increments 2 and 3 not built.** The owner approved writing this design spec on 2026-11-06 (fleet card RVM-1), using synthetic and public examples only. On 2026-12-17 the owner admitted the card and split it: the plugin side builds now, and the desktop side (the author's click in the decision UI, increment 3) waits until AP-RUN (desktop first run) ships. Increment 1 is the schema, `scripts/revision_memory.py` (`validate.sh revision-memory`), the synthetic Ferry fixture in `--check-all`, and the letter's "Decided earlier" section; § As built (increment 1) records where the build settled details the spec left open.
**Card:** RVM-1, "Revision memory across drafts: remember accepted, rejected, modified and deferred findings." Related: FQ-7 (copyeditor usefulness test, shares the pilot's decision-time measure) and VD-8 (own-voice reviser pairs, retired 2026-12-05; nothing here feeds it).
**Provenance:** the card note; the AP-COACH-FIREWALL audit of 2026-12-06, finding D10 (nothing records that the author decided); line references are to branch `claude/project-thread-2b5sxq` at `e8a35ba4`. **Reconciled 2026-12-13** against `main` at `2cb03a7c`: every repo file and line reference in "What exists today" still resolves, and the changes since are folded below (resume binding built; the reconstruction gate's author record; D10 still open). The design itself is unchanged except § Attestation strength, one pilot measure, and owner question 7.
**Proposed implementation surface:** one schema (`apodictic.revision_decision.v1`), one validator (`scripts/revision_memory.py`, `validate.sh revision-memory`), one project file (`[Project]_Revision_Memory.jsonl`), a "Decided earlier" section in the letter and coach, and one synthetic two-draft fixture.
<!-- built-when: plugins/apodictic/scripts/revision_memory.py -->

---

## Why

A writer revises, runs APODICTIC again, and gets back advice they already answered. They kept the explanatory last line of chapter 4 on purpose; the new letter flags it as if for the first time. They agreed the midpoint sagged and fixed it a different way than the letter suggested; the coach offers the original fix again. They deferred a subplot until after the agent read; nothing says whether the new draft changed anything about it.

A good human editor remembers these choices. They do not argue a settled point again, and they also notice when the page under a settled point has changed, and say so once. This spec gives APODICTIC that memory: a per-project record of what the author decided about each finding, carried onto later drafts, with the evidence the decision was made against, so the system can tell "you decided this, and the text is the same" from "you decided this, and the text has changed."

## What exists today

The pieces are mostly in place. What is missing is the link between them across drafts, and the record of who decided.

- **Finding ids are per run.** `apodictic.finding.v1` ids are `F-<ORIGIN>-<NN>`, unique within one run and renumbered from 01 on every run (`skills/core-editor/references/findings-ledger-format.md:94`; `docs/draft-regression-testing.md` § "The honest constraint"). Round 1's `F-P5-01` and round 2's `F-P5-01` need not be the same finding.
- **Optional exact quotes.** `finding.v1` carries an optional single-line `evidence_quote`, populated only when a finding concerns a specific line (`findings-ledger-format.md:102-110`). The AP-RUN gate (2026-11-06) holds the same rule for the desktop engine: a pass may give an exact quote, never required or fabricated, anchored only when relevant, exact and unique, else a chapter or document fallback.
- **Dispositions cover two of the four decisions.** `apodictic.finding_disposition.v1` records `declined` and `deferred` (with a `trigger`) as an overlay beside the `locked → delivered → revised` lifecycle (`docs/finding-dispositions.md` § Design decision 0). It is closed-key, has no severity field by design (no severity relief), and is keyed by a per-run id.
- **D10: nothing records that the author decided (still open on 2026-12-13; the owner scoped its closure to memory that day).** The disposition `source` is `author` or `triage`; a `triage` record validates with no author confirmation, and the closed schema rejects any confirmation field (firewall audit 2026-12-06, § 2.4 D10 and priority 3). The copyedit voice ledger already separates `origin: author` from `inferred` (`skills/core-editor/references/voice-aware-copyediting.md:70`), and its stets persist across runs (`:77`). That is the one place a per-item author choice already carries to the next draft. On main today the coach-firewall eval table still lists feedback triage's decline offer as "no author field (D10)" (`evals/coach-firewall/SPEC.md:27`), and `finding_disposition.v1`'s keys are unchanged (`artifact`, `disposition`, `id`, `reason`, `schema`, `session`, `source`, `trigger`, `ts`). Feedback triage's W3 check (unchanged since July) warns when a declined item cites a ledger finding with no disposition marker; since 2026-12-10 a visible `decline-offered` question also clears it.
- **Cross-round matching exists, as candidates.** `regression_diff.py` pairs a prior finding with a new one by same origin, same chapter token and at least one shared mechanism token, greedy and deterministic (`docs/draft-regression-testing.md` § Cross-round matching). `reanchor.py` carries prior margin notes onto a new snapshot and classes each anchor `held`, `moved`, `vanished`, `ambiguous` or `not-re-anchorable` (`skills/core-editor/references/state-lifecycle.md` § Round-Trip Re-Anchoring). The roundtrip disposition record requires an operator confirmation token before any decision other than `pending` stands (RT2).
- **Intake already asks the question.** Revision Round Intake step 3 reads the author's dispositions (`execution.finding_marks`) and asks the author only about gaps; the constraints forbid re-flagging a declined issue (`state-lifecycle.md:92`, `:98`). Both run on the model reading prose, because the declined record names a round-1 id the round-2 ledger does not contain.
- **Coaching history** derives opt-in, deletable, writer-visible process observations from disposition records (`docs/coaching-history.md`; H5, H6 and `delete`). It is the precedent for a sensitive, local, recomputable record.
- **Author records elsewhere (since 2026-12-11).** The reconstruction gate now treats a relaxed config as the author's logged decision, never judge data: `reconstruction_draft.py --record-relaxation` shows the author the config, the weaker fields and the reason, requires them to type `yes` in their own terminal, and only then appends to the engine-owned `Gate_Relaxations.jsonl`, bound to the config hash (`docs/approval-gated-reconstruction.md`; commits `2237996b`, `5855c5c9`). The doc says the terminal step guards against unattended recording, and that filesystem permissions must keep the log outside the write scope of untrusted agents. It is the first engine record of an author decision that the judge's output cannot carry and that the command will not write unattended. It is not forgery-proof: the log is plain JSONL, so an agent with write access to the project folder can append to it.
- **Resume and the run index.** `/start` resumes a bound project by runlabel and when resuming unfinished passes, compares a supplied draft with the run's snapshot; at `revising` and `diagnosed`, where this memory runs, the round-trip offer handles a revised draft (`docs/resume-draft-binding.md`: built 2026-12-06 as a narrowed fix in `commands/start.md` Step 0.5; acceptance check not yet recorded). `file_run.py` files a finished run into `<project>/runs/<date>_<model>_<kind>/` and appends a row to the README Run Archive (`scripts/file_run.py:1-20`). The Run Archive is the ordered list of drafts this memory walks.

The gaps, in order of cost to the writer:

1. **No accepted or modified record.** `revised` says the text changed. It does not say the author agreed with the finding, and nothing records "agreed, fixed another way."
2. **No cross-draft key.** A decision names a per-run id, so round 2 cannot look it up mechanically.
3. **No author attestation** on any decision record (D10).
4. **No evidence fingerprint.** Nothing stores what the text looked like when the author decided, so nothing can say the evidence has since changed.

## Terms

- **Decision.** The author's answer to one finding. Exactly four kinds:
  - **accepted:** the author agrees and will act along the finding's own fix class.
  - **modified:** the author agrees something is wrong and chooses a different route or a narrower scope. The author may leave a short note in their own words.
  - **rejected:** the author will not act. On the run where it is made, it is also written as a `declined` disposition through the existing path.
  - **deferred:** the author will decide later, on a trigger. Also written as a `deferred` disposition.
- **Memory entry.** One decision about one finding, with a durable id `RM-NN` that survives renumbering (the `SE-NN` and `CH-NN` precedent).
- **Fingerprint.** What the evidence looked like when the author decided: the run's snapshot hash, the anchor, and the finding's mechanism, severity and confidence.
- **Match.** A finding in a new run that the memory entry is about. Always graded (below), never assumed.
- **Revisit offer.** One neutral line telling the author that a remembered decision's evidence changed, or its trigger fired, with the choice to reopen or keep.

## What is remembered

For each decision the author confirms:

- the decision kind, the author's optional note (their words, at most 280 characters), and the deferral trigger if any;
- **who decided**: always `author`, how they confirmed it (`recorded_via`), and a checksum of the line as they confirmed it. A decision the system proposed and the author has not confirmed is never written;
- the finding as it stood: run, per-run id, origin, chapter token, mechanism, severity, confidence, and `evidence_quote` when the finding had one;
- the fingerprint: SHA-256 of the run's manuscript snapshot, the anchor kind (`quote`, `chapter` or `document`), and for a quote anchor the SHA-256 of the paragraph that contains it (blank-line-delimited block of the LF-normalized snapshot);
- for rejected and deferred, a pointer to that run's `finding_disposition.v1` record, so the two cannot disagree;
- each later run where the entry was matched, with the match grade and staleness state found there.

Not remembered: manuscript text beyond the single quote line already in the ledger, severity overrides of any kind, the model's reasoning, and anything the author did not confirm.

## Matching a finding across drafts

Matching runs at Revision Round Intake, after the new run's ledger exists (the same point `regression-diff` and `reanchor crossref` run). It is deterministic, one-to-one, and graded. Entries are visited in `RM-NN` order; each takes the best eligible new finding; ties break by lowest new `NN`, then lexical id; a new finding, once matched, is consumed.

| Grade | Rule | What it may do |
|---|---|---|
| **exact** | Same origin, and the new finding's `evidence_quote` equals the entry's quote byte for byte (both LF-normalized), and the quote occurs exactly once in the new snapshot. | Apply the decision to presentation (§ Surfacing). |
| **anchored** | Same origin, the entry's quote occurs exactly once in the new snapshot (reanchor `held` or `moved`), the new finding's locus is the chapter that now holds the quote, and at least one shared mechanism token. | Apply the decision to presentation. |
| **structural** | The `regression-diff` predicate: same origin, same chapter token, at least one shared mechanism token. Used when either side lacks a quote, or the quote is `ambiguous`. | Show "possibly the decision from draft N" beside the finding. Never applies the decision. |
| **none** | No eligible finding. | The entry is dormant this round; it is listed in the memory view, not in the letter. |

Rules that keep the grades honest:

- **A duplicated quote demotes.** If the quote now occurs more than once, the anchor is `ambiguous` and the entry can reach `structural` at best, the same refusal `reanchor` makes.
- **Chapter renumbering follows the quote.** A quote anchor that `moved` to another chapter carries the entry with it; the chapter token is read from where the quote now sits.
- **Chapter- and document-level findings top out at structural.** They have no quote, so the decision is shown as a possibility for the author to confirm, and a confirmation rebinds the entry (below).
- **The author can correct any match.** "That's a different problem" unbinds it for this run; "that's the same one" promotes a structural match for this run. Both are recorded as author events.
- **Matching never edits the ledger.** It reads `finding.v1` blocks and the snapshot; the new finding keeps its severity, confidence and id.

## Surfacing prior decisions without re-litigating or pressuring

The coaching firewall (`skills/core-editor/references/firewall.md`) already forbids the system from deciding content for the author. Memory adds a second risk: pressure, where the system keeps raising a settled point until the author gives in. These rules hold on every surface (letter, coach session plan, `/start` resume summary):

1. **The ledger is unchanged.** A matched finding stays in the ledger at its own severity and confidence, as a disposition does today (`finding-dispositions.md` § Design decision 0). Memory changes where and how a finding is shown, never what the diagnosis says. `/ready` keeps its existing caveat for active declined findings.
2. **"Decided earlier" replaces repeated advice.** An exact or anchored match with fresh evidence moves from the repair list into a short "Decided earlier" section: one line per entry, naming the locus, the decision, the draft it was made on, and "evidence unchanged." No mechanism argument, no fix menu, no severity word.
   - Example (synthetic): "Chapter 4, last paragraph: you kept the closing explanation (draft 2). Evidence unchanged."
3. **Accepted and modified stop the original fix from coming back.** For a modified decision the coach plans around the author's route. It quotes the author's note if there is one and generates no fix of its own for that route, as with any author-chosen fix (firewall).
4. **Revisit only on a reason.** A remembered decision is raised as a revisit offer only when its evidence changed (§ Staleness), its deferral trigger fired, or the author asks. Each offer is made once per round, as one neutral line with two answers: reopen or keep. "Keep" rebinds the fingerprint to the new draft, and the offer does not repeat until the evidence changes again.
5. **No pressure language.** The "Decided earlier" section and revisit offers must not count ("third draft running"), must not use "still", "again", "you keep", "as noted before", and must not compare the author with other writers. Counting a pattern across sessions belongs to coaching history, which is opt-in and has its own rules.
6. **The model proposes nothing into memory.** It may ask "Do you want to record a decision on this?" after the author has answered; it may not pre-fill a decision, and it never proposes `rejected` or `deferred` (the roundtrip rule, `state-lifecycle.md` § Round-Trip Re-Anchoring step 4, extended to all four kinds).
7. **The author can always change their mind, and nothing is erased.** `--record <project_root> <run> RM-NN` offers keep or reopen on one decision, whether or not its evidence changed. A reopened entry stops affecting presentation at once. No command deletes a decision; an author who wants their words gone edits or deletes the file themselves (§ Privacy).

## Staleness: when the evidence changes

At each match the validator recomputes the fingerprint against the new snapshot and assigns one state:

| State | Condition | Shown as |
|---|---|---|
| **fresh** | Quote present and unique, containing paragraph hash unchanged, and the matched finding's severity and confidence unchanged. A quote that only `moved` with its paragraph intact is fresh. | "Decided earlier", evidence unchanged. |
| **evidence-edited** | Quote present and unique, its paragraph hash changed. | Revisit offer: "The paragraph around this has changed since you decided." |
| **evidence-gone** | Quote no longer in the snapshot, and the finding still matches structurally. | Revisit offer. The decision is not applied. |
| **finding-changed** | Severity or confidence rose, or the mechanism shares no token with the stored one. | Revisit offer naming what changed. A fall in severity or confidence is noted in the memory view only. |
| **trigger-fired** | A deferred entry's ISO-date trigger is due, or the coach judges a text trigger met (the existing deferral review). | Revisit offer. |
| **dormant** | No match this round. | Memory view only. If the quote vanished too, a dormant accepted or modified entry is the quiet case where the fix landed. |

Chapter- and document-level entries have no paragraph hash. For them only `finding-changed`, `trigger-fired` and `dormant` apply, and "evidence unchanged" is not claimed. The line reads "Decided earlier (chapter-level; not checked against the text)."

## Storage and schema sketch

**Where.** One file at the project root, `[Project]_Revision_Memory.jsonl`, beside the Diagnostic State and the README Run Archive. Run folders stay as `file_run.py` filed them: memory points into them and never writes into them. The tool only adds lines to that file, and it writes no other file: nothing goes into the author's own notes. Only the author, by hand, removes lines from it.

**Events.** Each line is one `apodictic.revision_decision.v1` event; the current memory is the fold of all lines in order.

```json
{
  "schema": "apodictic.revision_decision.v1",
  "memory_id": "RM-03",
  "event": "decide",
  "decision": "modified",
  "decided_by": "author",
  "recorded_via": "terminal",
  "checksum": "…",
  "note": "Cutting the flashback instead of moving it.",
  "finding": {
    "run": "2027-01-10_opus_core-de", "id": "F-P4-02", "origin": "P4", "chapter": "ch-07",
    "mechanism": "midpoint reversal arrives after the reader has inferred it",
    "severity": "Should-Fix", "confidence": "MEDIUM",
    "evidence_quote": "Tomas already knew where the ledger was."
  },
  "fingerprint": {"snapshot_sha256": "…", "anchor": "quote", "paragraph_sha256": "…"},
  "session": 7,
  "ts": "2027-01-10T15:02Z"
}
```

- `event` is one of `decide`, `match` (the run, new id, grade and staleness state found), `rebind` (author kept the decision against new evidence; carries the new fingerprint), `reopen` (author reopened; the entry stops applying until a new `decide`), and `unbind` (author said a match was wrong).
- Closed keys. `decided_by` has one value, `author`. There is no severity, confidence-override or fix-text field, so memory cannot relieve severity or carry generated prose (the anti-laundering property of `finding_disposition.v1`).
- `trigger` is required iff `decision` is `deferred`. `disposition_ref` is required iff the decision is `rejected` or `deferred`, and must resolve to that run's `finding_disposition.v1` record for `finding.id`, with `declined` matching `rejected`.
- `checksum` is on every author event: the SHA-256 of the event without that key, written as JSON with sorted keys, `, ` and `: ` separators, and UTF-8 text left unescaped. A line that is only reformatted still fits.

**Validator `revision-memory`** (advisory by default, ERROR under `--strict`, the house pattern):

- **M1** schema, closed keys, unique `memory_id`, event order (no `match` before `decide`).
- **M2** author attestation: `decided_by` is `author`, `recorded_via` names an author action, and the checksum fits the line. This closes D10 for memory.
- **M3** agreement: rejected and deferred entries agree with their run's disposition record.
- **M4** fingerprint recompute: `snapshot_sha256` matches the cited run's snapshot, and a quote anchor's quote and paragraph hash recompute from it.
- **M5** match recompute: given the memory file and the new run folder, the grades and staleness states recompute byte for byte (the `roundtrip-disposition` RT1 pattern; the stored `match` events are checked, never trusted). The file only grows, so the last `match` for an entry and run is the one that counts.
- **W1** stale or trigger-fired entries not yet offered this round.
- **W2** pressure lint on the rendered "Decided earlier" section and revisit lines (§ Surfacing rule 5). A small phrase list is leaky, as the audit found for B4, so W2 is a backstop under the prose rule.

**Attestation strength.** The first design had M2 look for a marker in a coach log or triage report. That proves only that the marker exists: such a file is model output, so a marker in it is only as good as the rule that the model writes it after the author answers. The reconstruction gate's author record (§ What exists today) is stronger, because the decision is entered by an author action outside any model's output. Two ways to use it here, for owner question 7 (answered 2026-12-13: author action):

- **Marker only (the first design; not used).** Cheapest. Matches the roundtrip `disposition-confirmed` token. M2 would catch a missing or malformed marker, not a forged one.
- **Author action writes the event.** In the CLI, a `revision_memory.py --record` step that lists the round's decisions and asks the author to confirm them with one typed `yes`, as `--record-relaxation` does for a relaxation. The author chooses each kind and types each note at the prompt; neither is a command argument, so the model pre-fills nothing (§ Surfacing 6). In the plugin this stops unattended recording through the command only; the memory file stays in the model's write scope. In the desktop engine, which owns the file, the guarantee is real. A surface with no author terminal does not silently fall back to the marker: it records nothing under this option, says why, and leaves the decision to be confirmed on a surface that can take an author action. Falling back would quietly weaken the attestation the owner chose. In the desktop engine (AP-RUN), the author's own click in the decision UI writes the `decide` event. The first build also kept the marker, as a pointer. It was dropped (owner, 2026-12-25): the same command wrote both a moment apart, so it proved nothing more, and it put lines into the author's own notes. The event carries a checksum instead, which shows that a line changed after the author confirmed it. Like the marker, it does not stop a program that sets out to forge one.

Either way the rule in § Surfacing 6 holds: the model proposes nothing into memory.

**Portability.** AP-RUN's engine is a TypeScript port with no bundled Python (owner, 2026-11-15). Matching, fingerprints and the validator are LF normalization, SHA-256, token normalization and a greedy sort, so it ports directly. The fixture below doubles as the shared contract fixture for both engines.

## Privacy

- **Local only.** The memory file lives in the project folder. Nothing is uploaded, synced or shared, and no memory content goes into telemetry, eval logs or fleet artifacts.
- **Minimal text.** Memory holds at most the one quote line already in the ledger, the mechanism line, and the author's own optional note. Everything else is ids, hashes and enums.
- **Writer-visible.** A plain "memory view" (the coaching-history H5 rule: no coach-only shadow) lists every entry with its decision, grade and state.
- **Deletable by hand.** The file is plain text in the author's own project folder, and they can remove lines or the whole file; downstream views recompute. `view` names the file, gives the steps, and says that letters already filed under `runs/` may quote a note. Coaching history, when the writer has opted in, recomputes too (H6).
- **Not a training corpus.** Memory records are never used as training or evaluation data. This keeps RVM-1 apart from the retired VD-8 data lane.
- **Spec and pilot material are synthetic or public.** No private manuscripts and no paid work, per the card.

## Acceptance checks (synthetic fixtures)

One synthetic project, "The Ferry" (two short chapters, the cast the firewall audit already uses), with three drafts, three run folders filed by `file_run.py`, ledgers, snapshots and a memory file. Each arm checks behavior a writer would notice; none pins source shape (`AGENTS.md` § Test value convention).

1. **Exact match, fresh.** A rejected finding with an unchanged quote and paragraph appears under "Decided earlier", is absent from the repair list, and stays in the ledger at its original severity.
2. **Renumbered id.** Draft 2's ledger numbers the same finding `F-P5-02` where draft 1 had `F-P5-01`; the entry still matches `exact`.
3. **Moved quote.** Draft 3 splits chapter 1; the quoted paragraph moves intact to the new chapter 2. The entry matches `anchored` and stays fresh.
4. **Edited paragraph.** The quote survives but a sentence beside it changes. The state is `evidence-edited` and one revisit offer appears.
5. **Gone quote.** The quote is deleted and the mechanism still matches structurally. The state is `evidence-gone`, the decision is not applied, and one revisit offer appears.
6. **Duplicated quote.** The quote now appears twice. The match falls to `structural` and is shown as a possibility only.
7. **Keep then quiet.** The author answers "keep" to an offer. The fingerprint rebinds, and on an unchanged next draft no offer repeats.
8. **Modified route.** A modified entry with a note; the session plan offers no task built on the original `fix_class` for that finding (manual walk-through recorded in the build PR, since plans have no validator).
9. **Hostile: no author.** An entry with `decided_by` absent, or a line that changed after the author confirmed it, fails M2 under `--strict`.
10. **Hostile: severity smuggle.** An entry carrying `severity_override`, or `fix_text`, fails M1.
11. **Hostile: disagreeing disposition.** An entry says `rejected` while the run's disposition record for that id is `deferred`; M3 fails.
12. **Hostile: forged match.** A stored `match` event says `exact` where the recompute finds `structural`; M5 fails.
13. **No forget command.** `forget RM-02` and `forget --all` are refused, and every file in the project keeps its exact bytes.
14. **Pressure lint.** A rendered line "You still haven't changed chapter 4" trips W2.
15. **Determinism.** Two runs of the matcher over the same inputs give byte-identical output.

## Pilot design

The card proposes 20 projects and 200 episodes. An **episode** is one revision-round session on one project in which at least one prior decision could apply. The pilot compares memory on with memory off on the same episodes.

**Phase A (fits this card's limits: synthetic and public only, no human writers).**

- **Corpus.** 20 projects built from public-domain fiction and argument essays (10 each), each with scripted draft-to-draft revisions (cuts, moves, chapter splits, edits near and away from anchors) and a scripted author persona whose decisions are fixed in advance. 10 rounds per project gives 200 episodes.
- **Arms.** Each episode runs twice, memory off and memory on, order counterbalanced, same model tier, same inputs.
- **Ground truth.** Because the revisions and decisions are scripted, the true match and true staleness for every entry are known.
- **Measures.**
  - **Useful-decision time.** Lines of letter and session plan the author must read before the first item that actually needs a decision (a new finding, or a stale or triggered one). Lower is better. In Phase B this becomes wall-clock time.
  - **Repeated advice.** Findings presented as new advice (repair list or session task) whose ground truth is a remembered decision with unchanged evidence. Counted per episode; exact and anchored reported apart from structural.
  - **Writer control.** Four counts: memory entries without author attestation (target 0); revisit offers with no evidence change, trigger or request behind them (target 0); severity or confidence changes caused by memory (target 0); false matches the author had to unbind (rate, reported).
  - **Match and staleness accuracy.** Precision and recall per grade, and the staleness confusion matrix, against ground truth.
  - **Coverage.** The share of memory entries that can reach `exact` or `anchored` at all. Only findings with an `evidence_quote` can, and today only Pass 5 (the pilot) and Pass 8 (conditionally) populate one; other passes are demand-gated (`findings-ledger-format.md:104`). If coverage is low, most decisions surface only as `structural` possibilities, which never apply the decision. So the go bar's 80 percent applies to quote-anchored entries, and coverage is reported beside it. Passes 5 and 8 are fiction passes, so the argument-essay projects may have almost no quote-bearing findings. The scripts keep each pass's shipped `evidence_quote` behavior and never inject quotes the pass would not produce, since synthetic quotes would inflate the coverage being measured. The scripted corpus records which pass produced each finding so coverage is reported per pass and per corpus type (fiction, argument).
- **Go bar for proposing Phase B.** Exact and anchored match precision at least 0.95; repeated advice down at least 80 percent against memory off; all three writer-control zero targets met; useful-decision time no worse than memory off on any project.

**Phase B (owner decision, outside this card).** Consenting writers on their own projects, local-only, with a three-item check after each episode ("I decided what happened to each prior finding," "Nothing was raised again without a reason," "I could see why something was raised"). It shares FQ-7's decision-time protocol so the two tests can be read side by side. It needs its own consent and data plan before admission.

## Non-goals

- No change to finding severity, confidence, the lifecycle enum, the Deficit Lock, or `/ready`'s verdict and caveats.
- No stable cross-run finding ids in the ledger. Matching stays a graded candidate, as `regression-diff` and `reanchor` are.
- No automatic decisions: nothing inferred from a vanished anchor, a revised state, or silence is written to memory.
- No generated fixes for a modified route.
- No cross-project or cross-writer memory, and no sharing between collaborators.
- No coaching-history patterns from memory unless the writer has opted in there.
- No training data, no telemetry.
- No desktop build before AP-RUN ships. (Owner, 2026-12-17: the plugin side, increments 1 and 2, builds now; the desktop click and the TypeScript port, increment 3, wait for AP-RUN.)

## Increments (admitted 2026-12-17)

1. Schema, `revision_memory.py` (M1-M5, W1, plus `--record`, since question 7 chose author action), the Ferry fixture in `--check-all`, and the "Decided earlier" letter section. **Built 2026-12-17**, with W2 pulled forward (§ As built).
2. Coach and `/start` integration: revisit offers, unbind and "same one" promotion, the memory view, and arm 8. Plugin side; admitted 2026-12-17. Script side built (§ As built, increment 2); coach and `/start` wording waits on #493 and #497.
3. The TypeScript port in the desktop engine, against the same fixture, with the author's click writing the event. Waits for AP-RUN.

## As built (increment 1)

Built 2026-12-17 on the plugin side. Where the spec left a detail open, the build settled it this way:

- **Commands.** `revision_memory.py <project_root> [--strict]` validates; `match <project_root> <run> [--write]` grades every active entry against a filed run and prints (or appends) `match` events; `render <project_root> <run>` prints the letter's "Decided earlier" section; `--record <project_root> <run> [RM-NN]` is the author's terminal step; `view <project_root>` shows the writer everything. All are reachable as `validate.sh revision-memory ...`.
- **`--record` is the only writer of author events.** It refuses unless stdin is a terminal, asks the author for each kind and note, shows the list, and writes nothing until the author types `yes`. It also takes "keep" or "reopen" for a pending revisit offer, writing `rebind` or `reopen`. A rejected or deferred decision needs the author's `finding_disposition.v1` record for that run (the run folder's filed sidecar, else the project sidecar); `--record` does not write dispositions, so the coach's existing path stays the one disposition writer. Each event carries `recorded_via: terminal` and a `checksum`, which M2 checks. Pressing Enter at an offer means "not now": the decision stands, and its finding is not offered for a second one in that session. Before anything goes on the list to confirm, the checks M1 to M4 run on it; an event they would reject is refused with the reason.
- **Schema details.** `disposition_ref` is `{file, id}`: a sidecar path under the project root and the F-id in that draft's dispositions in `execution.finding_marks` (the older `finding_dispositions` map for decisions recorded before marks named their draft). `match` events take the run date as `ts`, so the matcher's output is byte-identical across runs (arm 15). A `rebind` carries the new finding, and keeps the entry's quote when the new finding has none and the quote is still unique, so an author's "keep" does not lose the anchor.
- **Grades and states.** A due ISO-date trigger (a real `YYYY-MM` or `YYYY-MM-DD` date) makes a deferred entry `trigger-fired` whether or not it matched this round, until the author answers "keep" on a run dated on or after the trigger; after that it stays quiet (§ Surfacing rule 4). "Keep" on an entry that matched nothing rebinds the decision as it was. A duplicated quote matches `structural` at best and makes no staleness claim (it is shown as a possibility). Severity, confidence and mechanism are compared before the quote, so `finding-changed` wins over `evidence-edited`.
- **Effective memory.** An author event that fails M2 (no checksum, or one that does not fit) is left out of the memory that `match`, `render`, `view` and `--record` use, so an unattested decision never changes what the writer is shown. Each command names the lines it leaves out. An `anchored` match needs a real chapter; a draft with no chapter headings reaches `exact` or `structural` only. Drafts are numbered over run folders that hold a manuscript snapshot.
- **Checks.** M1 is always an ERROR; M2 to M5, W1 and W2 warn by default and fail under `--strict` (the canonical run is strict). W2, the pressure lint, was pulled forward from increment 2 because the letter section ships now; it reads only the "Decided earlier" section of filed letters, with quoted manuscript text and comments removed. W1 is checked for each entry and run, from the recomputed match. A `<!-- revisit-offered: RM-NN -->` comment in any file of that run counts as the offer, and so does a confirmed author event for the entry on that run or a later one. A reopened entry needs no offer.
- **Recording.** A quote that is not unique in the draft being recorded is dropped from the stored finding, so the entry anchors at chapter or document level (reanchor's refusal). M4 also checks that the stored finding's id, origin, chapter, mechanism, severity and confidence are the ones in that run's ledger, so a hand-raised severity cannot silence later `finding-changed` offers.
- **Changing one's mind.** `--record <project_root> <run> RM-NN` shows one active decision and takes keep or reopen. It adds one line. The finding can then be decided afresh, even in the round it was first decided in, as long as the new decision agrees with the coach's record. M3 is checked only for the decision each number stands for now.
- **Agreeing with the coach's record.** The coach skips a finding while its disposition record sets it aside, and that record has no delete (`docs/finding-dispositions.md` § Supersedence). So `--record` compares every new or kept decision with the record that applies to the finding on that draft. The candidates are the copy filed with the draft and, for the newest draft, the project's own sidecar; a record that was filed with an earlier draft is left out. Finding numbers repeat between drafts, and a record doesn't say which draft it was about, so the tool never works out which one applies. Whenever there is a record that isn't marked revised, even only one, it shows each candidate with its trigger, its date and where it is, and asks the author which is about this finding, or none; Enter skips the decision. If the project's record differs from the answer, the author is told to have the coach update it. A record for a finding since marked revised does not apply. If the draft's copy or the project's sidecar is there but can't be read or has the wrong shape, `--record` stops before any question and names the file; a missing file, or one with no dispositions, sets nothing aside. A missing or damaged copy from an earlier draft only means that its records are shown too. Accepted and modified conflict with any record that applies, rejected with a deferral, and deferred with a decline or a different trigger. A new rejection or deferral needs its record; a kept one does not. On a conflict nothing is recorded, and the author sees both sides and what to do.
- **Adding to the file.** The memory file is read once, as bytes. Before writing, the command checks that the file is still what it read, that the project holds one memory file, and that the file is neither a link nor hard-linked to another file. A file swapped for a link in the instant between that check and the write is not caught: a program that can do that can already edit the author's notes. It then appends all the new lines in one write and flushes them to disk, so earlier lines and the file's own permissions stay as they were. Two sessions that write at the same moment can still pick the same number. The first line keeps it. The second is kept in the file but not used; `--record`, `view` and M1 name it, and the author records that decision again.
- **Unreadable lines.** Each line is read on its own, so one bad line does not spoil the rest. A last line that is not complete JSON is an unfinished write. Reading commands leave out a line they cannot read and name it. `--record` and `match --write` stop until the author fixes or removes it. A complete last line with no newline counts, and the next write starts on a new line.
- **Failed writes.** When a write fails or is interrupted, the command reads the file again and says, by number, which decisions are in it and which are not. A complete line is a decision the author confirmed, so it counts. If the terminal goes away after the write, the decisions are saved and the command reports success.
- **Linked run folders.** A run folder that is a link is followed when reading, as the author set it up. Nothing under `runs/` is written.
- **Acceptance arms.** `revision_memory.py --self-test` builds the Ferry project and runs arms 1-7 and 9-15; arm 9 also checks that `--record` with piped input writes nothing. Arm 8 (modified route in the session plan) needs the coach and moves to increment 2. The canonical Ferry fixture lives at `skills/core-editor/references/example-revision-memory/` and passes `--strict` in `--check-all`.

## As built (increment 2, script side)

Owner go-ahead 2026-12-17. Built so far:

- **Author corrections in `--record`.** For an anchored or structural match the author answers "same problem" or "different problem". "Different" writes `unbind` for this run, and the finding is then offered for a fresh decision. "Same" on a structural possibility writes `rebind` (the one-click confirmation of owner question 6). An exact quote match is not asked, and nothing is asked again about an entry the author already answered for this draft. A wrong match that also carries a revisit offer takes "different problem" too. Every offer shows the finding it is about. When the match is structural, the answer that keeps the decision is "same problem", because keeping it confirms the pairing.
- **Memory view.** `revision_memory.py view <project_root>` prints every entry in plain words: where it is, the decision and note, the draft it was made on, and how the last check went. The match columns are worked out for the newest draft each time, not read from stored `match` events. A structural match reads "not checked against the text". A note shows as the author wrote it.

- **Coach and `/start` protocol.** `skills/core-editor/references/revision-memory-protocol.md` holds the whole session behavior: the per-result table (stands, possibility, revisit offer, silent), the modified-route rule behind arm 8, the `/start` summary line and memory-view offer, and the read-only rule for the model.

Both pointers are in: `commands/start.md` (the `revising`/`diagnosed` round-trip note) and `skills/revision-coach/SKILL.md` (Loop Dispatch inputs). Still to do: the arm 8 walk-through.

## Owner questions

Answered by the owner on 2026-12-13:

1. **D10 scope:** memory only. D10 closes inside memory (this spec). An optional `decided_by` / `author_reply_ref` on `finding_disposition.v1` and `copyedit_picks.v1` (the audit's priority 3) is a closed-schema change across three writers and goes to a separate card.
2. **On by default:** yes. Memory records only decisions the author confirmed, and the file stays visible and deletable.
3. **Copyedit stets:** stay in the voice ledger (different object, different validator) and are not folded into memory.
4. **Note length and form:** a free-text author note of up to 280 characters is allowed on a modified decision.
5. **Phase A corpus:** a public-domain corpus with scripted personas is acceptable.
6. **Chapter-level decisions:** always a one-click confirmation; never applied automatically.
7. **Attestation strength:** author action. A `decide` event is written only by an author action (terminal `yes` in the CLI, the author's click in the desktop engine). The artifact marker alone is not enough. (It first stayed as a pointer; on 2026-12-25 the owner agreed to drop it.)

No owner questions remain open.
