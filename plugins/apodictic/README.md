# APODICTIC Development Editor

A development editor for fiction **and** argument-shaped nonfiction. It reads what you wrote, diagnoses the structure of a story *or* an argument, and leaves your prose alone unless you ask.

AI-powered developmental editing framework for fiction and persuasive/argument-shaped nonfiction (op-eds, policy briefs, testimony, and essays, via the Nonfiction Argument Engine), as well as narrative nonfiction and memoir. It diagnoses structural issues through systematic passes, genre-calibrated analysis, and specialized audits. Fiction and nonfiction share one spine (diagnose → letter → marked-up piece) with separate front ends.

## What It Does

The Development Editor works like a human developmental editor: it reads a manuscript or argument-shaped piece, infers what it's trying to do, and diagnoses where it succeeds or struggles. It infers the author's intent from the text first, then measures the work against that intent.

**For fiction:** The editor predicts the manuscript's contract (genre, reader promise, controlling idea) from the text alone. Where the inferred contract and the author's stated intent disagree, the text isn't communicating what the author intended, and that gap is worth diagnosing.

**For argument-shaped nonfiction:** The engine infers the argument contract (the claim, the audience, the burden of proof, the stakes), then measures the piece against it. The Nonfiction Argument Engine flags missing warrants, scope drift, and unmet strongest objections via **Dialectical Clarity** and its Red-Team, Persuasion, and Evidence companions.

**The Firewall:** The system diagnoses problems and identifies classes of solution. Its diagnostic workflows never invent content (new plot events, arguments, characters, dialogue, imagery). Drafting happens only when you ask: `/reconstruct`, from claims you approved, or a scene-level handoff, which drafts only after you confirm it.

## What This Plugin Does and Does Not Do

**It does:**
- Diagnose structural problems in fiction and narrative nonfiction manuscripts
- Identify where a manuscript succeeds or struggles relative to its own implied contract (genre, reader promise, controlling idea)
- Provide genre-calibrated analysis across literary fiction, horror, mystery, thriller, science fiction, fantasy, romance, and cross-genre hybrids
- Track continuity, pacing, character arcs, reveal economy, emotional dynamics, and thematic coherence across 11 systematic passes
- Run specialized audits for specific craft concerns (scene function, shelf positioning, prose-pattern and voice calibration, worldbuilding integration, force delivery, and more)
- Diagnose argument-shaped nonfiction with the **Nonfiction Argument Engine** — argument spine, support, and warrant, plus Red-Team, Persuasion, and Evidence companions
- Maintain a **Legal Risk Register** that flags possible defamation, privacy, and rights exposure for a lawyer's review — it flags, never adjudicates, and is never legal advice
- **Triage feedback** and build a **beta-reader instrument** — sort and prioritize beta-reader/editor notes, and turn a diagnosis into targeted reader questions
- Render **manuscript-structure visualizations** and offer **Diagnostic-Vocabulary** and **Editor-Scaffolding** operator modes
- Keep projects addressable and resumable (`/projects`, state-driven resume), including **Retcon Planning** and **State Cards**
- Generate editorial letters, revision checklists, and diagnostic state that persists across revision rounds
- Guide pre-draft writers from idea to draftable structure

**It does not:**
- Rewrite prose, generate new scenes, invent characters, or produce creative content during diagnosis (the Firewall; `/reconstruct` and a confirmed scene-level handoff are the opt-in drafting paths)
- Line edit, copyedit, or proofread
- Replace a human developmental editor's judgment — it provides analytical scaffolding, not verdicts
- Guarantee commercial viability, publication readiness, or literary merit
- Add telemetry, analytics, or a server of its own. Diagnostic state stays on your local disk. The optional `/research` and citation-checking modes query public scholarly services (Crossref, OpenAlex, Semantic Scholar, Unpaywall, CORE, PubMed, and the Wayback Machine) with a DOI, title, short search query, or URL; see [PRIVACY.md](https://github.com/anotherpanacea-eng/apodictic/blob/main/PRIVACY.md)

The system diagnoses structure. The author creates content. After diagnosis you can stay inside APODICTIC's revision-coaching and editor workflows (session planning, stuck-point help, the revising-loop dispatcher), or step outside the diagnostic firewall to draft.

## Intended Audience

**Fiction pillar:** Fiction writers working on novels, novellas, and story collections — and by extension, narrative nonfiction, memoir, and creative nonfiction with genre-appropriate calibrations.

**Nonfiction & argument pillar:** Writers of persuasive, argument-shaped nonfiction — policy briefs, op-eds, testimony, essays, academic arguments. The Nonfiction Argument Engine diagnoses argument structure (claim ladder, warrant gaps, unmet objections, scope drift) using the same diagnose → letter → marked-up-piece spine as the fiction path.

**Secondary audiences:** Human developmental editors seeking analytical scaffolding, and writing groups using diagnostic vocabulary for structured feedback.

The plugin assumes its user is an adult working on a creative or argumentative project. Its outputs are structural diagnoses, editorial letters, and revision recommendations — analytical documents, not content.

## Components

### Workflows

**Fiction pillar:**
- **Development Edit** — The main workflow: intake protocol, 11 analysis passes, synthesis, revision rounds, genre calibration
- **Pre-Writing Pathway** — Guides writers from idea to draftable structure (no manuscript required). Writer mode calibration, seed inventory, readiness gates, option architecture, complexity budget, prospective contract, re-entry diff protocol.
- **Plot Coaching** — Plot structure diagnosis (50 spines across 12 families), selection coaching, fantasy & series architecture
- **Specialized Audits** — 38 available audits (3 universal, 20 craft, 10 genre, 5 tag), including 3 primary tags (cozy, philosophical, erotic content) and 2 companion intimacy audits; plus 6 internet-enabled research modes. A small catalog dispatches to five owning skills: narrative craft, genre/reader expectations, argument analysis, research/verification, and prose measurements

**Nonfiction & argument pillar:**
- **Nonfiction Argument Engine** — Diagnoses argument-shaped nonfiction (op-eds, policy briefs, testimony, essays): infers the argument contract (claim, audience, burden, stakes), then flags missing warrants, scope drift, and unmet strongest objections. Produces an argument editorial letter and marked-up piece. Companions: Dialectical Clarity, Red-Team, Persuasion, Evidence.
- **Dialectical Clarity** (`/audit dialectical`) — Deep-dive argument structure audit: claim ladder, thesis–antithesis balance, rhetorical fairness, straw-position detection
- **Argument companions** — Red Team, Persuasion, Evidence, and Adversarial Evidence Review audits (`/audit argument-red-team`, `argument-persuasion`, `argument-evidence`, `adversarial-evidence-review`) plus the Field Reconnaissance and Citation Verifier research modes; all read the shared `Argument_State.md`
- **Nonfiction pre-draft, author decisions, and export** — argument-spine planning before a draft (`/pre-writing`), approval-gated claim-graph decisions (`/adjudicate`), and an optional AIF argument-map export
- **Argument-Decision / ArgScope** (`/audit argument-decision`) — Structure-level argument AI-tell audit: paragraph-role arc + discourse-mode mix, per-signal contributions

**Shared:**
- **Legal Risk Register** — Flags possible defamation, privacy, and rights exposure for counsel to review. It flags, never adjudicates — not legal advice
- **Feedback Triage & Beta-Reader Instrument** — Sort, cluster, and prioritize beta-reader/editor feedback, and turn a diagnosis into targeted beta-reader questions
- **Projects** — Addressable, resumable editing projects (`/projects`, state-driven resume), with Retcon Planning and State Cards
- **Revision Coaching** — Post-diagnostic coaching: session planning, stuck-point help, momentum tracking, deadline management, and Try a Revision (what a proposed cut or move would leave hanging)
- **Manuscript-structure visualizations** and **Diagnostic-Vocabulary / Editor-Scaffolding** operator modes

### Commands

**Start here:**
- `/start` — I have a manuscript or argument — what should I do with it?
- `/ready` — Is this ready to submit?
- `/coach` — I have a diagnosis — how do I revise?
- `/pre-writing` — I have an idea but no manuscript yet.
- `/triage-feedback` — Sort and prioritize beta-reader / editor feedback.
- `/projects` — List, resume, and tidy my editing projects.
- `/apodictic` — What can this plugin do? Where do I start?

**More tools** (run these by name when you need them):
- `/audit` — Run a specific deep-dive analysis — including argument audits (dialectical, argument-decision).
- `/research` — I need internet-assisted verification.
- `/plot-coach` — Is my plot structure working?
- `/legal-risk` — Flag legal exposure (defamation, privacy, rights) for a lawyer's review.
- `/world-bible` — Check my worldbuilding bible for self-contradiction (rules, magic costs, geography/timeline).
- `/book-index` — Draft a back-of-book index for my nonfiction book that I only have to approve.
- `/copyedit` — Copyedit my manuscript without flattening my voice.
- `/reader-questions` — Turn my diagnosis into targeted beta-reader questions.
- `/new-project` — Set up a new editing project.

**Argument drafting (advanced):**
- `/adjudicate` records your approvals on an existing reconstruction graph.
- `/reconstruct` drafts from the approved material.

### Selection Guide

- See `AUDIT_SELECTION_MATRIX.md` for a practical routing chart of core passes, full passes, Pass 11 sub-passes, specialized audits, tag audits, and research modes.
- See `overview-dashboard.html` for a visual map of workflows, pass blocks, and audit families.
- See `route-explorer.html` for an interactive walkthrough of the `/start` router — answer the three intake questions and see where each combination routes.
- See `project-dashboard.html` for an at-a-glance **snapshot** of your projects — paste the registry payload `/projects` produces and see where each project stands on the lifecycle rail plus its `/start <id>` launch command. Render-only (a viewer/launcher, not a live monitor).

## Usage

### Getting Started
```
/start
```
The intake router asks what you have (idea, fragments, partial draft, complete draft, series, or an argument-shaped piece), what you need (draft, diagnose/fix, submission readiness, AI cleanup), and any modifiers (deadline, AI-assisted text, nonfiction, editing for someone else, co-authoring). Routes you to the right workflow automatically. All other commands remain available as direct shortcuts.

### Full Development Edit
```
/start path/to/manuscript.md
```
Answer "complete draft" + "diagnose/fix" and the router runs intake, core passes (reverse outline, reader experience, structural mapping, character audit, reveal economy), and synthesis. Outputs an editorial letter, revision checklist, and diagnostic state.

### Argument-Shaped Nonfiction
```
/start path/to/op-ed.md
/audit dialectical
```
Answer "an argument-shaped piece" and the router sends op-eds, policy briefs, testimony, academic arguments, open letters, white papers, legal briefs, regulatory comments, and expert affidavits to the Nonfiction Argument Engine. It infers the claim, audience, burden of proof, and stakes, then writes an argument editorial letter and `Argument_State.md`, the shared argument record the companions read. After that, run the companions you need: `/audit argument-red-team` (strongest opposition), `/audit argument-persuasion` (audience fit), `/audit argument-evidence` (evidence chain), `/audit adversarial-evidence-review` (would each claim-evidence link survive a hostile expert), `/research field-recon` (counterevidence and literature gaps), and `/research citation-verifier` (do the sources exist and say what you claim). `/coach` plans the revision. No draft yet? `/pre-writing` builds the argument spine first. `/adjudicate` records your decisions on a reconstructed claim graph, and an optional AIF export turns `Argument_State.md` into a standard argument-map graph.

### Submission Readiness
```
/ready
```
The full "is this ready?" workflow. Runs the baseline Core DE passes (0, 1, 2, 5, 8) → Synthesis → Pass 11 → Compression Test, in the standard read. Swarm runs only if you choose it: you can ask for it, and on a model with limited context it may be offered (with its cost) when the book is too long for one read, has six or more points of view, or a past run came out thin. The workflow produces a unified readiness assessment with verdict, market reality check, opening conversion gate, SR code inventory, and query/synopsis diagnostic. For deadline-constrained writers, say "I'm on a deadline" during intake to get Submission Triage (single-pass go/no-go) instead.

### Quick Diagnosis
```
/start
# then answer: diagnose/fix → name one concern, e.g. "pacing in Act II"
```
A focused check on that one concern, without the full pass sequence.

### Pre-Writing Pathway
```
/pre-writing
```
For writers with an idea but no manuscript. Calibrates writer mode (architecture-first vs. discovery-first), inventories seeds, builds a protagonist engine, offers 2–3 structural candidates, sets complexity caps, and produces a Structural Plan or Minimal Viable Plan. When the writer returns with a draft, the Re-Entry Diff Protocol compares intent against execution.

### Plot Coaching
```
/plot-coach
```
Helps choose or fix a plot structure. Works for pre-drafting planning, stuck drafts, and structural pivots.

### Specialized Audit
```
/audit character
/audit shelf
/audit
```
Run a named audit or list all 38 available audits.

### Research Mode
```
/research comp
/research fact-check
```
Internet-enabled research to validate comps, check facts, verify genre currency, or surface representation context.

## Execution Modes

APODICTIC selects its execution mode based on the available context window. On models with ≥1M token context (e.g., Claude Opus 5.5), the default is **single-agent mode**: one subagent runs all passes sequentially in a single context, with the full manuscript in view throughout. This is the fastest and most token-efficient option, viable for manuscripts up to roughly 200,000 words.

You can request **swarm mode**: each pass runs as an independent subagent loading the full manuscript. The gain is **architectural isolation** (each pass cannot see prior analysis until reconciliation). In the one like-for-like test, a core edit of a 137,000-word novel, it used about **1.9x the new tokens** of the default mode (one run each). Hybrid mode has no comparable measurement. An earlier validation reported ~2× findings, but a 2026-06 N=1 re-test on long fiction did not reproduce a recall advantage, and a 2026-12 test on a novel with ten planted defects found no advantage either (swarm named nine, the standard read ten; one run each). APODICTIC therefore does not suggest it on models that can hold the whole book and every pass. It is the backup for models with limited context.

On standard-context models (<1M tokens), APODICTIC falls back to per-pass subagent dispatch with three tiers: **sequential** (each pass gets the full manuscript), **hybrid** (later passes get targeted excerpts via a focus map), and **swarm** (parallel independent subagents).

**When to consider each mode:**

- **Single-agent** (default on large-context models): Most manuscripts, quick diagnostics, budget-constrained runs.
- **Swarm**: When you ask for it, or as the backup on a standard-context model when a long book does not fit one read. Each pass still loads the whole book, so the book plus one pass must fit the model's window.
- **Sequential**: The standard read on standard-context models.
- **Hybrid**: Only when you ask for it by name.

**What a run uses.** Measured on public-domain novels with Claude Opus 5.6 at high effort, in the default mode unless a row says otherwise:

| Work | Book length | New tokens | Time |
|---|---|---|---|
| Full edit | 37,500 words | 1.5 to 2.5 million | 29 to 44 minutes |
| Full edit | 73,000 words | 2.2 to 3.3 million | 38 to 48 minutes |
| Full edit | 137,000 words | 4.4 million (one run) | 66 minutes |
| Core edit | 137,000 words | 3.9 million (one run) | 51 minutes |
| Core edit in swarm mode | 137,000 words | 7.5 million (one run) | 69 minutes |

A run in the default mode also re-reads 7 to 11 times as many tokens from cache, which cost less each; the swarm run re-read about 5 times as many. Sequential mode has not been measured, and the one hybrid run was counted differently, so neither has a cost comparison. Other models will differ. Short stories, single audits, `/ready`, `/coach` and `/triage-feedback` have not been measured yet; see [what is measured and what isn't](https://github.com/anotherpanacea-eng/apodictic/blob/main/docs/measured-run-costs.md).

To invoke swarm: tell the editor "run this in swarm mode" at intake.

## Model Requirements

APODICTIC is designed for and tested on **Claude Opus**. It will run on smaller models (Sonnet, Haiku), but with meaningfully degraded results — particularly in severity honesty, thematic interpretation, deliberate ambiguity handling, and fix quality. The framework includes anti-sycophancy protocols, adversarial self-checks, and severity floor rules that require strong instruction-following to work as intended. If you're evaluating the framework, use the best model available.

## Framework Version

Current version is in `.claude-plugin/plugin.json`. Capabilities: 50 plot spines across 12 families, 38 available audits (3 universal, 20 craft, 10 genre, 5 tag), 6 research modes, 11 core passes, the evaluative Pass 11 gate, the pre-writing pathway, and the intake router. Includes contract-driven and finding-driven audit integration pipeline.

## License

This work is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

You can use, adapt, and share this framework for non-commercial purposes, with attribution and under the same license. See [LICENSE](LICENSE) for details.

**Additional permission.** You may install, run, and use APODICTIC to edit or evaluate your own work, or work you are editing for someone else, including work that will be published or sold. Editors and book coaches may charge clients for editorial services they perform with it. The license puts no conditions on reports, notes, editorial letters, or revised manuscripts just because they were made with APODICTIC; it does not decide who owns them, and it grants no rights in third-party or APODICTIC material quoted in them. You still may not sell or commercially redistribute APODICTIC itself, or charge others for access to the tool. This permission applies to v2.16.0 and all later releases; the full wording is at the top of [LICENSE](LICENSE).

## Author

anotherpanacea
