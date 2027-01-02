# Video Game Writing: Level-Setting Research

**Status:** Built (`genre-game.md` module and `/audit game-writing`).
**Date:** 2026-12-30
**Purpose:** The research behind the game module and audit. Plugin runs never load this file.

## How this was made

Four research strands were run here (structure and choice, small text forms, file formats, player evidence). The same
eight-part question was then put, blind, to three models from other families, each with web search: GPT (Astra 6.3),
Gemini (4 Neon) and Grok (4.7). None saw the others' answers or ours.

Links in this brief point to pages opened during the research unless marked *(not opened)*. Pages were read through an
extraction tool, so check wording before quoting. Three things here are our own proposals rather than sourced standards:
the flag names, the severities and the table of game types. No study we found validates a set of editorial flags for games.

## The central finding

All four answers reached the same starting point. **An editor of games reads possible experiences, and the script is
evidence for them.** A novel has one reading order. A game script has many, and the player picks among them. A line can be
excellent on the page and false when it plays.

Four working rules follow.

1. **The condition is part of the sentence.** Judge a line together with its trigger, its required state and its effects.
   Emily Short's storylet is this unit: content, prerequisites, effects
   ([Short](https://emshort.blog/2016/04/12/beyond-branching-quality-based-and-salience-based-narrative-structures/)).
2. **A game makes two promises.** One is what the player may change. The other is what the game reserves the right to do
   anyway. Both are legitimate. The defect is breaking either without admitting it.
3. **Identify the form first.** A bark, a quest log and a love scene have different jobs, and a virtue in one is a fault
   in another.
4. **Say what the text cannot show.** Frequency, timing, delivery, staging and play data decide many questions. Without
   them the honest output is a question.

## Choice

**A choice with no plot effect is no defect in itself.** The famous disputes share one checkable fault: the game signals
one kind of influence and delivers another. Telltale's opening card promised a story "tailored by how you play" while its
plots funnelled together ([PC Gamer](https://pcgamer.com/telltales-choices-arent-about-plot-but-something-more-significant), which argues that
the choices still matter for character and theme).
*Mass Effect 3* players objected that one last choice outweighed the earlier ones
([The Ringer](https://www.theringer.com/2022/3/4/22961040/mass-effect-3-ending-legacy-backlash)).

What the experiments say, and no more than that:

- Fendt et al. (2012) compared a branching text story with linear versions, on five agency questions and one other.
  Branching differed clearly from choice-specific feedback on one of the six, and the authors conclude that such feedback
  preserves most of the sense of agency. Feedback alone beat generic feedback on only one of the six, so we stop short of
  "acknowledgement is enough"
  ([paper](https://www.cs.uky.edu/~sgware/reading/papers/fendt2012achieving.pdf)).
- Cardona-Rivera et al. (2014), 88 adults: agency ratings mostly rose when options led to differing outcomes
  ([paper](https://cs.uky.edu/~sgware/reading/papers/cardonarivera2014foreseeing.pdf)).

These are small studies of short text stories. They support no numeric rule.

**The option text is half the writing and usually the least edited half.** Rennick and Roberts studied 355 choices from 23
games and advise that an option should convey intention and tone above exact wording
([Game Studies](https://gamestudies.org/2502/articles/rennick_roberts_improving_optionality)). A gloss is a normal
interface form. A label that names one act and performs another is a fault under every school we read.

**Read the menu as a whole.** Options nobody picks still tell the player who this character could be.

## Structure

Name the pattern before looking for its failure. The taxonomy is Sam Kabo Ashwell's
([archived copy](https://gwern.net/doc/www/heterogenoustasks.wordpress.com/927e47e1d10dd1b25586b7dc48eaa3a5a4ab5cdd.html)),
extended by Short's storylet and salience structures (linked above).

| Pattern | Its own failure |
|---|---|
| Time cave | Thin late branches; most players miss most of it |
| Gauntlet | Every side path is punishment or decoration |
| Branch and bottleneck | The shared scene forgets what differed |
| Sorting hat | Commitment before the player understands it; one route got the budget |
| Hub, quest map | Local stories assume an order the map does not enforce |
| Loop and grow | The loop repeats and nothing grows |
| Storylets | A fragment assumes history its prerequisites do not guarantee |
| Salience pool | A general line claims a fact only a specific line knows |

Rejoining is normal and economical. The question is whether anything crosses the join.

## Small forms

- **Barks.** One line, one trigger, heard many times. Valve's system matched lines to facts, limited jokes by chance and
  gave running gags expiry times ([Ruskin, GDC 2012](https://cdn.fastly.steamstatic.com/apps/valve/2012/GDC2012_Ruskin_Elan_DynamicDialog.pdf)).
- **Item text.** Accurate about function first. Lore rides on that attention and stays short
  ([PC Gamer](https://www.pcgamer.com/the-art-of-flavour-text/)).
- **Quests.** "The mystery should never be in the action that the player needs to do" (Jeff Kaplan,
  [GDC report](https://www.gamedeveloper.com/game-platforms/gdc-learning-from-i-world-of-warcraft-i-s-quest-design-mistakes)).
  "Fetch quest" names a structure. The fault is an arbitrary wrapper
  ([PC Gamer](https://www.pcgamer.com/games/rpg/why-wont-fetch-quests-die-the-horrible-truth-is-we-need-them)).
- **Found documents.** Written by someone, for someone, in that world. The player should have something left to infer
  ([Smith and Worch slides](https://slidetodoc.com/level-design-workshop-what-happened-here-environmental-storytelling/)).
- **Strings for translation.** Assembled sentences and missing speaker notes cost real rework
  ([Game Developer](https://gamedeveloper.com/programming/the-indie-developer-s-guide-to-a-kickass-game-localization-part-i-how-to-prepare-your-game-for-localization)).

## What a script can prove

Most formats are plain text with a citable node name (passage, `knot.stitch`, node title, label). Existing checkers catch
broken references. They miss a good deal else: in our test the ink compiler said nothing about an orphan knot, an
always-false branch, or choices that run out. Ren'Py's lint treats every label as reachable, because code may jump
anywhere ([source](https://github.com/renpy/renpy/blob/master/renpy/lint.py)). ChoiceScript's Quicktest forces both sides
of every `*if`, and its documentation says it is not guaranteed to find all dead code
([docs](https://www.choiceofgames.com/make-your-own-games/testing-choicescript-games-automatically)).

The audit therefore uses three evidence levels: **on the page**, **conditional** (true if the supplied files are
complete), and **needs a build**. "No literal link points here" is a fair claim. "Unreachable" usually is not.

## What only one source raised, and we kept

- **The missing response** (GPT). The player learns something important, returns to the person it concerns, and every
  available conversation proceeds as if nothing happened. No bad paragraph exists to quote. The gap is the finding.
- **Remembered act, misread motive** (GPT). The player spares a prisoner out of fear, and the ending praises compassion.
  Track the act, the intention and the game's later account separately.
- **Productive friction** (Gemini). An editor trained to smooth prose will sand off the hesitation, difficulty and gaps
  that some games are made of.
- **Right channel** (Grok). Objectives exist to tell. Discovery text exists to be found. The failure is a riddle in the
  objective or a lecture in the discovery.
- **Severity, confidence and reach are separate** (GPT). A certain defect on an obscure route is a different problem from
  a possible defect on the only route.

## Where the sources disagree, and what the audit does

| Dispute | Positions | Audit's choice |
|---|---|---|
| Must choices have consequences? | [Choice of Games](https://www.choiceofgames.com/2016/12/how-to-write-intentional-choices/) wants intention and consequence. [Failbetter](https://www.failbettergames.com/news/the-decision-gap) defends reflective choices. Jon Ingold values buy-in ([report](https://gamedeveloper.com/design/should-games-have-meaningful-choices-)). | Ask the author at intake. Judge against the answer. |
| Numbers (words between choices, lines per bark pool, words per turn) | Gemini and Grok offered several. Choice of Games publishes house limits. Our strands found no evidence for a general limit. | None. Use a limit only when the author or publisher supplies it. |
| Clash between story and mechanics | [Hocking](https://www.clicknothing.com/click_nothing/2007/10/ludonarrative-d.html) treats it as damage. Others treat it as a subject. | Needs two quoted pieces of evidence. Always a question. |
| Should every character sound distinct? | Gemini and Grok flag shared voice. GPT cites a designer who defends a unified register. | Flag only where the script asks the player to tell speakers apart. |
| Who should the hero be? | Alexander Freed centres the player character *(not opened)*. Meg Jayanth limits the hero so others have agency ([report](https://www.pcgamer.com/the-case-for-giving-players-less-control-and-npcs-more/)). | Record the protagonist contract at intake. |

## Common advice the audit does not enforce

"Every choice must matter." "Players don't read." "Keep it short." "Show, don't tell." "Never take control away." "Cut
anything that repeats." Each has strong counterexamples. *Disco Elysium* builds character from trivial choices the game
remembers ([Game Developer](https://gamedeveloper.com/business/understanding-the-meaningless-micro-reactive-and-marvellous-writing-of-i-disco-elysium-i-)).
*80 Days* runs past half a million words and tempts players into bad decisions
([MCV](https://mcvuk.com/development-news/80-days-writer-tempt-your-players-into-making-bad-decisions/)).

## Games worth studying

Sourced lessons: *Disco Elysium* and *80 Days* (above); *Portal*, for asking playtesters to tell the story back
([Game Developer](https://www.gamedeveloper.com/pc/best-of-gdc-the-secrets-of-i-portal-i-s-huge-success)); *Hades*, for
failure that delivers story
([Game Developer](https://gamedeveloper.com/design/how-supergiant-weaves-narrative-rewards-into-i-hades-i-cycle-of-perpetual-death));
*Fallen London*, for storylets (Short, above). Named by two or more of the four answers, sources *(not opened)*: *Outer
Wilds* (every text works as a first text), *Dark Souls* (designed gaps in item lore), *Pentiment* (type as voice), *Kentucky
Route Zero* (choices with no right answer), *Firewatch* (conversation that survives interruption), *What Remains of Edith
Finch* (a new rule for each story).

## Left out on purpose

- **A script parser.** The audit reads scripts directly and accepts reports from the engine's own tools. If testing shows
  that models mistrace long scripts, a small mapping script is the next step.
- **Writing help.** The audit diagnoses. IFComp and Hosted Games both restrict AI-generated content
  ([IFComp rules](https://ifcomp.org/rules/), [Hosted Games](https://www.choiceofgames.com/write-a-hosted-game)).
- **Mechanics, art, audio and level design**, except where the author supplies facts about them.
