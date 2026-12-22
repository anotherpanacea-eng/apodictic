# Cost-honest routing: stop steering writers into the expensive readiness mode (spec)

**Status:** built 2026-12-17 (this PR). Fleet card AP-COST (goal AP-G9), admitted 2026-12-17. Source: deep question p52 (2026-12-17). All three models said to stop recommending the expensive mode for submission runs; GPT Astra 6.3 High traced the specific places below.
<!-- built-when: plugins/apodictic/skills/core-editor/references/submission-readiness.md no longer says "recommends swarm" (location hint; acceptance below decides) -->

**Owner rulings:**
- 2026-11-10: hybrid runs are author opt-in only (PR #447). This spec extends the same rule to swarm for submission runs.
- 2026-12-17: admitted "Cost honesty: stop steering writers into the expensive readiness mode and fix conflicting /ready cost copy".
- 2026-12-17: the six-month reset moves to its own card (AP-AGE), and `/ready` stops mentioning swarm (reasons below).

**Done bar (from the card):** the router never escalates a cheap request into swarm or an expensive `/ready` without an explicit opt-in; one consistent cost description for `/ready` across docs; `validate.sh --check-all` green.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra or Sol at high. Prose in four reference files plus one validator change with its self-tests.

## Why

Two of the three writers who gave feedback hit cost or access limits (one could not pay for an API key; one ran out of usage in two days on a book). The record says swarm's case is weak: the 2026-06 N=1 re-test measured about 8.5x the captured token cost and "did not reproduce a recall advantage" (`run-core.md` §Swarm Mode). Yet the product recommends it at exactly the moment the July novelist said they were waiting for (`/ready`).

## What exists today

1. **Q5 escalates every submission run to swarm.** `run-core.md` §Quality-Risk Mode Selection: "Q5, Submission readiness ... Default escalation: any baseline → swarm." `intake-router-runtime.md` (~L146 and ~L164) tells the router to "Recommend B" (swarm) when goal = `submit`, on both large- and standard-context hosts. `commands/ready.md:27` repeats it for standard-context hosts.
2. **Declining needs an override, and a validator enforces it.** `config_checks.py quality-risk-triggers` fires Q5 on `GOAL: submit` and errors unless the contract carries `<!-- override: quality-risk-Q5 ... -->`; `cost-floor` CF4 errors on a budget cap below swarm without that marker. A writer who picks the standard read is recorded as overriding a quality rule.
3. **"Targeted or excerpt-based read" maps to hybrid.** `intake-router-runtime.md` standard-context table: "User asks for a targeted or excerpt-based read → That is hybrid (`execution:hybrid`)". A writer saying "just look at the middle chapters" may be trying to spend less; hybrid is the mode that cost about 9x its estimate on 2026-11-09.
4. **`/ready`'s pass set has several descriptions.** `submission-readiness.md` Phase 2 runs the five baseline passes (0, 1, 2, 5, 8), then synthesis, then Pass 11 (four default subpasses, conditional 11E) and a compression test. `pass-dependencies.md` §2 and `submission-triage.md:195` say "all + 11"; `route-explorer.html:542` and `overview-dashboard.html:681` say all passes plus 11.
5. **The workflow and README recommend swarm too.** `submission-readiness.md:59` ("the standard-context version recommends swarm"), which `ready.md:23` makes required reading; the router's §2b option text (`intake-router-runtime.md:124-139,152-157`, "final-round insurance"); `run-core.md:200` (offer hybrid when the author asks about targeted reading); plugin `README.md:176-184` (recommends swarm before submission, calls hybrid automatic).
6. **Other paths to swarm that are not about the goal.** `preflight.sh:116-122` sets the standard-context floor to swarm at 100,000+ words, where the sequential read no longer fits; Q3 (many POVs) and Q4 (prior underdiagnosis) recommend swarm (`config_checks.py:87-112`); `run-core.md:225-228` takes the larger of floor and recommendation; the mid-run check (`run-core.md:301-309`) can recommend sequential to swarm.
7. **"Is this ready?" goes straight to `/ready`.** `intake-router-runtime.md:235-240` maps "help me decide if this is done" to `submit`; `submission-readiness.md:21-24` accepts a generic "is this ready?"

## The change

1. **Retire Q5** the way Q1 and Q2 were retired (number kept so existing override markers stay valid). Goal = `submit` no longer escalates. The router's submit row becomes: "Run A (standard read). Do not offer B at `/ready`; run it only if the writer asks for swarm by name." Same in `ready.md:27`, the large-context table, the §2b option text, `submission-readiness.md:59` and the plugin README. Swarm stays documented in `run-core.md` and the README's mode list.

   **Precedence for the other paths (item 6).** The goal never adds swarm. Two things still can, and both need the writer's pick, said plainly with the cost: (a) the fit floor, when the manuscript is too long for the sequential read on this host (swarm then gives each evaluative pass its own context with the full manuscript, `run-core.md:208`); (b) Q3 (many POVs) or Q4 (prior underdiagnosis), as a reason about this manuscript, not about submitting. Neither is pre-filled as the default at `/ready`. If the writer declines, the existing records still apply: the Q3/Q4 acknowledgment and CF4 pairing (`config_checks.py:136-153,372-380`), and a recorded cap with disclosure below the fit floor (`intake-router-runtime.md:183-189`). Only a plain submission goal, with neither condition, needs no override. The mid-run check may suggest a change but never switches mode without asking.
2. **Validator.** `config_checks.py` `_fired_triggers` stops firing Q5; an existing `quality-risk-Q5` marker is accepted and ignored. Existing tests that assert Q5 fires must move, or `--check-all` fails: `validate_canonical.py:966-974` (CF4 goal=submit arm), `config_checks.py:814-833` (Q5 firing, override, code-span decoy, suffix collision), `:1037-1045,1079-1081` (CF4 demotion, paired override) and `:1161-1169` (the `(5, "swarm")` mapping). Move the demotion and override-boundary cases to Q3 or Q4, and replace the Q5-positive cases with one case: a capped contract with `GOAL: submit` raises no Q5. Update the worked examples `example-cost-floor-contract.md:19-20`, `example-quality-risk-contract.md:7,20-21` and `cost-floor-override.md:26`. No new tests beyond that.
3. **Separate scope from execution.** The "targeted or excerpt-based read" row, and `run-core.md:200`, route to targeted diagnosis (the concern-to-pass table in `pass-dependencies.md` §2) on the named material. Hybrid runs only when the writer asks for hybrid by name, as #447 intended. A generic "is this ready?" gets one scope question first: a quick impression of named chapters, or the full `/ready` read.
4. **One `/ready` pass set.** `pass-dependencies.md` §2, `submission-triage.md:195`, `route-explorer.html:542` and `overview-dashboard.html:681` change to "baseline (0, 1, 2, 5, 8), synthesis, Pass 11 and the compression test", matching `submission-readiness.md` and `ready.md`. The cost line in `ready.md` and the README's Submission Readiness section (outside the generated Commands block, which AP-CMD rewrites) describes that work without a cost multiple. The README's mode list keeps swarm's own cost line (roughly 5x to 8x).

## Why not mention swarm at `/ready`

- **No demonstrated recall advantage.** The only re-test (2026-06, N=1) cost about 8.5x in captured tokens and did not reproduce a recall advantage (`run-core.md` §Swarm Mode). It did show somewhat better severity calibration and fewer contested-valence flips (`docs/swarm-vs-single-eval-pilot/comparison-report.md`), which is why swarm stays available by name.
- **The moment invites it.** A writer about to submit is anxious; "final-round insurance" read as a one-line offer then works as an upsell, and it implies the standard read is incomplete.
- **Cost is the reported pain.** Two of the three writers who gave feedback hit cost or usage limits.
- **Precedent.** Hybrid became author opt-in only on 2026-11-10 (#447) after a run cost about 9x its estimate. Swarm at `/ready` gets the same treatment: available by name, never suggested because of the goal. It is still offered, with its cost, when the book does not fit one read on the host or Q3 or Q4 fires (change 1, precedence).

## Out of scope

- The six-month full re-read in `state-lifecycle.md` §When to Reset to Full Analysis. Split to its own card, AP-AGE, on 2026-12-17; built 2026-12-22.
- Budget or single-pass toggles that skip disconfirmation and spot-check subagents (Neon High). Worth its own card if wanted.
- A cheaper first read (Fable High's "Opening Read" of the first 10,000 words). Not admitted.
- `preflight.sh` to Python (Neon High).

## Acceptance

- A capped contract with `GOAL: submit` and no override passes `quality-risk-triggers` and `cost-floor`.
- Grep: no file under `plugins/` tells the router to recommend swarm or hybrid for `goal = submit` or for a targeted request.
- Walk-throughs of the router text (by hand, no new tests): a 120,000-word submission on a standard-context host gets the fit-floor choice with cost and runs swarm only on a yes (a no records the cap and disclosure); a six-POV 80,000-word submission gets Q3 as a reason with cost, not a default; "is this ready?" gets the scope question; "look at chapters 10 to 14" gets targeted diagnosis; "I query agents Friday" gets the standard `/ready` read with no swarm offer; "run the full /ready" runs it without the scope question.
- The surfaces in item 4 name the same `/ready` work.
- `validate.sh --check-all` green.

## Owner questions

None open. On 2026-12-17 the owner split the six-month reset out and asked for the case against mentioning swarm at `/ready`; see § Why not mention swarm at `/ready`.
