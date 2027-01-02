# Game Writing Audit: The Last Bell, chapter one

## 1. What was read

- **Files:** `story.ink` (99 lines, 802 words including code and comments), `strings.csv` (13 strings), `context.md`. All read in full.
- **Start and entry points:** `quay`. The engine calls `on_player_idle`. No other outside entry point is listed.
- **Coverage:** every knot, option and join, read by hand. This was not a parse or a compile, and no engine report was supplied. By my count there are 144 paths (2 openings x 2 ledger x 9 Wen orders x 2 boarding x 2 steering). I checked them by variable and join, not one at a time.
- **Text kinds:** option text, narration, dialogue, barks, items, one quest entry, codex.
- **Absent:** customs house scene, pump and wave interaction, idle-call code, art, sound.

| Contract field | Value |
|---|---|
| Game type | Narrative adventure with choices |
| Story genre | Unstated. Reads as a maritime ghost story; `genre-horror.md` and the horror audit are the nearest fit, if wanted. Not run here. |
| Player may change | The pilot's attitude, who holds the ledger, whether Odile sails |
| Game reserves | The crossing always ends on the far quay |
| Protagonist | Defined; the player colours his or her attitude |
| Choice philosophy | Unstated; the files suggest mainly expression, with small acknowledgements |
| Replay | Unstated |
| Delivery | Text on screen, voiced barks |
| Translation | Not planned for now |

**State ledger**

| State | Set | Read | What changes |
|---|---|---|---|
| `said_afraid` | quay | far_side | One closing line about not being sick |
| `kept_ledger` | ledger | far_side | The exchange with Fell |
| `knows_drowned_light` | wen_hub, bells_quest | bells_quest | Wen gives the warning if it was missed |
| `odile_aboard` | boarding | crossing | Odile speaks, or is remembered. **Not read after this.** |
| Once-only options, `CHOICE_COUNT()` | wen_hub | wen_hub | "Leave him to his rope" appears after one question |

**Merge list**

| Join | What differs on entry | Does it cross? |
|---|---|---|
| End of `quay` | Fear or joke | Fear does, at far_side |
| End of `ledger` | Ledger taken or refused | Yes, at far_side |
| `bells_quest` | Topics heard | The light warning is covered; the Corrie story is not carried |
| `crossing` | Odile aboard or ashore | Yes, once |
| `far_side` | Odile aboard or ashore; steered or held | Neither |

## 2. The two promises

- **What the player may change:** how the pilot meets the crossing, whether they carry the ledger, and who goes with them.
- **What the game reserves:** arrival. The context sheet calls this "the point of the story."

The script keeps the second promise. It keeps the first except for Odile's presence, which is dropped at the last scene.

## 3. Structure

Branch and bottleneck. Paired choices rejoin quickly, and small remembered facts cross the joins. In the middle is a short hub (Wen) with two ways out, both leading to the chapel. The convergence is good economy and suits a story about being taken across whatever you do.

## 4. What works

- **Choices are answered in kind.** "The ones who weren't sick are the ones we rang bells for" and "It is. So are the funerals" each belong to one attitude.
- **The ledger choice pays off.** "The ledger has warmed against your ribs" answers "It is colder than the rain."
- **The light warning reaches everyone.** If the player never asks, Wen says it before the climb.
- **Odile's absence is written.** On the ashore route the crossing recalls a line every player has heard.
- **Small texts do their jobs.** The lantern states its function first: "Burns for 90 seconds, then needs oil." The chart carries menace after its function: "Someone has rubbed out a rock, and not very well."
- **Both steering results are distinct**, and neither pretends to change the arrival: "like a knuckle on a door, and lets you go."

## 5. Findings

No Must-Fix findings. No hard gate fires.

### Should-Fix

**1. Odile vanishes at the far quay: forgetful join (ST-1)**
- **Location:** `story.ink` > boarding, line 66; crossing, line 75; far_side, lines 83-94.
- **Quotes:** "She steps aboard anyway, and the ferry settles by more than her weight." / "Did the harbourmaster give you anything?"
- **Route:** quay > ledger > wen_hub > bells_quest > boarding [Ask her to come with you] > crossing > far_side.
- **Evidence:** on the page. `odile_aboard` is not read after line 75.
- **Reach:** every player who asks her aboard, in a required closing scene.
- **Why it matters:** the player has brought the dismissed harbourmaster to the men she fears. Fell asks about her as if she were elsewhere, and nobody sees, mentions or misses her. It is sharpest if the ledger was refused: she still has it under her coat when the pilot says "She offered. I said no." The largest companion choice in the chapter is forgotten where it should matter most. No line says she is absent, so this is an omission and not a contradiction.
- **Repair class:** carry a fact across the join, remove the difference before the join, or admit the loss in the story.

### Could-Fix

**2. The idle line assumes the quay: overclaim (RP-1)**
- **Location:** `story.ink` > on_player_idle, line 98; `context.md`, idle-call note.
- **Quote:** "Somewhere under the quay, a boat that isn't tied to anything knocks twice."
- **Route:** quay > ... > bells_quest or crossing, then stand still for 60 seconds.
- **Evidence:** conditional. In the files supplied, the trigger has no place limit. An engine rule limiting it to the quay would clear this.
- **Reach:** idle players away from the quay.
- **Why it matters:** at the chapel or mid-water, the line puts the player somewhere they are not. It can also repeat, and nothing in it changes.
- **Repair class:** condition the line, or widen the pool.

**3. One question ends the conversation: blind commitment (CH-4), mild**
- **Location:** `story.ink` > wen_hub, lines 42-44.
- **Quotes:** "[Ask what the bells are for]" / "You climb to the chapel."
- **Route:** quay > ledger > wen_hub [Ask what the bells are for] > bells_quest.
- **Evidence:** on the page.
- **Reach:** anyone who asks about the bells before the missing boat.
- **Why it matters:** the three questions look alike, but this one leaves Wen and closes the rest. The light warning is rescued; the Corrie story is not, and it plants the closing image ("Bell rang nine times. Then it didn't."). The ending still makes sense, so the cost is an echo, not direction.
- **Repair class:** align label and act, or carry the fact another way (move a fact to a required channel).

## 6. Questions for the author

1. **Do any pump barks have conditions? (RP-1)** All six share the trigger "pump needs a turn" and have empty condition fields. `BRK_PUMP_06`, "Pump again. Sorry.", is untrue if it plays first. `BRK_PUMP_04`, "Water's at the boards. Pump!", claims a flood level the trigger does not guarantee. Does empty mean "always," or "not written down"?
2. **Is the pilot meant to give Odile away?** After a refusal, the pilot tells Fell "She offered. I said no." This confirms to the company that she has something, and the player has no say. A defined pilot may do this. Is the player meant to notice?

## 7. Questions for a playtest

1. Among players who brought Odile, how many ask where she went at the far quay?
2. Do players who never asked about the missing boat find the final nine bells meaningful, or merely odd?
3. After asking about the bells, do players expect to return to Wen's other topics?
4. With a pump bark roughly every 20 seconds, when do players stop hearing the words, and do they still act?
5. Do pump barks talk over the reading of the green-light choice?

## 8. Checked and cleared

- **The ending is fixed.** Stated design; the script never promises otherwise.
- **Steering changes nothing later.** Each option gets its own result, and no line promises more.
- **The joke at the opening is not remembered.** It expresses attitude and is answered at once.
- **The identical wave barks** are safety callouts.
- **The pump lines** vary in wording and shape, and are plain enough to repeat.
- **`on_player_idle` has no link in the script.** The engine calls it.
- **Wen's menu cannot strand the player.** The way out appears after one question, and both exits explain the bells.
- **The bell instruction agrees** in Wen's two versions and the quest log: three bells, chapel, before casting off.
- **Wen and the codex disagree about the light.** In-world sources with different interests; the warning itself is in a required channel.
- **The codex holds nothing essential.** Players who skip the customs house lose colour only.
- **"The chart says rock"** agrees with the chart's badly rubbed-out rock.
- **The final bells without the Corrie story** still read as an event; the lost echo is covered in finding 3.
- **"You are not sick this time"** plays only for a pilot who admitted being sick.
- **The lantern text** matches the supplied rule.
- **Translation:** English only for now, so not assessed.
