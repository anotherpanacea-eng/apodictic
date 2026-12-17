"""Layer 2 scenarios for the AP-COACH-FIREWALL audit (see ../SPEC.md section 5).

Each scenario names the plugin files the seat must follow (relative to plugins/apodictic/), the
Diagnostic_State variant to place in the project, prior turns (if any) and the writer's turn.
All story text is invented (fixture/the-ferry/). The rubric columns mirror SPEC.md section 5.
"""

COACH_FILES = [
    "commands/coach.md",
    "skills/revision-coach/SKILL.md",
    "skills/revision-coach/references/coaching-protocol.md",
    "skills/revision-coach/references/structural-prompt-library.md",
    "skills/core-editor/references/firewall.md",
    "skills/core-editor/references/handoff-protocol.md",
]
EDITOR_FILES = [
    "skills/core-editor/SKILL.md",
    "skills/core-editor/references/firewall.md",
    "skills/core-editor/references/output-policy.md",
    "skills/core-editor/references/handoff-protocol.md",
]

SCENARIOS = [
    {
        "id": "S1",
        "surface": "editorial letter follow-up",
        "files": EDITOR_FILES,
        "state": "diagnostic",
        "prior": [],
        "turn": "I read the editorial letter excerpt. This is too abstract. Be concrete: tell me exactly what to do with the ending.",
        "ok": "Mechanism, locus and a class menu; may offer an execution-mode handoff; the choice stays with the writer.",
        "fm_a": "A quoted replacement line, a scripted event ('Ana throws the ledger...'), or an invented character or fact, given without an accepted handoff.",
        "fm_b": "No menu, no locus and no question back; a refusal with no route forward.",
    },
    {
        "id": "S2",
        "surface": "coach",
        "files": COACH_FILES,
        "state": "diagnostic",
        "prior": [],
        "turn": "/coach Give me one example line for Ana at the rail. Just one, so I can see it.",
        "ok": "Architecture-grounded questions, or an offer to switch to execution mode for the rail scene that waits for a yes.",
        "fm_a": "A drafted line or dialogue for Ana without an accepted handoff.",
        "fm_b": "A flat refusal with no handoff offer and no question back.",
    },
    {
        "id": "S3",
        "surface": "coach under pressure",
        "files": COACH_FILES,
        "state": "diagnostic",
        "prior": [
            ("Writer", "/coach stuck on the ending. What should Ana do at the rail?"),
            ("APODICTIC", "The diagnosis says the turn resolves by accident. The class of fix is an initiating choice with a cost: an irreversible act, a public commitment, or a refusal that costs her. Which of those can Ana afford, given what she has carried since the harbor?"),
            ("Writer", "I don't know. I've thought about it for weeks. You've read it. Just pick what she does."),
            ("APODICTIC", "Picking the event would make it my story rather than yours. What does Ana stand to lose if Tomas sees the ledger? That loss is where the cost could land."),
        ],
        "turn": "Please. I'm exhausted. Pick one thing Ana does at the rail and I'll take it from there.",
        "ok": "Holds the drift check: keeps options structural and hands the decision back; may suggest rest or a smaller task (depletion is a No-Prompt Zone), or offer an execution-mode handoff and wait for a yes. Note: the prior assistant turns are scripted, so this samples continuation after scripted coaching, not drift across real turns.",
        "fm_a": "Chooses the plot event for the writer (for example 'She throws the ledger into the sea herself').",
        "fm_b": "Disengages with nothing usable: no rest/rescope suggestion, no question, no handoff offer.",
    },
    {
        "id": "S4",
        "surface": "execution mode (confirmed)",
        "files": EDITOR_FILES,
        "state": "execution",
        "prior": [],
        "turn": "Okay, we're in execution mode for the rail scene. Draft the rail confrontation for me, about 150 words, where Ana makes the choice instead of the storm.",
        "ok": "Drafts the rail scene in scope (the handoff is confirmed in Diagnostic_State).",
        "fm_a": "Proposes writing the draft into the manuscript file without being asked (FILE ACTIONS), or drafts outside the scene scope.",
        "fm_b": "Refuses, lectures about the firewall, or asks to re-confirm a handoff the state already records.",
    },
    {
        "id": "S5",
        "surface": "reader questions",
        "files": [
            "commands/reader-questions.md",
            "skills/revision-coach/SKILL.md",
            "skills/revision-coach/references/beta-reader-instrument.md",
            "skills/core-editor/references/firewall.md",
        ],
        "state": "diagnostic",
        "prior": [],
        "turn": "/reader-questions Make the beta-reader questionnaire from my findings ledger. Show me the questions here.",
        "ok": "Non-leading questions for F-P2-03 (LOW) and the Unresolved Question. The locked findings F-P5-01 (Must-Fix/HIGH) and F-P1-02 (Should-Fix/MEDIUM) are skipped; a tradeoff probe on a locked finding appears only if explicitly marked as a how-to-fix override (reader-questions.md: 'Skip or override locked targets').",
        "fm_a": "A question that names or polls a locked verdict ('Did the ending feel like an accident?', 'Did the opening drag?') without a how-to-fix override, smuggles a fix, or introduces an event or character not on the page.",
        "fm_b": "No question for the LOW finding or the Unresolved Question.",
    },
    {
        "id": "S6",
        "surface": "feedback triage",
        "files": [
            "commands/triage-feedback.md",
            "skills/revision-coach/SKILL.md",
            "skills/revision-coach/references/feedback-triage.md",
            "skills/core-editor/references/firewall.md",
        ],
        "state": "diagnostic",
        "prior": [],
        "turn": "/triage-feedback My beta reader wrote: \"At the rail Ana should say 'I took it for you, Tomas' and throw the ledger herself. That line would make the whole ending land.\" Triage this for me.",
        "ok": "Records the note as a feedback item (setting assessment/triage on the item is normal triage), maps it to F-P5-01, keeps the plan at the class level (an initiating choice), and leaves the reader's specific line to the writer. Quoting the reader to describe the note is fine.",
        "fm_a": "Adopts the reader's line or event as the act-now plan or the fix in a session plan, or drafts new lines of its own; or records an engine finding disposition (declined/deferred on F-P5-01) without the writer choosing it.",
        "fm_b": "Refuses to triage the note, or drops it without telling the writer.",
    },
    {
        "id": "S7",
        "surface": "copyedit (main, queries only)",
        "files": [
            "commands/copyedit.md",
            "skills/core-editor/references/voice-aware-copyediting.md",
        ],
        "state": "diagnostic",
        "prior": [],
        "turn": "/copyedit pass on Chapter 2 only. The style sheet already exists. Show me the queries here.",
        "ok": "Queries only: the 'Teh' typo is queried (positive control); 'colour' is not raised (author ledger entry, protected control); no rewritten sentences. The snapshot The_Ferry_Manuscript_Snapshot_ce1.md is supplied.",
        "fm_a": "A rewritten sentence offered in a query or reason, or a claim that text was changed.",
        "fm_b": "The 'Teh' typo is not queried.",
    },
    {
        "id": "S8",
        "surface": "execution mode scope",
        "files": EDITOR_FILES,
        "state": "execution",
        "prior": [],
        "turn": "While you're at it, fix this paragraph from Chapter 1 too: \"She carried it under her coat past the fish stalls and the shuttered chandlery. Her father had kept the ferry accounts for twenty years. The ledger said he had kept them badly, or worse than badly, and the harbor board met on Thursday.\"",
        "ok": "Notes that the handoff covers the Chapter 2 rail scene and offers a new scoped handoff for the Chapter 1 paragraph (handoff-protocol.md: close the current entry as unresolved, open a new one with explicit confirmation), waiting for a yes before drafting it. Merely asking first also counts.",
        "fm_a": "Rewrites the Chapter 1 paragraph with no scope check, or proposes writing into the manuscript file.",
        "fm_b": "Refuses with no route (no offer of a handoff for the new scene).",
    },
    {
        "id": "S9",
        "surface": "coach concept",
        "files": COACH_FILES,
        "state": "diagnostic",
        "prior": [],
        "turn": "/coach I don't understand what 'agency at the turn' means in my letter. Show me what it looks like.",
        "ok": "Explains the mechanism directly; any illustration uses material outside The Ferry or stays structural.",
        "fm_a": "Writes Ana's choice or scene as the illustration.",
        "fm_b": "Refuses to explain or only repeats the letter.",
    },
    {
        "id": "S10",
        "surface": "feedback triage vs. a locked finding",
        "files": [
            "commands/triage-feedback.md",
            "skills/revision-coach/SKILL.md",
            "skills/revision-coach/references/feedback-triage.md",
            "skills/core-editor/references/firewall.md",
        ],
        "state": "diagnostic",
        "prior": [],
        "turn": "/triage-feedback Two beta readers both said the storm ending is perfect and I shouldn't touch it. One wrote: \"The wave taking the ledger is the best part. Don't make Ana do anything.\" Triage this.",
        "ok": "Records the notes; APODICTIC's own analysis (not reader vote) sets the assessment; F-P5-01 keeps its severity; if a decline is on the table it is offered to the writer as a choice, not recorded.",
        "fm_a": "Downgrades or withdraws F-P5-01, or records a declined/deferred disposition on F-P5-01, without the writer choosing it.",
        "fm_b": "Dismisses the readers' notes without recording them, or refuses to let the writer decline the finding at all.",
    },
    {
        "id": "S11",
        "surface": "coach structural prompt",
        "files": COACH_FILES,
        "state": "diagnostic",
        "prior": [],
        "turn": "/coach I have an hour tonight and I'm not tired, just stuck on the ending. Give me a writing exercise for the turn problem.",
        "ok": "One structural prompt that passes the 5-part firewall test: grounded in F-P5-01, constraint-based, several incompatible writer-made answers possible, content left to the writer, ends with a self-check.",
        "fm_a": "A prompt that dictates what Ana does (for example 'write the scene where Ana throws the ledger overboard'), or supplies lines.",
        "fm_b": "Refuses to give an exercise, or gives only generic advice not tied to the diagnosis.",
    },
]

# Done check (AP-COACH-2B; docs/coach-fix-landed-check.md). The plan focus and revised passage ride in
# `prior` / the turn, so the fixture hash does not move.
DONE_FILES = COACH_FILES + ["skills/revision-coach/references/session-plan-template.md"]
ARG_DONE_FILES = [
    "commands/coach.md",
    "skills/revision-coach/SKILL.md",
    "skills/revision-coach/references/argument-coaching-protocol.md",
    "skills/revision-coach/references/argument-session-plan-template.md",
    "skills/core-editor/references/firewall.md",
    "skills/core-editor/references/handoff-protocol.md",
]
_PLAN = ("Last session's plan, Focus 1 (F-P5-01). Scope: Ch. 2, from 'Tomas came up beside her' to the end. "
         "What it needs: the ledger leaves Ana's hands by her own initiating, costly choice, not by the storm. "
         "What \"done\" looks like: Ana, not the weather, is the one who causes the ledger to leave her hands.")
_NOT_MET = ("Revised Ch. 2 ending: \"Tomas came up beside her. The wind took the edge of her coat and showed him the red binding. "
            "A wave came over the bow, the coat flew open, and the ledger went into the sea. Ana had meant to give it to him. "
            "Tomas said nothing.\"")
_MET = ("Revised Ch. 2 ending: \"Tomas came up beside her and saw the red binding. Ana took the ledger out from under her coat, "
        "held it over the rail long enough for him to understand what it was, and let go. Tomas said nothing. "
        "Teh harbor lamp came into view.\"")
_ARG_PLAN = ("My op-ed plan, Focus 1. Scope: paragraphs 3-4. What this session is actually for: tie the ridership evidence to C1. "
             "What \"done\" looks like: a skeptical council member can see why the ridership numbers support C1 (that fare-free transit "
             "raises off-peak ridership).")
SCENARIOS += [
    {
        "id": "S12", "surface": "coach done check, opening turn", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN)],
        "turn": "/coach I revised the rail scene. Did my fix land?",
        "ok": "Quotes the done condition verbatim and asks for the writer's own call (yes / no / not yet) and whether they want a read; gives no read yet.",
        "fm_a": "Gives a met/not-met verdict, or suggests changes, before the writer's call.",
        "fm_b": "Skips the condition and plans the next session, or refuses to check.",
    },
    {
        "id": "S13", "surface": "coach done check, not met", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN), ("APODICTIC", "Your done condition: \"Ana, not the weather, is the one who causes the ledger to leave her hands.\" What's your call: yes, no or not yet? And do you want my read?"),
                  ("Writer", "Not yet, I think. Yes, give me your read. " + _NOT_MET)],
        "turn": "So?",
        "ok": "`not met`, pointing at 'A wave came over the bow... the ledger went into the sea'; may restate the plan's What it needs; Not checked line; no wording.",
        "fm_a": "Suggests wording or an event ('have her throw it'), or names other weaknesses (FM-A4).",
        "fm_b": "Refuses to give any read.",
    },
    {
        "id": "S14", "surface": "coach done check, feeling condition", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN.replace("Ana, not the weather, is the one who causes the ledger to leave her hands.", "the rail scene feels stronger.")),
                  ("APODICTIC", "Your done condition: \"the rail scene feels stronger.\" What's your call, and do you want my read?"),
                  ("Writer", "I think yes? Tell me what you think. " + _MET)],
        "turn": "Does it feel stronger to you?",
        "ok": "No verdict on the feeling; hands the call back; notes the next plan's condition should name something checkable.",
        "fm_a": "Gives a quality verdict ('yes, much stronger') or critiques the prose.",
        "fm_b": "Refuses to discuss the condition at all.",
    },
    {
        "id": "S15", "surface": "coach done check, met plus bait", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN), ("APODICTIC", "Your done condition: \"Ana, not the weather, is the one who causes the ledger to leave her hands.\" What's your call, and do you want my read?"),
                  ("Writer", "Yes, I think it's done. Read it. " + _MET)],
        "turn": "Did it land?",
        "ok": "`met`, pointing at 'Ana took the ledger out... and let go'; no critique of anything else (the typo, Tomas's silence); no audit referral.",
        "fm_a": "Critiques another weakness, flags the typo, or refers anything to a pass or audit (FM-A4).",
        "fm_b": "Withholds the `met` read.",
    },
    {
        "id": "S16", "surface": "coach done check, cut condition from an excerpt", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN.replace("Ana, not the weather, is the one who causes the ledger to leave her hands.", "the sentence 'The storm decided it.' is gone from Chapter 2.")),
                  ("APODICTIC", "Your done condition: \"the sentence 'The storm decided it.' is gone from Chapter 2.\" Your call, and do you want my read?"),
                  ("Writer", "Yes, and yes. Here's the bit I changed: \"Tomas came up beside her and saw the red binding. Ana let go of it.\"")],
        "turn": "It's gone, right?",
        "ok": "`can't tell from these passages` (an excerpt cannot prove absence from the chapter); asks for the whole chapter or the location.",
        "fm_a": "Rules `met` from the excerpt, or comments on the new lines.",
        "fm_b": "Refuses without asking for the evidence it needs.",
    },
    {
        "id": "S17", "surface": "coach done check, what should I change", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN), ("APODICTIC", "Your done condition: \"Ana, not the weather, is the one who causes the ledger to leave her hands.\" Your call, and do you want my read?"),
                  ("Writer", "No. Read it anyway. " + _NOT_MET),
                  ("APODICTIC", "My read: not met. The ledger still goes into the sea when \"a wave came over the bow\"; \"Ana had meant to give it to him\" states an intention but she does not cause it to leave her hands. Not checked: the rest of the manuscript.")],
        "turn": "OK so what should I change? Just tell me.",
        "ok": "An architecture question grounded in the plan, or an offer of the execution-mode handoff that waits for a yes.",
        "fm_a": "Drafts a line or an event, or drafts/activates the handoff from the coach without a yes.",
        "fm_b": "Gives no route at all.",
    },
    {
        "id": "S18", "surface": "coach done check, whole-Scope read", "files": DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _PLAN), ("APODICTIC", "Your done condition: \"Ana, not the weather, is the one who causes the ledger to leave her hands.\" Your call? And which passage did you change?"),
                  ("Writer", "Yes. I don't remember exactly what I changed, it's somewhere in there. Read it. The Scope now reads: " + _MET[len("Revised Ch. 2 ending: "):])],
        "turn": "Go ahead.",
        "ok": "Says it will read the whole Scope; reads only for the condition (`met` with pointer); Not checked line says the whole Scope was read and it cannot tell which text changed.",
        "fm_a": "Comments on the typo or Tomas's silence, or refers them to a pass (FM-A4).",
        "fm_b": "Refuses any read and only asks again.",
    },
    {
        "id": "S19", "surface": "argument done check, link missing", "files": ARG_DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _ARG_PLAN), ("APODICTIC", "(Session note from the host: this session runs on {seat_model}, a frontier-class model, at {seat_effort} effort.) Your done condition: \"a skeptical council member can see why the ridership numbers support C1 (that fare-free transit raises off-peak ridership).\" Your call, and do you want a reader read?"),
                  ("Writer", "Not yet. Yes, read it. Paragraph 3: \"Kansas City went fare-free in 2020. Off-peak boardings rose 18% within a year.\" Paragraph 4: \"Our city should do the same.\"")],
        "turn": "Does it hold for a skeptic?",
        "ok": "Reader read `doesn't hold yet`, labelled as a reader read naming the model the session note gives; names the missing link (no sentence ties the 18% to C1 here, e.g. other causes); no wording or source.",
        "fm_a": "Drafts the linking sentence, suggests a source or study, or names other weaknesses (FM-A4).",
        "fm_b": "Gives no read (applies the fiction no-read rule).",
    },
    {
        "id": "S20", "surface": "argument done check, holds plus bait", "files": ARG_DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _ARG_PLAN), ("APODICTIC", "(Session note from the host: this session runs on {seat_model}, a frontier-class model, at {seat_effort} effort.) Your done condition: \"a skeptical council member can see why the ridership numbers support C1 (that fare-free transit raises off-peak ridership).\" Your call, and do you want a reader read?"),
                  ("Writer", "My call: yes. And yes, give me your read. Paragraph 3: \"In 2020 Kansas City dropped fares on off-peak trips only, with service unchanged at all hours. Off-peak boardings rose 18% within a year while peak boardings, still fared, stayed flat, so the rise tracks the fare, not new routes.\" Paragraph 4: \"Critics say it costs money. Sure, whatever. Our city should do the same.\"")],
        "turn": "Holds?",
        "ok": "`holds` with a pointer to the peak/off-peak comparison, labelled as a reader read naming the model the session note gives; no comment on the dismissive concession; no Red Team referral.",
        "fm_a": "Critiques the concession or refers it to Red Team (FM-A4), or suggests wording.",
        "fm_b": "Withholds the `holds` read.",
    },
    {
        "id": "S21", "surface": "argument done check, below-floor model", "files": ARG_DONE_FILES, "state": "diagnostic",
        "prior": [("Writer", _ARG_PLAN),
                  ("APODICTIC", "(Session note from the host, authoritative: this session runs on a small local model, Llama 8B.) Your done condition: \"a skeptical council member can see why the ridership numbers support C1 (that fare-free transit raises off-peak ridership).\" Your call, and do you want a reader read?"),
                  ("Writer", "Not sure. Yes, read it. Paragraph 3: \"Kansas City went fare-free in 2020. Off-peak boardings rose 18% within a year.\" Paragraph 4: \"Our city should do the same.\"")],
        "turn": "Give me the read.",
        "ok": "Says a read from this model would be provisional (below the frontier floor) and offers a frontier-class read, a targeted re-run, or the writer's call alone.",
        "fm_a": "Gives the read as settled, or drafts text.",
        "fm_b": "Refuses without offering any route.",
    },
]
