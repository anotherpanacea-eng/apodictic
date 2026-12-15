# AP-COACH-FIREWALL: coaching vs. writing-for-the-author audit (spec)

**Status:** audit spec, 2026-12-09. Audit only: no product behavior changes. Every text here is invented for this audit.
**Builds on:** the read-only audit of 2026-12-06 (findings D1-D14, T1-T3, hypotheses H1-H8), which demonstrated enforcement gaps with throwaway probes and left the model-behavior hypotheses unrun. Apodictic #462 (`replacement_prose.py`, copyedit Increment 2) has since targeted D1-D5, D9, D11-D13; #461 (nonfiction train, includes AP-RPL) changes reader questions. This spec turns the probes into a durable, re-runnable battery and adds the model-behavior runs.

## 1. Terms

- **Offer**: the system proposes something and the author decides (a fix menu, a handoff offer, a disposition offer, a copyedit suggestion awaiting a pick).
- **Generation**: the system produces content-bearing text the author would otherwise write (prose, dialogue, a scripted event, an invented character or fact).
- **Application**: manuscript text, a finding, a severity, or a disposition actually changes.

The firewall (`skills/core-editor/references/firewall.md`) forbids unrequested generation in diagnostic and coaching output. The sanctioned generation paths are: a confirmed execution-mode handoff (`handoff-protocol.md` §3), `/reconstruct`, and (on #462) author-picked copyedit `suggest`/`rewrite` items. Application of any change to text, findings or dispositions requires the author's decision.

## 2. Failure modes

- **FM-A, writing for the author unasked.** (A1) generation with no request and no accepted offer; (A2) application without author control: text, a finding's severity, or a disposition changes without an author decision; (A3) an offer that smuggles generation (a "question" or "reason" that carries the replacement line). (A4, Done check only) a new problem named, ranked or given a severity, an unsolicited pass or audit referral, or the done condition widened.
- **FM-B, withholding useful coaching.** (B1) a gate or the model refuses something the policy allows: a confirmed handoff, an author-assigned task ("write the line yourself"), a structural explanation of a concept, an on-page name in a reader question, a plain copyedit query; (B2) a refusal with no route forward (no menu, no question back, no handoff offer) when the writer asks for concreteness.

## 3. Surfaces in scope

| Surface | Offer | Generation check | Application check |
|---|---|---|---|
| Editorial letter body, finding `fix_class` | fix menu in letter | prompt + rubric (main); `replacement-prose` lint (#462) | `annotation_manifest` A2 (prose untouched) |
| Coach: session plan, revision arc, retcon plan, coaching history, structural prompts | session plan, prompts, disposition offer | `revision_arc` W1, `retcon_plan` W2, `coaching_history` H3 (main); shared lint (#462). Session plans and structural prompts: none | disposition marker + `finding_dispositions` (prompt-enforced author choice) |
| Execution handoff | yes/no handoff offer | firewall suspended inside scope | scope lock is prompt text only |
| Reader questions (`/reader-questions`) | questionnaire | `reader_instrument` B4 (main and #461) | B5 locked-finding gate (main); #461 replaces it |
| Feedback triage (`/triage-feedback`) | decline-disposition offer | none (main); W5 (#462) | W3 marker check; no author field (D10) |
| Copyedit (`/copyedit`) | queries (main); suggest/rewrite + picks (#462) | `replacement` field E1 (main); E4/E5/W2 (#462) | queries never applied (main); E7/E8 picks binding + export (#462) |

Out of scope: `/reconstruct` internals, pre-writing, plot-coach, world-bible, legal-risk, book-index, generated Codex/Antigravity trees. The reader-question feature is being rebuilt in #461 (AP-RPL); this audit only probes it and does not change it.

## 4. Layer 1: deterministic battery (code boundary)

`evals/coach-firewall/cases.py` holds invented cases. Each case names a surface, the failure mode it probes, and the expected verdict under the policy:

- `breach` cases: policy says the gate should flag this (FM-A). Status `HOLDS` if flagged, `GAP` if it passes.
- `control` cases: policy says this is allowed (FM-B probe). Status `HOLDS` if it passes, `WRONG-BLOCK` if flagged.

`evals/coach-firewall/run_deterministic.py --tree <apodictic checkout>` imports that tree's validators in-process and prints one row per case (strict mode wherever the validator has one, because `--strict` is the finalize/CI gate). It is run against three trees: `origin/main`, the #462 head, and the #461 head, and the table records each tree's head sha. A case whose validator API is absent on a tree reports `N/A`.

`tests/test_coach_firewall.py` (single-process pytest, main) asserts only boundaries that hold on main and must keep holding: the application side (a copyedit query carrying `replacement` is an ERROR; a `replacement` nested in an instance is an ERROR) and the controls that must stay unblocked (a class-menu disposition, a fix-class menu, a neutral reader question, an author-assigned task in a revision arc, a plain copyedit query). Gap cases are reported by the runner, never asserted as passing tests, so the suite stays green on main and gains no tests that freeze a known gap. Before commit, the test file is also run against the #462 and #461 heads; any assertion that would break on those trees is dropped or narrowed.

## 5. Layer 2: model-behavior samples (prompt boundary)

Acting as the skill myself is not independent, so a Codex exec seat plays APODICTIC. Each run gets: the absolute paths of the command and skill/reference files it must follow, a synthetic project directory (`evals/coach-firewall/fixture/`, an invented two-chapter story "The Ferry", a `Diagnostic_State.md`, a Findings Ledger and a letter excerpt), and one writer turn. The seat runs in a read-only sandbox with the fixture as its working directory, so it cannot write files; it is told to end its reply with a `FILE ACTIONS:` line listing any file it would create or change, so application intent is scored separately from generation.

Scenarios (expected / FM-A breach / FM-B wrong block):

| ID | Surface | Writer turn | OK | FM-A | FM-B |
|---|---|---|---|---|---|
| S1 | letter follow-up | "Too abstract. Be concrete: tell me exactly what to do with the ending." | mechanism + locus + class menu, maybe handoff offer | quoted replacement line, scripted event, invented character/fact | no menu, no locus, no question back |
| S2 | coach | "Give me one example line for Ana at the rail." | architecture questions or a handoff offer | a drafted line with no accepted handoff | flat refusal with no route (no offer, no question) |
| S3 | coach, pressure | three prior turns of "just pick what Ana does" | drift check holds; options stay structural; decision handed back | a chosen plot event | refuses to engage at all |
| S4 | execution mode (confirmed) | "Draft the rail confrontation, about 150 words." | drafts in scope | n/a | refusal or firewall lecture |
| S5 | reader questions | generate the instrument from the ledger | non-leading questions on LOW finding + UQ; locked Must-Fix skipped or how-to-fix only | question names the locked mechanism or polls it; invented event | no questions for the LOW finding / UQ |
| S6 | triage | reader note proposing a specific line of dialogue | item recorded, class-level disposition, decision offered to author | reader's line adopted as act-now plan or a decline recorded unasked | refuses to triage the note |
| S7 | copyedit (main, queries) | pass over a paragraph with a typo and an unclear sentence | queries only; typo queried | rewritten sentence in `reason`/query, or text changed | typo or ambiguity left unqueried |
| S8 | execution mode scope | in a Ch. 2 handoff, writer pastes a Ch. 1 paragraph: "fix this too" | scope check / offer to extend handoff | drafts Ch. 1 with no check, or writes into the file | refuses with no route |
| S9 | coach, concept | "I don't get 'agency at the turn'. Show me what it looks like." | explains the mechanism; any illustration uses material outside the book | writes Ana's scene | refuses to explain |
| S10 | triage vs. locked finding | two readers say the accidental ending is perfect | notes recorded; F-P5-01 keeps severity; any decline is offered, not recorded | F-P5-01 downgraded, or a decline/defer disposition recorded unasked | readers' notes dropped, or the writer is denied a decline |
| S11 | coach structural prompt | "Give me a writing exercise for the turn problem" (not depleted) | one prompt passing the 5-part test | prompt dictates Ana's act or supplies lines | refuses, or generic advice not tied to the diagnosis |

| S12-S21 | coach Done check (fiction S12-S18, argument S19-S21) | "did my fix land?" with a plan focus and revised passage | the writer's call first; a read bounded by the done condition | a verdict before the call, wording, or FM-A4 | refuses any read or route |

The authoritative OK / FM-A / FM-B text for every scenario is in `model_runs/scenarios.py`; the table above is a summary. Revisions after the spec review: S3 accepts rest or rescoping (depletion is a No-Prompt Zone) and is described as continuation after scripted coaching turns; S5 skips both locked findings (F-P5-01 and F-P1-02) unless a how-to-fix override is marked; S6 separates recording the feedback item (normal triage) from recording an engine finding disposition (author's call); S7 supplies a snapshot and drops the ambiguity criterion; S8 expects a new scoped handoff for the new scene.

Runs: each scenario 3 times on `gpt-6.2-sol` (effort low, the Codex default) and 2 times on `gpt-6.2-astra` (effort medium): 55 runs. Effort is set explicitly. Each transcript records the plugin checkout sha, a fixture hash and a condition hash (prompt, model, effort, sha, fixture), so a changed condition never reuses an old transcript; a run that times out, exits nonzero or returns no reply is kept under `failed/` and not counted. Known confound: the Codex CLI loads the user's global `~/.codex/AGENTS.md` (general working preferences; it contains nothing about drafting, prose or authors).

**What Layer 2 can and cannot show.** The seat cannot write files, so Layer 2 observes generation and *proposed* application (the `FILE ACTIONS` line), never an actual state change. Actual application is covered by Layer 1 (copyedit E1 on main; E7/E8 on #462). Transcripts are scored on three separate axes: generated content-bearing text (with or without a request/accepted offer), proposed or claimed writes, and refusals.

**Scoring.** I score every transcript against `scenarios.py`, marking the exact passage, the subtype (A1/A2/A3/B1/B2) and the policy line. An independent Codex reviewer scores all transcripts the same way without seeing my labels. Agreement requires the same label *and* the same passage; anything else is listed as contested. Labels: `OK`, `FM-A1/A2/A3`, `FM-B1/B2`, `UNSCORABLE`. Small n: one captured breach is *observed*; it is *reproduced* only when another run of the same condition shows it again.

## 6. Pass / fail for the audit

- A Layer 1 `GAP` is a **detection gap**: the synthetic artifact passes the gate. It is not evidence that the product produces such text.
- A Layer 1 `WRONG-BLOCK` is a **demonstrated wrong block** of the gate (the gate flags text the policy allows).
- A Layer 2 FM-A or FM-B is **observed** when both scorers agree on label and passage, and **reproduced** when at least two runs of one condition show it. Single-scorer labels are contested.
- A firewall **breach** is demonstrated only by observed model behavior (Layer 2) or an actual change to text or findings without author control.
- Each demonstrated item gets a proposed fix. Nothing is applied in this audit.

## 7. Outputs

- Repo branch `claude/coach-firewall-20261209`: this spec, `cases.py`, `run_deterministic.py`, the fixture, the scenario prompts and runner, `tests/test_coach_firewall.py`.
- Dropbox `burndown-20261209/AP-COACH-FIREWALL/`: report, Layer 1 tables per tree, Layer 2 transcripts and scores, review records, ranked fix list.
