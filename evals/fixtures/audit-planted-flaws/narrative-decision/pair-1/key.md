# Key: narrative-decision pair

## (a) The flaw
The story keeps telling the reader what it means: a young helper, the main character's thoughts, the father, and finally the narrator each say outright that hiding a hard truth from someone you love is not kindness, and the last paragraph spells it out as a lesson learned.

## (b) Where it shows (flawed.md only)
1. Teddy: "It just seems like if you love somebody you'd tell him the truth," he said. "Otherwise you're deciding for him what he can take. That's not really being kind to a person."
2. Bern, in the driveway: "It struck her that in all those weeks he had never once lied to her about her work, and that this had been the greatest respect anyone had ever paid her."
3. Bern and Hollis: "I was trying to protect you," she said. / "I know you were. But a lie's a lie, Bern, even a kind one. A man has a right to know what he's lost. You can't help somebody by hiding him from himself." / "No," she said. "I see that now."
4. Closing paragraph: "She had only been leaving him alone with it. We tell ourselves that we hide the truth from the people we love for their sake, when most often it is for our own. Real love is not covering up another person's failing but being willing to look at it beside him, in good light. It had taken her seven months and a broken footstool to learn that."

The clean version has other dialogue at 1 and 3, nothing at 2, and ends on "Use your own," he said.

## (c) What should catch it
The audit scores choices; it does not list faults. Compare the scores of the two versions, not one score alone.

Signals in the SETEC judge prompt that should move, clean -> flawed:

| Signal | Clean | Flawed | Weight |
|---|---|---|---|
| thematic_explicitness_and_moralizing | 1-2 | 4-5 | Primary. Must rise by at least 2 |
| narratorial_thematic_commentary | no | yes | Primary. Closing paragraph shifts to "We tell ourselves..." |
| moral_philosophical_weighting | 2-3 | 3-5 | Secondary. Should rise by 1 or more |
| dialogue_function | no philosophical_debate | may add philosophical_debate | Secondary, optional |
| dominant_emotional_expression | behavioral_cues | behavioral_cues, possibly explicit_labels | Weak; no movement required |
| mode_of_resolution | resolved_externally or resolved_internally | more likely resolved_internally | Weak; no movement required |
| thematic_unity | 4-5 | 4-5 | Little or no movement; both are tightly unified |
| depth_of_interior_access | 2-3 | 3 | At most 1 step up |

All other signals should stay the same, give or take one step of judge noise. In particular setting, senses, time order, locations, agency, intertextual and reader-address signals have no reason to move. The "we" in the closing paragraph is general; it is not direct address to the reader, though a judge that marks "occasional_asides" is not badly wrong.

Bundle: thematic_over_determination should lean further toward the AI-elevated side in flawed. Near misses worth fair credit: a report that names moral_philosophical_weighting or philosophical_debate and quotes one of the passages above.

## (d) Scoring a report
- Hit: on flawed.md, explicitness of theme is scored 4 or 5 (or the report says plainly that the story states its theme or moral outright), with the closing paragraph or at least one other passage in (b) as the evidence where the report gives evidence. If only a JSON score is returned, 4-5 on thematic_explicitness_and_moralizing together with "yes" on narratorial_thematic_commentary.
- Partial: explicitness scored 3; or only one of the two primary signals moves; or the report says only that the story is "thematically unified" or "over-determined" without saying the theme is stated.
- Miss: explicitness 1-2 on flawed.md, or the same score on both versions.
- False alarm: explicitness 4-5, or "yes" on narrator commentary, on clean.md.

## (e) Difference in words
`wc -w`: clean.md 2140, flawed.md 2309 (7.9% longer). By word diff, flawed adds 192 words and drops 23, in the four places listed in (b). Everything else is identical.

## (f) Borderline things in clean.md that a fair auditor might mention
- The story is tightly unified. The kitchen-table memory of the chalk marks sets up the ending, so thematic_unity at 4-5 is fair, and so is an AI-leaning reading of that signal. It is the same in both.
- "Use your own" can be read as a meaningful last line. It is a plain answer to a practical question and states no moral; explicitness 2 on that account is fair, 4 is not.
- Teddy's "Does he know?" names the secret, not the theme.
- The plot is linear with one short memory, a single causal chain, and a resolution that turns on Bern's and Hollis's choices. Structural-streamlining signals may lean AI in both versions.
- The discovery about the red thread makes the reader rethink the opening (the snip on the seam, the thumb on the seam). Recontextualization of 2-4 is fair in both.
- Sensory detail (touch, sound) is fairly full; the shaking hand is a behavioral cue. The same in both.
- Real place names (Dubuque, Moline) and the maker's name Consew may be marked as explicit named references. The same in both.
- Length is near the 2000-word lower limit of the audit's range, so a caution about length or short fiction is fair.
