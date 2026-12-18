# Refuted findings in `/ready` — spec (apodictic)

**Status:** **Built 2026-12-06, Option A; acceptance passed 2026-12-15** (three synthetic cases, Opus 5.5 seat; withdrawal also requires `refutation-evidence` to pass in the run, per `submission-readiness.md`; the coach's leverage ladder now counts a withdrawal by the same rule, so it no longer offers `/ready` on a marker alone) (owner chose "withdrawn, tally unchanged" on 2026-12-06). `submission-readiness.md` §Confidence and ceiling rule + template line, `pass-11.md` Non-Negotiables.
**Estimate:** Option A was one prose PR, about 10 lines across two files. No validator, schema or tally change.
**Provenance:** the `/ready` half of deferred finding 2 of the external Codex framework review of 2026-10-16 (private document; summarized here, not quoted). Left out of [reader-probes-locked-findings.md](reader-probes-locked-findings.md) §Not in this spec as an owner decision. Line references are to `main` at `cd7880d`.

---

## The problem

The Finding Disconfirmation Pass (`run-synthesis.md` Step 6b) can refute a finding: counter-evidence quoted from the manuscript snapshot shows the mechanism does not operate. The letter then withdraws it. The finding leaves the root causes and the revision plan and moves to a **Withdrawn on counter-evidence** list. But "its locked severity still counts in the structured triage tally and in any verdict cap that reads it" (`run-synthesis.md:207`; `docs/finding-disconfirmation.md:277`).

`/ready` has no rule for a withdrawn finding. Its verdict reads Must-Fixes through Pass 11B and the Non-Negotiables (`pass-11.md:226-245`, `:505-519`), and the template's Diagnostic Summary reads the letter (`submission-readiness.md:182-186`). Nothing tells it that a withdrawn Must-Fix is not an open repair obligation. So a manuscript whose only Must-Fix was refuted can still be held below `READY` by a finding the letter told the author not to fix. The letter and the verdict disagree, and the author gets two answers.

## What `main` does today

- Refutation outcome and letter treatment: `run-synthesis.md:189-207`. The withdrawal marker is the ID-scoped `<!-- override: softness-downgrade F-… — refuted: <reason> -->`, written by the synthesis agent; the record is `[Project]_Refutation_Record_[runlabel].md`, one `apodictic.refutation.v1` block per finding, its quotes checked against the snapshot by `refutation-evidence`.
- Severity is never remapped (`run-synthesis.md:199`). `triage_summary` must equal the ledger severity tally (`structured-findings`, `output-structure.md:314`), and `disposition-check` DP2.4 forbids a tally decrement (`docs/finding-dispositions.md:160`).
- `/ready` already reads two set-aside families: active declined Must-Fixes cap the verdict at `CONDITIONALLY VIABLE` unless a per-id rationale is given, and fired deferred Must-Fixes block `READY` (`submission-readiness.md:113`). Both are pinned in a mechanically checked caveat block (`:169-172`, DP1).
- The coach already skips withdrawn findings by reading the same override markers (`revision-coach/SKILL.md:86`).

## The contract choice (owner)

**A. `/ready` treats a refuted finding as withdrawn; the tally is unchanged (recommended).** A Must-Fix that carries both a `refuted` refutation record and the matching withdrawal marker in the delivered letter is not open for the readiness verdict. It does not cap the verdict and is never a Non-Negotiable. The assessment lists it on one pinned line, `**Withdrawn Must-Fixes:** F-… — <reason> — reopens if <condition>`, so the author sees it was weighed and set aside on evidence. `triage_summary`, the Deficit Lock, DP2.4 and every honesty gate stay exactly as they are: the finding is still counted as a Must-Fix the diagnosis produced, and `/ready` simply stops treating it as one the author must repair.

**B. Also remove refuted findings from the tally.** `triage_summary` would count only non-withdrawn findings. That changes the `structured-findings` equality, DP2.4's decrement guard and the `deficit-lock` reading, all of which were built so that no written channel can lower a count. Larger, and it reopens the anti-laundering surface for no user-visible gain over A.

**C. Keep today's behavior and say so.** A refuted Must-Fix still caps `/ready`. One sentence in `submission-readiness.md`. Smallest, but the letter and the verdict keep disagreeing.

The rest of this spec builds A.

## Smallest change (Option A)

1. **`submission-readiness.md` §Confidence and ceiling rule (`:113`), one sentence.** A Must-Fix **withdrawn on counter-evidence** (its `apodictic.refutation.v1` block has `outcome: refuted` and the delivered letter carries its `softness-downgrade … refuted:` marker; both are needed) is not open for the verdict. It sets no ceiling and is never a Non-Negotiable. A refuted finding the synthesis kept at its tier (delivered at LOW/UNCERTAIN with an author-verification ask, `run-synthesis.md:207`) is not withdrawn and is read as today.
2. **Template (`:169-172`), one line.** `**Withdrawn Must-Fixes:** [omit when none] F-P2-03 — [one-clause counter-evidence] — reopens if [what new evidence would reopen it, from the letter's Withdrawn list]`. Informational. No validator parses it.
3. **`pass-11.md` Non-Negotiable Issues (`:505`), one sentence.** Withdrawn findings are never Non-Negotiables.
4. One `changelog.d/` fragment.

## Behavior it protects

- A Must-Fix that the framework's own adversarial pass refuted against the text no longer holds a manuscript below `READY` after the letter told the author to leave it alone.
- Unchanged: author objection or compensating strengths still never refute (Step 6b); severity is never remapped; the tally still counts every finding the diagnosis produced; declined and deferred Must-Fixes keep their existing caps.

## Deletion test

- **Nothing added mechanically.** No validator, schema field, sidecar key or gate. The withdrawn status is read from two artifacts that already exist and are already validated (`refutation-evidence`, `refutation-write-scope`).
- **Why two signals, not one.** The marker alone is the general severity-relief channel; requiring the `refuted` record as well means only a refutation, never a hand-written override, removes the cap.

## Acceptance check

Manual walk-through, recorded in the build PR, on a synthetic run folder:

1. One Must-Fix, refuted with a record and marker, no other Must-Fix, Pass 11 otherwise clean → `READY` is available; the Withdrawn line names it.
2. Same, but the marker exists without a `refuted` record → the finding is open; no `READY`.
3. A refuted finding kept at its tier with an author-verification ask → read as open, as today.
4. `python plugins/apodictic/scripts/validate.py --check-all` stays green (no validator changed).
