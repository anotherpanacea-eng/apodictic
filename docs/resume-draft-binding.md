# Bind a resumed run to its draft — spec (apodictic)

**Status:** **Built 2026-12-06, narrowed fix; acceptance run 2026-12-10 with gaps** (four cases held on the prose; the runlabel-to-folder, message-wording and step-order gaps it found were fixed 2026-12-15: `last_session.run_folder` (set at intake) and a reworded `contract-check` warning; re-check pending) (owner admitted it 2026-12-06 after the investigation below). `commands/start.md` Step 0.5 item 1.
**Estimate:** the narrowed fix was about 6 lines in `commands/start.md`; the 2026-12-15 fixes added one sidecar field, `last_session.run_folder`.
**Provenance:** deferred finding 10 of the external Codex framework review of 2026-10-16 (private document; summarized here, not quoted). Burndown card OCA-9. Line references are to `main` after the 2026-10-26 train (#398).

---

## The deferred finding

When `/start` resumes a bound project, it checks the stored contract hash against the **newest** contract file and calls a mismatch "manuscript/contract changed out-of-band." A contract hash cannot see an edit to the manuscript alone. Picking the newest contract is also ambiguous when the project has several runs. The review asks resume to bind the project, the selected run, its contract and the draft. When the draft has changed, the writer should choose between continuing the old snapshot and analyzing the revised draft, with anchors revalidated. The review found this by reading the docs. It did not reproduce a stale-draft failure.

## What `main` does today

- `plugins/apodictic/commands/start.md:37` — the contract-hash precondition: "locate the contract via the newest `runs/*/[Project]_Contract_*.md`", run `contract-check`, and on mismatch say "(manuscript/contract changed out-of-band)".
- `contract-check` hashes only the contract file (`plugins/apodictic/scripts/validate.py:606-611`). `contract_hash` is set from the contract at intake (`skills/core-editor/references/run-core.md:118`; sidecar field `output-structure.md:321`).
- The sidecar already names its run: `last_session.runlabel` (`output-structure.md:311`). Contracts are named `[Project]_Contract_[runlabel].md` (`output-structure.md:143`).
- Core-de and full-de runs already write a frozen, LF-normalized copy of the draft, `[Project]_Manuscript_Snapshot_[runlabel].md`, at intake (`run-core.md:20`; `output-structure.md:144`). `run-core.md:20` also says a mid-run manuscript revision needs a new runlabel and a fresh snapshot. Partial-de and fragment-de runs skip the snapshot.
- `/start` passes a "resolved run folder" to `lifecycle-node` (`start.md:54`, `:56`), but never says how that folder is chosen.
- For the `revising` and `diagnosed` nodes, the round-trip resume offer (`start.md:58`) already re-anchors a prior run's findings onto a revised draft (`reanchor`, `state-lifecycle.md:169-206`).
- The newest-contract glob came from the project-addressability design (`docs/project-addressability.md:110`, `:121`).

## Investigation (2026-12-06)

The card asked for the current resume flow to be tried on a realistic example before anything is built. A scratch project (`Lark`) with a sidecar at `next_action: run_passes`, a core-de run folder holding its contract and snapshot, and a later partial-de run folder, run through the same checks `/start` Step 0.5 uses (`validate.py contract-check`, `validate.py lifecycle-node`):

| Case | What the current checks do | User-facing result |
|---|---|---|
| Manuscript edited between sessions, contract not | `contract-check`: `OK: Contract unchanged.` `lifecycle-node`: `diagnosing`. Nothing compares the draft with the run's snapshot. | **Missed.** Resume dispatches the remaining passes, and each pass "receives the full manuscript" (`run-core.md:184`), which is now the revised draft. Pass 0/1 artifacts and the snapshot describe the old text, later passes the new one, and synthesis merges them with no notice. |
| A newer run folder whose contract is not the recorded one | The newest-contract glob picks it; `contract-check` prints `WARNING: Contract has been modified since intake.` (reworded 2026-12-15 to say the contract does not match the recorded hash and may belong to another run) | **Caught, with a misleading message.** The writer is told the contract changed when it did not. It fails safe: Step 0.5 drops to a re-ground. |
| Draft unchanged | All checks pass. | Correct resume. |
| Node `revising` or `diagnosed` with a revised draft | No passes remain; the round-trip offer (`start.md:58`) already handles a revised draft by re-anchoring. | Covered today. |

Two later gates notice a mixed-text run only by accident: `refutation-evidence` fails when a counter-evidence quote comes from the new text (quotes are checked against snapshot bytes, `run-synthesis.md:182`), and the annotated-copy gates fail when anchors land on moved lines. Both fire late, inside synthesis, with messages about quotes and anchors rather than about the draft. A run that uses neither gets no signal at all.

**Conclusion.** One real gap: a mid-run resume (`diagnosing`, and `execution` when it resumes passes) silently analyzes a revised draft against an earlier run's artifacts. The run-selection problem is a confusing false alarm that already fails safe, so it does not need new routing; a wording fix is enough. The `revising`/`diagnosed` half of the original spec duplicates the round-trip offer and is dropped.

## Smallest change (narrowed)

All in `commands/start.md` Step 0.5 item 1 (`:37`):

1. **Wording.** On a hash mismatch say "the contract changed since intake (or a newer run's contract was found)", not "manuscript/contract changed out-of-band".
2. **Draft check before resuming passes.** Only when the node is `diagnosing` or `execution` with passes remaining, the run folder named by `last_session.runlabel` holds `[Project]_Manuscript_Snapshot_[runlabel].md`, and the writer supplied the draft this session: compare the draft (LF-normalized, single trailing newline, the `run-core.md:20` rule) with the snapshot, using a shell or Python compare.
   - **Same** → resume as today.
   - **Different** → two options: **Finish <runlabel> on its snapshot** or **Start a new run on the revised draft** (new runlabel and fresh snapshot, the existing `run-core.md:20` rule).
   - **No snapshot, no draft, or no way to compare** → one line saying the draft was not checked, then resume. Never claim a comparison that did not run.
   - **In every case** the remaining passes of a run read its snapshot, in this session or a later one. The comparison only decides whether to start a new run. (Added 2026-12-17 after an outside review: a finish-on-snapshot choice that lived only in one session was lost on the next resume.)
3. One `changelog.d/` fragment.

## Deletion test

- **Nothing added.** The snapshot already is the fingerprint, so no draft hash, validator, `next_action` key or refusal. One sidecar field was added after acceptance (2026-12-15): `last_session.run_folder`, set at intake, so the check and `contract-check` find the run's folder without a glob.
- **Dropped from the 2026-10-29 version:** run selection by `last_session.runlabel` with a pick-list (the false alarm already fails safe), and the `revising`/`diagnosed` prompt (covered by the round-trip offer).

## Acceptance check

Manual walk-through on the `Lark` scratch project, recorded in the build PR: (1) edited draft at `diagnosing` → the two-option prompt; (2) unchanged draft → no prompt; (3) partial-de run without a snapshot → the not-checked line; (4) a newer unrecorded contract → the corrected mismatch wording. No automated test: the change is routing prose (`AGENTS.md` § Test value convention).

## Owner decision

**Drop**, or **admit the narrowed fix**. Recommendation: admit it. The gap is reproducible and silent, and the fix is a few lines of routing prose with no new mechanism. Dropping is reasonable if mid-run resumes after editing the manuscript are rare in practice.
