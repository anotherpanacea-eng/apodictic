---
description: Run a specialized audit or list available audits
argument-hint: [audit-name] or no argument to list all
---

Run a specialized audit from the APODICTIC Development Editor framework.

Load `../skills/specialized-audits/SKILL.md`.

**If no argument is provided** (or argument is "list" or "help"):
Display the complete list of available audits with brief descriptions:

### Universal Audits (recommended for every manuscript)
- **stakes** — Stakes System: pressure architecture, escalation geometry, consequence engine
- **decision-pressure** — Decision Pressure: choice plausibility, option visibility, tradeoff reality
- **scene-turn** — Scene Turn: scene-level mechanics, entry/exit charge, turns (Bickham)

### Craft Audits
- **character** — Character Architecture: psychology engine, arc types, agency, voice
- **emotional-craft** — Emotional Craft: emotional precision, earned moments
- **dialectical** — Dialectical Clarity: argument structure, rhetorical fairness
- **shelf** — Shelf Positioning: target reader, genre contract, comps, signals
- **series** — Series & Composite Novel: standalone function, hope calibration
- **interiority** — Interiority Preservation: POV interiority in high-intensity scenes
- **female-interiority** — Female Interiority: agency, desire, independence
- **literary-craft** — Literary Craft: load-bearing vs. ornamental prose, defamiliarization, hybrid calibrations
- **banister** — Banister (Epistemic Humility): rhetorical fairness, straw opposition
- **ai-prose** — AI-Prose Calibration: voice singularity, lexical genericism, echo stacks, register seams
- **narrative-decision** — Narrative-Decision (StoryScope): structure-level AI tells, 33 narrative-decision signals, per-signal contributions
- **argument-decision** — Argument-Decision (ArgScope): structure-level argument AI tells, B1 paragraph-role arc + B2 discourse-mode mix, per-signal contributions
- **force** — Force Architecture: force delivery, consequence/escalation tracking, inert force diagnosis
- **short** — Short Fiction: compression, single-effect, ending resonance
- **compression** — Compression: expendable material, cut list, word-savings map
- **reception-risk** — Reception Risk: reception exposure, extractability, sensitivity-review handoff
- **series-continuity** — Cross-Volume Series Continuity: consequence propagation, state tracking, thread inventory, hope calibration across volumes
- **content-advisory** — Content Advisory: where the manuscript depicts intense material, at what intensity, on/off-page — for content warnings, retailer metadata, sensitivity handoff
- **persona-divergence** — Reader-Persona Simulation: runs the reader-dynamics lens through several declared reading dispositions and reports where audiences' experiences diverge
- **pov-voice-profile** — POV Voice Profile: per-POV voice signatures and distance discipline (opt-in)

### Genre Audits
- **comedy** — Comedy & Satire: timing, landing rate, tonal integration
- **historical** — Historical Fiction: period authenticity, research integration
- **memoir** — Memoir & Creative Nonfiction: truth-craft balance, narrator reliability
- **narrative-nonfiction** — Narrative Nonfiction Craft: scene construction in fact-based work
- **fanfic** — Fan Fiction Conversion: IP scaffolding, worldbuilding gaps
- **sff-worldbuilding** — SFF Worldbuilding Integration: five-dimension framework, load-bearing analysis
- **horror-craft** — Horror Craft Integration: dread architecture, consequence embodiment, subgenre calibrations
- **supernatural-horror** — Supernatural Horror: belief threshold, wrongness tracking, supernatural pressure architecture, 8 subgenre calibrations
- **grimdark** — Grimdark / Dark Fantasy: moral argument, violence economy, power anatomy, compromise pressure, consequence persistence, hope calibration
- **mystery-thriller** — Mystery/Thriller Architecture: information pressure, clue economy, fair play
- **game-writing** — Game Writing: choices and promises, state across routes, barks, items, quests and found text

### Tag Audits
- **cozy** — Cozy Tag: safety envelope, belonging engine, recovery rhythm
- **philosophical** — Philosophical Tag: question architecture, dramatic embodiment, conceptual progression
- **erotic** — Erotic Content: intimate scene integration, load-bearing analysis, consent calculus
- **consent** — Consent Complexity: consent timeline, boundary tracking
- **queer** — Queer Romance/Erotica: pronoun clarity, tropes, joy/struggle

### Plot Architecture
Plot structure analysis uses a separate skill. Run `/plot-coach` for spine diagnosis (50 spines across 12 families), selection coaching, and structural triage.

### Nonfiction Argument Engine
The **dialectical** audit is the entry point for all argument-shaped nonfiction: op-eds, policy briefs, testimony, academic arguments, open letters, white papers, legal briefs, regulatory comments, and expert affidavits. It produces `Argument_State.md`, which companion modules then consume:
- `/audit dialectical` — run first; produces the shared argument state
- `/audit argument-red-team` — hostile-reader pressure test (requires `Argument_State.md`)
- `/audit argument-persuasion` — audience calibration and framing guidance (requires `Argument_State.md`)
- `/audit argument-evidence` — provenance, testimony calibration, verification queue (requires `Argument_State.md`)
- `/audit adversarial-evidence-review` — hostile-expert survivability of each claim-evidence link (requires `Argument_State.md` plus the argument-evidence, citation-verifier, and field-recon outputs for the same draft)
- `/research field-recon` — counterevidence, literature gaps, source-ecosystem health
- `/research citation-verifier` — does each cited source exist, say what you claim, and fit the claim
- `/coach` — argument revision coaching (reads `Argument_State.md` + companion annotations)

Companion modules will refuse to run without a populated `Argument_State.md`. Run `/audit dialectical` first.

**If an argument is provided:**
Select the owning family from `../skills/specialized-audits/SKILL.md`, load that family's skill and the named protocol, and run the full audit on the manuscript. Apply all logic gates, produce flagged findings with specific scene/page evidence, and output a focused audit report. Command aliases and output contracts remain unchanged.

**Output location** (per `../skills/core-editor/references/output-structure.md` §Folder Architecture):
- Create run folder: `runs/YYYY-MM-DD_{model}_audit/` inside the project root
- Write audit artifact(s) into the run folder
- Update `Diagnostic_State.md` at the project root (merge any new findings or severity changes)
- Update `SYNTHESIS.md` at the project root if new findings alter the revision plan
- Append row to `README.md` run archive table

If multiple audits run together in one session, they share a single `audit` run folder.

Manuscript context: $ARGUMENTS
