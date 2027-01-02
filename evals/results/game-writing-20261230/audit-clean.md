# Game Writing Audit: The Last Bell, chapter one

**Verdict:** a sound chapter. No hard gate fires. One gap deserves work: the far quay forgets that Odile may have crossed with you. The rest is small.

## 1. What was read

- **Files:** `story.ink` (99 lines), `strings.csv` (13 strings), `context.md`. All read in full.
- **Method:** traced by hand. The script was not compiled and no engine report was supplied.
- **Start and outside entry:** `quay`; the engine calls `on_player_idle`.
- **Length:** about 800 words in `story.ink`, code and comments included. Playthrough length was not counted.
- **Text kinds:** option text, dialogue, narration, barks, items, one quest entry, two codex entries. No cutscene or interface text.
- **Absent:** engine code, bark selection rules, later chapters, art and sound.

**Routes traced**

| Route | Choices |
|---|---|
| A | afraid > take ledger > ask boat > ask light > ask bells > Odile aboard > steer away |
| B | joke > refuse ledger > ask bells at once > Odile ashore > hold course |
| C | joke > refuse ledger > ask boat > leave Wen > Odile aboard > steer away |

All other options were read, and their joins checked.

**State ledger**

| Variable | Set | Read | What changes |
|---|---|---|---|
| `said_afraid` | `quay` | `far_side` | The "not sick this time" line |
| `kept_ledger` | `ledger` | `far_side` | The whole exchange with Fell |
| `knows_drowned_light` | `wen_hub`, `bells_quest` | `bells_quest` | Wen's warning, if not yet heard |
| `odile_aboard` | `boarding` | `crossing` only | One line at the green light |

`CHOICE_COUNT()` also holds back "Leave him to his rope" until one question has been asked.

**Merge list**

| Join | What differs on entry | Crosses the join? |
|---|---|---|
| End of `quay` | Fear or joke | Yes |
| End of `ledger` | Took or refused | Yes |
| `bells_quest` | Which questions were asked | Light: yes. The Corrie: no |
| `crossing` | Odile aboard or ashore | Yes, once; lost at `far_side` |
| `far_side` | Steered or held | No |

**Contract fields:** narrative adventure; story genre unstated (it reads as maritime ghost story); defined protagonist; expressive choices; mixed delivery; replay unstated; translation not planned for now.

## 2. The two promises

- **The player may change:** the pilot's attitude, whether the ledger is carried, who comes along, how the green light is met.
- **The game reserves:** the crossing and the arrival. The context sheet says this is the point, and Odile's "Then you're in it now, same as me" suits it.

## 3. Structure

A short branch-and-bottleneck chain with one question hub. Every branch rejoins within a few lines, and three of the four choices outside the hub are recalled later. The hub always keeps an exit. This is economical and fits the design.

## 4. What works

- **The refusal is honored.** `ledger`: "If they find that on me I'm finished." Fell's later question gets a different answer: "She offered. I said no."
- **Fear is remembered lightly.** `far_side`: "You are not sick this time. You notice that, and wish you hadn't."
- **The needed warning reaches everyone.** Wen gives the green-light advice in `bells_quest` if the player never asked. The optional codex deepens it and is not required.
- **The bell instruction agrees everywhere.** Both exits from Wen and `QST_BELLS` say three bells, at the chapel, before casting off.
- **Labels are honest.** Each option names the act that follows.
- **Items state function first.** `ITM_LANTERN` matches the supplied 90-second rule, then earns its last clause: "by people who expected wind."
- **Pump barks vary in shape and urgency.** The identical wave callouts are right for safety.

## 5. Findings

### Should-Fix

**1. Missing response: Odile vanishes on arrival (ST-6)**
- **Location:** `story.ink > boarding`, `far_side`
- **Quotes:** "She steps aboard anyway, and the ferry settles by more than her weight." / "Did the harbourmaster give you anything?"
- **Route:** C, and every route where she boards. Sharpest on C: she still has the ledger "back under her coat", and the pilot tells the company "She offered. I said no."
- **Evidence:** conditional. In the files supplied, nothing after `crossing` reads `odile_aboard`. A later chapter could pick her up, but this scene would still pass over her.
- **Confidence / reach:** high / everyone who asked her aboard.
- **Why it matters:** the company men she warned of are asking about her while, as far as the player knows, she is present. Nobody sees her, she says nothing, and the pilot's answer exposes her without comment. The player's largest choice about a person disappears where it should matter most.
- **Repair class:** carry a fact across the join, or admit the loss in the story.

### Could-Fix

**2. Assumed route: the last image echoes a line many players never heard (ST-2)**
- **Location:** `wen_hub`, `far_side`
- **Quotes:** "Bell rang nine times. Then it didn't." / "a bell rings nine times. Then it doesn't."
- **Route:** B. Asking about the bells first leaves the hub before the Corrie is explained. `CDX_CORRIE` does not mention nine.
- **Evidence:** on the page.
- **Confidence / reach:** high on the route, moderate on the harm / anyone who skips the Corrie question.
- **Why it matters:** the closing line still works as an eerie sound, so nothing breaks. But its meaning, that this is the Corrie's bell, is lost. Fine if meant as a reward for asking.
- **Repair class:** move a fact to a required channel, or condition the line.

**3. Overclaim: "again" may be the first call (RP-1)**
- **Location:** `strings.csv > BRK_PUMP_06`
- **Quote:** "Pump again. Sorry."
- **Route:** any crossing where this bark is drawn first. Its condition cell is empty.
- **Evidence:** conditional on the engine having no first-play rule.
- **Confidence / reach:** moderate / an occasional first draw; true every time after.
- **Why it matters:** Wen apologizes for repeating a request he has not made.
- **Repair class:** condition the line.

**4. Overclaim: the idle line assumes the quay (RP-1)**
- **Location:** `story.ink > on_player_idle`
- **Quote:** "Somewhere under the quay, a boat that isn't tied to anything knocks twice."
- **Route:** `quay > ... > crossing`, then stand still for 60 seconds.
- **Evidence:** conditional. The supplied trigger names no location; the engine may restrict it.
- **Confidence / reach:** moderate / players who idle away from the quay.
- **Why it matters:** at sea there is no quay to be under. The line can also repeat, and nothing in it changes.
- **Repair class:** condition the line, or widen the pool.

### Considered and not raised

- **Steer or hold.** The options rejoin at `far_side`, and no variable or later line distinguishes them. Each has its own immediate answer, and the design says the crossing takes you regardless. No broken promise.
- **The chart.** The rubbed-out rock, the painted light and Wen's "Chart's wrong" support one another.

## 6. Questions for the author

1. Is Wen aboard? He says "before **we** cast off" on one exit and "before **you** cast off" on the other. His barks play during the crossing, but no scene places him there.
2. Is the chapel climb playable? `QST_BELLS` appears when `bells_quest` starts, and that same passage narrates all three bells being rung. If there is no play between, the objective arrives already done.
3. Does `BRK_PUMP_04`, "Water's at the boards," fire only when water is that high? Its listed trigger is only that the pump needs a turn.
4. The speaker is "MR. FELL" once and "FELL" twice. Is that deliberate, and does the engine match voices or portraits on the name?

## 7. Questions for a playtest

1. Do players who brought Odile ask where she went on the far quay?
2. What do players who never asked about the Corrie think the nine bells mean?
3. Do players at the green light feel they decided something, and does the arrival feel like the point or like a cancelled choice?
4. By the end of the crossing, do any pump barks irritate, "Sorry" in particular?
