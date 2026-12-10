# Hybrid Mode — Focus Map Architecture

*Reference file for the APODICTIC Development Editor. Loaded when the author has asked for hybrid execution mode.*

**Status:** Specification (tested on 83k manuscript)
**Version:** Draft 3
**Date:** 2026-02-24

---

## Overview

Hybrid mode is an execution mode between sequential and full swarm. Pass 0+1 reads the entire manuscript and produces a **focus map** alongside the standard reverse outline and reader experience log. Subsequent passes load the reverse outline (the compressed manuscript) plus only the excerpts the focus map targets — not the full text.

**Pre-flight dependency:** Hybrid mode requires pre-flight metadata (see `execution-modes-reference.md` §Pre-flight Diagnostics). Pre-flight provides the triage subagent's `max_turns` budget — computed as `ceil(total_lines / 500) + 20` — which ensures enough turns for full-manuscript I/O plus a buffer for complex targeting decisions. Pre-flight also detects missing chapter structure (e.g., from epub conversion) and passes section boundary data to the triage subagent so it doesn't waste turns searching for headers that don't exist.

**Cost profile:** Approximately 1–1.5x the tokens of sequential mode (~500–690k for a 118k-word manuscript), versus swarm's ~2.5x (~1.2M).

**Quality profile:** Architectural isolation for later passes (each runs in its own context), with the outline serving as compressed manuscript representation. Later passes see the full structure but deep-read only where the focus map directs them. Risk: the focus map misses something Pass 0+1 didn't recognize as significant from an outliner/reader lens.

---

## Architecture

### Pass Grouping

| Subagent | Passes | Input | Output |
|----------|--------|-------|--------|
| **Triage subagent** | Pass 0 + Pass 1 (combined) | Full manuscript, contract, pre-flight metadata | Reverse outline, reader experience log, **focus map**, initial ledger entries. Dispatched with `max_turns` from pre-flight. |
| **Pass 2 subagent** | Pass 2: Structural Mapping | Reverse outline, focus map excerpts (structural), contract, accumulated ledger | Beat map, causal chain, structural flags, ledger entry |
| **Pass 5 subagent** | Pass 5: Character Audit | Reverse outline, focus map excerpts (character), contract, accumulated ledger | Character cards, agency timeline, ledger entry |
| **Pass 8 subagent** | Pass 8: Reveal Economy | Reverse outline, focus map excerpts (information), contract, accumulated ledger | Reveal ledger, fairness flags, ledger entry |
| **Synthesis subagent** | Synthesis | Reverse outline, complete Findings Ledger, focus map excerpts (verification) | Editorial letter |

### Ledger Persistence Requirement

**Each subagent's Findings Ledger entry must be written to the `[Project]_Findings_Ledger_[runlabel].md` file immediately upon return, before dispatching the next subagent.** This makes the parent orchestrator stateless between dispatches — it needs to know which passes have run and where the files are, not what they found. If the parent's context compacts mid-run, no analytical content is lost because all findings persist on disk.

This requirement was identified during testing: a context compaction during parallel dispatch of Pass 5 and Pass 8 required manual recovery of subagent results from the session transcript. With immediate file persistence, the compaction would have been seamless.

### Why Pass 0+1 Is the Triage Subagent

Both Pass 0 and Pass 1 require full sequential reading. Pass 0 builds the reverse outline by documenting what literally happens in each scene. Pass 1 tracks naive reader experience — boredom, confusion, delight, belief failures — which requires reading the manuscript as a reader reads it: in order, without skipping.

No other pass combination requires the full text in the same way. Passes 2, 5, and 8 analyze *patterns* across the manuscript — structural architecture, character psychology, information flow — which the reverse outline captures in compressed form. What they need beyond the outline is targeted access to specific scenes where the pattern is under pressure.

The triage subagent's dual role — outlining *and* reading — gives it two complementary lenses for focus map construction. The outliner sees structural anomalies (arbitrary breaks, orphan scenes, unusual ratios). The reader sees experiential failures (belief breaks, immersion drops, promise drift). Together these catch more targets than either lens alone.

---

## Focus Map Specification

### What the Focus Map Is

A structured document produced by the triage subagent (Pass 0+1) that tells each subsequent pass which manuscript excerpts to deep-read beyond the reverse outline. It is a targeting instrument, not an analysis — it says *where to look* and *why*, not *what's wrong*.

### What the Focus Map Is Not

- Not a diagnosis. The focus map does not assign severity, root causes, or recommendations. Those are the later passes' jobs.
- Not a filter. Later passes still receive the complete reverse outline and can reason about any scene's structural role. The focus map targets *deep reading* — access to the actual prose, dialogue, interiority — not analytical attention.
- Not exhaustive. The focus map will miss things. The mitigation strategies (confidence tiers, broad-net targets, the outline as safety net) reduce but do not eliminate this risk.

### Output Format

The focus map is saved as `[Project]_Focus_Map_[runlabel].md` alongside the reverse outline.

```markdown
# Focus Map

## Manuscript Information
**Title:** [Title]
**Triage subagent date:** [Date]
**Total scenes:** [N]
**Scenes targeted:** [N] ([%] of total)

---

## Targeting by Pass

### Pass 2: Structural Mapping

#### High-Confidence Targets
[Scenes where structural analysis clearly needs the actual prose.]

| Scene | Location | Targeting Rationale | What to Examine |
|-------|----------|-------------------|-----------------|
| [#] | [Ch/section] | [Why this scene needs deep reading for structural analysis] | [Specific structural question the prose can answer] |

#### Broad-Net Targets
[Scenes where something structural *might* be happening that the outline can't fully capture.]

| Scene | Location | Signal Detected | Confidence Note |
|-------|----------|----------------|-----------------|
| [#] | [Ch/section] | [What Pass 0/1 noticed] | [Why this might or might not matter structurally] |

---

### Pass 5: Character Audit

#### High-Confidence Targets

| Scene | Location | Targeting Rationale | What to Examine |
|-------|----------|-------------------|-----------------|
| [#] | [Ch/section] | [Why this scene needs deep reading for character analysis] | [Specific character question the prose can answer] |

#### Broad-Net Targets

| Scene | Location | Signal Detected | Confidence Note |
|-------|----------|----------------|-----------------|
| [#] | [Ch/section] | [What Pass 0/1 noticed] | [Why this might or might not matter for character] |

---

### Pass 8: Reveal Economy

#### High-Confidence Targets

| Scene | Location | Targeting Rationale | What to Examine |
|-------|----------|-------------------|-----------------|
| [#] | [Ch/section] | [Why this scene needs deep reading for information flow] | [Specific information-flow question the prose can answer] |

#### Broad-Net Targets

| Scene | Location | Signal Detected | Confidence Note |
|-------|----------|----------------|-----------------|
| [#] | [Ch/section] | [What Pass 0/1 noticed] | [Why this might or might not matter for information flow] |

---

### Synthesis: Verification Excerpts

[Scenes the synthesis subagent should have access to for verifying specific editorial letter claims. Populated during the run as passes identify key evidence scenes — the triage subagent seeds this with scenes it expects will be cited.]

| Scene | Location | Expected Relevance |
|-------|----------|--------------------|
| [#] | [Ch/section] | [Why synthesis might need to verify a claim against this scene's prose] |

---

## Cross-Pass Targets

[Scenes flagged for multiple passes. These are often the most analytically productive excerpts — the intersection of structural, character, and information concerns.]

| Scene | Location | Passes | Signal |
|-------|----------|--------|--------|
| [#] | [Ch/section] | [2, 5] | [What makes this scene relevant to both] |

---

## Coverage Statistics

| Pass | High-Confidence Scenes | Broad-Net Scenes | Total Unique Scenes | Est. Token Load |
|------|----------------------|------------------|--------------------|-----------------|
| Pass 2 | [N] | [N] | [N] | [~Nk] |
| Pass 5 | [N] | [N] | [N] | [~Nk] |
| Pass 8 | [N] | [N] | [N] | [~Nk] |
| Synthesis | [N] | — | [N] | [~Nk] |
| **Total unique** | | | [N] ([%] of manuscript) | [~Nk] |

### Coverage Interpretation

[Brief note explaining what the coverage numbers mean for this specific manuscript. What kind of scenes were targeted, what kind were left out, and why. If coverage is notably high or low, explain what that says about the manuscript's density and interconnection. End with: "If you want broader coverage, request swarm mode."]
```

### Targeting Grammar

Each focus map entry answers three questions:

1. **Where?** Scene number and location in manuscript (matching the reverse outline's scene numbering).
2. **Why?** What the triage subagent detected that makes this scene worth deep-reading for a specific pass. This is a signal description, not a diagnosis.
3. **What to look for?** The specific analytical question the later pass should bring to the prose. This frames the deep reading — not "analyze this scene" but "check whether the protagonist's decision here is motivated by the setup in Scene 12 or comes from nowhere."

### Targeting Rationale Categories

The triage subagent should draw from these signal types when building the focus map. Not every category will fire for every manuscript; this is a recognition vocabulary, not a checklist.

**From Pass 0 (Outliner Lens):**

| Signal | What It Looks Like | Relevant Passes |
|--------|-------------------|-----------------|
| Arbitrary scene break | Scene ends without conflict resolution, decision, or natural break | 2 (causal chain), 5 (agency) |
| Unusual ratio | Scene has extreme dialogue/action/interiority skew vs. manuscript average | 2 (pacing), 5 (interiority), 8 (information delivery) |
| Word count anomaly | Scene is 2x+ or 0.5x average length without clear structural reason | 2 (pacing, proportional analysis) |
| Information density spike | Scene delivers 3+ new pieces of information | 8 (reveal economy, information overload) |
| Information vacuum | Scene advances time without delivering new information | 2 (orphan scene test), 8 (pacing of reveals) |
| Transition mechanism unclear | How the scene connects to the next is ambiguous from outline alone | 2 (causal chain gaps) |
| POV shift | Scene changes POV character | 5 (voice consistency), 8 (knowledge management) |

**From Pass 1 (Reader Lens):**

| Signal | What It Looks Like | Relevant Passes |
|--------|-------------------|-----------------|
| Belief failure | "I don't believe this decision/reaction/coincidence" | 5 (motivation, agency), 8 (information the character has) |
| Orientation failure | "Where am I? When? Who's speaking?" | 2 (structural anchoring), 8 (information management) |
| Boredom signal | "I would skim or skip" | 2 (pacing, orphan scene), 5 (low-agency passage) |
| Emotional spike | Strong positive or negative reader response | 5 (character craft), 8 (reveal timing) |
| Promise drift | What the book seems to offer shifts from what the contract says | 2 (structural alignment), 5 (character arc alignment) |
| Immersion break | Something pulls the reader out of the fictional world | 5 (voice drift), 8 (unfair misdirection) |
| "I would stop reading" | Strongest negative signal — something is actively driving the reader away | All passes (cross-pass target) |

**Composite Signals (both lenses together):**

| Signal | What It Looks Like | Relevant Passes |
|--------|-------------------|-----------------|
| Structural pivot + belief failure | A major turning point where the reader doesn't buy what happens | 2 + 5 (cross-pass target) |
| Information spike + emotional flatness | A lot is revealed but nothing lands | 8 + 5 (cross-pass target) |
| Arbitrary break + orientation failure | Scene ends abruptly and the next scene's opening is disorienting | 2 + 8 (cross-pass target) |

---

## Confidence Tiers

### High-Confidence Targets

Scenes where the triage subagent can articulate a specific analytical question that requires the actual prose to answer. The signal is clear and the relevant pass is obvious.

**Inclusion threshold:** The triage subagent can complete the sentence: "Pass [N] needs to read this scene because [specific question] cannot be answered from the outline alone."

**Examples:**
- "Pass 5 needs to read Scene 31 because the protagonist makes a major decision with no visible motivation in the outline — the prose may contain interiority that explains it, or may confirm the motivation gap."
- "Pass 8 needs to read Scene 18 because the outline shows three revelations in one scene — the prose will reveal whether they're sequenced effectively or pile up."

### Broad-Net Targets

Scenes where the triage subagent detected a signal but can't articulate a precise analytical question. Something seems worth examining, but the triage subagent's lenses (outliner + reader) aren't the right tools to say exactly what.

**Inclusion threshold:** The triage subagent can complete the sentence: "Something about this scene made me [notice/pause/flag it], but the specific diagnostic question is for Pass [N] to determine."

**Examples:**
- "Scene 11 reads fine as a reader and outlines normally, but the protagonist's dialogue feels different here — Pass 5 may want to check voice consistency."
- "Scene 22 has normal information delivery but the emotional temperature drops to zero between two high-emotion scenes — Pass 5 or Pass 8 may find this significant."

### The Inclusion Bias

**When in doubt, include the scene as a broad-net target.** The cost of including an unnecessary scene is marginal (a few hundred extra tokens per scene). The cost of missing a scene that a later pass needed is an analytical blind spot that can't be recovered.

There is no enforced targeting range. The triage subagent targets what it finds — a well-constructed novel with densely interconnected scenes may produce 20% targeting; a sprawling manuscript with many structurally inert scenes may produce 50%. The focus map reports coverage statistics so the user can see what happened.

**Advisory ceiling only:** If total unique coverage across all passes exceeds 60%, the hybrid mode's token savings are diminishing and the user should consider full swarm instead. There is no floor — if the triage subagent genuinely finds only 15% of scenes worth targeting, forcing it to pad adds noise without signal. The inclusion bias instruction above ("when in doubt, include as broad-net") provides sufficient upward pressure.

---

## Excerpt Extraction Protocol

When the parent orchestrator dispatches a later-pass subagent, it constructs the subagent's input by:

1. **Loading the full reverse outline.** Every later pass receives the complete outline — this is the compressed manuscript representation and is always included.

2. **Extracting targeted scenes.** For each scene in the pass's focus map (both high-confidence and broad-net), extract the full scene text from the manuscript file. Use the reverse outline's scene boundaries (location markers) for extraction.

3. **Formatting the excerpt package.** Present excerpts in manuscript order with clear scene markers:

```markdown
## Targeted Excerpts for Pass [N]

*These excerpts were selected by the triage subagent's focus map.
The full reverse outline provides structural context for all scenes;
these excerpts provide the actual prose for targeted deep reading.*

### Scene [#] — [Location] (High-Confidence)
**Targeting rationale:** [From focus map]
**What to examine:** [From focus map]

[Full scene text]

---

### Scene [#] — [Location] (Broad-Net)
**Signal detected:** [From focus map]
**Confidence note:** [From focus map]

[Full scene text]

---

[Continue for all targeted scenes]
```

4. **Calculating token load.** Report the estimated token count for the excerpt package in the subagent dispatch. If the excerpt package exceeds 80k tokens for a single pass, flag this to the user — it suggests the manuscript may be better served by full swarm mode.

---

## Risk and Mitigation

### Primary Risk: Missed Scenes

The focus map is built from two analytical lenses (outliner + reader), but later passes bring different lenses (structural architect, character psychologist, information-flow analyst). A scene that reads fine and outlines normally may contain a subtle character motivation break that only Pass 5's lens would recognize.

**Mitigations (in order of implementation priority):**

1. **The reverse outline as safety net.** Every later pass sees the full outline. If the outline's scene summary suggests something worth investigating, the pass can flag it in its findings even without the prose. The finding would note: "Scene [N] may warrant closer examination — the outline suggests [X] but prose-level analysis was not available in this run." This creates a record of the gap, even if it can't fill it.

2. **Broad-net inclusion bias.** The focus map errs on inclusion (see §Confidence Tiers). Targeting 30–50% of scenes means the majority of analytically productive scenes are covered. The scenes most likely to be missed are ones that seem unremarkable from *every* available lens — which are, by definition, the scenes least likely to contain significant findings.

3. **Cross-pass targets.** Scenes flagged for multiple passes are often the most analytically productive. The focus map's cross-pass target section ensures these scenes aren't accidentally omitted from any relevant pass.

4. **Synthesis verification excerpts.** The synthesis subagent receives a small set of scenes identified during the run as key evidence. If a pass's finding depends on a specific scene's prose, the synthesis can verify the claim directly rather than relying on the pass's characterization alone.

### Secondary Risk: Focus Map Quality Variance

The quality of the focus map depends on the triage subagent's analytical sensitivity. A less attentive triage run produces a thinner focus map, which cascades into thinner later passes.

**Mitigations:**

1. **Structured targeting vocabulary.** The targeting rationale categories (§Targeting Grammar) provide a recognition vocabulary that reduces the chance of the triage subagent overlooking a signal type. It doesn't have to generate the categories — it recognizes and records them.

2. **Coverage statistics as self-check.** The focus map includes a coverage table. If targeting falls below 25% of scenes, the triage subagent is prompted to reconsider whether it's being too conservative. This is a soft guardrail, not a hard constraint.

3. **Sequential fallback.** If the focus map produces fewer than 10 targets across all passes, the parent orchestrator should flag this to the user and suggest sequential mode may be more appropriate for this manuscript (the manuscript may not have enough complexity to benefit from hybrid mode's targeted excerpt approach).

### Tertiary Risk: Excerpt Boundary Errors

Scene extraction depends on the reverse outline's location markers being accurate enough to extract clean scene boundaries from the manuscript file.

**Mitigation:** The reverse outline already records scene locations as part of Pass 0's standard output. Hybrid mode depends on these being precise enough for extraction (chapter/section markers, ideally with line number ranges). If the manuscript lacks clear scene breaks, the triage subagent should note this in the focus map metadata and the parent orchestrator should fall back to chapter-level extraction.

**Text outside every scene.** Scene ranges cover scenes only. Front matter (title page, dedication, author's note, table of contents), book, part and chapter epigraphs, and other text that sits between or before scenes falls outside every range, so no excerpt carries it and no later pass reads it. Epigraphs and front matter often set the book's promise and frame, so Pass 0 records each such block as a non-scene unit in the reverse outline with its own line range, and the parent orchestrator adds those units to every later pass's excerpt set. They are short, so the token cost is small.

---

## Token Cost Model

Estimates for a 118,000-word manuscript (~180k tokens of raw text).

| Component | Sequential | Hybrid | Full Swarm |
|-----------|-----------|--------|------------|
| Triage (Pass 0+1) | ~250k (full read) | ~250k (full read + focus map generation) | ~250k |
| Pass 2 input | ~220k (full manuscript) | ~80k (outline 40k + excerpts ~40k) | ~220k (full manuscript) |
| Pass 5 input | ~220k (full manuscript) | ~95k (outline 40k + excerpts ~55k) | ~220k (full manuscript) |
| Pass 8 input | ~220k (full manuscript) | ~90k (outline 40k + excerpts ~50k) | ~220k (full manuscript) |
| Synthesis input | ~80k (ledger + excerpts) | ~70k (outline 40k + ledger + verification excerpts) | ~80k (ledger + excerpts) |
| **Estimated total** | **~400–500k** | **~500–690k** | **~1,000–1,200k** |
| **Cost multiplier** | **1x** | **~1–1.5x** | **~2.5x** |

These estimates assume:
- Reverse outline compresses the manuscript to ~20–25% of original token count (~40k tokens)
- Focus map targets vary by manuscript (tested range: 22–33% per pass on an 83k manuscript)
- Each targeted scene averages ~1,500 tokens of prose
- Output tokens (analysis, ledger entries, focus map) add ~15–20% overhead per subagent
- They cover the analytical passes and synthesis only. The post-synthesis Evidence Spot-Check and the Step 6b Finding Disconfirmation Pass each run as their own subagent (`run-synthesis.md`), and the spot-check subagent loads the whole manuscript (~180k tokens here). In hybrid mode, where the analytical passes read excerpts, that load is a second full read on top of triage, so budget it as one; the spot-check is not a minimal add-on here.

**Tested cost (83k-word manuscript, 2 analytical passes):** ~337k total (~0.8x sequential). Projected for 3 analytical passes on the same manuscript: ~407–450k (~0.9–1.0x sequential). Hybrid is now cheaper than sequential for most manuscripts because later passes receive excerpts instead of the full manuscript. The cost advantage grows with manuscript length.

---

## Integration with Existing Modes

Hybrid mode uses the same pass specifications, Findings Ledger protocol, staged visibility rules, and synthesis format as sequential and swarm modes. All three modes use subagent dispatch (see `run-core.md` §Subagent Dispatch). The only differences are:

1. **The focus map is a new output** from Pass 0+1, produced only in hybrid mode.
2. **Later passes receive excerpts instead of the full manuscript.** Their analytical instructions are identical; their input is narrower.
3. **The parent orchestrator performs excerpt extraction** — a step that doesn't exist in sequential or swarm mode (where each subagent loads the full manuscript).

**Hybrid is opt-in only (2026-11).** It runs only when the author asks for it; pre-flight, the quality-risk triggers, the intake menu, and the mid-run escalation check never select or propose it. A hybrid Full DE on an 86k-word novel cost ~4.3M subagent tokens against a 460k preflight estimate and covered 44–64% of the text per pass. The machinery stays for hosts where it may still fit, such as a local app with a small context window. See `run-core.md` §Hybrid Mode.

---

## Open Questions (Partially Resolved by Testing)

1. ~~**Optimal scene targeting percentage.**~~ **Resolved: no enforced range.** Tested at 22–33% per pass on an 83k manuscript. The triage subagent's natural targeting was appropriate without a mandated range. Spec now uses inclusion bias + advisory ceiling (60%) instead of a target range. Remains untested on manuscripts above 120k words or below 40k words.

2. **Focus map quality across genres.** Untested. The targeting rationale categories are genre-agnostic. Do genre-specific signals (e.g., horror dread architecture, mystery clue placement) require genre-tuned focus map categories, or does the broad vocabulary capture them adequately?

3. **Outline compression ratio.** Partially tested. The 83k manuscript's triage subagent used ~126k tokens (input + output), consistent with full read + outline + focus map generation. Compression ratio not directly measured. Needs explicit measurement on next run.

4. **Broad-net signal value.** Untested directly. Would require comparing findings from targeted vs. untargeted scenes. No gaps were identified in the 83k test where a finding seemed to be missing a scene it should have accessed, but this is negative evidence.

5. **Synthesis verification adequacy.** Partially tested. The synthesis subagent correctly identified that it could verify structural claims from the outline but not prose-level claims (voice analysis, sensory detail, specific dialogue). For a full editorial letter, the verification excerpt mechanism needs more scenes than the 83k test provided. The synthesis should receive 5–10 key evidence scenes for spot-checking.

---

## Focus Map Architectural Decision Framework (Phase 5)

**Status:** Decision framework documented. Empirical test deferred (see "Test deferred" note below). **Default: Focus Map remains hybrid-only** unless a future test produces data supporting cross-mode adoption.

The model-capability review spec §Phase 5 specified an empirical acceptance criterion for adopting Focus Map across all execution modes (single-agent, sequential, hybrid, swarm). The framework below specifies the test, the metrics, the guards, and the decision rule. When the test is run, the data + decision are recorded in a date-stamped review-log entry under `docs/review-log/`.

### Test hypothesis

> Adopting Focus Map in single-agent and sequential modes (in addition to its existing hybrid-mode use) improves at least 2 of {Severity Honesty, Audit Routing Coverage, Cross-Pass Connection Density, Author Usability} by ≥1 point on at least 2 of {Fixture A, Fixture B, Fixture C} fixtures, without reducing pass independence and without causing the synthesis to overfit to triage framing.

### Test design

For each of three test fixtures (one literary fiction, one argument-shaped nonfiction, one short-fiction control), run two arms:

- **Arm A (control):** Current behavior. Single-agent, sequential, and swarm produce no Focus Map. Hybrid produces it.
- **Arm B (treatment):** Focus Map produced in all four modes. In single-agent and sequential, the Focus Map is analytical framing only — later passes still see the full manuscript (no excerpt extraction). In hybrid, existing behavior. In swarm, triage produces it; passes 2/5/8 may consult it as a seeding artifact but remain architecturally isolated.

The treatment arm preserves the spec's anti-overfit condition: in non-hybrid modes the Focus Map does not gate manuscript access, so passes retain independence.

### Target metrics (M1-M4)

- **M1 — Severity Honesty:** 1-5 manual scoring. Whether severity matches evidence weight; whether retry loop fires when warranted; whether final verdict is calibrated.
- **M2 — Audit Routing Coverage:** Count of audit recommendations made vs. ground-truth audit need per fixture's known-good calibration.
- **M3 — Cross-Pass Connection Density:** Count of distinct cross-pass connections logged in Findings Ledger entries.
- **M4 — Author Usability:** 1-5 manual scoring. Whether the editorial letter's Decision-Layer (Protected Elements / Author Decisions / Control Questions) gives the author actionable revision control.

### Pass-independence guards (G1-G2, anti-overfit)

- **G1 — Cross-Pass Connection independence:** Treatment arm's Cross-Pass Connections per pass must not decrease vs. control arm. Decrease indicates passes converging on triage's framing (overfitting).
- **G2 — Findings outside Focus Map:** Synthesis Notable Findings that originate outside the Focus Map's targeting list must remain ≥40% of total findings, matching current swarm-mode baseline of independent findings.

### Acceptance criteria

Adopt Focus Map in all modes only if:
- M1-M4 improves on **≥2 metrics for ≥2 fixtures**, AND
- G1 satisfied for all fixtures, AND
- G2 satisfied for all fixtures.

If only one fixture improves, only one metric improves, or G1/G2 fails on any fixture: **do not adopt**. Keep Focus Map hybrid-only.

If acceptance criteria met: adopt per per-mode role definitions — single-agent (planning + self-check artifact), sequential (pass-targeting guide, not excerpt selector), hybrid (controls selective reading and excerpt packages — existing behavior), swarm (may seed independent passes or be skipped to preserve maximum independence).

### Test deferred

**Implementation note (Phase 5):** running 6 fixture comparisons (3 fixtures × 2 arms) is non-trivial scope expansion beyond Phase 5's prose-and-validator priorities. The decision framework above is documented; the test runs are deferred to a follow-on workstream when bandwidth permits. Until that test runs and produces data supporting broader adoption, Focus Map remains hybrid-only. This preserves the conservative default per spec.

**Phase 7 Wave 3 formalization (v1.8.2):** the deferral is now a named ROADMAP item — see `ROADMAP.md §Deferred (Empirically-Gated Decisions) §Focus Map Architectural Decision — Empirical Test`. The ROADMAP entry names the re-evaluation triggers (canonical fixture corpus expansion making the 6-run cost worthwhile, OR Pass 10 Timeline integration forcing the cross-mode question). The framework default — Focus Map hybrid-only — holds until a re-evaluation trigger fires and the test produces data clearing the acceptance bar above.

### Decision-recording protocol

When the test eventually runs:

1. Pre-register the test (fixture set, target metrics, binary checks, regression fixtures).
2. Run both arms on all three fixtures.
3. Score M1-M4 and G1-G2 per arm per fixture.
4. Compare against acceptance criteria.
5. Record the result + decision in a date-stamped review-log entry: `docs/review-log/<YYYY-MM-DD>_focus-map-cross-mode-test.md`. The entry documents the test, the data, the decision rationale, and any framework changes that follow (per the "If adopted" / "If not adopted" branches of the Phase 5 implementation plan).
6. If adopted: update this section with a "Resolved (date)" annotation; restructure the Architecture section to specify per-mode Focus Map roles; update `run-core.md` mode subsections; update `run-synthesis.md` for cross-mode verification excerpts.
7. If not adopted: update this section with a "Resolved (date) — keep hybrid-only" annotation citing the test data.

**Default until then:** Focus Map remains a hybrid-mode-only artifact. Single-agent, sequential, and swarm modes do not produce a Focus Map.
