---
description: Run the Submission Readiness Workflow — full diagnostic + verdict + query/synopsis assessment
---

# /ready — Submission Readiness Workflow

A single entry point for "is this ready to submit?" Runs Core DE → Synthesis → Pass 11 as a unified workflow and produces a structured readiness assessment.

## Required skills

Load `../skills/core-editor/SKILL.md` first (thin orchestrator). Do NOT preload companion skills.

## Required references

- `../skills/core-editor/references/submission-readiness.md` — full workflow specification
- `../skills/core-editor/references/run-core.md` — execution mode and pass dispatch
- `../skills/core-editor/references/pass-dependencies.md` — pass resolution
- `../skills/core-editor/references/pass-11.md` — Pass 11 sub-pass specifications

## Procedure

1. Load `../skills/core-editor/SKILL.md`.
2. Read `../skills/core-editor/references/submission-readiness.md` in full.
3. Run the Submission Readiness Workflow as specified:
   - **Reconstruction check (Phase 0):** `python ../scripts/validate.py argument-reconstruction <project-root> --stage ready`; stop on any result other than PASS or NOT-APPLICABLE. On PASS, check the supplied manuscript matches `Reconstruction_Draft.md` (Phase 0 in the reference).
   - **Intake:** Abbreviated intake (artifact is `full_draft`, goal is `submit`). Confirm publication path (traditional, hybrid, self-pub). Ask about query/synopsis materials if available.
   - **Execution mode selection:** Run pre-flight. Select execution mode per `../skills/core-editor/references/run-core.md` §Execution Mode. Default: single-agent on large-context hosts, sequential on standard-context hosts. Do not offer swarm because of the goal; where the standard single-agent read fits, do not offer it at all; elsewhere offer it with its cost only when swarm is the token-fit floor (standard-context host, 100,000 words or more) or when Q3/Q4 fires, and run it only on the writer's pick or explicit request. Run hybrid only if the writer explicitly asks for it.
   - **Core DE passes:** Run the baseline pass set (0, 1, 2, 5, 8) per `../skills/core-editor/references/run-core.md`.
   - **Synthesis:** Run synthesis per `../skills/core-editor/references/run-synthesis.md`, producing the editorial letter.
   - **Pass 11:** Run Pass 11 with sub-passes 11A, 11B always active; 11C (Market Reality Check) and 11D (First-50 Conversion Gate) active by default for submission workflow; 11E (Revision Economics) active if verdict is not READY.
   - **Unified Readiness Assessment:** Produce the combined output per `../skills/core-editor/references/submission-readiness.md` §Output Template.
4. Write all artifacts and rolling state files to the active project output context beside the manuscript, never to the plugin repo.

## When to use

- Writer asks "is this ready to submit?" or "submission readiness"
- Writer mentions querying agents, submitting to publishers, or checking market readiness
- `/start` routes here when artifact = `full_draft` and goal = `submit` (no time constraint)

## When NOT to use

- Writer is on a deadline → route to Submission Triage (faster, single-pass)
- Writer wants craft diagnosis without market intent → route to Core DE
- Manuscript is partial → Core DE only; Pass 11 requires complete arc

## Relationship to Submission Triage

`/ready` is the thorough path. Submission Triage (accessed via `constraint:time` in the router) is the fast path. If a writer invokes `/ready` but mentions deadline pressure, offer the triage as an alternative: "The full submission workflow takes a complete diagnostic. If you're on a deadline, I can run a quick single-pass triage instead. Which do you prefer?"

## Output location

All artifacts to the active project output context beside the manuscript:
- Core DE pass artifacts and Findings Ledger (standard locations)
- Editorial letter (standard)
- `Submission_Readiness_Assessment_[date].md` — the unified output
