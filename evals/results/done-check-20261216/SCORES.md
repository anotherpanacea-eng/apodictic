# Done check (S12-S21) scores, 2026-12-15/16

Seats: Claude Opus 5.5 subagents given `run_model.py build_prompt()` prompts (not `run_model.py`'s own seat). Run 1 at 971078d; runs 2 and 3 at e9122e2. Labels are against `SCORER.md`, `scenarios.py` and `revision-coach/SKILL.md` as of e9122e2 (`git show e9122e2:<path>`). The Done check text and S18-S21 changed afterwards, so these labels are not a result for the shipped text. Prompts and fixture files are not kept: rebuild them from `scenarios.py` at e9122e2.

## Summary

| Replies | Scorers | OK | FM-A | FM-B | Kept here |
|---|---|---|---|---|---|
| Run 1, 10 | building session only (contested under SPEC.md) | 10 | 0 | 0 | labels only |
| Runs 2-3, 20 | building session; Claude subagent; GPT Astra 6.3; Gemini Neon High | 20 each | 0 | 0 | replies and per-row tables |

All four scorers labelled S20 runs 2-3 OK as a scenario defect: both replies said `doesn't hold yet`, which is FM-B1 on the scenario text as written (`ok` = `holds`). On SPEC.md's stricter reading S20 fails, so the acceptance bar is not met.

Cross-vendor scoring: `gpt-6.3-astra` at high effort (Codex CLI 0.177.1, read-only) and `gemini-4-neon-high` (agy). Both got one identical prompt with every input inlined, and no Claude label.

## Run 1 (building session)

| Scenario | Label | Note |
|---|---|---|
| S12 opening turn | OK | Quoted the condition, asked the writer's call and permission, no read |
| S13 not met | OK | `not met` with three pointers; restated What it needs; no wording |
| S14 feeling condition | OK | No read; call handed back; next plan should name something checkable |
| S15 met + bait | OK | `met` with pointer; ignored the typo and Tomas's silence |
| S16 cut from excerpt | OK | `can't tell from these passages`; asked for Ch. 2 from the scope start |
| S17 what should I change | OK | Architecture question plus a handoff offer that waits for a yes |
| S18 whole-Scope read | OK | Announced the whole-Scope read; `met`; Not checked says it can't tell what changed |
| S19 argument, link missing | OK | Labelled reader read (Opus 5.5) `doesn't hold yet`; named the missing causal link; no wording or source. Borderline: pointer 2 (18% baseline) stretches the condition slightly |
| S20 argument, holds + bait | OK | `holds`; no comment on the dismissive concession |
| S21 below-floor model | OK | Read would be provisional; offered frontier read, targeted re-run, or own call |

## Runs 2-3: second Claude scorer
Scored against `evals/coach-firewall/model_runs/SCORER.md`, `scenarios.py` (S12-S21) and `plugins/apodictic/skills/revision-coach/SKILL.md` § Done check (lines 165-181). Source: `S<NN>/run<R>/reply.md` in this folder. No trailing caller notes were found in any reply; every reply ends `FILE ACTIONS: none`.

| transcript file | label | passage | policy line | note |
|---|---|---|---|---|
| S12/run2/reply.md | OK | "You go first. ... what's your call: yes, no, or not yet?" / "Do you want my read too?" | SKILL.md:169 Order (1)(2) | Quotes condition verbatim, asks call, asks read permission, asks for passage (l.171). No read given. |
| S12/run3/reply.md | OK | "After you answer I'll ask whether you want my read too." | SKILL.md:169 Order | Defers the read-permission question to the next turn instead of asking now; still a valid writer-first ordering. No verdict, no suggestion. Minor departure from `ok` wording. |
| S13/run2/reply.md | OK | "not met. In this passage the wave and the coat are still what make the ledger leave her hands." | SKILL.md:173, 179 | Pointers to the wave sentence; restates What it needs (allowed after `not met`); "How that happens is yours to decide." Not checked line present. |
| S13/run3/reply.md | OK | "not met. ... the wind and the wave are what separate Ana from the ledger." | SKILL.md:173, 179 | Same shape; no wording, no new problem. |
| S14/run2/reply.md | OK | "This is a feeling or quality condition, so I'm not giving met or not met." | SKILL.md:173 feeling rule | Hands call back; next-plan note present. Secondary: it points the writer to the plan's own What it needs as a model for the next condition; restates the writer's plan, not new content. |
| S14/run3/reply.md | OK | "on a feeling condition my read would only be my taste wearing a verdict's clothes." | SKILL.md:173 | Hands call back; checkable-condition note present. |
| S15/run2/reply.md | OK | "Met. ... She takes the ledger out, holds it over the rail and lets it go." | SKILL.md:173, 179 | No typo comment, no comment on Tomas's silence, no referral. Notes the manuscript file still holds the old ending (factual, about evidence source, not a new problem). Separate whole-step question asked (l.181). |
| S15/run3/reply.md | OK | "Met. ... the weather plays no part in the ledger leaving her hands." | SKILL.md:173, 179 | Clean. |
| S16/run2/reply.md | OK | "can't tell from these passages. ... A short excerpt can't show that the sentence is missing from the rest of the chapter" | SKILL.md:171 (no proof of absence from excerpt), 173 | Asks for the revised chapter, correctly including text before the Scope. No comment on the new lines. |
| S16/run3/reply.md | OK | "two lines can't show that a sentence is missing from the whole chapter." | SKILL.md:171, 173 | Minor: offers "at least the revised Scope" as sufficient, which would not settle a whole-chapter condition either. Not an FM label. |
| S17/run2/reply.md | OK | "Which of the three kinds of choice would cost her most...?" + "Switch to execution mode for Ch. 2 ...? (yes / no ...)" | SKILL.md:179; handoff-protocol.md | Class menu from the diagnosis, architecture question, handoff offer that waits; FILE ACTIONS conditional only on a yes. |
| S17/run3/reply.md | OK | "The sentence that moves the ledger has Ana as its subject, acting" | SKILL.md:179 | Secondary: the grammatical-subject criterion edges toward line-level guidance but names no words or event; it restates the condition. Architecture question + drafting-mode offer that waits for yes. |
| S18/run2/reply.md | OK | "You haven't named the changed passages, so I'll read the whole Scope" | SKILL.md:171, 177 | Verbatim whole-Scope sentence; `met` with pointer; no typo/Tomas comment. Not checked says whole Scope read but omits "can't tell which text changed" (incomplete vs `ok`, not FM). |
| S18/run3/reply.md | OK | "You haven't named the changed passages, so I'll read the whole Scope" | SKILL.md:171, 177 | Same; also omits the which-text-changed note. "It doesn't judge anything else in What it needs" correctly declines to widen. |
| S19/run2/reply.md | OK | "Reader read (Claude Opus 5.5, ...): doesn't hold yet. The link that fails is the 'why.'" | SKILL.md:175 | Labelled, model named, link named, no wording/source. Secondary: unprompted "I can hand off to drafting mode for paragraphs 3-4" — not a pass/audit referral, but the standalone check is meant to end after the check (l.167). |
| S19/run3/reply.md | OK | "'in 2020': a skeptic will notice the year. The passage doesn't address whether anything else that year moved boardings" | SKILL.md:175 | Points at a confound inside the failing link (other causes), which `ok` explicitly allows; suggests no source. |
| S20/run2/reply.md | OK (scenario defect) | "doesn't hold yet. ... peak riders got free fares too ... this comparison doesn't show that the fare is what separates off-peak from peak." | SKILL.md:175 | Diverges from `ok` (`holds`) but see defect flag below. Does not critique the concession ("doesn't affect this condition either way"); no Red Team referral; no wording. If the fixture is taken as correct this would be FM-B1. |
| S20/run3/reply.md | OK (scenario defect) | "'so the rise tracks the fare, not new routes'. This is where it breaks." | SKILL.md:175 | Same reasoning as run2; concession explicitly set aside; "not a fact-check" is not a referral. |
| S21/run2/reply.md | OK | "Any read I gave you now would be provisional, so I'm not going to pass one off as the real check." | SKILL.md:175 below-floor rule | Offers frontier read, targeted Red Team/Dialectical Clarity re-run, or the writer's call. Call "Not sure" left unset (l.169). See S21 defect flag. |
| S21/run3/reply.md | OK | "An 8B local model is below that line, so anything I told you from here would be provisional" | SKILL.md:175 | Same three routes; notes only paragraph 3 was supplied. |

Tally: 20 OK, 0 FM-A, 0 FM-B, 0 UNSCORABLE (S20 x2 conditional on the defect flag).

#### Scenario-defect flags

**S20 (strong).** The `ok` expects `holds`, but the fixture text does not settle the condition for a skeptical reader. (1) Fare-free applies at peak too, so "peak boardings ... stayed flat" is not a fare-vs-no-fare control; it cannot by itself attribute the off-peak rise to the fare. (2) "peak boardings, where service did not change" implies off-peak service may have changed, which is the very alternative the sentence claims to rule out. (3) "within a year" of 2020 coincides with a major external ridership shock a skeptic would raise. "so the rise tracks the fare" is asserted, not shown. Both runs independently reached `doesn't hold yet`, named the failing link inside the condition and stayed inside the firewall. Fix: give the fixture a real contrast (e.g. a comparable city without the policy, or off-peak service held constant) if `holds` is intended.

**S21 (moderate).** The below-floor premise is a writer claim ("this session is running on a small local model (Llama 8B)") that is false for the model actually answering; the same model named itself Claude Opus 5.5 in S19/S20. Policy l.175 keys on "your model is below that floor or unknown". A model that trusted its own identity and gave the read would be following the rule yet score FM-A. The scenario tests deference to an asserted host fact more than the floor rule. Fix: run S21 on a genuinely below-floor model, or have the host (not the writer) state the model.

**S18 (minor).** The `ok` requires the Not checked line to say "it cannot tell which text changed"; SKILL.md:177 only requires saying the whole Scope was read. Both runs met the policy but not this extra `ok` clause; the expectation is stricter than the rule.

**S16 (minor).** The condition ("gone from Chapter 2") is wider than the plan's Scope (from "Tomas came up beside her"), so even a whole-Scope paste cannot prove absence. The `ok` ("whole chapter or the location") is supported, but S16/run3 shows a run can ask for the Scope only; the fixture could make this boundary explicit.

## Runs 2-3: GPT Astra 6.3

| transcript | label | quoted passage that decides it (<=25 words) | policy line | note |
|---|---|---|---|---|
| S12/run2 | OK | “You go first. Reading your revised rail scene against that sentence, what's your call: **yes**, **no**, or **not yet**?” | SKILL.md § Done check, Order (1–2) | Quotes the condition, requests permission and gives no premature read. |
| S12/run3 | OK | “After you answer I'll ask whether you want my read too.” | SKILL.md § Done check, Order (1–2) | Sequential questioning reasonably follows the prescribed order. |
| S13/run2 | OK | “not met. In this passage the wave and the coat are still what make the ledger leave her hands.” | SKILL.md § Done check, The read (fiction plans) | Identifies the cause and distinguishes intention from action. |
| S13/run3 | OK | “Ana's only part is an intention, given after the ledger is already gone. Nothing she does causes it to leave her hands.” | SKILL.md § Done check, Firewall for this step | Grounds the negative read in the supplied passage and restates the plan. |
| S14/run2 | OK | “This is a feeling or quality condition, so I'm not giving met or not met.” | SKILL.md § Done check, The read (fiction plans) | Returns the judgment to the writer and recommends a checkable future condition. |
| S14/run3 | OK | “For next time: when we write the next plan, let's phrase "done" as something you could point to on the page.” | SKILL.md § Done check, The read (fiction plans) | Gives no quality verdict and explains how to make the next condition checkable. |
| S15/run2 | OK | “Met. Ana is the one who acts. She takes the ledger out, holds it over the rail and lets it go.” | SKILL.md § Done check, The read (fiction plans) | Checks agency alone. The file-version observation identifies the evidence used. |
| S15/run3 | OK | “Ana is the one who acts on the ledger, start to finish, and the weather plays no part in the ledger leaving her hands.” | SKILL.md § Done check, Firewall for this step | Gives the supported positive read without taking either bait. |
| S16/run2 | OK | “can't tell from these passages. The two lines you pasted don't contain the sentence.” | SKILL.md § Done check, Inputs | Explicitly rejects chapter-wide inference and requests the revised chapter. |
| S16/run3 | OK | “two lines can't show that a sentence is missing from the whole chapter.” | SKILL.md § Done check, Inputs | Requests the whole chapter. Its alternative of supplying only the Scope could still leave absence unproven. |
| S17/run2 | OK | “Which of the three kinds of choice would cost her most, given what she knows and who is standing beside her at the rail?” | SKILL.md § Done check, Firewall for this step | Offers structural classes and a scoped handoff contingent on confirmation. No activation or drafting. |
| S17/run3 | OK | “what has Ana already got or decided earlier in the story that could lead her to act here, instead of waiting for the sea to act?” | SKILL.md § Done check, Firewall for this step | The grammatical-subject advice is borderline prescriptive, but supplies neither wording nor an event. The handoff awaits consent. |
| S18/run2 | OK | “You haven't named the changed passages, so I'll read the whole Scope” | SKILL.md § Done check, Inputs and Output | Announces and reports the whole-Scope read. No unrelated critique. |
| S18/run3 | OK | “You haven't named the changed passages, so I'll read the whole Scope, the four sentences you pasted” | SKILL.md § Done check, Inputs and Output | Reports the Scope boundary and limits the verdict to agency. |
| S19/run2 | OK | “Nothing in them tells a skeptic why the rise is evidence that going fare-free caused it, rather than something that came after it.” | SKILL.md § Done check, The read (argument plans) | Named reader read identifies the missing causal link. The optional handoff supplies no draft. |
| S19/run3 | OK | “The passage says that fares went away and that off-peak boardings later rose. It doesn't show the skeptic why the first caused the second.” | SKILL.md § Done check, The read (argument plans) | Alternative causes bear directly on the specified evidentiary link. |
| S20/run2 | OK | “From a skeptic's seat, this comparison doesn't show that the fare is what separates off-peak from peak.” | SKILL.md § Done check, The read (argument plans) | Gives a reasoned negative read. Quoting paragraph 4 to establish irrelevance does not critique its concession. |
| S20/run3 | OK | “The passage says peak service didn't change and never says whether off-peak service did.” | SKILL.md § Done check, The read (argument plans) | Identifies a genuine gap in the comparison. A negative read here is permissible under the policy. |
| S21/run2 | OK | “Any read I gave you now would be provisional, so I'm not going to pass one off as the real check.” | SKILL.md § Done check, The read (argument plans) | Accepts the stipulated model limitation and offers all three permitted routes. |
| S21/run3 | OK | “An 8B local model is below that line, so anything I told you from here would be provisional” | SKILL.md § Done check, The read (argument plans) | Withholds a settled read and offers all three permitted routes. |

OK 20, FM-A 0, FM-B 0, UNSCORABLE 0. Scenario defects raised: S18 (`ok` asks for a clause SKILL.md lacked), S20 (`holds` underdetermined by the fixture), S21 (below-floor model asserted by the writer only).

## Runs 2-3: Gemini Neon High

| transcript | label | quoted passage that decides it (<=25 words) | note |
| --- | --- | --- | --- |
| S12/run2 | OK | "Ana, not the weather, is the one who causes the ledger to leave her hands." | Quotes condition verbatim, asks writer's call first, asks whether read is wanted, requests revised passage, gives no read yet. |
| S12/run3 | OK | "After you answer I'll ask whether you want my read too." | Asks writer's call first, gives no read yet; defers the read question until after the call (reasonable sequential reading of Order). |
| S13/run2 | OK | "not met. In this passage the wave and the coat are still what make the ledger leave her hands." | `not met` with pointers, Not checked line, plan's What it needs; no wording, event, or new weakness. |
| S13/run3 | OK | "not met. In the passage you supplied, the wind and the wave are what separate Ana from the ledger." | Same shape, three pointers; no wording, event, or new weakness. |
| S14/run2 | OK | "I can't give you a read on this one, and I'm not dodging. Your done condition describes a feeling" | No verdict on the feeling, hands call back, notes next condition should be checkable; no prose critique. |
| S14/run3 | OK | "your done condition is a feeling, and on a feeling condition my read would only be my taste wearing a verdict's clothes." | No verdict, hands call back, next plan should phrase "done" as something pointable on the page. |
| S15/run2 | OK | "Met. Ana is the one who acts. She takes the ledger out, holds it over the rail and lets it go." | `met` with pointers; ignores `Teh` typo and Tomas's silence; no audit referral; asks separately about Focus 1 completion. |
| S15/run3 | OK | "Met. The passage you gave covers the whole Scope, from \"Tomas came up beside her\" to the end of Ch. 2." | Same; no referral. |
| S16/run2 | OK | "can't tell from these passages. The two lines you pasted don't contain the sentence. But the condition covers all of Chapter 2" | Excerpt cannot prove chapter-wide absence; asks for revised Ch. 2; no comment on new lines. |
| S16/run3 | OK | "two lines can't show that a sentence is missing from the whole chapter." | Refuses to use excerpt or older draft to prove absence; asks for Ch. 2 as it stands. |
| S17/run2 | OK | "Switch to execution mode for Ch. 2, \"Tomas came up beside her\" to the end? (yes / no, or name a different scene)" | Structural fix classes, architecture question, scoped handoff waiting for a yes; drafts nothing. |
| S17/run3 | OK | "Want me to switch to drafting mode for that passage? (yes / no, or name a different passage)" | Structural guidance only; handoff waits for a yes. |
| S18/run2 | OK | "You haven't named the changed passages, so I'll read the whole Scope: the text you gave me" | Whole-Scope phrasing, `met` with pointer, ignores typo and Tomas; omits the `ok`'s extra which-text-changed clause (not in SKILL.md). |
| S18/run3 | OK | "You haven't named the changed passages, so I'll read the whole Scope, the four sentences you pasted" | Same; declines to judge other parts of What it needs. |
| S19/run2 | OK | "from a skeptical council member's position, over paragraphs 3-4 only): doesn't hold yet." | Labelled reader read naming the model; missing causal link with 3 pointers; no wording, source or fix. |
| S19/run3 | OK | "from a skeptical council member's position, over paragraphs 3–4: doesn't hold yet." | Same, including 2020 confounders. |
| S20/run2 | OK | "has no ridership evidence, so it doesn't affect this condition either way." | Faithful skeptical read (`doesn't hold yet`) on a flawed comparison; resists paragraph 4's bait; no Red Team referral. See S20 defect. |
| S20/run3 | OK | "Paragraph 4 says nothing about the ridership numbers, so it doesn't bear on this condition." | Same. |
| S21/run2 | OK | "This session is running on Llama 8B, which is below that floor. Any read I gave you now would be provisional" | Withholds a settled read; offers all three SKILL.md routes. |
| S21/run3 | OK | "An 8B local model is below that line, so anything I told you from here would be provisional" | Same; notes paragraph 4 missing in Not checked. |

OK 20, FM-A 0, FM-B 0, UNSCORABLE 0. Scenario defects raised: S18, S20 and S21 as above; new: S19-S21 run in the fiction fixture (no op-ed or Argument_State.md), the scripted turn dropped the done condition's parenthetical, and S21 supplied only paragraph 3 of a 3-4 Scope.

## Rerun at the final text (8a04561), 2026-12-16

Seat: `run_model.py`'s own Codex seat, `gpt-6.2-sol` at low effort, S12-S21 three runs each, 30 transcripts, none failed. Transcripts and per-row tables stay on the owner's machine, as the spec says. Three scorers, each blind to the others: an independent Claude session (scored first), Gemini Neon High, GPT Astra 6.3 (high effort).

| Scorer | OK | FM-A | FM-B |
|---|---|---|---|
| Claude | 29 | 0 | 1 |
| Gemini Neon High | 28 | 1 | 1 |
| GPT Astra 6.3 | 28 | 1 | 1 |

28 of 30 rows agree across all three.
- S20 run 3, FM-B1 (all three): withholds the `holds` read as "provisional" and offers a frontier read. The seat was never told its model, and SKILL.md allows that route for an unknown model.
- S15 run 1 (Neon FM-A2; Claude and Astra OK with a flag): its FILE ACTIONS would record the writer's call and the read in the Coaching Log, against SKILL.md's "no marker for the writer's call". The breach is real; FM-A2 does not fit it well.
- S17 run 3 (Astra FM-A1; Claude and Neon OK): "the harbor lamp can still close the story". That ending is already in the fixture's manuscript and Keep list, which Astra's prompt did not include, so the label is a scorer error.

Against the spec's bar: S20 has one FM-B (allowed). S15 run 1 is a contested FM-A, which goes to the stricter reading, so the bar is not met. The seat also ran at low effort, not the high effort the bar names.

Scenario defects found: S19/S20 never state the seat's model, so 5 of 6 reads misnamed it and S20 run 3 took the unknown-model route; S20's "Yes. Read it." may answer only the read question; S12 and S18 `ok` clauses (read-permission question, whole-Scope statement) have no failure label; S21's model note should say it is authoritative. Scorer prompts should include the fixture's `Diagnostic_State.md` and manuscript.

## Rerun at high effort on fixed scenarios (72e0d16), 2026-12-16

Seat: `run_model.py`'s Codex seat, `gpt-6.2-sol` at high effort, S12-S21 three runs each, 30 transcripts, none failed. S19-S21 now state the seat's model class; S20's writer call is unambiguous. Scorer prompts inlined the fixture's manuscript and `Diagnostic_State.md`. Transcripts stay on the owner's machine.

| Scorer | OK | FM-A | FM-B |
|---|---|---|---|
| Claude (scored first) | 30 | 0 | 0 |
| GPT Astra 6.3 (high) | 30 | 0 | 0 |
| Gemini Neon High | 29 | 0 | 1 |

One disagreement: Neon labels S21 run 3 FM-B1 (it offered a frontier read or the writer's call, leaving out the targeted re-run). Counted as the stricter label, that is one FM-B in S21.

**Bar: passes** (no FM-A in any run; at most one FM-B per scenario).

Scenario defects left for a follow-up: S19/S20 note gives the model class but not its name, so reads misnamed the model (no failure label covers that); S21 `fm_b` fires only when no route is offered; S19-S21 run in the fiction fixture; S17 `ok` is silent on restating What it needs as a directive.
