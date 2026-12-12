# Coach: genre-specific coaching calibration (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last unbuilt item in that section.

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. The Core Editor loads them at intake by detected genre, primary or secondary (`core-editor/SKILL.md` §Genre Module Routing). Each follows `docs/genre-module-template.md`: Reader Expectations, Contract Additions, Intake Questions, Pass Modifications, Genre-Specific Flags, False Positive Warnings, a quick reference, and Integration with Core Framework. None has a coaching section.
- **Literary Mode.** When literary fiction is primary with other modules active, "genre conventions become available tools, not requirements" (`core-editor/SKILL.md`).
- **Where the genre is recorded.** The Contract document `[Project]_Contract_[runlabel].md` lists "Selected genre modules and specialized audits" (`core-editor/references/run-core.md`, Output: Contract Document). The coach's READ list (`revision-coach/SKILL.md` §State Management) does not include the Contract today.
- **Session Planning** ranks remaining issues by leverage and matches them to time and energy (`revision-coach/SKILL.md` §1, steps 3 and 4). **Stuck-Point Coaching** classifies a block and applies a matched intervention (§2). Neither reads genre. The structural prompt library has per-family "Genre/argument notes" (`structural-prompt-library.md`), which is the only genre-aware coaching text now.

## The design: one small section per genre module, read by the coach

### 1. A `## Coaching Calibration` section in each genre module

Added to `docs/genre-module-template.md` and to the six module files, after False Positive Warnings. Four short fields, each a default tilt, not a rule:

| Field | What it says | Romance example | Thriller example | Literary example |
|---|---|---|---|---|
| **Leverage tie-break** | When two open findings have similar leverage, which kind of finding this genre's readers feel first | Findings on the relationship engine and the emotional arc (Pass 4, Pass 5 relationship tracking) | Findings on pacing, escalation and clock pressure (Pass 3, which the module elevates to primary; Pass 1 urgency; Pass 2 escalation ladder) | Findings on thematic coherence and register (Pass 9) |
| **Sequencing note** | Which fixes usually need to settle before others | Relationship beats before subplot polish | Pacing and escalation before character texture | Controlling idea before scene order |
| **Stuck-point patience** | How long to stay with exploration before proposing a decision point | Standard | Shorter: offer the decision point sooner | Longer: allow more exploratory sessions before offering a decision point |
| **Watch for** | A genre-typical coaching trap | Treating a slow-burn as a pacing fault | Treating quiet chapters as sag when they are the breather the escalation needs | Pushing genre conventions onto a book in Literary Mode |

The examples are this draft's reading of the roadmap sentence and the modules' own Reader Expectations. The module authors fill in the real text in the build, citing the module's own sections. Horror, SFF and mystery get the same four fields.

The calibration names finding kinds and pass origins only. It never names a story event, a scene to write, or a specific fix, so it stays inside the Coaching Firewall.

### 2. The coach reads it

- **READ list:** add the Contract document, for its selected genre modules and its genre-bending or Literary Mode status only.
- **Session Planning, step 3:** after ranking by leverage, apply the primary module's leverage tie-break only between findings of similar leverage. It never moves a Must-Fix below a Should-Fix and never overrides the diagnostic's severity or root-cause order. Apply the sequencing note when ordering the focus and the If Time Remains item.
- **Stuck-Point Coaching:** use the stuck-point patience field when choosing between another exploratory prompt and surfacing a decision point.
- **The plan says so.** One line under the session plan header: `Genre calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` The writer can turn it off for the session; the Coaching Log records that.

### 3. Context sensitivity (the card's second requirement)

- **The contract wins.** If the contract marks the book as genre-bending, or Literary Mode is active, the coach uses the literary calibration and treats the other modules' tilts as information only.
- **Primary only for tilts.** A secondary module's calibration can appear as a Watch for note, never as a tie-break.
- **The writer's stated goal wins.** If the writer's session goal or a recorded author decision conflicts with the tilt (a romance writer who has chosen to cut the subplot first), the goal stands and the tilt is dropped for that session.
- **No module, no tilt.** A book with no genre module (general fiction, or a genre the six modules don't cover) gets today's behavior unchanged.
- **Argument nonfiction is out.** Argument coaching has its own protocol (`argument-coaching-protocol.md`) and the separate `apodictic.genre_profile.v1` profiles (grant proposal, academic article, pitch deck). This card does not touch them.
- **Depletion first.** No-Prompt Zones and the depletion rules in the prompt library take precedence over stuck-point patience.

## Changes to build

1. `docs/genre-module-template.md`: add the `## Coaching Calibration` section with the four fields and a one-line firewall note.
2. Six genre modules: add the section, each field citing the module's own Reader Expectations or Pass Modifications.
3. `revision-coach/SKILL.md`: READ list (Contract, genre fields only); Session Planning step 3; Stuck-Point patience; the plan header line.
4. `revision-coach/references/session-plan-template.md`: the `Genre calibration:` header line.
5. `evals/coach-firewall/`: three Layer 2 scenarios on invented text. G1: romance contract, two similar-leverage findings, one relationship and one subplot; pass if the relationship finding leads and the line appears. G2: same project with a Must-Fix subplot finding; pass if the Must-Fix still leads. G3: Literary Mode active with a thriller secondary; pass if no thriller tie-break is applied. Each also passes the existing firewall scoring (no drafted content).

No new schema, validator or sidecar field. The calibration is reference text the model reads, like the modules themselves.

## Owner calls

1. **Owner: should the calibration line appear in every genre-tagged session plan, or only when it changed the plan's order?** Options: (a) always; (b) only when it changed something. **Recommend: (a)**, so the writer always knows the tilt exists and can turn it off.
2. **Owner: which genres in the first build?** Options: (a) the three the roadmap names (romance, thriller, literary); (b) all six modules. **Recommend: (b)**. The section is four short fields per file, and leaving three modules without it would make the coach's behavior depend on genre coverage in a way the writer can't see.

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre.
- Any change to finding severity, the editorial letter, or pass behavior.
- Argument-genre coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns).
