# Cost-honest routing: stop steering writers into the expensive readiness mode (spec)

**Status:** proposed, not built. Fleet card AP-COST (goal AP-G9), admitted 2026-12-17. Source: deep question p52 (2026-12-17). All three models said to stop recommending the expensive mode for submission runs; GPT Astra 6.3 High traced the specific places below.
<!-- built-when: plugins/apodictic/skills/core-editor/references/run-core.md contains "Q5 retired" -->

**Owner rulings:**
- 2026-11-10: hybrid runs are author opt-in only (PR #447). This spec extends the same rule to swarm for submission runs.
- 2026-12-17: admitted "Cost honesty: stop steering writers into the expensive readiness mode and fix conflicting /ready cost copy".
- 2026-12-17: the six-month reset moves to its own card (AP-AGE), and `/ready` stops mentioning swarm (reasons below).

**Done bar (from the card):** the router never escalates a cheap request into swarm or an expensive `/ready` without an explicit opt-in; one consistent cost description for `/ready` across docs; `validate.sh --check-all` green.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra or Sol at high. Prose in four reference files plus one validator change with its self-tests.

## Why

Two of the three writers who gave feedback hit cost or access limits (one could not pay for an API key; one ran out of usage in two days on a book). The record says swarm's case is weak: the 2026-06 N=1 re-test measured about 8.5x the cost and "did not reproduce a recall advantage" (`run-core.md` §Swarm Mode). Yet the product recommends it at exactly the moment the July novelist said they were waiting for (`/ready`).

## What exists today

1. **Q5 escalates every submission run to swarm.** `run-core.md` §Quality-Risk Mode Selection: "Q5, Submission readiness ... Default escalation: any baseline → swarm." `intake-router-runtime.md` (~L146 and ~L164) tells the router to "Recommend B" (swarm) when goal = `submit`, on both large- and standard-context hosts. `commands/ready.md:27` repeats it for standard-context hosts.
2. **Declining needs an override, and a validator enforces it.** `config_checks.py quality-risk-triggers` fires Q5 on `GOAL: submit` and errors unless the contract carries `<!-- override: quality-risk-Q5 ... -->`; `cost-floor` CF4 errors on a budget cap below swarm without that marker. A writer who picks the standard read is recorded as overriding a quality rule.
3. **"Targeted or excerpt-based read" maps to hybrid.** `intake-router-runtime.md` standard-context table: "User asks for a targeted or excerpt-based read → That is hybrid (`execution:hybrid`)". A writer saying "just look at the middle chapters" may be trying to spend less; hybrid is the mode that cost about 9x its estimate on 2026-11-09.
4. **`/ready`'s pass set has two descriptions.** `submission-readiness.md` Phase 2 runs the five baseline passes (0, 1, 2, 5, 8), then synthesis, then Pass 11. `pass-dependencies.md` §2 maps "Submission readiness" to "all + 11".

## The change

1. **Retire Q5** the way Q1 and Q2 were retired (number kept so existing override markers stay valid). Goal = `submit` no longer escalates. The router's submit row becomes: "Run A (standard read). Do not offer B at `/ready`; run it only if the writer asks for independent reads by name." Same in `ready.md:27` and the large-context table. Swarm stays documented in `run-core.md` and the README's mode list.
2. **Validator.** `config_checks.py` `_fired_triggers` stops firing Q5; an existing `quality-risk-Q5` marker is accepted and ignored. Update the Q5 self-tests to assert "no fire on goal=submit". CF4 then needs no Q5 marker. Q3 and Q4 are unchanged.
3. **Separate scope from execution.** The "targeted or excerpt-based read" row routes to targeted diagnosis (the concern-to-pass table in `pass-dependencies.md` §2) on the named material. Hybrid runs only when the writer asks for independent reads by name, as #447 intended.
4. **One `/ready` pass set.** `pass-dependencies.md` §2 "Submission readiness" row changes to "baseline (0, 1, 2, 5, 8) + 11", matching `submission-readiness.md` and `ready.md`, which are what `/ready` actually runs. One cost line in `ready.md` and the plugin README: "A `/ready` run costs about one standard full read plus a short Pass 11." The README's mode list keeps swarm's own cost line (roughly 5x to 8x).

## Why not mention swarm at `/ready`

- **No measured benefit.** The only re-test (2026-06, N=1) cost about 8.5x and did not reproduce a recall advantage (`run-core.md` §Swarm Mode).
- **The moment invites it.** A writer about to submit is anxious; "final-round insurance" read as a one-line offer then works as an upsell, and it implies the standard read is incomplete.
- **Cost is the reported pain.** Two of the three writers who gave feedback hit cost or usage limits.
- **Precedent.** Hybrid became author opt-in only on 2026-11-10 (#447) after a run cost about 9x its estimate. Swarm at `/ready` gets the same treatment: available by name, never suggested.

## Out of scope

- The six-month full re-read in `state-lifecycle.md` §When to Reset to Full Analysis. Split to its own card, AP-AGE, on 2026-12-17.
- Budget or single-pass toggles that skip disconfirmation and spot-check subagents (Neon High). Worth its own card if wanted.
- A cheaper first read (Fable High's "Opening Read" of the first 10,000 words). Not admitted.
- `preflight.sh` to Python (Neon High).

## Acceptance

- A contract with `GOAL: submit` and no override passes `quality-risk-triggers` and `cost-floor`.
- Grep: no file under `plugins/` tells the router to recommend swarm or hybrid for `goal = submit` or for a targeted request.
- `pass-dependencies.md`, `submission-readiness.md` and `ready.md` name the same pass set.
- `validate.sh --check-all` green.

## Owner questions

None open. On 2026-12-17 the owner split the six-month reset out and asked for the case against mentioning swarm at `/ready`; see § Why not mention swarm at `/ready`.
