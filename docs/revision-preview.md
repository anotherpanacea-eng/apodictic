# Try a revision first: what would this cut or move put at risk? (spec)

**Status:** Increment 1 built 2026-12-17 (this PR); argument version is Increment 2. Fleet card AP-WHATIF (goal AP-G6), admitted 2026-12-17. Source: deep question p52 (2026-12-17). It was the top pick of both Gemini Neon High ("blast-radius revision sandbox") and GPT Astra 6.3 High ("give the writer a working reverse outline").
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "### 11. Try a Revision" (location hint; acceptance below decides) -->

**Owner rulings:**
- 2026-12-17: admitted "Try a revision first: check a proposed cut or move against the reverse outline and say what it would break".
- 2026-12-17: its own `/coach` mode (not a Retcon door); the argument version waits for Increment 2.

**Done bar (from the card):** the writer names a proposed structural change; the tool reads the existing reverse outline and ledgers and lists the setups, payoffs and findings the change puts at risk, without drafting prose; one worked example.

**Build fields:** `tier: SIMPLE`, builder Claude (Opus class), cross-vendor review by Astra at high. Prompt and reference text plus one synthetic worked example. No schema, no validator in Increment 1.

## Why

The writer's hardest stretch is between the letter and the rewrite: choosing among plausible fixes and finding out late that a small cut broke something twelve chapters on. APODICTIC has already mapped the book. Today it uses that map to explain the diagnosis and, after the writer revises, to check ripple effects (`state-lifecycle.md` Revision Round Protocol; `regression-diff`). No mode lets the writer compare their own alternatives *before* rewriting: "If I cut Chapters 3 and 4, what do I lose?" The Compression audit (`compression-audit.md`) already asks what can be removed; what is new here is comparing alternatives the writer supplies before committing to one.

The writer supplies the creative decision; the tool supplies knowledge of the manuscript. That is inside the Firewall by construction.

## What exists today

- **Pass 0 reverse outline** (`core-editor/references/reverse-outline-template.md`): what happens, what the reader learns, transitions, per scene.
- **Setup–Payoff Ledger** (`docs/setup-payoff-ledger.md`, `SP-NN` / `PO-NN` ids) and the **Reader-Contract Reverse Outline** (`docs/reader-contract-outline.md`), which tie promises to the scenes that set them up and pay them off.
- **Findings Ledger** and **Protected Elements** in fiction letters (`run-synthesis.md` Step 8); Protected Elements are a prose list without ids, and argument letters may skip Control Questions.
- **Retcon Planning Door A** (`docs/retcon-planning.md`): once a writer *commits* to a late decision, it derives setup debt and a blast radius. It needs a decided target and builds a State Card and Retcon Plan, which is more than a quick "what if".

## The mode

A new revision-coach mode, **Try a Revision**, reached by `/coach` ("what if I cut…", "what would I lose if…", "compare these two orders") and offered at the end of a session plan. `commands/coach.md` gets an explicit branch for these phrasings ahead of its scene/problem and returning-writer branches, or Stuck-Point Coaching and Momentum Tracking would take them. Like brain-break, the mode is exempt from the session log and state writes.

**Operations (Increment 1):**
1. **Cut** one or more units (scene, chapter, section).
2. **Move** a unit to a new position.
3. **Compare** two orders the writer supplies.

Up to three options per request, each named by the writer.

**Read set:** the coach's existing diagnostic basis (`revision-coach/SKILL.md` § Diagnostic basis), which may span more than one run folder: the Pass 0 outline, Setup–Payoff Ledger (if present), Reader-Contract outline (if present), Findings Ledger, decision-layer material, and the letter's Protected Elements. Active dispositions and locked Keep/Cut decisions are respected. Never the whole manuscript by default. Cite ids where they exist and prose labels otherwise (Protected Elements have no ids, and ledger anchors may be coarse); a relationship that is absent or ambiguous is reported as unknown, never inferred as present.

**Output, per option (said in the conversation; saved only if the writer asks):**
- **What the change touches:** a short table of affected relationships, each with its id where one exists (otherwise a prose label) and location: a setup left without its payoff or a payoff left without setup; a reader fact presupposed later; a Protected Element that loses support; an open finding the change would address or worsen.
- **What the outline cannot tell:** for example whether a surviving scene establishes the promise on its own, or whether the new rhythm is better. These need the passages read.
- **Smallest next check:** the two or three passages to read, by location. The writer may ask the coach to read just those.

**Rules.**
- **No "safe" verdict.** The output lists questions made newly relevant. Astra's check on the reader-contract example found that whether "either setup suffices" or "both are needed" is not recorded, and four of eleven arrangements change answer on that point. A green light would overclaim.
- **No replacement content.** It never proposes events, scenes or lines to fill a gap; it may name the class of fix as the letter does.
- **No state change.** It does not edit the ledger, finding states or dispositions. A writer who picks an option can carry it to Retcon Door A or into a session plan.
- **Missing map.** If no Pass 0 outline exists, the coach says so, states what building one costs, and with the writer's consent hands off to Core Editor for Pass 0. The coach never runs passes itself.

## Argument version (Increment 2)

For argument pieces the same question is "what becomes misleading if I remove this?": a qualification, warrant or concession dropped while the conclusion survives. Astra proposed checking a shorter version (summary, op-ed, testimony) against the full piece. The argument engine's claim graph supports it. Deferred to Increment 2 by the owner, 2026-12-17.

## Acceptance

- One synthetic worked example (no real manuscript) in `revision-coach/references/`: a 12-scene outline with four setup–payoff pairs; a cut, a move and a compare, each listing the touched relationships and the unanswerable questions.
- A hostile case: a move that places a payoff before its setup is reported as a question, not as an error.
- The same example includes a protected element with no id and an unresolved ledger anchor; both are reported by label or as unknown, not invented.
- After the example runs, no finding, disposition or coaching record has changed.
- A request with no outline gets the cost statement, a Pass 0 handoff offer, and no invented map.
- A worked example only; no validator.
- `validate.sh --check-all` green.

## Owner questions

None open. Both were answered 2026-12-17 (see Owner rulings).
