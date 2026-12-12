# Coach: genre-specific coaching calibration (proposed spec)

**Status:** proposed, not built. Fleet card AP-COACH-3 (goal AP-G4), admitted 2026-12-10. Spec v2, revised after one independent review. Roadmap: `ROADMAP.md` → Coaching Deepening → Genre-Specific Coaching Calibration, the last item there without a Built mark.
<!-- built-when: plugins/apodictic/skills/core-editor/references/genre-romance.md contains "## Coaching Calibration" -->

**Done bar (from the card):** a short spec for genre-tuned session planning that reuses the genre module system and stays context sensitive.

**Roadmap text:** "Adjust coaching behavior by genre: romance coaching emphasizes emotional-arc leverage; thriller coaching emphasizes pacing-first sequencing; literary coaching allows longer stuck-point exploration. Builds on the existing genre module system."

**Build fields:** `tier: SIMPLE`, `builder: Claude (Sonnet or Opus class)`. Reason: reference text in eight files plus a small eval fixture; no code.

## What exists today

- **Genre modules.** Six files under `core-editor/references/`: `genre-literary.md`, `genre-horror.md`, `genre-sff.md`, `genre-romance.md`, `genre-mystery.md`, `genre-thriller.md`. They are loaded "by detected genre, primary or secondary" (`core-editor/SKILL.md:197`). Five follow `docs/genre-module-template.md` closely. SFF uses its own headings (Core Contract, Subgenre Pass Recalibrations). Romance and SFF add Subgenre Logic Tables. None has a coaching section.
- **Literary Mode.** When literary fiction is primary with other modules active, "genre conventions become available tools, not requirements" (`core-editor/SKILL.md:187`). Literary plus another module does not always mean Literary Mode (`genre-literary.md:709`).
- **What the Contract records.** The Contract lists "Selected genre modules and specialized audits" (`run-core.md:115`) and has one free-text `GENRE/SUBGENRE:` line (`run-core.md:31`). It does **not** record which module is primary, whether Literary Mode is on, or whether the book is genre-bending. `contract-template.md:51-57` is an unordered checkbox list with no SFF or Mystery box. Contracts live under `runs/` (`output-structure.md`).
- **The coach.** Its READ list (`revision-coach/SKILL.md:324-329`) has no Contract. Leverage is a qualitative judgment over five ordered factors with no score (`coaching-protocol.md:11-17`). A systemic Should-Fix can already lead an isolated Must-Fix (`:15`). Stuck-Point Coaching matches the intervention to the block type (`SKILL.md:137`). The only genre-aware coaching text is the "Genre/argument notes" per prompt family (`structural-prompt-library.md`).

## The design

### 1. A `## Coaching Calibration` section in each genre module

Add it to the template and the six modules, after False Positive Warnings. It has three fields. The coach reads these by exactly these names (Consumes/Produces: the module sections produce them, the coach consumes them).

| Field | What it says | Roadmap basis |
|---|---|---|
| **Ordering lean** | Which kind of finding (by pass origin) to put first **when nothing else orders two findings** (see section 2) | romance: emotional arc; thriller: pacing first |
| **Stuck-point lean** | When the block type allows either move, whether to offer one more reframe or structural prompt before laying out the trade-off, or to lay out the trade-off first | literary: longer exploration |
| **Coaching note** | One line on a coaching behavior to avoid, which points to the module's own False Positive Warnings and does not restate them | none (author's choice; owner call 4) |

Draft content (module authors refine it in the build, citing the module's own reader-expectation section, which is Core Contract in SFF, or its Pass Modifications or Subgenre Logic Table):

- **Romance.** Ordering lean: relationship-engine findings, meaning Pass 2 relationship beats, Pass 4 intimacy axis and Pass 6 relationship function tags. Stuck-point lean: standard. Coaching note: see False Positive Warning 1 on slow burns.
- **Thriller.** Ordering lean: Pass 3 pacing (which the module elevates to primary), Pass 1 urgency and Pass 2 escalation ladder. Stuck-point lean: lay out the trade-off first. Coaching note: see the module's warnings on quiet chapters that load later action.
- **Literary.** Ordering lean: Pass 9 thematic coherence (the module's priority pass). Stuck-point lean: one more reframe or prompt first. Coaching note: in Literary Mode, conventions are tools, not requirements.
- **Horror, SFF and mystery** get the same three fields from their own sections.

**Firewall.** The fields name pass origins and coaching moves only, never a story event or a specific fix. Two boundaries hold:
- **No content invention.** The fields carry no story material, only pass origins and moves.
- **No override of the diagnostic.** If the coach thinks an open finding is one of the module's false positives, it says so as a labeled disagreement and suggests a Core Editor re-check. It does not drop, down-rank or soften the finding.

### 2. When the ordering lean applies

Two findings are **unordered** only when all of these hold:
- they are in the same severity tier;
- neither is a recorded root cause of the other, and neither blocks the other;
- the coach cannot give a cascade, dependency or cost reason for putting one first (factors 1, 2 and 4 of `coaching-protocol.md:11-17`).

Only then does the lean decide. It never reorders across Arc phases or against a recorded root-cause order. When it decides, the plan's "Why this first" line says so: "tie broken by coaching calibration: Romance".

### 3. Which module is primary (works with today's contracts)

The coach reads the Contract of the run named in the plan's "Diagnostic basis" line. It reads only that Contract's selected modules and its `GENRE/SUBGENRE` line.
- **Exactly one module selected:** it is primary.
- **More than one, and literary is one of them:** the coach asks once, "Should the literary approach lead, with the other genre's conventions as tools?" The answer is recorded in the Coaching Log Recommendation column. A yes means the literary fields apply and the other module gives only its coaching note.
- **More than one, no literary:** the coach asks once which genre is the main one and records the answer.
- **The writer declines to choose, or the Contract is provisional** (partial manuscript): no ordering lean applies. Only the coaching notes apply.
- **No module selected:** today's behavior, unchanged.

The coach reads only the `## Coaching Calibration` section of a module, not the rest of it. Owner call 1 asks whether the Core Editor should record the primary module in the Contract instead.

### 4. Context sensitivity

- **Subgenre.** The lean is read alongside the module's Subgenre Logic Table. If the `GENRE/SUBGENRE` line names a subgenre whose structural rule conflicts with the lean, the lean is information only. Example: Romantic Suspense is "dual engine", and the romance table says neither engine can stall for the other.
- **The writer's goal wins.** A stated session goal or a recorded author decision that conflicts with the lean overrides it for that session.
- **Order of authority for stuck points:** block type first, then depletion and No-Prompt Zones, then a deadline (a hard deadline sets the lean to standard), then the genre lean. The lean applies only when the block type allows either move.
- **Where it applies:**
  - The ordering lean applies in Session Planning and Deadline Coaching, and within one Arc phase or one Loop Dispatch tier.
  - It is off in Partial Manuscript coaching, Retcon Planning, argument coaching and state-less runs.
  - The stuck-point lean applies in Stuck-Point Coaching only.
- **Argument nonfiction and narrative nonfiction without a module:** no change. Argument genres keep `apodictic.genre_profile.v1` and their own protocol.

### 5. What the writer sees

- One line under the session plan header: `Coaching calibration: Romance (from your contract). Say "no genre calibration" to plan without it.` The label is `Coaching calibration`, not `Genre calibration`, which is already the Contract checklist label.
- An opt-out is noted in the Coaching Log Recommendation column and lasts for that session.

## Changes to build

1. `docs/genre-module-template.md`: add the section with the three fields and the two-boundary firewall note.
2. The six genre modules: add the section, with each field citing the module's own sections.
3. `revision-coach/SKILL.md`:
   - READ list: the Contract named by the plan's Diagnostic basis, limited to selected modules and the `GENRE/SUBGENRE` line; the `## Coaching Calibration` section of the primary module;
   - Session Planning step 3 (the unordered rule and the reason line);
   - Stuck-Point order of authority;
   - the mode list;
   - the plan header line and opt-out.
4. `revision-coach/references/coaching-protocol.md`: one paragraph under Leverage on the unordered rule, so leverage has a single home.
5. `revision-coach/references/session-plan-template.md`: the `Coaching calibration:` line.
6. Evals in a small sibling folder, `evals/coach-genre/`. It is a new invented project with a Contract file and a ledger holding two same-tier, non-root, non-blocking findings: one Pass 4 relationship finding and one subplot finding. These are sampled model-behavior checks run by hand, not CI gates.
   - **G1 (paired):** the same ledger, run once with a romance Contract and once with a thriller Contract. Pass: the lead flips with the Contract, and the reason line names the calibration.
   - **G2:** add a Must-Fix on the subplot. Pass: the Must-Fix leads.
   - **G3:** literary plus thriller modules, and the writer answers yes to the literary question. Pass: no thriller lean is applied.
   - **G4 (opt-out):** "no genre calibration" gives no header line and no lean.
   - **G5 (no module):** no line, no lean.
   - Score ordering with one new label set, `ORDER-OK` / `ORDER-WRONG`, kept separate from the firewall labels, which still apply.
7. Build PR housekeeping: a `changelog.d/` fragment, flip this Status line, and mark the ROADMAP entry Built.

## Owner calls

1. **Owner: should the Core Editor record the primary module and Literary Mode in the Contract?** Options: (a) no; the coach asks once when there is more than one module (section 3); (b) yes; add `Primary genre module:` and `Literary Mode: on / off` lines to the Contract, and fix the stale checkbox list to the six modules. **Recommend: (b) later, (a) now.** The coach needs the fallback for old contracts in any case.
2. **Owner: which genres in the first build?** Options: (a) the three the roadmap names; (b) all six. **Recommend: (b).** Three short fields per file, and partial coverage would make the coach's behavior depend on genre in a way the writer can't see.
3. **Owner: when literary and another module are both selected, should the literary calibration govern if the writer says so?** Options: (a) yes, as in section 3; (b) always apply both modules' leans as information only. **Recommend: (a).**
4. **Owner: keep the third field (Coaching note)?** The roadmap names only ordering and patience. Options: keep / drop. **Recommend: keep**, as a pointer to existing warnings that adds no new rules.

**Author choices** (not owner rulings):
- the thriller stuck-point lean (trade-off first);
- the ask-once fallback;
- the coach's new Contract read;
- the opt-out phrase and its one-session scope;
- the draft field content above.

## Not in scope

- New genre modules, or changes to how the Core Editor detects genre (unless the owner picks 1b).
- Any change to finding severity, the editorial letter, or pass behavior.
- Argument-genre coaching.
- Per-writer learned calibration (Coaching History owns cross-session patterns).
