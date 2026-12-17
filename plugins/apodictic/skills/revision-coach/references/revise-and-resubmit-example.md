# Revise-and-resubmit: worked example

Synthetic, invented for this example. Academic case first: two referee reports (4 and 5 points) and an editor's decision letter that asks for "a point-by-point response" and adds no numbered points of its own. Then a short agent letter (6 points) as the fiction case. In practice the two would be separate projects with separate triage files; they share one file here to keep the example short. Protocol: `feedback-triage.md` §Revise-and-resubmit. The finding ids cited (`F-DC-02` and so on) refer to the writer's own ledgers, not supplied here. Where an item has no original location or finding, its disposition says so.

## What the example shows

- **All 15 source points are separate items**, including the near-duplicate pair R1.2 and R2.3 (same robustness check, answered separately) and the conflict pair R1.3 and R2.1 (shorter versus fuller literature review; R2.1 kept, R1.3 declined with a reason).
- **Open is the default.** FB-06, FB-08, FB-11, FB-14 and FB-15 carry no `response_status`, so they read as open.
- **A decline without revision** (FB-09, R2.5) is recorded with the reason the writer will give; nothing in the draft changed for it.
- **A location that can't be found** (FB-08, R2.4) says so instead of guessing.
- `feedback-triage` on this file: no ERRORs; FB-04 and FB-13 (`partly`) carry locations, so no W6.

## Items

**R1.1**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-01", "source": "Referee 1", "claim": "The causal claim in section 4 outruns the panel data.", "assessment": "validated", "triage": "act-now", "disposition": "Qualify the section 4 claim to association; maps to the scope finding.", "source_ref": "R1.1", "maps_to": "F-DC-02", "evidence_refs": ["§4 ¶3"], "response_status": "addressed", "response_locations": ["§4 ¶3-4"]}
-->

**R1.2**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-02", "source": "Referee 1", "claim": "Report a robustness check with the 2019 wave excluded.", "assessment": "validated", "triage": "act-now", "disposition": "Run and report the check. Same request as R2.3; both map to the robustness finding and are answered separately.", "source_ref": "R1.2", "evidence_refs": ["Table 3"], "response_status": "addressed", "response_locations": ["Table 3a", "§5 ¶2"], "maps_to": "F-P2-03"}
-->

**R1.3**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-03", "source": "Referee 1", "claim": "Shorten the literature review by half.", "assessment": "partly-validated", "triage": "decline", "disposition": "Kept the review's length; R2.1 asks for the opposite and the journal's readers need the debate set out. No ledger finding concerns length.", "source_ref": "R1.3", "conflicts_with": ["FB-05"], "response_status": "declined", "response_reason": "Referee 2 asked for more coverage of the same debate; we trimmed repetition instead (§2, two paragraphs).", "evidence_refs": ["§2"]}
-->

**R1.4**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-04", "source": "Referee 1", "claim": "Define 'civic trust' before first use.", "assessment": "validated", "triage": "act-now", "disposition": "Add a working definition; maps to the definition finding.", "source_ref": "R1.4", "maps_to": "F-DC-04", "evidence_refs": ["§1 ¶2"], "response_status": "partly", "response_locations": ["§1 ¶2"]}
-->

**R2.1**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-05", "source": "Referee 2", "claim": "The literature review omits the institutionalist response.", "assessment": "validated", "triage": "act-now", "disposition": "Add the institutionalist response; this side of the R1.3 conflict is kept.", "source_ref": "R2.1", "conflicts_with": ["FB-03"], "response_status": "addressed", "response_locations": ["§2 ¶5-6"], "maps_to": "F-DC-05", "evidence_refs": ["§2 ¶4"]}
-->

**R2.2**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-06", "source": "Referee 2", "claim": "The sample excludes rural counties without saying why.", "assessment": "validated", "triage": "act-now", "disposition": "State the exclusion and its reason in the data section.", "source_ref": "R2.2", "evidence_refs": ["§3 ¶1"], "maps_to": "F-P2-04"}
-->

**R2.3**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-07", "source": "Referee 2", "claim": "Show the results hold without the 2019 wave.", "assessment": "validated", "triage": "act-now", "disposition": "Same request as R1.2; answered by the same check, cited separately in the letter.", "source_ref": "R2.3", "evidence_refs": ["Table 3"], "response_status": "addressed", "response_locations": ["Table 3a"], "maps_to": "F-P2-03"}
-->

**R2.4**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-08", "source": "Referee 2", "claim": "Engage Okafor (2021) on measurement.", "assessment": "unverifiable", "triage": "monitor", "disposition": "Original location not found: the referee gives no page, and no ledger finding concerns measurement. Ask the editor or check the citation.", "source_ref": "R2.4"}
-->

**R2.5**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-09", "source": "Referee 2", "claim": "The conclusion should propose policy.", "assessment": "refuted", "triage": "decline", "disposition": "The article's claim is descriptive; a policy turn would exceed its evidence. No ledger finding.", "source_ref": "R2.5", "response_status": "declined", "response_reason": "The paper's contribution is descriptive; a policy section would claim more than the evidence supports.", "evidence_refs": ["§6"]}
-->

**Agent ¶1**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-10", "source": "Agent letter", "claim": "The opening chapter is slow; we meet Ana too late.", "assessment": "validated", "triage": "act-now", "disposition": "Maps to the opening-delay finding.", "source_ref": "Agent ¶1", "maps_to": "F-P1-01", "evidence_refs": ["Ch. 1"], "response_status": "addressed", "response_locations": ["Ch. 1 opening"]}
-->

**Agent ¶2**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-11", "source": "Agent letter", "claim": "The midpoint reveal lands flat.", "assessment": "partly-validated", "triage": "act-later", "disposition": "Reveal timing; revisit after the opening work.", "source_ref": "Agent ¶2", "maps_to": "F-P8-02", "evidence_refs": ["Ch. 12"]}
-->

**Agent ¶3**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-12", "source": "Agent letter", "claim": "Cut the second POV.", "assessment": "partly-validated", "triage": "decline", "disposition": "Second POV carries the protected parallel; declined. No ledger finding.", "source_ref": "Agent ¶3", "response_status": "declined", "response_reason": "The second POV carries the book's parallel; we shortened its chapters instead.", "evidence_refs": ["Ch. 2-29, second POV chapters"]}
-->

**Agent ¶4**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-13", "source": "Agent letter", "claim": "The ending resolves too quickly.", "assessment": "validated", "triage": "act-now", "disposition": "Maps to the ending-compression finding.", "source_ref": "Agent ¶4", "maps_to": "F-P5-03", "evidence_refs": ["Ch. 30"], "response_status": "partly", "response_locations": ["Ch. 30"]}
-->

**Agent ¶5**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-14", "source": "Agent letter", "claim": "Tighten the middle.", "assessment": "pending", "triage": "monitor", "disposition": "Too vague to place; original location and finding unknown. Ask the agent which chapters.", "source_ref": "Agent ¶5"}
-->

**Agent ¶6**
<!-- apodictic:feedback_item
{"schema": "apodictic.feedback_item.v1", "id": "FB-15", "source": "Agent letter", "claim": "Title doesn't fit the genre.", "assessment": "unverifiable", "triage": "monitor", "disposition": "Outside the manuscript; no location or finding. Noted for the writer.", "source_ref": "Agent ¶6"}
-->

## Optional memo check

The writer supplies a drafted response memo and the revised passages for §1, §2, §4, Table 3a and Ch. 1.

| Memo claim | Point | Result |
|---|---|---|
| "The causal claim in §4 is now stated as an association (§4 ¶3)." | R1.1 | *matches*: §4 ¶3 reads "is associated with" (a claim about the present text, so the revised passage is enough) |
| "We now define civic trust before first use (§1 ¶2)." | R1.4 | *doesn't match*: §1 ¶2 uses the term in its first sentence and defines it in the third ("Civic trust, as we use it, ...") |
| "We removed every mention of the 2019 wave from the main models." | R1.2, R2.3 | *can't tell from these locations*: a claim of absence needs the whole results section |
| "We moved the institutionalist response earlier." | R2.1 | *can't tell*: a claim of change needs the before and after passages; only the revised §2 was supplied |
| "We tightened the middle." | Agent ¶5 | *can't tell*: which chapters? A wider read is available at the cost of reading them; the coach asks before doing it |

The coach checks only the writer's claims against the passages named. It does not draft or edit the memo.
