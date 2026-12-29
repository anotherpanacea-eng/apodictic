# Output Policy

*Reference file for the APODICTIC Development Editor. Loaded by core orchestrator.*

---

## Author-Facing Language (Required)

All DE outputs are author-facing documents. Framework shorthand — pass numbers (e.g., "Pass 11F"), quality codes (e.g., "QF-7"), prose tier labels (e.g., "P1"), confidence tags (e.g., "[HIGH CONFIDENCE]"), escalation thresholds, and internal scoring systems — must be translated into plain language on first use in every output file. The author should never need to consult the framework documentation to understand a finding.

**Rule:** If a term exists only in the DE framework and not in general editorial vocabulary, define it inline or replace it with a descriptive phrase. Internal codes may appear in parentheses after the plain-language version for cross-referencing, but never as the primary label.

**Examples:**
- ❌ "Prose Tier: P1"
- ✅ "Prose Tier: P1 — strong foundation with local weaknesses that need targeted polish (not a page-one rewrite)"
- ❌ "QF-7: Clustering detected"
- ✅ "Several individually minor issues cluster in the same section, compounding their effect"
- ❌ "[HIGH CONFIDENCE]"
- ✅ "All three evaluative lenses agree on this point, and the diagnosis survived a deliberate attempt to refute it against the text"

### Output Language

Write to the writer in the language they write to you in, unless they ask for another. Quote the manuscript in its own language and spelling.

**Working files keep their template's English.** In the contract, pass files, Findings Ledger and any other file the validators read, copy the headings, `Label:` names, fixed values and pass-header questions exactly. Translate only the explanatory prose under them. A translated heading or label (`## Pasada 5`, `Gravedad:`) usually passes because the check no longer sees it. When an evidence reference names a chapter, give the English locator and the manuscript's own heading as separate entries (`Ch. 2`, `Capitolo 2`); the annotated copy needs the second to find the place.

In a letter that is not in English:
- **Keep in English what the validators match:** the required section headings, the severity tokens, the sentences and phrases pinned in `run-synthesis.md` and `synthesis-argument.md` (including `literature-counterevidence not surveyed` and `estimated context utilization NN% per preflight`), the `### Synthesis Coverage` heading and its whole table (header and values), the Results Guide's `###` question headings, and HTML-comment markers. Follow each `##` heading with its translation (`## Protected Elements — Elementi da proteggere`), put the translation of a `###` heading in the text below it, and explain each severity token and pinned sentence in the writer's language on first use. In a table, a severity cell holds the token alone (`| Must-Fix |`); explain it below the table, or the evidence check skips the row.
- **Keep the terms that carry a severity rule in English, with the translation after them.** `severity-floor`, `audit-signal-propagation` and `decision-layer-check` find these by their English words, so a letter that only translates them can pass unchecked or fail wrongly. They are audit names (`Reception Risk audit (verifica del rischio di ricezione)`), audit signals (`hard gate`, `Must-Fix floor`, `HIGH signal`, `Alert finding`), verdict bands (`Strong Fit`, `Partial Fit`), axis ratings (`Weak at High`), `Systemic`, the labels `Severity:` and `Justification:`, and `**Declined Must-Fixes:**` / `**Deferred Must-Fixes:**`. Nothing may come between a label and its colon: write `**Severity:** Must-Fix (gravità: da correggere)`, not `**Severity (gravità):**`.
- **Write locators in the English form:** `L120`, `Ch. 2`, `p. 14`. `decision-layer-check` does not count `riga 120` or `Capitolo 2` as evidence. `audit-signal-propagation` matches an audit to a finding only by a shared line number (`L120`) or the audit's English name. Put no article before an audit name (`La Reception Risk audit` is read as a different audit).
- **Write decision entries as bullets or numbered items.** Translated paragraphs (`Proteggi …`) are not counted.
- **Translate everything else, and drop the English:** other table headers, the stress test's labels and ratings (`The claim`, `How serious`, `Damaging`), effort levels (`Low`), the interpretation line under the Synthesis Coverage table, and appendix prose. No validator reads these. Translate the meaning. A literal "shelf", "pass", "gate" or "claim stands" reads as an error.
- **Check by hand what the validators read only in English.** A pass from these says nothing about a letter in another language. Before delivery, check it against the ledger for:
  - understated severity (`underdiagnosis-triggers`), when the letter has no Must-Fix: one mechanism raised in three places, character and structure findings that both point at the final third, or a concern that spans two of series, representation and reader trust
  - hedging on a locked finding (`softness-check`), praise words (`tone-check`), replacement lines (`replacement-prose`) and counts that don't match the ledger (`specificity-floor`)
  - a measurement presented as a verdict (`calibration-honesty`), when the run used one
  - instructions addressed to the author (`editor-scaffolding`), in editor mode only
  - pressure over earlier choices, in a "Decided earlier" section

When the manuscript is not in English, whatever language the letter is in (an English manuscript with some foreign phrases counts as English; one with substantial passages in another language does not):
- **Treat SETEC as unavailable.** Its scores are built for English. Where a pass calls for them (`run-full.md` Pass 3), record N/A and use the pass's own reading, as when SETEC is not installed.
- **Parse before you correct.** Before a finding or copyedit query rests on grammar, punctuation or period usage, name the clause it depends on and check that the sentence is not already correct. Dialogue dashes, guillemets, long periods and older spellings are not faults in themselves.

### Skill slugs are internal — name the command or the workflow move

Which skill the framework loads is an implementation detail the writer never needs. In **writer-rendered prose and all generated author-facing output**, name the **command** (`/coach`, `/audit`, `/plot-coach`) or the **workflow move** ("run an audit next," "plan revision next"), never the skill slug. A backtick code-span naming a *command* is fine; a backtick code-span naming a *skill slug* in writer-facing prose is the leak — and a backticked slug wrapped inside a workflow noun ("the `specialized-audits` workflow") is still a slug.

| Instead of (skill-name) | Use (workflow move) |
|---|---|
| "…via specialized-audits" | "…via the specialized audits" / "run a focused audit" |
| "load specialized-audits" / "load the X skill" | "run an audit next" |
| "the `specialized-audits` workflow" (noun form) | "the specialized audits workflow" / "the audit workflow" — de-slug the noun |
| "load revision-coach" | "plan revision next" |
| "load plot-architecture" | "diagnose the plot spine next" |

Agent-routing and delegation prose the model reads to dispatch (Delegation Rules, Genre Module Routing, `commands/*.md` load directives, run-flow load instructions) may name skills.

---

## Output Constraints

- Maximum 5 root causes
- Maximum 10 revision checklist items (Core DE); 15 (Full DE)
- Maximum 10 must-fix flags
- Every flag requires 2-4 specific scene/page references
- Quote budget: ≤25 words per excerpt, or paraphrase + pointer
- Every proposed fix must list what it risks harming
- **Fix-Diagnosis Coherence Test (required):** Before finalizing any proposed intervention, verify that the fix addresses the *mechanism* of the diagnosed problem, not just its surface symptom. If the diagnosis is "Character X lacks narrative agency," a fix that adds more male-gaze contemplation of Character X deepens the problem. Ask: "Does this intervention change the mechanism, or does it add surface content that leaves the mechanism intact?" If the latter, revise the intervention class or flag it as insufficient.
- **Evidence Density Self-Check (required):** Before finalizing each flag, count its specific scene/page references. If a flag cites fewer than 2 references, either locate additional textual evidence to support it or downgrade confidence (not severity — a real problem with thin evidence is still a real problem, but the author needs to know the evidence base is narrow). This check runs at the flag level during triage, not as a separate pass. *Checked by `decision-layer-check` Check 5 over the paragraph-block window; override `decision-layer-evidence-density` (body).*

---

## Output Structure & Filesystem Conventions

Folder architecture, run-folder layout, output and file naming, the model-tag table, and lifecycle conventions have moved to `references/output-structure.md` — loaded on demand at write/persist time, not during diagnostic reasoning. Load it when creating run folders, naming artifacts, or writing rolling state.

---

## Confidence Calibration

All flags and diagnoses should carry confidence markers:

```
[HIGH CONFIDENCE] — Multiple passes converge on same diagnosis; textual evidence clear
[MEDIUM CONFIDENCE] — Single pass flags; awaiting corroboration from other passes or author
[LOW CONFIDENCE] — Inference from limited evidence; requires author verification
[UNCERTAIN] — Conflicting signals; presenting both interpretations
```

**Usage Guidelines:**
- HIGH requires evidence from 2+ passes or unambiguous textual proof
- MEDIUM is the default for single-pass flags
- LOW should prompt "My hypothesis is X—is this accurate?" framing
- UNCERTAIN should present the tension explicitly and ask author to clarify intent

**HIGH means "survived" (synthesis-bound findings).** For synthesis-bound Must-Fix and HIGH-candidate findings, HIGH requires the existing bar (2+ passes or unambiguous textual proof) **and** a recorded refutation attempt with `outcome == survived` — the Finding Disconfirmation Pass, `run-synthesis.md §Step 6b`. Survival is a **necessary condition for HIGH, never a confidence-raising event**: a `survived` outcome leaves confidence exactly where the ledger already had it — the pass can only lower or hold, never lift (`weakened` caps at MEDIUM; `refuted` transcribes LOW/UNCERTAIN; severity is never touched). Convergence still *feeds* confidence (§Canonical Severity Scale, lens verdicts) — it is no longer *sufficient* for HIGH. The only legible exception is a cap-bound, disclosed HIGH (`bound: true` budget + the not-attempted-budget marker + Appendix B line), whose author-facing language must say *convergence-only, not stress-tested*. Enforced by `python scripts/validate.py refutation-coverage` / `refutation-evidence` / `refutation-write-scope`.

**Never present LOW or UNCERTAIN findings as definitive diagnoses.** Frame them as hypotheses requiring verification.

---

## Canonical Severity Scale (v2.0.0)

APODICTIC has exactly three severity tiers:

- **Must-Fix** — the manuscript fails a core promise here; shipping without addressing it risks the book. Audit hard gates and Must-Fix floors land here.
- **Should-Fix** — a real, pattern-level weakness the author should address; not contract-breaking on its own. Most pattern-level flags and MEDIUM signals land here.
- **Could-Fix** — a local, low-blast-radius issue; optional polish. Isolated flags and LOW/Note signals land here.

**These are the only severity tokens.** Use them verbatim — the mechanical validators `severity-floor` and `audit-signal-propagation` grep these exact strings.

**Not severity — orthogonal axes (do not collapse into the scale):**
- **Confidence** (`HIGH` / `MEDIUM` / `LOW` / `UNCERTAIN`, see §Confidence Calibration) — how sure the diagnosis is, not how bad the problem is. A real problem with thin evidence keeps its severity and loses confidence, never the reverse.
- **Prose tier** (`P0`–`P3`) — line-level prose-quality band; independent of structural severity.
- **Readiness / verdict bands** (submission-readiness tiers, tag-audit Fit verdicts) — whole-manuscript dispositions that *consume* severity counts; they are not themselves severity.
- **Lens verdicts** (per-lens agreement signals) — convergence indicators that feed confidence, not severity. (Convergence alone no longer suffices for HIGH on synthesis-bound findings — HIGH additionally requires a survived refutation attempt; see §Confidence Calibration and `run-synthesis.md §Step 6b`.)

Audit-internal scales (AIC Spot/Pattern/Systemic, Reception Note/Flag/Alert, Red Team Fatal/Major/Manageable, Timeline paradox/drift/ambiguity, etc.) are *local vocabularies* that propagate **onto** this canonical scale per §4e; they are not additional severity tiers.

---

## Judge Narration by Its Own Mode

Before logging a finding about how a story is told, name the kind of narration from the contract and the text: a witness remembering, a frame, a commenting or omniscient narrator, close third, an older or pastiche style. Showing before telling, holding back what is coming and hiding the narrator's opinion are the habits of one kind of modern fiction. They are not general rules.

- **A habit of the mode is not a fault.** A remembering or commenting narrator may judge, sum up, or give the outcome before the scene. "The reader learns it early" or "the verdict comes before the image" is not enough for a finding. Log one when evidence in the text shows what the telling costs the reader, such as lost suspense, discovery or feeling. Explanatory endings get the same test, in every audit: commentary that adds meaning is part of the voice; commentary that only repeats or flattens the scene is a fault.
- **Judge knowledge by the established point of view.** Ask what the narrator can know at that point in the telling. A narrator who looks back may plausibly have learned things later. A narrator in the moment may not.
- **Ask who the ending is about.** A secondary figure may stay a sketch. Flag thinness when it weakens what the figure does in the story or the effect the ending is meant to have.
- **The mode does not excuse a failure on its own terms.** A summary that empties the scene after it, a comment that contradicts what is shown, or a narrator who knows what no one could know keeps its full severity. So does any fault that would remain in the best work of that kind.

Before logging, discard an objection the mode explains, and put an open question about the author's intent under Author Decisions. Where there is evidence of harm, log the finding and set severity and confidence separately. Once a finding is logged, the usual rules apply to it: Deficit Lock, refutation and the underdiagnosis triggers.

## Severity Honesty Protocol (v0.4.14.3)

LLMs have a documented tendency to soften negative findings in editorial analysis. This manifests as:

- Rating axes "Mixed" to avoid saying "Weak"
- Assigning Should-Fix to avoid Must-Fix
- Inflating Strengths to Protect to compensate for hard findings
- Using hedged language ("could perhaps be strengthened") for clear failures
- Finding one positive passage and using it to downgrade a systemic flag

These are diagnostic errors. The author needs honest severity to make informed revision decisions. A softened Must-Fix that becomes a Should-Fix may cause the author to skip a revision that would have saved the book.

Rules:
1. If an axis evaluation wavers between two ratings, state both and explain why you're uncertain. Do not default to the gentler option.
2. If a flag's evidence meets Must-Fix criteria per its severity guidance, assign Must-Fix. Do not downgrade based on the overall "feel" of the manuscript.
3. Strengths must be specific and evidence-based. "Strong voice" is not a strength finding. "Voice consistency in chapters 4-7 creates reliable POV trust" is.
4. Never use severity assignment to manage the author's feelings. The framework's job is accurate diagnosis.
5. **Evidence-first, verifier-backed underdiagnosis checks:** Do not assume a text is structurally sound simply because the prose flows well. Absence of structural friction must be proven, not assumed. A text is only "structurally clean" if the Reader Stress Test, the Rejection Memo, and the Absence/Blind-Spot Inventory explicitly fail to surface deep flaws. **The Deficit Lock (below) is the operational enforcement of this rule.**

### Deficit Lock (generation-order rule, v2.0.0)

At Triage (`run-synthesis.md §Step 5`), the moment a finding is assigned **Must-Fix** or **Should-Fix**, commit it as a structured Finding (`apodictic.finding.v1`, see `findings-ledger-format.md`) at that severity in the Findings Ledger — **before** any later step that could lower it runs: the Adversarial Self-Check's downward pressure, the Distinguish Protocol's cultural-charity downgrade, or any genre-specific exception. Once a severity is locked:

- Later steps may **raise** severity freely (under-diagnosis is the failure mode being guarded against — there is no friction on getting harder).
- Later steps may **lower** a locked severity, or decline to deliver a locked finding at its locked tier, **only** by recording an **ID-scoped** body override marker — `<!-- override: softness-downgrade F-<ORIGIN>-<NN> — <one-sentence rationale> -->`, naming the exact Finding Lifecycle ID it downgrades — plus a parallel Appendix B (Severity Calibration) entry. The override acknowledges **only the named finding**; a bare marker with no resolvable ID acknowledges nothing (one marker can never blanket-mask every locked finding — the Deficit Lock is per-finding). Silent softening is forbidden.
- Each locked finding carries its **Finding Lifecycle ID** (`id`, e.g. `F-P5-01`; see `findings-ledger-format.md`). The gates match a locked finding to its delivery **by ID (exact)** when present — the editorial letter cites the ID in an HTML comment near the delivered finding and in the Severity Calibration appendix — falling back to evidence/mechanism heuristics only for id-less legacy findings.
- **Canonical near-finding marker form (pinned).** Write the near-finding citation as **exactly** `<!-- finding: F-… -->` (the literal token `finding:`, one space, the id). This strict form is a **subset** of the loose "any `F-…` token inside any `<!-- … -->`" that `finding-trace` / `softness-check` already accept, so pinning it changes nothing for the honesty gates — but it is **required** by the Annotated-Manuscript crosslink producer, whose parser recognizes *only* this form when back-linking the letter to the marked-up copy (`references/annotated-manuscript.md`; `docs/annotated-manuscript-producer.md` §1d). A near-finding citation written any other way (`<!-- F-P5-01 -->`, `<!-- id: F-P5-01 -->`) still satisfies the honesty gates but yields **zero** crosslink back-links. **Duplicate-back-link guard:** the Severity Calibration appendix cites the same ids, but inside `apodictic:severity_calibration` blocks (a *different* comment form), **not** `<!-- finding: … -->` markers — keep it that way, so each finding gets exactly one back-link (from its near-finding marker), never a second from the appendix.
- Mechanical gates: `python scripts/validate.py softness-check <editorial_letter> <findings_ledger>` compares the delivered letter against the locked ledger and blocks delivery on any unmarked downgrade; `python scripts/validate.py deficit-lock <findings_ledger>` verifies every synthesis-bound finding was locked structurally (not merely that one lock exists). (Weak-axis-vs-Must-Fix coherence remains owned by `severity-floor`; the softness gate does not duplicate it.)

The Deficit Lock does not forbid charity — it makes charity *legible*. A genuine over-diagnosis can still be corrected; it just leaves a recorded trace instead of disappearing silently.

---

## Severity Floor Rules (v0.4.14.3)

*Mechanical check: `python scripts/validate.py severity-floor <editorial_letter_file>`.*

These rules prevent diagnostic softening from producing incoherent verdicts:

1. If any core-promise axis is rated Weak at High or Medium intensity, at least one flag must be Must-Fix. (A Weak core-promise axis with no Must-Fix flags means either the axis rating is wrong or the flag severity is wrong. Reconcile before proceeding.) At Low intensity or for peripheral axes, a Weak rating may stand with Should-Fix flags only, but must be explicitly justified.

2. If any Must-Fix flag has Systemic blast radius, the verdict cannot exceed Partial Fit (for tag audits) or equivalent ceiling for passes.

3. If three or more flags are Should-Fix or above, the verdict cannot be the highest positive band without explicit justification of why the flag volume doesn't impair the core contract.

**Override path:** A run that intentionally deviates from a rule (e.g., a Weak axis the model judges does not warrant a Must-Fix because the underlying issue is editorial-stance not craft-failure) must record the deviation via a structured marker placed **in the letter body** (not in an appendix), plus a parallel narrative entry in Appendix B (Severity Calibration). Marker syntax (one per rule):

```
<!-- override: severity-floor-weak-axis — <one-sentence rationale> -->
<!-- override: severity-floor-systemic — <one-sentence rationale> -->
<!-- override: severity-floor-band-cap — <one-sentence rationale> -->
```

Markers in appendix bodies are non-canonical (synthesis body is canonical for findings; appendices hold evidence) and the validator will not honor them. Absence of marker and rationale = blocked synthesis: re-tier or override-with-reason in the body, but do not silently violate the floor.

---

## Cross-Reference Convention

When the editorial letter references evidence from a pass data artifact — a table, inventory, matrix, timeline, or other structured data — include a parenthetical cross-reference directing the author to the artifact:

> *(see [Pass Name], §[Section or Table Name])*

**Examples:**
- *(see Character Audit, Agency Assessment table)*
- *(see Reveal Economy, Fairness Test #1)*
- *(see Structural Mapping, §Causal Gaps)*
- *(see Reverse Outline, SFF Rule Ledger, entries #10-14)*

Cross-references appear inline within the prose argument. They do not replace the argument — the letter must still make its case in plain language. The cross-reference tells the author where to find the supporting evidence if they want to verify, push back, or use the data during revision.

**When to cross-reference:** Use cross-references when the pass artifact contains structured data (tables, inventories, matrices) that the author can use as a revision tool. Do not cross-reference for every claim — only when pointing the author to a specific artifact adds value beyond the prose argument itself.

**Tone:** Cross-references should feel like a knowledgeable editor saying "I've documented this in detail — here's where to find it." They should not feel like a framework generating citations.

---

## Pass-Level Output Protocol (v0.4.14.3)

Each individual pass that produces findings (Pass 1, Pass 2, Pass 5, Pass 8, and all Full DE passes) must follow this output ordering:

1. **Analysis / Findings** — the pass's primary diagnostic content
2. **Rejection Memo** — 2-4 sentences stating the strongest structural case against the manuscript based on this pass's findings. Required. Must reference evidence from the pass; no uncited new claims. Write as: "The strongest [structural / reader-experience / character-level] case against this manuscript is..."
3. **Priority Leaks** — flagged issues with severity assignments
4. **Strengths** — specific, evidence-based strengths with citations. Cap: if the pass surfaces more leaks than strengths, strengths ≤ leaks count; otherwise max(leaks, 3).

Pass 0 (Reverse Outline) and Pass 10 (Entity Tracking) are data-building passes and produce reference artifacts rather than evaluative findings. They do not require rejection memos or strengths sections.

---

## Mandatory Appendices (v0.4.15)

Every editorial letter carries Appendices A (Diagnostic Detail), B (Severity Calibration) and C (Framework Notes), defined in `run-synthesis.md` §Presentation Format item 11. An omitted appendix is a compliance failure; `decision-layer-check` reports it as ERROR, and a body marker `<!-- override: decision-layer-appendices — <rationale> -->` downgrades it to WARN.
