# Specialized Audit: Game Writing
## Version 0.1.0
*Drafted: December 2026*
*Synthesized from four-model research (Claude, GPT, Gemini, Grok)*
*Status: Specialized audit — genre-specific*

---

## Purpose

This audit evaluates writing meant to be played: branching dialogue, option text, barks, item descriptions, quests, found documents, codex entries, cutscenes and interface text. It asks whether each text does its job at the moment and in the state where the player meets it, and whether the game keeps its promises about what the player can change.

**When to activate:**
- The manuscript is a game script, string table, quest document or interactive fiction source
- The author says the project is a game, visual novel or interactive story

**When not to activate:**
- Prose about games, or prose with game rules inside the fiction (LitRPG is SF/F: `genre-sff.md`)
- A novelization, unless the author asks how it differs from the game

Load `../core-editor/references/genre-game.md` with this file for intake, contract fields, reading rules and type calibration. In a standalone `/audit game-writing` run, take the contract fields from the supplied files, ask at most three questions about what is missing, and mark the rest `unstated`. If the author cannot answer, proceed. A standalone run does not load the story-genre module. Name the story genre and offer its audit.

**This audit never writes game text.** No options, lines, branches or endings.

---

## Core Questions

1. **Promise.** What does the game tell the player they can change, and does the script honor that?
2. **Options.** Does each label name the act that follows?
3. **State.** Is every line true on every route that can reach it?
4. **Information.** Does what the player needs arrive, on time, in a channel they will use?
5. **Repetition.** Can lines that repeat survive repeating?
6. **Fit.** Does each kind of text do its own job?
7. **Absence.** What response has the player been led to expect that never becomes possible?

---

## Before the inventory: a first-time read

Do this first, because it can't be done after you know the story. Take the opening, then the start of up to three major scenes. Read each only up to and including its first choice or handover, with whatever the player would have by then: earlier text on that route, and any staging, art, interface or sound notes supplied. Leave out design notes, character sheets and later scenes. If one file mixes staging with design notes, use the staging only. If you can start a fresh reader, give the excerpt to one. If you have already read further, say so and lower the confidence.

Write one line for each, from the excerpt alone:

1. Who is here, and what are they to each other?
2. What is happening, and what could go wrong or right?
3. What can I do now, and why might I want to?
4. What am I curious about, or enjoying?

"I can't tell" is an answer. Sort each one: **intended mystery** (the text shows that it knows I don't know, and gives me something to wonder about), **shown elsewhere** (staging I wasn't given may carry it: a question for the build), or **missing** (IN-6 or CH-7). Never ask for more words by default. A picture, an action or one noun can do this work.

---

## Step 1: Inventory

Before judging, list what was supplied and what was not:

- Files, format, start point, outside entry points, engine reports
- Text kinds present (option text, dialogue, barks, items, quests, documents, codex, cutscenes, interface)
- Structure pattern or patterns, named and described
- **State ledger:** each variable, where it is set, where it is read, which text changes. Include visit counts where the language keeps them (ink knots, for example).
- **Merge list:** each join, and what differs among the routes that enter it

On a long script, build the ledger and merge list for the main route and the largest choices first, and state the coverage. Use a search tool for names and links where the host has one. An unaided reading of a large graph is not a parse, so say which you did.

---

## Step 2: Set the evidence level

Every finding carries one.

| Level | Meaning | Wording |
|---|---|---|
| **On the page** | The quoted text shows it | State it |
| **Conditional** | True if the supplied files are complete | "In the files supplied, ..." and name what could change it |
| **Needs a build** | Depends on timing, frequency, voice, art, layout or play data | A playtest question, with no severity |

Claims that sound safe and are not:

| Avoid | Say |
|---|---|
| "Unreachable" | "No link in these files points here" |
| "This choice does nothing" | "These options rejoin at X, and no variable or later line distinguishes them" |
| "This repeats too often" | "This line can repeat, and nothing in it changes" |
| "Players will be bored" | A playtest question |
| "It compiles, so it has no dead ends" | Compilers find broken links, and many dead ends pass |

Record three things separately: **severity** (how much harm), **confidence** (evidence level), **reach** (every player, one route, or an optional corner).

---

## Step 3: Flags

### Choice (CH)

**CH-1 Broken Promise.** The text presents a choice as consequential ("she will remember this," "everything depends on you"). The script does not deliver what it promised. If it promised to remember, one honest acknowledgement keeps the promise. If it promised to decide an outcome, a passing mention does not, and neither does a variable nothing uses. If the promise could be kept in an episode you were not given, make it a question.
- *Quote:* the promise, both options, the shared continuation.
- *Do not flag:* choices that express attitude, motive or manner and are answered as such; a loss the story admits; deliberate powerlessness the text has prepared; obvious jokes.

**CH-2 Label and Act Mismatch.** The option names one act, and the character performs another. A question becomes an accusation. A different *act* is the flag. A different tone is a lesser finding. Different wording is none.
- *Quote:* the label beside the line it triggers.
- *Do not flag:* a gloss whose act, target and attitude match; a hero established as unable to say what they mean.

**CH-3 Erased Refusal.** The player declines, and the story proceeds as if they agreed, without acknowledging it.
- *Do not flag:* coercion or fate the text admits; a choice offered about method after the act is settled.

**CH-4 Blind Commitment.** A casual-looking option locks a route, ends the story or costs something major, with no clue.
- *Do not flag:* a premise built on uncertainty; a quick, recoverable failure; routes chosen through small choices, as visual novels often do. The player should understand the *act*. Knowing its *outcome* is optional.

**CH-5 Menu With One Answer.** Every option takes the same stance, or says the same thing in different tones while the scene claims that the answer decides something. Or one is visibly right: longer, wiser, or set against cartoon alternatives. Read each menu on its own and say what each option would commit the hero to.
- *Do not flag:* a choice about how to say something that must be said, such as a farewell or a confession; a scene about pressure or complicity; satire; a teaching moment; a character who is always long-winded.

**CH-6 Presumed Heart.** Narration or an ending tells a player-shaped hero what they feel, believe or meant. Includes the game remembering the act and misreading the motive: mercy recorded, compassion praised, when the player's stated reason was fear.
- Go by the contract field HERO'S OWN REASONS. If it is unstated, a motive the script established earlier is fair, and one that overrides the player's stated reason is not.
- *Do not flag:* narrators marked as unreliable; another character's opinion of the hero.

**CH-7 Ungrounded Decision.** When the menu appears, the player can't tell what the options mean: what is being decided, what each act would express, or what sort of cost is in play. The game may withhold the outcome. It should not withhold the decision by accident. This holds even when every option advances the story and nothing is punished.
- *Quote:* the menu, and the last thing the player was told that bears on it. Name what is missing.
- *Do not flag:* uncertainty the scene makes the subject of the choice; low-stakes exploration; a guess the text presents as a guess; meaning that staging could carry (a question).
- *Not CH-4:* there, the act is clear and its cost is hidden. Here, the act itself is unclear.
- *Not IN-1:* there, a required fact exists in an optional place. If the fact is in optional text and no one is blocked without it, use this flag.

### State and route (ST)

**ST-1 Merge Amnesia.** After a join, a shared line contradicts one of the routes into it. The dead speak. The friend who stayed behind takes your arm. If one route brought a companion along and nothing later shows whether they are there, ask. Silence is not a contradiction.
- *Quote:* both passages, and the route.

**ST-2 Assumed Route.** A line relies on an event, meeting or fact the player could have skipped, met later, or never been offered.
- *Quote:* the line, and a route that lacks it.
- *Do not flag:* a line that supplies what it needs; a condition or order lock that covers it.

**ST-3 Loose State.** A variable set and never read, or read and never set. Conditions that contradict each other.
- Usually a symptom. Report it under CH-1 or ST-4 when it causes one of those. Alone, ask what it was for.
- *Do not flag:* variables the engine, achievements or a later episode use.

**ST-4 No Way On.** A continuing route ends with no exit, no ending frame and no return. Choices that run out count.
- *Do not flag:* endings, marked or clearly written as such; real failure states; knots the engine calls; dialogue nodes that hand back to play; Ren'Py or ChoiceScript labels that run on into the next one.

**ST-5 First Time, Every Time.** A line that can repeat claims to be a first: a greeting to a stranger, an "only" death.
- *Do not flag:* one-shot lines, resets the fiction explains, amnesia that other lines support.

**ST-6 Missing Response.** The player learns, holds or does something that clearly concerns a character, and a scene that calls for it gives no way to let it matter. In parser and object-led games: the text puts forward a noun or an obvious action, and the supplied source or transcript does not answer it. There may be no bad line to quote.
- *Quote:* the discovery, and the later scene where it should have an outlet. Name the expectation the text itself created.
- *Do not flag:* minor facts, silence the story uses, or scenes outside the supplied files. Limit to the two or three strongest.
- *Severity:* make it a **Question** when a bark, a staged action or a file you were not given could carry the response.

### Information (IN)

**IN-1 Essential Text in an Optional Place.** A fact needed for a required action or scene appears only in a codex, a side conversation or skippable banter.
- *Do not flag:* secrets, optional endings, a second required channel, or puzzles and exploration where finding the text is the play.

**IN-2 Split Instruction.** Dialogue, journal, objective or tooltip disagree about target, place, number, timing or motive.
- *Do not flag:* a deliberate lie that a later line exposes; an update the player is told about.
- First try to reconcile the sources. If a careful player could, it is Should-Fix at most.

**IN-3 Riddle in the Objective.** The place meant to say what to do is vague about the action, target or place. That place is often a line of speech: directions, a warning, a request. Its twin: the discovery text that lectures.
- *Do not flag:* investigation play with a clear first lead; puzzles as puzzles.

**IN-4 Note to the Player.** A document or speech tells its in-world reader what they already know, or is written at a moment no one would write.
- *Do not flag:* reports, wills, lessons, letters to strangers.

**IN-5 Solved for You.** A line states the conclusion the player was about to draw, or names a feeling or theme the scene has just shown.
- *Do not flag:* opt-in or delayed hints; late recaps; repeated *instructions*, which are service.

**IN-6 Lost Newcomer.** Every line is correct, and a new player still can't tell who these people are, what is going on or why to care. Names, factions and history arrive as if already known.
- *Quote:* the first lines that assume the knowledge. Say which of the four first-time questions fails, and by what point the player needed the answer.
- *Do not flag:* a mystery the scene points at; disorientation the character shares; sparse text whose staging was not supplied (a question); sequels, for facts the contract says players bring with them.

### Repeating lines (RP)

**RP-1 Overclaim.** A triggered or general line asserts a fact, order or place its trigger does not guarantee. "That's my last bullet" fires whenever ammunition is low.
- An empty condition field may mean "always" or "not written down." Unless the files say which, make it a question.
- *Do not flag:* figures of speech; cases a stricter rule always wins.

**RP-2 Wears Out.** A frequent trigger draws on a joke, rare phrase or little story that works once. Needs supplied frequency. Without it, ask.
- *Do not flag:* one-shot or rare lines; safety callouts, where sameness helps.

**RP-3 Variants in Name Only.** A pool's lines share one opening, shape or joke.
- *Do not flag:* deliberate catchphrases, uniform groups, recognizable callouts.

**RP-4 Exhaustible Menu.** A conversation hub whose topics never change, open anything, cost anything or end, so the player clears the list.
- *Do not flag:* terminals and reference desks; short menus; topics that open topics.

### Function and voice (FV)

**FV-1 Buried or False Function.** Item, ability or interface text hides what the thing does behind lore, or promises an effect the supplied rules contradict.
- *Do not flag:* a separate stats field; designed discovery; unreliable labels that play exposes fairly.

**FV-2 One Thing, Many Names.** The same object, place or meter is named differently where the player must match them.
- *Do not flag:* established aliases, contested names, puzzles about identity.

**FV-3 Anyone's Errand.** The quest giver has no want, risk or relation, and nothing is learned, complicated or changed.
- *Do not flag:* job boards, teaching quests, an honest breather. A fetch quest is a structure, and structures are not faults.

**FV-4 Wrong Mouth.** The interface leaks into a character, or the reverse, in a game that keeps them apart.
- *Do not flag:* comic or self-aware games; in-character tutorials whose instruction survives.

**FV-5 Same Voice.** Speakers the player must tell apart share diction, rhythm and jokes. Or one speaker loses their own voice for a scene: compare it with their lines elsewhere. For depth, use Character Architecture.
- *Do not flag:* a deliberate house register, hive minds, drilled speech, or lines that may be carried by performance.

**FV-6 Hard to Translate.** Sentences assembled from parts, fixed pronouns or plurals around variables, progress that depends on a pun. **Only when translation is planned or unknown.** If unknown, one note for the whole script.

**FV-7 Unearned Payoff.** A reveal, callback or emotional turn leans on something set up too faintly, too late, or only on some routes, so it plays as information. If the setup appears on no route at all, use ST-2.
- *Quote:* the payoff, and the strongest setup you can find. Say how far apart they are and which routes carry it.
- *Do not flag:* a deliberate surprise that earlier scenes make sense of afterward; setup that may sit in material you were not given (a question).

**FV-8 Wrong Size.** A character's reaction is much bigger or smaller than what the player did, and nothing accounts for it.
- *Do not flag:* a character known for overreacting or hiding feeling; a delayed reaction; a reason the player can find later.

---

## Step 4: Text against rules

Compare story and mechanics only when the author supplied a rule, reward, objective or design note. Quote both. "The captain calls every death a tragedy. The reward table pays per kill. Is the script aware of this?" Ask once, and ask even when the clash looks clear, because it may be the subject. Never infer a mechanic. Rewards set in the script itself (experience, money, items, doors opened) count as supplied: list them beside each way a quest can end, and see what the game pays the player to do. This step covers story and theme. Item, ability or interface text that misstates a supplied rule is FV-1.

---

## Step 5: Read each scene alone

Reading straight through finds broken routes and misses flat writing, because fluent lines pass. So go back. Do this after Steps 1 to 4, and write the notes as you go.

**List the scenes that carry weight**: where the player makes a choice the scene cares about, where someone gets news, asks, offers, confesses, parts, or brings up the past. Expect one for every 60 to 100 lines of dialogue, not counting code. Spread them from the first page to the last.

**Open one scene at a time**, by its lines, without looking at the next scene or at your findings so far. Before opening the next, write one short line for each question that applies:

1. **Menu.** For each option: "by this I ___ them." Then for each reply: could it be moved under another option? The same verb twice, or replies that could be swapped, in a scene that treats the answer as weighty, is a flat choice (CH-5).
2. **Size.** What has this person just heard or suffered, from 1 to 5? How big is the response, from 1 to 5? A gap of two or more with no reason on the page is FV-8.
3. **Voice.** Read only this person's lines, in order. Set one line from another scene beside them. If you would not know them for the same speaker, that is FV-5.
4. **Past.** If someone brings up an old deed or a shared memory, what do they want by it here? If they want nothing, and the scene needed a push at that point, note it.
5. **Last word.** Cover any line that names a feeling or a theme. If the scene already showed it, that is IN-5.

A fault found here is a finding with a severity, not an opportunity. Quote the line. Then do the two lists.

**Two lists across the whole script.** Scene reading can't find these, because the fault is something absent or far away.

- **Sent somewhere.** Every line that sends the player to a person, place, object or time: an order, an invitation, a lead, a warning. Beside each write who, where, what and when, as far as the player needs them to act. Search the script for anything blank. If it is nowhere, that is a finding (IN-3).
- **Owed.** Every later moment that leans on an earlier one: a death, a farewell, a bargain, a confession, a change of heart, a repeated phrase, "you know what this means." For each, find the line that prepared it and copy its id. Ask whether a player who met only that line would feel this moment. If you find nothing, or only a hint, that is a finding (FV-7).

Each flag's *Do not flag* list still applies, and so does the rule that something merely absent from partial material is a Question.

---

## Step 6: Craft opportunities

Steps 1 to 5 ask what is wrong. This one asks what could be better. Load `references/genre/game-writing-lessons.md` and use each lesson's *Reviewer* line on the scenes that carry the most weight. Most lessons will not apply.

- For item, ability and monster text, logs, found documents and places, use `references/genre/game-text-lessons.md` in the same way (T1 to T9).
- A lesson may point to a named flag. If that flag's own test is met, report it as a finding.
- Otherwise it is a **craft opportunity**: no severity, no code, never in the findings ledger. Name the lesson, the place, and what the scene could gain. Give at most five, strongest first.
- Name places where the script already makes one of these moves well. Those belong under "What works."
- Skip a lesson where its *Where it fails* line fits. Never list a missing move as a fault.
- Read "A caution for the reader of this file" there before advising. Use "Stock moves" for habits that recur across scenes. A recurring one counts as one craft opportunity.

---

## Before you write a finding

Genuine quotes can still mislead. For each finding, reopen the script at its lines and check three things. Drop or soften what doesn't survive.

1. **Who says it?** A menu line belongs to the player, and a log entry to the hero.
2. **What comes next?** Read the lines after your quote. A reply you missed may answer the complaint.
3. **What must the player have done, and be carrying, to see it?** Say so, and say how narrow that is.

**A second reading finds more.** One pass over a long script misses faults, and a fresh pass misses different ones. When the author wants a thorough check, offer to repeat the whole audit in one or two fresh sessions that haven't seen the first report, then merge the findings. Say that this multiplies the cost. Splitting the script scene by scene among several readers costs more and hasn't been shown to do better. Check the merged list once, after merging.

---

## Have a fresh reader check the serious findings

More than half of serious findings turn out to be taste, or smaller than claimed. Before you hand in the report, have the Must-Fix and Should-Fix findings checked by a fresh reader who has not seen your reasoning. Give them the script, the context and the report, and ask them to read the whole script first. This roughly doubles the cost, so tell the author when that matters, and skip it if they decline. If you can't start a fresh reader, check the findings yourself and say so in the report. That works less well. A confirmed finding is one a second reader agreed with. It is more likely to be right, and it isn't proven. Readers often confirm a vague direction that a quest log or map marker would settle, so ask the author about those.

For each finding, the checker:

1. Opens the script again at the lines cited, and thirty lines either side.
2. Tries to prove the finding wrong. Who says it? What comes next? Which conditions lead there? Is the "missing" thing elsewhere? Does the character have a reason? Does the script do this on purpose?
3. If the facts stand, asks what a player on that route would lose, and whether it should change before release.

Then they mark it **Confirmed** (the facts hold, the player loses something they can name, and it should be changed) or **Doubtful** (anything else), with one sentence of reason and a line number. They add no findings, and change no wording or severity.

**Never delete a doubtful finding.** Checkers who were allowed to delete threw out real faults. The commonest was a reaction too small for its moment, because a script usually offers some excuse for one.

---

## Severity

| Severity | When |
|---|---|
| **Must-Fix** | A hard gate below fires |
| **Should-Fix** | The flag recurs, or one instance costs the player meaning, trust or direction on a required route or a major choice |
| **Could-Fix** | The harm is mild or the text is optional, even if the line itself is required. A plain contradiction of what the player did or saw is at least Should-Fix, optional or not |
| **Question** (no severity) | The supplied text does not show a problem without the missing piece, or the answer needs a build |

A conditional finding keeps its severity when the supplied text shows the problem. Name what could change it. **When the whole problem is that something seems absent,** and material you were not given could hold it, it is a Question. This rule wins over the gates.

A contradiction counts whether a line denies what the player did, what the player saw, or what the same speaker said before, unless the text shows a lie, a mistake or a change of mind.

### Hard Gates

A gate requires **on the page** evidence, or **conditional** evidence of something the supplied text does, with the missing piece named. A gate never fires on "needs a build."

**Required** means the player can't avoid it: everyone who reaches that point meets the scene. For a contradiction, judge the scene the line sits in, even if the clash shows on only some routes. Where the game draws scenes from a pool and none is guaranteed, nothing in the pool is required, so the first two gates don't fire there. Use Should-Fix. If the files can't show what every player must meet, ask the author once. With no answer, use Should-Fix and say it could rise.

1. **Blocked player.** On a required route: no way on (ST-4), conflicting instructions for something the player must do themselves (IN-2), or an essential fact the route never supplies (IN-1, ST-2).
2. **Broken world.** On a required scene, a line contradicts what the player did or saw (ST-1, CH-3), or cites an event that happens on no route (ST-2).
3. **Broken contract.** The choice the game makes most of, or advertises, is not honored (CH-1), or an option performs a violent or irreversible act its label hides (CH-2, CH-4).

---

## Failure Clusters

| Cluster | Signs | Possible root, to raise as a question |
|---|---|---|
| **Painted doors** | CH-1, CH-5, ST-3 | Choices added after the story was fixed |
| **Forgetful world** | ST-1, ST-5, ST-6 | State tracked in code and never handed to the writing |
| **Writer's order** | ST-2, IN-1, FV-7 | Written and read only in file order |
| **Two bibles** | IN-2, FV-1, FV-2 | A revision that reached some files and missed others |
| **Insider's draft** | IN-6, CH-7, IN-1 | Written by someone who already knows the world |
| **Seen once** | RP-1 to RP-4 | Lines judged on the page and never in rotation |

When three or more signs share a root, group them under the cluster's name. Offer the root as a question: the script shows the pattern, and only the author knows how it came about. Each keeps its own severity.

When two flags describe one fault in one place, report it once, under the flag that names the cause, and mention the other.

---

## False Positive Warnings

- **Rejoining is normal.** Flag only when nothing crosses the join and the text promised it would.
- **No plot effect is no fault.** Test against the author's CHOICE PHILOSOPHY. Under an expressive design, CH-1 needs an explicit broken promise.
- **Late payoff looks like no payoff.** Search every supplied file for later reads before raising CH-1 or ST-3.
- **Redundancy is often cover** for skipped, missed or interrupted text. This protects facts and instructions. It does not excuse explaining a feeling the scene already showed (IN-5).
- **Friction can be the point.** Hesitation, difficulty, silence and gaps may be the design. Ask what the friction is for.
- **Sparse text may share the stage** with art, sound or type. Do not call a line underwritten without knowing what else is present.
- **Fragments may contradict each other** because their in-world writers disagree.
- **No universal numbers.** There is no supported limit for words per line, words between choices, or lines per pool. Apply a number only when the author, interface or publisher supplies it.

---

## Distinguish From

| Neighbor | It asks | This audit asks |
|---|---|---|
| Decision Pressure | Is a character's decision hard and plausible? | Is the player's option honest, and is it answered? |
| Series Continuity | Do volumes agree? | Does each route agree with itself? |
| Mystery/Thriller Architecture | Are clues fair? | Did the clue reach this route? |
| SFF Worldbuilding | Does the world carry story? | Does lore arrive in a channel that suits it? |
| Short Fiction | Does one small piece compress well? | Does a small text do its job in play? |

---

## Audit Output

Write `[Project]_Audit_Game_Writing_[runlabel].md`:

1. **What was read.** Files, total words, routes traced, coverage, what was absent, contract fields taken from the files or `unstated`.
2. **The two promises,** as the script makes them.
3. **Structure,** named and described in a short paragraph.
4. **What works.** Specific strengths to protect, with quotes. Include choices and small texts.
5. **Findings,** in two lists, *Confirmed* and *Doubtful*, each ordered by severity then reach. Could-Fix findings are not checked and go in a third list. Open the Doubtful list with: "A second reader argued against these. Some are still real faults. Look hardest at the ones about a flat choice or a muted reaction." Give the checker's reason with each. If nothing was checked, use one list and say so. Each finding has: flag and name; location (file, node or string ID); quote (25 words or fewer per passage); the route that shows it; evidence level; why it matters to the player; class of repair; and a lesson number, if one in the lessons file fits.
6. **Craft opportunities,** up to five (Step 6), each with its lesson number, so the author can take it up with `/coach learn`. A stock move has no number; name the habit instead.
7. **Questions for the author,** where missing material decides the answer.
8. **Questions for a playtest.** Up to five, specific enough to observe.
9. **Checked and cleared.** A line each for patterns that look like faults here and are not.

In the report, use the plain names. Put codes in parentheses.

**Repair classes** (name the class, never the content): carry a fact across the join · condition the line · remove the difference before the join · admit the loss in the story · align label and act · move a fact to a required channel · align the sources · state function first · widen or retire the pool · open an outlet · cut the promise · ground the player before the menu · make the options differ · cut the explanation · strengthen or move the setup.

---

## Integration with Core Framework

- Runs after Pass 8 in a full run and uses Passes 0, 1, 2, 5 and 8. The first-time read is done before Pass 0, so use those notes here. Can run alone.
- Merge findings the passes already raised. Do not count them twice.
- In the editorial letter, lead with confirmed findings. Put a doubtful one as something for the author to look at, with the checker's reason.
- Severity reaches the letter through `pass-dependencies.md` §4e.

---

## The Fundamental Question

**When this line plays, is it true, does it do its job, and does it remember the player?**
