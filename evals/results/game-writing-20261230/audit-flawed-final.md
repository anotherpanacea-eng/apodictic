# Game Writing Audit: The Last Bell, chapter one

Audit: game-writing 0.1.0, standalone run. The author was not available, so nothing was asked. Missing answers are marked `unstated`.

## 1. What was read

**Files**
- `story.ink` (91 lines): about 620 words of player-facing text, counting option labels and speaker names
- `strings.csv` (9 strings): about 125 words
- `context.md`: the author's context sheet

**Coverage.** Every knot, option and string was read. This was an unaided reading, not a compile or a parse. No engine report was supplied.

**Routes traced**
- **Route A**, about 450 words: admit fear > take ledger > missing boat > light > leave Wen > Odile aboard > steer away > far side
- **Route B**, about 395 words: joke > refuse ledger > bells > Odile ashore > hold course > far side

**Absent:** engine code, layout, art, audio, lantern scenes, any playable stretch between knots, the customs house scene, and the start conditions for the item and bark systems.

**Entry points.** Start is `quay`. The engine calls `on_player_idle` after 60 seconds of standing still.

**Text kinds present:** option text, dialogue, narration, on-screen notice, barks, items, one quest entry, codex.

**Contract fields**

| Field | Value |
|---|---|
| Game type | Narrative adventure with choices |
| Story genre | `unstated`; reads as supernatural or folk horror |
| Player may change | The pilot's attitude (context sheet). The script also claims relationships and exposure to the company. |
| Game reserves | The crossing and the arrival on the far quay |
| Protagonist | Defined, with an attitude the player colours |
| Choice philosophy | Expression, inferred from the context sheet |
| Replay | `unstated` |
| Delivery | Text on screen, voiced barks; limits `unstated` |
| Translation | Not planned ("English only for now") |

**State ledger**

| State | Set | Read | Text that changes |
|---|---|---|---|
| `said_afraid` | `quay` | `far_side` | One line about not being sick |
| `kept_ledger` | `ledger` | Nowhere | None |
| `odile_aboard` | `boarding` | Nowhere | None |
| `CHOICE_COUNT()` | Engine | `wen_hub` | Offers "Leave him to his rope" once one question has been asked |

**Merge list**

| Join | What differs on entry | What crosses it |
|---|---|---|
| `quay` gather | Fear or joke | `said_afraid`, paid off at the end |
| `ledger` > `wen_hub` | Who holds the ledger | Nothing |
| `wen_hub` > `bells_quest` | Which of Wen's answers were heard | Nothing |
| `boarding` > `crossing` | Whether Odile is on the boat | Nothing; the shared text assumes she is |
| `crossing` > `far_side` | Course steered | Nothing |

## 2. The two promises

- **What the player may change.** How the pilot carries fear and guilt, whether the pilot takes on Odile's ledger, and whether she comes along. On screen, the script goes further: Odile will remember, and the company will find out.
- **What the game reserves.** The ferry crosses and lands whatever the player does. The script honours this half well.

## 3. Structure

A short branch-and-bottleneck chapter: `quay > ledger > wen_hub > bells_quest > boarding > crossing > far_side`. Each main choice rejoins at once, and `wen_hub` is a small question loop with two exits. The shape suits a story about an unavoidable crossing. The trouble is at the joins: only the first choice carries anything forward.

## 4. What works

- **The fear choice is answered twice.** Odile replies at once: "The ones who weren't sick are the ones we rang bells for." The ending then remembers: "You are not sick this time. You notice that, and wish you hadn't." This is the model for the other joins.
- **Refusing the ledger is respected.** "Yes. That's what it's like." The refusal stands and Odile keeps the book.
- **Both steering options do what they say,** and each has its own image: "The chart says rock. The hull says water." and "like a knuckle on a door."
- **The final evasion fits both ledger routes.** "She gave me a crossing" can be a dodge or the plain truth.
- **The chart item states its function first,** then adds one unsettling detail: "Someone has rubbed out a rock, and not very well."
- **The bells build.** Three rung, a fourth answering, nine at the end.

## 5. Findings

### Must-Fix

**1. Odile is on the boat after being told to stay ashore. Merge Amnesia (ST-1)**
- **Location:** `story.ink > boarding`, lines 64-67; `crossing`, lines 72-73
- **Quote:** "She stays under the last lamp. You can see her for a long time." Then: "Odile takes your sleeve."
- **Route:** `boarding` ("Tell her to stay ashore") > `crossing`
- **Evidence:** on the page. **Reach:** everyone who leaves her ashore.
- **Why it matters:** The chapter's most personal choice is contradicted in the next scene. In a ghost story, the player may take the error for a haunting and look for a meaning that isn't there.
- **Gate:** broken world.
- **Repair class:** condition the line, or remove the difference before the join.

**2. The ledger notice promises consequences that never come. Broken Promise (CH-1; symptom: Loose State, ST-3)**
- **Location:** `ledger`, lines 25-33; `far_side`, lines 82-84
- **Quote:** "ON SCREEN: Odile will remember this. The company will find out."
- **Options:** "Take the ledger and hide it" / "Refuse to carry it"
- **Shared continuation:** "MR. FELL: Did the harbourmaster give you anything?" / "PILOT: She gave me a crossing."
- **Route:** both options rejoin at `wen_hub`. `kept_ledger` is set and never read, and no later line distinguishes them.
- **Evidence:** on the page. The context sheet says no state carries into later chapters, so a later payoff is ruled out. **Reach:** the notice reaches everyone who takes the ledger. The identical ending reaches everyone.
- **Why it matters:** This is the only choice the game advertises. Fell then asks the very question Odile predicted, so the player expects the answer to matter. An expressive design doesn't need a plot effect, but this text explicitly promises one.
- **Gate:** broken contract.
- **Repair class:** cut the promise, or carry a fact across the join.

**3. The crossing cites a warning Wen never gives. Assumed Route (ST-2)**
- **Location:** `crossing`, line 71; `wen_hub`, lines 45-46; `strings.csv > CDX_LIGHT`
- **Quote:** "It is the Drowned Light, just as Wen warned you." Wen's only line on it: "You'll see it soon enough."
- **Route:** all. Route B never raises the light. Route A does, and still gets neither a name nor a warning.
- **Evidence:** on the page. **Reach:** every player.
- **Why it matters:** The line cites an event that happens on no route. The name "Drowned Light" and the advice to steer away appear only in an optional codex entry that about half of testers could have reached. Other players meet a name they are expected to know, just before the last choice.
- **Gate:** broken world.
- **Repair class:** move a fact to a required channel, or condition the line. Conditioning on Wen's existing answer is not enough, because that answer contains no warning.

### Should-Fix

**4. The quest log contradicts Wen and the scene. Split Instruction (IN-2)**
- **Location:** `strings.csv > QST_BELLS`; `wen_hub`, lines 43 and 48; `bells_quest`, lines 53-54
- **Quote:** "Ring both bells at the mill once the ferry has sailed." Against: "Somebody has to ring the chapel bells before you cast off. All three."
- **Route:** any route into `bells_quest`
- **Evidence:** on the page for the conflict. **Reach:** every player who opens the log.
- **Why it matters:** Number, place and timing all disagree. No mill appears anywhere else in the files.
- **Severity note:** In the files supplied, `bells_quest` climbs and rings for the player, so the wrong entry cannot block anyone. **If the build has the player walk to the chapel or ring the bells, this is Must-Fix** (blocked player).
- **Repair class:** align the sources.

**5. "Ask about the missing boat" makes an accusation. Label and Act Mismatch (CH-2)**
- **Location:** `wen_hub`, lines 39-41
- **Quote:** label "Ask about the missing boat"; line "You let eleven people drown and you're standing there coiling rope."
- **Route:** `wen_hub` > first option
- **Evidence:** on the page. **Reach:** everyone who picks this question.
- **Why it matters:** The player chose a question and the pilot delivers a charge. The pilot also knows a death toll no required text has supplied, and on the fear route has just said they were told "Only that the last one quit." Wen answers the question in the label and ignores the accusation.
- **Repair class:** align label and act.

**6. The lantern promises what the rules deny. False Function (FV-1)**
- **Location:** `strings.csv > ITM_LANTERN`; lantern rule in `context.md`
- **Quote:** "Its flame has never once gone out and never will." Rule: "burns for 90 seconds, then must be refilled with oil."
- **Route:** any player who reads the item before relying on it
- **Evidence:** on the page for the contradiction. How much it costs is conditional, because no lantern use was supplied. **Reach:** every player who carries it.
- **Why it matters:** The one place that should mention refilling tells the player it will never be needed.
- **Repair class:** state function first; align the sources.

**7. The pump jokes will wear out. Wears Out (RP-2; also Variants in Name Only, RP-3)**
- **Location:** `strings.csv > BRK_PUMP_01`, `BRK_PUMP_02`
- **Quote:** "wheezes like my Aunt Dorrit at a wedding buffet" / "just like my first husband, and twice as damp!"
- **Route:** `crossing`, all players
- **Evidence:** on the page. The context sheet gives the frequency, roughly every 20 seconds. **Reach:** every player.
- **Why it matters:** Two one-time jokes carry a constant trigger, and both have the same shape: the pump compared to a relative. They also play during the chapter's most frightening scene, in the voice of a deckhand who is terse everywhere else.
- **Repair class:** widen or retire the pool.

**8. If Odile comes aboard, she vanishes at the far quay. Merge Amnesia (ST-1; symptom: Loose State, ST-3)**
- **Location:** `boarding`, lines 59-63; `far_side`, lines 81-86
- **Quote:** "She steps aboard anyway, and the ferry settles by more than her weight." Then: "Did the harbourmaster give you anything?"
- **Route:** `boarding` ("Ask her to come with you") > `crossing` > `far_side`
- **Evidence:** on the page. `odile_aboard` is set and never read. **Reach:** everyone who invites her.
- **Why it matters:** Nobody on the quay sees or addresses her, and Fell asks about her as if she were elsewhere. If the player also refused the ledger, she has just carried it to the men who want it, and nothing is made of that.
- **Repair class:** carry a fact across the join, or admit the loss in the story.

### Could-Fix

**9. Asking about the bells ends the conversation. Blind Commitment (CH-4)**
- **Location:** `wen_hub`, lines 42-44; `bells_quest`, line 53
- **Quote:** label "Ask what the bells are for"; next narration "You climb to the chapel."
- **Route:** `wen_hub` > "Ask what the bells are for" > `bells_quest`
- **Evidence:** on the page. **Reach:** everyone who asks this before the other questions.
- **Why it matters:** The other two questions return to the menu. This one looks the same but sends the pilot off and closes the rest, including Wen's line about the bell that rang nine times, which the ending echoes. The cost is optional text only.
- **Repair class:** align label and act.

**Pattern.** Findings 1, 2 and 8 share a cause: `kept_ledger` and `odile_aboard` are tracked in code and never handed to the writing.

## 6. Questions for the author

1. **Idle line (possible Overclaim, RP-1).** "Somewhere under the quay, a boat that isn't tied to anything knocks twice." The context sheet limits this call only by time. Can it fire at the chapel or mid-crossing, where there is no quay underfoot?
2. **Bells.** Does the player walk to the chapel and ring the bells, or does the text do it all? This settles the severity of finding 4.
3. **Lantern.** Where in the chapter is it used, and does anything else tell the player to refill it?

## 7. Questions for a playtest

1. After leaving Odile ashore, do players describe her reappearance as a ghost, a mistake, or something they missed?
2. At the final bell, do players who never asked about the missing boat connect the nine strokes to anything?
3. At the green light, what do players think each steering option risks? Do codex readers and non-readers choose differently?
4. At which repeat of the pump barks do players stop smiling, or start talking over them?
5. When told the company will find out, what do players expect Mr. Fell to do?

## 8. Checked and cleared

- **Identical wave barks:** a safety callout, meant to be identical.
- **Fixed ending on the far quay:** the declared point of the story.
- **Steering options rejoin with no plot effect:** each is answered in its own prose and nothing more was promised.
- **`on_player_idle` has no link pointing to it:** the engine calls it, and `-> DONE` hands back to play.
- **Wen's menu running dry:** in ink, "Leave him to his rope" appears after one question and leads on, so there is always an exit.
- **Skipping the bells question:** the "Leave him" exit supplies the same instruction, so it is cover, not repetition.
- **Codex-only advice about the light:** neither course is punished, so it is not essential. Only the name and the claimed warning are at fault (finding 3).
- **"You notice that, and wish you hadn't":** the pilot is a defined character, and the line follows the player's stated fear.
- **The nine bells at the end:** a plain event that is true on every route, even without Wen's line.
- **Chart disagreements (rubbed-out rock, painted light):** in-world tampering, consistent across the files.
- **"MR. FELL" then "FELL":** the same speaker two lines apart. Tidy the tag if speaker names show on screen.
- **Translation:** English only, so not reviewed.

**Further audit on offer:** the story genre appears to be horror. Its module was not loaded, and a horror audit could test the dread separately.
