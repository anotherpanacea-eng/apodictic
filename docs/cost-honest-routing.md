# Cost-honest routing: stop steering writers into the expensive readiness mode (spec)

**Status:** proposed, not built. Fleet card AP-COST (goal AP-G9), admitted 2026-12-17. Source: deep question p52 (2026-12-17). All three models said to stop recommending the expensive mode for submission runs; GPT Astra 6.3 High traced the specific places below.
<!-- built-when: plugins/apodictic/skills/core-editor/references/run-core.md contains "Q5 retired" -->

**Owner rulings:**
- 2026-11-10: hybrid runs are author opt-in only (PR #447). This spec extends the same rule to swarm for submission runs.
- 2026-12-17: admitted "Cost honesty: stop steering writers into the expensive readiness mode and fix conflicting /ready cost copy".

**Done bar (from the card):** the router never escalates a cheap request into swarm or an expensive `/ready` without an explicit opt-in; one consistent cost description for `/ready` across docs; `validate.sh --check-all` green.

**Build fields:** `tier: MEDIUM`, builder Claude (Opus class), cross-vendor review by Astra or Sol at high. Prose in five reference files plus one validator change with its self-tests.

## Why

Two of the three writers who gave feedback hit cost or access limits (one could not pay for an API key; one ran out of usage in two days on a book). The record says swarm's case is weak: the 2026-06 N=1 re-test measured about 8.5x the cost and "did not reproduce a recall advantage" (`run-core.md` §Swarm Mode). Yet the product recommends it at exactly the moment the July novelist said they were waiting for (`/ready`).

## What exists today

1. **Q5 escalates every submission run to swarm.** `run-core.md` §Quality-Risk Mode Selection: "Q5, Submission readiness ... Default escalation: any baseline → swarm." `intake-router-runtime.md` (~L146 and ~L164) tells the router to "Recommend B" (swarm) when goal = `submit`, on both large- and standard-context hosts. `commands/ready.md:27` repeats it for standard-context hosts.
2. **Declining needs an override, and a validator enforces it.** `config_checks.py quality-risk-triggers` fires Q5 on `GOAL: submit` and errors unless the contract carries `<!-- override: quality-risk-Q5 ... -->`; `cost-floor` CF4 errors on a budget cap below swarm without that marker. A writer who picks the standard read is recorded as overriding a quality rule.
3. **"Targeted or excerpt-based read" maps to hybrid.** `intake-router-runtime.md` standard-context table: "User asks for a targeted or excerpt-based read → That is hybrid (`execution:hybrid`)". A writer saying "just look at the middle chapters" may be trying to spend less; hybrid is the mode that cost about 9x its estimate on 2026-11-09.
4. **`/ready`'s pass set has two descriptions.** `submission-readiness.md` Phase 2 runs the five baseline passes (0, 1, 2, 5, 8), then synthesis, then Pass 11. `pass-dependencies.md` §2 maps "Submission readiness" to "all + 11".
5. **Age alone forces a full re-read.** `state-lifecycle.md` §When to Reset to Full Analysis: "Previous diagnostic is >6 months old." A writer returning to an unchanged draft after a semester pays for a new read.

## The change

1. **Retire Q5** the way Q1 and Q2 were retired (number kept so existing override markers stay valid). Goal = `submit` no longer escalates. The router's submit row becomes: "Default to A (standard read). Offer B in one line as final-round insurance at roughly 5x to 8x the cost; run it only if the writer picks it." Same in `ready.md:27` and the large-context table.
2. **Validator.** `config_checks.py` `_fired_triggers` stops firing Q5; an existing `quality-risk-Q5` marker is accepted and ignored. Update the Q5 self-tests to assert "no fire on goal=submit". CF4 then needs no Q5 marker. Q3 and Q4 are unchanged.
3. **Separate scope from execution.** The "targeted or excerpt-based read" row routes to targeted diagnosis (the concern-to-pass table in `pass-dependencies.md` §2) on the named material. Hybrid runs only when the writer asks for independent reads by name, as #447 intended.
4. **One `/ready` pass set.** `pass-dependencies.md` §2 "Submission readiness" row changes to "baseline (0, 1, 2, 5, 8) + 11", matching `submission-readiness.md` and `ready.md`, which are what `/ready` actually runs. One cost line in `ready.md` and the plugin README: "A `/ready` run costs about one standard full read plus a short Pass 11; the independent-lens option multiplies that by roughly 5 to 8."
5. **Age prompts a check, not a reset.** Replace the >6-months line with: "Previous diagnostic is >6 months old: run the draft check (`/start` resume) and ask whether the author's goals changed. Reset only if the draft or contract changed; otherwise carry the old findings forward, dated."

## Out of scope

- Budget or single-pass toggles that skip disconfirmation and spot-check subagents (Neon High). Worth its own card if wanted.
- A cheaper first read (Fable High's "Opening Read" of the first 10,000 words). Not admitted.
- `preflight.sh` to Python (Neon High).

## Acceptance

- A contract with `GOAL: submit` and no override passes `quality-risk-triggers` and `cost-floor`.
- Grep: no file under `plugins/` tells the router to recommend swarm or hybrid for `goal = submit` or for a targeted request.
- `pass-dependencies.md`, `submission-readiness.md` and `ready.md` name the same pass set.
- `validate.sh --check-all` green.

## Owner questions

1. **Swarm wording at `/ready`.** Offer it in one line (recommended), or stop mentioning it at `/ready` and leave it to writers who ask?
2. **The six-month reset (change 5).** It goes slightly past the card. Include it, or split it to its own card?
