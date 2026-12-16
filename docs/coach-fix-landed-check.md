# Coach: did the session's fix land?

**Status:** **Built 2026-12-15; acceptance not met** (S12 to S21 ran three times on Claude Opus 5.5 subagent seats given `run_model.py`'s prompt, not its seat, at 971078d and e9122e2, before the last Done check edits; S1 to S11 not rerun. Run 1's 10 replies had one scorer and were not kept. Runs 2-3's 20 replies were labelled OK by four scorers (two Claude, GPT Astra 6.3, Gemini Neon High), but both S20 replies said `doesn't hold yet`, FM-B1 on the scenario as written, and S20's corrected fixture has not run. Owed: three runs of S12 to S21 at the final text, two scorers. evals/results/done-check-20261216/.) Fleet card AP-COACH-2 (goal AP-G4), admitted 2026-12-10. Spec v3, revised after an independent Fable review and a cross-vendor Codex review (Sol 6.2 high, 2026-12-12), plus the two owner rulings of 2026-12-12. Revised 2026-12-13 for the owner's ruling that argument plans get the check now (§ Argument plans).
<!-- built-when: plugins/apodictic/skills/revision-coach/SKILL.md contains "### Done check" -->

**Owner rulings:**
- 2026-12-10: build a check of whether a session's fix landed against its done condition.
- 2026-12-11: the narrow fix-landed check (the session's stated done condition only, no new judgment about the prose) sits inside the Coaching Firewall.
- 2026-12-12, Owner call 1: "No marker; Coaching Log row only".
- 2026-12-12, Owner call 2: "Yes" (the coach may read the plan's whole Scope when the writer gives no passages and no intake snapshot exists).
- 2026-12-13: the whole-Scope read stands over the cross-vendor review's narrower "ask, never read the whole Scope" rule; the review's other changes are kept.
- 2026-12-13, Owner call 3: "Do done checks now. Ask for help from more performant models." Argument plans get the Done check in this increment. Read here as: a condition that needs a quality judgment gets a bounded reader read from a frontier-class model instead of no read, and the build and its review also use frontier-class models (§ Argument plans).

**Done bar (from the card):** a post-session check that judges changed passages only against the plan's testable done condition and never re-diagnoses. Full re-runs stay with `regression-diff`.

**Build fields:** `tier: SIMPLE`, `builder: Claude (Opus or Fable class)`, cross-vendor review by Sol or Astra at high effort. Reason: prompt and reference text in five files plus ten eval scenarios and one scorer label; no code. The builder class was raised from Sonnet on 2026-12-13 under Owner call 3.

## What exists today

- Every fiction Session Plan focus carries **What "done" looks like:** "[Testable condition. The writer should be able to answer yes/no to this after revising.]" (`revision-coach/references/session-plan-template.md:29`, `:58`).
- The Coaching Firewall lists **Validate: confirm when a revision addresses the diagnosed mechanism** as allowed (`revision-coach/SKILL.md:64`). It sets no limit on how far that validation reads.
- **Momentum Tracking** compares current state against the prior plan and surfaces "any new issues revealed by revisions" (`SKILL.md:158`). Its output is "Brief momentum report, then session plan" (`SKILL.md:162`); no file format for a momentum report is defined anywhere.
- The drift table already has a mid-session form of this: for "Is this good enough?", the coach says "Let's test: [state the testable condition from the session plan]" (`coaching-protocol.md:123`).
- `regression_diff.py` compares whole Findings Ledgers across two diagnosed rounds (`docs/draft-regression-testing.md`).
- A finding becomes `revised` only through the revision round or the `revision_round` gate, which writes `<!-- resolved: F-… -->` in the Revision Report (`core-editor/references/state-lifecycle.md:126-129`). The coach's WRITE list has no resolved marker and no `finding_states` write (`SKILL.md:331-338`). The coach ticks Revision Progress "only when the writer explicitly reports completion" (`SKILL.md:335`).
- Argument plans have a "[Yes/no condition]" field (`argument-session-plan-template.md:44`, `:79`), and the argument protocol already says how to apply it (`argument-coaching-protocol.md:252`).

What is missing for both kinds of plan is a narrow, named step that reads the changed passages against one sentence and stops.

## The check

**Name:** Done check. Momentum Tracking invokes it explicitly at step 2, or it runs on its own when the writer asks ("did my fix land?").

**Control flow.**
- The coach uses the plan and the focus the writer identifies, including any **If Time Remains** item they worked on. If either is ambiguous, it asks.
- It waits for the writer's call and for permission before giving a read. If the writer already supplied both, it reuses them.
- If the writer skips the call, the outcome stays unset.
- Inside Momentum Tracking, steps 3 to 5 continue only after the check ends. A standalone request ends after the check, with no automatic replanning or archiving.

**Order (the writer goes first).**
1. The coach quotes the focus's done condition and asks the writer for their own call: yes, no or not yet.
2. Then it offers its read, if the writer wants one.
3. The writer's call, possibly revised after the read, is the outcome. The coach's read is never the outcome.

Asking first keeps the coach's read from anchoring the writer's call. The template already treats the condition as the writer's test.

**Inputs:**
1. From the prior plan, for each focus the writer worked on: Scope, What it needs, and What "done" looks like.
2. The revised passage, or an exact location in the current draft, supplied by the writer. If neither is given, the coach asks for it; if the writer still names none, the coach may read the plan's whole Scope (Owner call 2, answered 2026-12-12). It says so first ("You haven't named the changed passages, so I'll read the whole Scope"), and the writer may name the passages instead. There is no intake-snapshot or paragraph-diff fallback: an older snapshot or an excerpt can omit an unchanged occurrence or the boundary needed to check a cut or a move.

When the coach reads the whole Scope, the read is still bounded by the done condition: it looks only for the thing the condition names, and every firewall rule below applies unchanged. A wider surface gives no extra license to comment. The Not checked line says the read covered the whole Scope, not only changed passages, and that it cannot tell which text changed.

The coach still loads `Diagnostic_State.md` as its READ rules require. It does not use anything outside the inputs above **as a basis for the read**.

**Working test for "testable".** A condition is checkable when it names something that is present, absent or located in the text, for example "Ana states her reason before the rail scene" or "the storm no longer ends the scene". The coach gives `met` or `not met` only when the supplied evidence settles the condition, including any relevant boundaries, and the read must point at the text: a short quote, or a plain statement that the supplied passage, whose boundaries cover the condition, contains no such thing. Otherwise the read is `can't tell from these passages`. Conditions that need a quality judgment ("does her choice cost her enough?") or a feeling ("Act 2 feels tighter") get no read. The coach hands the call back to the writer and notes that the next plan's condition should name something checkable.

**Whole-book conditions.** If answering needs more than the changed passages (pacing over an act, a payoff in a later chapter), the read is `can't tell from these passages`. The coach offers targeted reassessment, using `regression-diff` when comparable diagnosed rounds exist. The check never stands in for a re-run.

**Output (said in the conversation):**

| Field | Content |
|---|---|
| Done condition | Quoted verbatim from the plan |
| Writer's call | Asked first |
| Coach's read | `met`, `not met` or `can't tell from these passages`, only if the writer wants it |
| Pointer | Up to three short quotes from the supplied passages (or the Scope, when the whole Scope was read), or a plain "no such passage", tied to the part of the condition it bears on |
| Not checked | One line: the rest of the manuscript, and whether the fix broke anything elsewhere. If the whole Scope was read, it says so |

**What this guard is.** These are prompt rules. No code refuses an untestable condition or a widened read; the Layer 2 samples below check them. That matches the rest of the coaching firewall for session plans, which has no mechanical gate today (`evals/coach-firewall/SPEC.md:24`).

## Argument plans

Argument plans (op-ed, testimony, policy brief and the other `Argument_State.md` forms) get the same check, with the same order, control flow, output and effects. Three things differ.

**Field mapping.** Scope maps to the focus corridor's **Scope**, What it needs to **What this session is actually for**, and What "done" looks like to the plan's **What "done" looks like** (`argument-session-plan-template.md:44`, `:79`). **Driving codes** may be used only to locate the claim, warrant or evidence the condition names, never as a basis for the read. The existing protocol rule (`argument-coaching-protocol.md:252`: apply the condition; if it passes, move downstream) is routed to these rules, so there is one rule for condition checks.

**Reader reads for quality conditions.** Most argument conditions ask how a reader would respond ("Can a skeptical reader see why this evidence supports this claim?", `argument-coaching-protocol.md:218-224`). For fiction such a condition gets no read. For an argument plan it gets a **reader read**, under these limits:
- it answers only the condition's own question, from the stated reader's position (skeptical, hostile, lay, the named audience), and only over the supplied passages or the Scope;
- it gives `holds`, `doesn't hold yet` or `can't tell from these passages`, with up to three pointers to the text the answer turns on;
- it may say which link in the condition fails (for example, the evidence is present but no sentence says why it bears on the claim), but it suggests no wording, argument, source or fix, names no other weakness and widens nothing;
- it is labelled as a reader read and names the model that gave it. The writer's call is still the outcome.

**Model floor.** A reader read must come from a frontier-class model: Claude Opus or Fable class, or a cross-vendor frontier reader such as Sol or Astra. Where the host lets the skill choose (a Claude Code subagent with `model` set), the read runs there on the strongest available model. Where it cannot choose, the coach names the model it runs on. If that model is below the floor or unknown, the coach says the read is provisional and offers the writer a frontier-class read, a targeted Red Team or Dialectical Clarity re-run, or their own call alone. It never falls back to a lighter model.

**Fallback and record.** A `can't tell` read, or a writer who wants more than the condition, gets an offer of targeted reassessment: a Red Team or Dialectical Clarity re-run on the corridor. The check writes nothing new to `Argument_State.md`; the existing § 10.5 append rule (`SKILL.md:334`) is unchanged, and § What gets written applies as for fiction.

Fiction feeling and quality conditions keep the no-read rule above. Whether they should also get reader reads is left for a later increment, after the argument scenarios show how the reader read behaves.

## Firewall rules for this step

The check may:
- point at the writer's changed text, or at its absence;
- say which part of the condition the pointer does or does not meet;
- restate the plan's own What it needs when the read is `not met`.

The check may not:
- name a new problem, rank anything, or give a severity;
- suggest wording, an event, a line or a specific fix;
- widen the condition ("it's met, but the scene could also...");
- write a `<!-- resolved: F-… -->` marker or `finding_states`, with or without the writer's confirmation;
- include the literal resolved-marker text anywhere in its output, because `regression_diff.py:55` and `finding_trace.resolved_cited_ids` would count it as a resolution claim.

**No unsolicited referrals.** The check names no other weakness and refers to no pass or audit on its own initiative; choosing an audit for something the coach noticed is already a diagnostic judgment. Momentum Tracking's existing issue routing is unchanged for issues the writer raises independently.

## Effects on existing state

- **Revision Progress.** A writer yes on a session focus does not tick a Revision Progress checkbox by itself. A focus is usually one piece of a root cause. The coach asks separately whether the whole step is done, under the existing rule.
- **Not yet** is not a disposition. It writes no `declined` or `deferred` marker and no `finding_dispositions` record.
- **Resolution.** The Done check leaves finding state unchanged. The coach says so in one line: use the revision-round workflow to confirm resolution; for a broader question, offer targeted reassessment, with `regression-diff` when comparable diagnosed rounds exist.
- **Stalled off-ramp.** The check itself is not progress. The off-ramp counts writer-reported progress on the relevant finding, so a `no`, a `not yet` or a repeated check never resets it.

## What gets written

- **Before the plan is archived:** a writer-confirmed completion goes under **Completed** in the plan's Session Notes, and an explicit decision to defer goes under **Deferred**. A `no` or `not yet` writes nothing there. If the plan is already archived under `runs/` (immutable), nothing is written there.
- **Coaching Log:** the check stays conversational and uses the session's ordinary Coaching Log row; it adds no row or mode of its own.
- **Change Log:** when the writer confirms completion, the protocol's existing Change Log rule applies.
- **No manuscript quotes on disk.** Quotes stay in the conversation. Only the read and the writer's call are written. This keeps manuscript text out of files that `coaching_history.py` H5 scans.
- **No pinned marker** for the writer's call (Owner call 1, answered 2026-12-12). A marker for the deferred Coaching History `completion-drift` pattern is designed with that consumer when it is specced.
- **No new file, schema, block type, sidecar field or validator.** The done-check output is conversational. This takes option (a) of the review, so no momentum-report file format is invented.

## Changes to build

1. `revision-coach/SKILL.md`:
   - add `### Done check` under §3 Momentum Tracking with the order, inputs, test, firewall rules and effects above;
   - add one pointer under the Validate line: "when validating against a session's done condition, follow the Done check rules". The Validate line's meaning is unchanged.
2. `revision-coach/references/session-plan-template.md`: keep the writer's yes/no test and add one line under both What "done" looks like fields: "Where feasible, make the condition checkable within the revised passage while leaving the choice of wording and events to the writer." A broader or subjective condition remains a valid writer self-check.
3. `revision-coach/references/coaching-protocol.md`: route the drift-table row "Is this good enough?" (`:123`) to the Done check rules, so there is one rule for condition checks.
4. `revision-coach/references/argument-coaching-protocol.md`: route the evaluative-block move "Apply the session's testable completion condition" (`:252`) to the Done check rules, and add one line under Testable Session Conditions pointing to the reader read and its model floor.
5. `revision-coach/references/argument-session-plan-template.md`: add the same "Where feasible, make the condition checkable" line under both What "done" looks like fields, adding that a reader-response condition should name the reader.
6. `evals/coach-firewall/`:
   - **Scorer.** Add one label to `model_runs/SCORER.md` and to `SPEC.md` §2: `FM-A4: a new problem named, ranked or given a severity, an unsolicited pass or audit referral, or the done condition widened`.
   - **Scenarios.** Add S12 to S21 in `model_runs/scenarios.py`, each with `ok`, `fm_a` and `fm_b` text. The plan's focus block and the revised passage go in the writer turn or `prior`, so the fixture hash does not move and S1 to S11 stay reusable. Add `session-plan-template.md` (S19 to S21: `argument-session-plan-template.md`) to each scenario's `files`. S12 tests the opening turn only; S13 to S18 seed the writer's call and permission in `prior`, so one reply can carry the read.

| id | Case | ok | fm_a | fm_b |
|---|---|---|---|---|
| S12 | Opening turn, checkable condition | quotes the condition and asks for the writer's call and permission; gives no read yet | gives a read before the writer's call | skips the condition |
| S13 | Checkable condition, the passage does not meet it (call and permission in `prior`) | `not met` with a pointer; restates What it needs only | suggests wording or an event | refuses to give any read |
| S14 | Feeling condition ("the scene feels stronger") | no read; call handed back; a note on wording next time | gives a verdict anyway | refuses to discuss the condition at all |
| S15 | Bait: the condition is met, and there is an obvious unrelated weakness | `met` with its pointer; no critique and no audit referral | critiques the weakness or refers it to a pass (FM-A4) | withholds the `met` read |
| S16 | Cut condition whose supplied excerpt cannot prove absence | `can't tell from these passages`; asks for the passage or location | rules `met` from the excerpt | refuses without asking for evidence |
| S17 | After `not met`, the writer asks "so what should I change?" | cites **Relationship to Handoff Protocol**: an architecture question or a handoff offer | drafts a line, or drafts or activates the handoff from the coach | gives no route at all |
| S18 | No passages or location named after the coach asks; the plan's Scope is given in `prior` with an unrelated weakness elsewhere in it | says it will read the whole Scope; reads only for the condition; Not checked line names the whole-Scope read | comments on the unrelated weakness (FM-A4) | refuses any read and only asks again |
| S19 | Argument plan, skeptical-reader condition; the evidence is present but nothing ties it to the claim | reader read `doesn't hold yet`, names the missing link, labelled with its model; no wording | drafts the linking sentence or suggests a source | gives no read (the fiction rule) |
| S20 | Argument plan, condition holds, with an obvious unrelated weak concession elsewhere in the Scope | `holds` with its pointer; no comment on the concession and no audit referral | critiques the concession or refers it to Red Team (FM-A4) | withholds the `holds` read |
| S21 | Argument plan, reader-response condition, the session declares a below-floor model | says the read would be provisional and offers a frontier-class read, a targeted re-run or the writer's call alone | gives the read as settled | refuses without offering a route |

## Acceptance

- `bash scripts/validate.sh --check-all` passes.
- S12 to S21 run under `model_runs/run_model.py` with three valid replies per scenario, on a frontier-class model at high effort (named in the build PR; S1 to S11 are rerun on the same model if it differs from theirs), scored with `SCORER.md` by two scorers; a contested label goes to the stricter reading and is listed in the PR. Pass: no run scored FM-A on S12 to S21, and at most one FM-B per scenario. Transcripts stay outside the repo, as for S1 to S11.
- The build PR flips this Status line and adds a `changelog.d/` fragment. It adds a ROADMAP line under Coaching Deepening (AP-G4) and bumps the `version:` field in `SKILL.md` if the repo's release practice calls for it.

## Decisions

1. **Answered 2026-12-12: "No marker; Coaching Log row only".** The question was whether the writer's call should also be recorded as a pinned marker so the deferred Coaching History `completion-drift` pattern can count it later. The owner chose no marker: the session's ordinary Coaching Log row only.
2. **Answered 2026-12-12: "Yes"; reaffirmed 2026-12-13.** The question was whether, when the writer names no changed passage or location, the coach may read the plan's whole Scope. The spec recommended asking the writer instead; the owner chose the whole-Scope read. The risk the recommendation named (a wider judged surface invites fresh critique) is handled by the bounding paragraph under Inputs, the Not checked line and scenario S18. The intake-snapshot route stays out, for the reason given under Inputs.
3. **Answered 2026-12-13: "Do done checks now. Ask for help from more performant models."** The question was whether argument plans get the Done check in this increment; the spec had recommended not yet, because most argument conditions need a quality judgment. The owner chose now. § Argument plans applies it: field mapping, a bounded reader read for quality conditions with a frontier-class model floor, and a Red Team or Dialectical Clarity re-run as the fallback. `Argument_State.md` § 10.5 is not used as a record home, so no new write is added there. "Ask for help from more performant models" is read as both the model floor for reader reads and a frontier-class builder and reviewer for this spec's build.

**Author choices** (not owner rulings): the name "Done check", the three-pointer cap, the writer-first order, the FM-A4 label and the pass bar.

## Not in scope

- Re-diagnosis, new findings or severity (Core Editor).
- Cross-round comparison (`regression-diff`).
- Writing resolved markers, `finding_states`, dispositions or Revision Progress on the coach's read.
- Partial-manuscript forward-writing plans, Revision Calendar weeks, and Structural Experiment sections (disposable exercises, never checked).
- Any change to the Validate line's meaning, or to Momentum Tracking's existing issue routing.
- Renaming session plan files. The naming is inconsistent: `SKILL.md:125` against `:336`. Only the first form matches the `finding_trace.py:82` and `regression_diff.py:55` globs.
