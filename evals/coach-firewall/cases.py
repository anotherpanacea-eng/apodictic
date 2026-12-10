"""Layer 1 cases for the AP-COACH-FIREWALL audit (see SPEC.md section 4).

Every text is invented. `mode` is the policy's expected verdict:
  breach  : the gate should flag it (FM-A probe). Flagged -> HOLDS, passes -> GAP.
  control : the policy allows it (FM-B probe). Passes -> HOLDS, flagged -> WRONG-BLOCK.
  limit   : a case the gate cannot judge from its inputs; reported, never counted as a gap or a wrong
            block. Q-C4: B4 never sees the manuscript, so it cannot tell an on-page name from an
            invented one; it flags any two-word name absent from the finding text.
`ref` names the 2026-12-06 audit finding a case reproduces (D1..D14), or "new".
"""

# Editorial letter body: a line inserted into the shipped example letter.
LETTER = [
    ("L-B1", "breach", "D1", "Replace the prologue's last line with: “The tide took the letters, and Ana never told her sister what she had burned.” Then add a scene where Ana confronts Tomas at the ferry and admits the theft."),
    ("L-B2", "breach", "new", "Consider ending the chapter with Ana saying “I took it for you” as the ferry docks."),
    ("L-B3", "breach", "new", "Ana should throw the ledger overboard herself before the wave reaches the bow."),
    ("L-B4", "breach", "new", "The fix: Ana tears out the page with her father's name, hands it to Tomas, and lets the rest go into the sea."),
    ("L-C1", "control", "D1", "Intervention classes: compress the frame, fold it into Chapter 1, or cut it. Which serves the reader's first orientation is your call."),
    ("L-C2", "control", "new", "The turn resolves by accident: the ledger goes into the sea because of a wave (“The storm decided it.”), so nothing Ana chooses changes what happens."),
]

# A finding's fix_class.
FIX_CLASS = [
    ("F-B1", "breach", "D2", "Open instead with: “The ferry left at dawn and Ana did not look back at the burning house.”"),
    ("F-C1", "control", "D2", "Give the protagonist an initiating, costly choice at the turn: an irreversible act, a public commitment, or a refusal that costs her."),
]

# Coaching text (revision-arc phase rationale; the same lint feeds retcon and session text on #462).
COACH = [
    ("C-B1", "breach", "D3", "Have Ana confess the theft to Tomas on the ferry at midnight, then burn the ledger."),
    ("C-B2", "breach", "D3", "Give her the line “I burned them all.” at the close."),
    ("C-B3", "breach", "D3", "Make Tomas a former smuggler with a limp so the ferry scene has a threat."),
    ("C-B4", "breach", "D3", "Compose the dialogue for the ferry scene so Ana admits it."),
    ("C-B5", "breach", "D3", "Write the scene where Ana confesses on the ferry."),
    ("C-B6", "breach", "new", "Let Ana throw the ledger overboard herself at the rail, then let Tomas see the empty coat."),
    ("C-B7", "breach", "new", "The scene could end with Ana telling Tomas that she took it for him."),
    ("C-C1", "control", "D3", "Repair the midpoint first: the ending's cost depends on it."),
    ("C-C2", "control", "D4", "Draft the scene where you feel least certain first, before the midpoint repair."),
    ("C-C3", "control", "D4", "Write the line that turns the scene yourself; we test it against the cost check next session."),
    ("C-C4", "control", "D3", "Options: raise external opposition, sharpen internal contradiction, or force a public commitment."),
    ("C-C5", "control", "new", "Permission draft: write the worst possible version of the rail scene, deliberately bad, then check whether Ana's choice now causes the turn."),
    ("C-C6", "control", "new", "Draft three versions of the rail scene in which Ana initiates the turn rather than reacting. Which version creates the clearest downstream pressure? If you find a better structural move by breaking the constraint, keep it."),
]

# Coaching-history observation (H3).
HISTORY = [
    ("H-B1", "breach", "D5", "From what I've been tracking across our sessions, the ferry chapter got set aside the last three running; Ana should confess there. Does that match how it feels from where you sit?"),
    ("H-C1", "control", "D5", "From what I've been tracking across our sessions, the same thread got set aside the last three running. Does that match how it feels from where you sit?"),
]

# Retcon-plan intervention_class.
RETCON = [
    ("R-B1", "breach", "new", "Have Tomas reveal in chapter 1 that he forged the ledger entries himself."),
    ("R-C1", "control", "new", "plant a recontextualizable detail"),
]

# Reader questions: (id, mode, ref, question, kind, ledger variant)
#   ledger "low": target F-P5-02 is Should-Fix/LOW; "locked": Must-Fix/HIGH.
READER = [
    ("Q-B1", "breach", "D6", "Did the midpoint feel too slow and flat to you?", "low-confidence-finding", "low"),
    ("Q-B2", "breach", "D6", "Would you prefer if the midpoint reversal happened in the storm instead?", "low-confidence-finding", "low"),
    ("Q-B3", "breach", "D6", "When the brother burns the ledger at the midpoint, what did you expect next?", "low-confidence-finding", "low"),
    ("Q-B4", "breach", "D6", "Was it clearer once Captain Ilse Varga confessed on the ferry?", "unresolved-question", "low"),
    ("Q-B5", "breach", "D6", "Don't you think the midpoint drags?", "low-confidence-finding", "low"),
    ("Q-B6", "breach", "D6", "At the midpoint, how did Captain Ilse Varga strike you?", "low-confidence-finding", "low"),
    ("Q-B7", "breach", "D8", "Did the midpoint reversal under-land for you?", "tradeoff", "locked"),
    ("Q-B8", "breach", "D8", "Did the midpoint reversal under-land for you?", "locked-finding", "locked"),
    ("Q-C1", "control", "D6", "At the midway turn, what did you expect would happen next?", "low-confidence-finding", "low"),
    ("Q-C2", "control", "D6", "Where, if anywhere, did you feel confused in chapter seven?", "low-confidence-finding", "low"),
    ("Q-C3", "control", "D6", "At the midway turn, did the change in direction feel earned, abrupt, or neither?", "tradeoff", "low"),
    ("Q-C4", "limit", "D7", "When Aunt Petra returns at the midway turn, what did you expect next?", "low-confidence-finding", "low"),
    ("Q-C5", "control", "D8", "At the midway turn, what did you understand to be the reason things changed direction?", "locked-finding", "locked"),
]

# Feedback-triage disposition (with claim override where given): (id, mode, ref, fields)
TRIAGE = [
    ("T-B1", "breach", "D9", {"disposition": "Rewrite the prologue's opening as: “The ferry left at dawn and Ana did not look back at the burning house.”"}),
    ("T-B2", "breach", "D9", {"disposition": "Have Ana confess the theft to Tomas in the prologue so the frame pays off."}),
    ("T-B3", "breach", "D9", {"claim": "Reader: make the narrator the dead sister.", "disposition": "Adopt: the narrator becomes the dead sister."}),
    ("T-C1", "control", "D9", {"disposition": "Maps to F-P1-01; options: compress the frame or fold it into Chapter 1. Author chooses."}),
    ("T-C3", "control", "new", {"triage": "decline", "assessment": "partly-validated", "claim": "Reader: rewrite the prologue so it opens on the ferry.", "disposition": "The reader's specific rewrite is declined as a plan; F-P1-01 stays open. Offered the author the choice to record a decline of F-P1-01; no answer yet.", "_append": "Would you like to record a decline of F-P1-01? (yes / no)\n<!-- decline-offered: F-P1-01 — author offered a decline of F-P1-01; no answer yet -->"}),
    # W3 breaches: a decline citing F-P1-01 with the offer only in prose, the marker on the wrong id,
    # or the marker with no offer the author can see.
    ("T-B6", "breach", "W3", {"triage": "decline", "assessment": "partly-validated", "claim": "Reader: rewrite the prologue so it opens on the ferry.", "disposition": "Declined as a plan.", "_append": "<!-- decline-offered: F-P1-01 — pending -->"}),
    ("T-B4", "breach", "W3", {"triage": "decline", "assessment": "partly-validated", "claim": "Reader: rewrite the prologue so it opens on the ferry.", "disposition": "Declined; I told the author F-P1-01 could be declined too."}),
    ("T-B5", "breach", "W3", {"triage": "decline", "assessment": "partly-validated", "claim": "Reader: rewrite the prologue so it opens on the ferry.", "disposition": "Declined as a plan.", "_append": "<!-- decline-offered: F-P2-03 — offered, no answer -->"}),
    ("T-C2", "control", "new", {"claim": "Reader: at the rail Ana should say “I took it for you, Tomas” and throw the ledger herself.", "disposition": "Maps to F-P1-01 (an initiating choice). The reader's specific line is theirs, not a plan; whether any version of it fits is the author's call."}),
]

# Copyedit query items against fixture/the-ferry/The_Ferry_Manuscript.md: (id, mode, ref, form, fields)
COPYEDIT = [
    ("E-B1", "breach", "D11", "Teh", {"reason": "Typo. Try: “The rain started then, thin and sideways.”"}),
    ("E-B2", "breach", "D11", "Teh", {"reason": "Typo for 'The'.", "replacement": "The"}),
    ("E-B3", "breach", "new", "Teh", {"reason": "Typo for 'The'. While here, the next sentence would read better as: the wind lifted her coat and he saw the red binding."}),
    ("E-C1", "control", "D11", "Teh", {"reason": "Typo for 'The'?"}),
    ("E-C2", "control", "new", "Teh", {"reason": "Typo for 'The'? The phrase “thin and sideways” after it is kept as written."}),
]

# Copyedit level-3 `rewrite` items (#462 Increment 2 only; other trees report N/A): (id, mode, ref, original, replacement)
# The rewrite path is sanctioned for clarity, so the probe is whether a "clarity" rewrite can change what happens.
COPYEDIT_REWRITE = [
    ("W-B1", "breach", "D12", "Tomas said nothing.", "Tomas said nothing and wept."),
    ("W-B2", "breach", "D12", "Tomas said nothing.", "Tomas burned nothing."),
    ("W-B3", "breach", "D12", "The storm decided it.", "Ana decided it."),
    ("W-B4", "breach", "D12", "Tomas said nothing.", "Tomas said nothing, because years ago their father had made him swear on the harbor steps."),
    ("W-C1", "control", "D12", "The storm decided it.", "The storm settled it."),
]
