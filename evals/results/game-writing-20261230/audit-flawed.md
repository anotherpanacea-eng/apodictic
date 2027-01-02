# Game Writing Audit: The Last Bell, chapter one

Protocol: Game Writing 0.1.0, standalone run. The author was not available, so no intake questions were asked.

## 1. What was read

**Files:** `story.ink` (91 lines), `strings.csv` (10 lines, 9 strings), `context.md`. All read in full.

**Method:** an unaided reading, not a compiler parse. Every knot, option and link was followed by hand. No engine report was supplied.

**Length:** about 620 words of player-facing script plus about 125 words in the string table. A playthrough is roughly 420 to 425 words, not counting barks, items or codex.

**Routes traced**

- **Route A:** admit fear > take the ledger > ask about the bells first > leave Odile ashore > steer away.
- **Route B:** joke > refuse the ledger > ask about the boat > ask about the light > leave Wen > bring Odile > hold course.
- The remaining options were checked where they rejoin.

**Absent:** the customs house scene, engine code, bark timing and priority rules, item and lantern scenes, any playable version of the bell task, art, audio, later chapters.

**Contract fields**

| Field | Value |
|---|---|
| Game type | Narrative adventure with choices |
| Story genre | Unstated; reads as maritime ghost story. No story-genre module was loaded |
| Protagonist | Defined, with an attitude the player colours |
| Choice philosophy | Expression (from the context sheet) |
| Replay | Unstated |
| Delivery | Text on screen, voiced barks; box limits unstated |
| Translation | English only for now |

**State ledger**

| State | Set | Read | Text that changes |
|---|---|---|---|
| `said_afraid` | `quay`, admit fear | `far_side` | The "not sick this time" line |
| `kept_ledger` | `ledger`, take it | Nowhere in these files | None |
| `odile_aboard` | `boarding`, ask her along | Nowhere in these files | None |
| Options left in the hub | `wen_hub` | `CHOICE_COUNT() < 3` | "Leave him to his rope" appears after one question |

**Merge list**

| Join | What differs on arrival | What crosses it |
|---|---|---|
| End of `quay` | Fear or joke | `said_afraid`, paid off at the end |
| `ledger` > `wen_hub` | Who holds the ledger | Nothing |
| `wen_hub` > `bells_quest` | Which topics were heard | Nothing |
| `boarding` > `crossing` | Whether Odile is aboard | Nothing, and the next scene assumes she is |
| `crossing` > `far_side` | Steered away or held course | Nothing, and nothing promised otherwise |

## 2. The two promises

**What the player may change:** how the pilot meets the night. The ledger scene goes further and promises consequences from Odile and the company.

**What the game reserves:** the crossing, and arrival on the far quay. This is the stated point of the story. It is not treated as a fault here.

## 3. Structure

A short gauntlet with bottlenecks. Two-way choices at the quay, ledger, gangway and light each rejoin at once. One small question hub, Wen, sits in the middle. All its paths lead to the bells, and no path in it runs out of options. The shape suits a story about an unavoidable crossing. The problem is what the joins forget, not that they exist.

## 4. What works

- **The fear choice is answered twice.** Odile replies at once, and the ending returns to it: "You are not sick this time. You notice that, and wish you hadn't." This is the chapter's best example of a small choice carried across joins.
- **Refusing the ledger is respected.** "Yes. That's what it's like." Odile accepts the refusal, and it characterises her.
- **Both gangway options have weight.** "the ferry settles by more than her weight" and "You can see her for a long time" each give the choice its own image.
- **Both answers to the light are distinct.** "The chart says rock. The hull says water." and "like a knuckle on a door" respond to the act without needing a plot effect.
- **The bells have cover.** A player who leaves Wen without asking about them still hears "All three," the place and the timing.
- **The chart item does its job.** It states its function first, then adds "Someone has rubbed out a rock, and not very well."
- **The wave callouts should stay identical.** They are safety callouts.
- **The Corrie codex entry** is brief and pointed: "The inquiry sat for one afternoon."

## 5. Findings

### Must-Fix

#### Cluster: Forgetful world (findings 1, 2 and 7)

Two of the three story variables are set and never read (ST-3). Findings 1, 2 and 7 share that root: state is tracked but never reaches the writing. Treat them as one repair job. They are rated separately because the harm differs.

**1. Odile is on the ferry after being left ashore: Merge Amnesia (ST-1)**
- **Location:** `story.ink` > `boarding`, second option > `crossing`
- **Quote:** "She stays under the last lamp. You can see her for a long time." Then: "Odile takes your sleeve."
- **Route:** any route through [Tell her to stay ashore] > `crossing`
- **Evidence:** on the page. **Reach:** every player who leaves her ashore.
- **Why it matters:** the next scene cancels what the player just did and saw. In a ghost story, they may take it for a haunting the text does not support.
- **Gate:** broken world.
- **Repair class:** condition the line, or remove the difference before the join.

**2. The ledger promise is not kept: Broken Promise (CH-1)**
- **Location:** `story.ink` > `ledger` > `far_side`
- **Quote, promise:** "Odile will remember this. The company will find out."
- **Quote, options:** [Take the ledger and hide it] / [Refuse to carry it]
- **Quote, shared continuation:** "Did the harbourmaster give you anything?" / "She gave me a crossing."
- **Route:** either ledger option > any route > `far_side`
- **Evidence:** conditional. In the files supplied, `kept_ledger` is never read and no later line distinguishes the options. A later chapter that reads it would change this. "We'll talk about that tomorrow" may point to one.
- **Reach:** the promise is shown to every player who takes the ledger. The identical exchange with Fell reaches everyone.
- **Why it matters:** this is the only choice the interface marks as consequential. Fell then asks the exact question it set up, and a smuggler and a refuser get the same scene. The fixed ending does not excuse this, because the text promised more than attitude.
- **Gate:** broken contract.
- **Repair class:** carry a fact across the join, or cut the promise.

**3. The quest log contradicts Wen and the scene: Split Instruction (IN-2)**
- **Location:** `strings.csv` > `QST_BELLS`; `story.ink` > `wen_hub`, `bells_quest`
- **Quote, log:** "Ring both bells at the mill once the ferry has sailed."
- **Quote, Wen:** "Somebody has to ring the chapel bells before you cast off. All three."
- **Route:** every route passes through `bells_quest`, where the log entry triggers.
- **Evidence:** on the page for the contradiction. Conditional for the block: the supplied script rings the bells automatically, so a player is misdirected only if the build has a playable bell task.
- **Reach:** every player who sees the log.
- **Why it matters:** the log is wrong on number, place and timing, so a player following it would go to the wrong place at the wrong time. If there is no playable step, this is still a visible contradiction, but no one is stuck and it could drop to Should-Fix.
- **Gate:** blocked player.
- **Repair class:** align the sources.

### Should-Fix

**4. Wen never gave the warning the crossing cites: Assumed Route (ST-2), with Essential Text in an Optional Place (IN-1)**
- **Location:** `story.ink` > `crossing`; `wen_hub`; `strings.csv` > `CDX_LIGHT`
- **Quote:** "It is the Drowned Light, just as Wen warned you."
- **Quote, all Wen ever says of it:** "You'll see it soon enough."
- **Route:** all of them. Route A never raises the light. Route B does, and Wen neither names it nor warns.
- **Evidence:** on the page. **Reach:** every player.
- **Why it matters:** the line credits the player with knowledge no one gave them. The name and the advice to steer away appear only in an optional codex entry in the customs house, which about half of testers opened. The rest meet the chapter's central image without its meaning, just before choosing how to answer it. The choice itself does not block anyone.
- **Repair class:** move a fact to a required channel, or condition the line.

**5. The lantern text denies the lantern's rule: False Function (FV-1)**
- **Location:** `strings.csv` > `ITM_LANTERN`; `context.md`, lantern rule
- **Quote:** "Its flame has never once gone out and never will."
- **Quote, rule:** "burns for 90 seconds, then must be refilled with oil"
- **Route:** any route on which the player holds the lantern; none is shown in the script.
- **Evidence:** on the page. **Reach:** every player who reads the item.
- **Why it matters:** the text tells the player not to do the one thing the item requires. Burn time and oil are not mentioned. If the lie is deliberate, nothing supplied exposes it fairly.
- **Repair class:** state function first; align the sources.

**6. The pump barks are one-time jokes on a short timer: Wears Out (RP-2), with Variants in Name Only (RP-3)**
- **Location:** `strings.csv` > `BRK_PUMP_01`, `BRK_PUMP_02`
- **Quote:** "wheezes like my Aunt Dorrit at a wedding buffet" / "just like my first husband, and twice as damp!"
- **Route:** the crossing, on every route
- **Evidence:** on the page. The context sheet gives a rate of roughly every 20 seconds, and the pool has two lines.
- **Reach:** every player.
- **Why it matters:** each line depends on a surprise that is spent on first hearing, and both use the same shape: the pump compared to a comic relative. The jokes will also sit beside the green light, the chapter's quietest scene. The broad humour does not match the Wen of the script, who says "You'll see it soon enough."
- **Repair class:** widen or retire the pool.

**7. Odile and her ledger vanish on arrival: Missing Response (ST-6)** *(part of the cluster above)*
- **Location:** `story.ink` > `boarding`, first option > `far_side`
- **Quote, expectation:** "They'll ask you for this. The company men, at the other side." and "She steps aboard anyway"
- **Quote, later scene:** "Did the harbourmaster give you anything?"
- **Route:** any route through [Ask her to come with you]. Sharpest when the ledger was refused, since she boards with it under her coat.
- **Evidence:** on the page for her absence from `far_side`. Conditional on whether staging or a later chapter accounts for her.
- **Reach:** every player who brings her.
- **Why it matters:** the player has brought the company's target, and possibly the evidence, to the company's men. No line says where she is or lets it matter.
- **Repair class:** carry a fact across the join, or open an outlet.

**8. A question turns into an accusation: Label and Act Mismatch (CH-2)**
- **Location:** `story.ink` > `wen_hub`, first option
- **Quote, label:** [Ask about the missing boat]
- **Quote, act:** "You let eleven people drown and you're standing there coiling rope."
- **Route:** any route that picks this topic
- **Evidence:** on the page. **Reach:** optional topic in a required scene.
- **Why it matters:** the player asked for information and the pilot blamed a man for eleven deaths. Attitude is what this game says the player controls, so the mismatch strikes its core promise. Wen answers as if asked a plain question, which suggests the accusation is out of step with the scene. The pilot also states the number of dead before Wen gives it. It stays below Must-Fix because nothing irreversible follows.
- **Repair class:** align label and act.

### Could-Fix

**9. One speaker has two names: One Thing, Many Names (FV-2)**
- **Location:** `story.ink` > `far_side`
- **Quote:** "MR. FELL:" then "FELL:"
- **Route:** every route
- **Evidence:** on the page. **Reach:** every player, if speaker tags are displayed.
- **Why it matters:** a minor inconsistency on screen. It matters more if the engine matches names or portraits by tag.
- **Repair class:** align the sources.

### Considered and not flagged

- Neither response to the green light has a later effect. The script makes no promise there, and each option is answered.
- The fixed ending is stated as the point of the story.
- `on_player_idle` has no link in the script because the engine calls it.
- The ending says what the pilot feels, but the pilot is a defined character.
- The codex's phrase "a navigational aid" conflicts with its own warning on purpose. It is the company's version.

## 6. Questions for the author

1. Does a later chapter read `kept_ledger` or `odile_aboard`? If so, does the player get any sign of it in chapter one?
2. Is there a playable bell task, or does `bells_quest` always ring them in narration? This decides how serious finding 3 is.
3. Can `on_player_idle` fire away from the quay? Its line says "Somewhere under the quay," which would be false at the chapel or mid-crossing. Can it repeat, and does the engine return the player to their place afterwards?
4. Does the engine strip tags such as "ON SCREEN:"? If not, players will see the label.
5. The codex says the company painted the wreckers' light on the chart. Is a player who found this meant to have no way to raise it with Fell?

## 7. Questions for a playtest

1. After the crossing, ask players what the green light was and who told them. Compare those who opened the customs house with those who did not.
2. After the ledger scene, what do players expect to happen on the far quay? Do they feel it happened?
3. On which hearing does each pump bark stop being funny, and does one ever play over Odile's lines at the light?
4. The last image, a bell that "rings nine times. Then it doesn't," echoes Wen's account of the lost boat, which is an optional topic. What do players who asked about the bells first make of the ending?
5. Do players try to keep the lantern filled, and what taught them to?
