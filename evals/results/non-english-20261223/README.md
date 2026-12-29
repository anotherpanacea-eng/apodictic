# Italian, Spanish, French and German manuscripts, 2026-12-23

**Result.** The edit works in all four languages. Eight of eight runs finished, saved the manuscript intact, wrote to the
writer in the right language and quoted accurately, apart from one wrong word in each of the two German letters.
Three things go wrong: the automatic prose measurements are English and don't say so, several checks pass without having checked anything, and the letters mix in English labels and sometimes
misread a sentence.

Tested: apodictic `c199724` (v2.20.0 plus later changes), SETEC 2.1.0, Opus 5.6. The manuscripts are public-domain pieces of 960 to 2,560 words.

## What held up and what didn't

| Part | Tried on | Verdict |
| --- | --- | --- |
| Core edit, story | it, es, fr, de | Holds up. Findings rest on the text, and dialect and old spelling are respected |
| Core edit, argument, with the Dialectical Clarity kernel | it, es, fr, de | Holds up, with misreadings in Italian, French and German (below) |
| Argument Red Team | es | Holds up; the memo's labels were largely in English |
| Argument Persuasion | fr | Holds up; a few English labels |
| Short Fiction | it, fr | Usable. Its length bands and workshop rules (70/30 implicit to explicit) are given as general norms |
| Shelf Positioning | es | Holds up. It used Thema codes and Spanish venues and marked them unverified. It carries "shelf" over literally as *estante* |
| AI-prose, close reading | it (2), de | Holds up. Found none of its flags and refused to give an authorship verdict |
| AI-prose, SETEC measurements | all 8 | **Not valid.** See below |
| Argument Decision (ArgScope) | de | Structure labels usable. Comparisons with its averages are not: it found 0 hedges in a text with "beinahe" and "vielleicht" |
| Punctuation Cadence (script only) | it, es, fr, de | **Not valid as is.** Counts dialogue dashes as interruptions and French and Italian apostrophes as quotation marks (112 single-quote "pairs" in a French story with no single-quoted text) |
| Copyedit, light | fr | **Check it.** Two of seven queries were wrong, and its consistency search gave only false leads |

Not tried: the other audits, `/ready`, `/coach`, long books, and any language outside these four.

## The measurements lean towards "looks human"

SETEC's connective list, readability formula and thresholds are English. All eight pieces came back "Lightly smoothed", its
lowest band, with no flags and no language warning. That is not evidence, because a list of English connectives finds none
in Italian.

To check, the same deliberately formulaic short essay was written in English and Italian, sentence for sentence:

| | Band | Flags | Connectives per 1,000 |
| --- | --- | --- | --- |
| English | Heavily smoothed | sentence rhythm, connectives | 116 |
| Italian | Moderately smoothed | sentence rhythm | 0 |

The four AI-prose and Argument Decision runs all noticed this unprompted and told the writer the scores don't count. The skill now says so.

## Validators on accented and quoted text

**Fine:** Accented text went through the ledger, sidecar, contract hash and verbatim-quote checks. The annotated copy and
its HTML, Word, PDF and Obsidian exports passed on French. Project names such as `Perché_così`, `Straße_Übermut` and a
decomposed `Sustitución` passed the run gates.

**Wrong or empty:**

| Check | What happens |
| --- | --- |
| `refutation-evidence` | Didn't count « » as quotation marks. It warned in the Italian essay and the Spanish and French stories, and held up the French gate until the quotes were changed. **Fixed here** |
| `tone-check` | "A masterpiece, stunning and flawless" fails; "una obra maestra, deslumbrante e impecable" passes |
| `replacement-prose` | "Replace the last line with…" and "Add a scene where…" are caught in English and pass in Spanish |
| `synthesis-sections` | Translated headings fail, 13 of 14. Every run kept English headings with a translation beside them |
| `synthesis-coverage` | Crashes with a `ValueError` if the "estimated context utilization" phrase is translated |
| `preflight.sh` | Finds 0% dialogue and no usable point-of-view signal in all eight. In a plain C locale it skips one-letter words such as "è", "à", "á" and counts up to 3% short |
| HTML export | Marks every page `lang="en"`, which misleads screen readers |

## The second read

Sonnet 5.6 read each letter against its manuscript, without seeing the working notes.

- **Quotations:** well over 100 checked. Two were wrong: "aber" for "nur" in the German essay, "aufstehn" for "aufzustehn" in the German story.
- **Findings:** of 38 Must-Fix and Should-Fix findings, 8 were called sound, 25 arguable and 5 wrong. One of the five is our fault: the
  test's text conversion had run dialogue turns together in the Italian story, and the edit reported that.
- **Language:** correct and mostly natural. The common faults are literal translations of editorial jargon (*estante*, *pase*, *Behauptung bleibt
  bestehen*) and English left in tables, ratings and the appendix. One Spanish phrase says the wrong thing: "dar una muerte".

These wrong claims were checked against the manuscripts and are real:

- **French essay:** the letter's strongest objection says nothing in the text answers "educate them first". The end of the paragraph it quotes does.
- **German essay:** it says the bracket about women leaves its meaning unclear. The sentence blames the guardians.
- **Italian story:** it calls the last sentence's subordinate clause its main clause, then advises a change on that basis.
- **French copyedit:** it asks for a capital that is already there, and doubts an agreement that is correct ("un pied bot et chaussé").

## What changed, and the retest

1. `output-policy.md` has a language rule: what stays in English, what to translate, which checks prove nothing, and "parse before you correct".
2. `refutation_check.py` counts « ».
3. The prose-measurements skill and the language rule say to report SETEC scores as N/A outside English, including in a full edit's rhythm pass.

The Italian story (with its paragraphs repaired) and the Spanish essay were rerun on the new text:

| | Before | After |
| --- | --- | --- |
| English label and function words left in the letter, Italian story | 2.2% | 1.7% |
| Same, Spanish essay | 3.5% | 1.8% |
| Stress-test ratings and table headers | partly English | translated |
| Wrong grammar claims found by the reader | 1 (Italian) | 0 |
| Clear misreadings of the text | several | still at least one in each |

In these two reruns the rule cut the stray English and did not stop misreadings. Two pieces, run once each, on an earlier wording, can't show more than that. Much of what is left in English is text the validators
require. The Italian rerun also hit the crash in the table above by translating a pinned phrase, so the rule now names that phrase. A review after the reruns found two more spots where a translation would fail a validator, the Synthesis Coverage table and the Results Guide questions. The rule now names those too. A later review found that translating an audit name, an audit signal or a verdict band makes `audit-signal-propagation` or `severity-floor` pass without checking, and that `riga 120` or `Capitolo 2` does not count as a locator; a translated `Severity:` label skips the evidence check, even when the translation only sits between the word and its colon. All were reproduced, and the rule now covers them. A review on 2026-12-28 found more of the same kind: English-only checks the rule didn't list (`underdiagnosis-triggers`, hedging, `calibration-honesty`, `editor-scaffolding`), a table cell where an explained `Must-Fix` hides the row, and translated headings or labels in the ledger, contract and pass files. These were reproduced too. The rule now covers them, with a hand check where the scripts can't help.

### Retest of the final wording, 2026-12-28

The Italian story was edited again from scratch on the reviewed wording. Both gates cleared, the manuscript copy was intact, every quotation in the letter was exact, the working files kept their English templates, SETEC was left out, and the editor did the English-only checks by hand. That hand check found two severity triggers the script had passed.

It also showed a mistake in the rule. Stray English rose to 3.1%, because one clause told the editor to keep "any other label", so the stress test and effort levels stayed in English. The clause was narrowed, and only the letter was rewritten from the same diagnosis:

| Italian story | First run | First rule | Reviewed rule | Corrected rule |
| --- | --- | --- | --- | --- |
| English words left in the letter | 2.2% | 1.7% | 3.1% | 1.0% |
| Of those, outside the Synthesis Coverage note | 15 | 2 | 52 | 4 |

What remains is mostly the coverage note the validators require. The seven letter checks passed.

Misreadings remain. A second reader (Sonnet 5.6) judged the three Should-Fix findings as two arguable and one wrong, and the first letter called the narrator's jury role a mere pretext without noticing that the baron brings it up at line 87. The rewritten letter caught that. The corrected wording has had one letter in one language, with no full edit.

**An outside reader.** Gemini Neon High read the rewritten letter against the story, without knowing what the other readers had said. It would not send the letter to an Italian author.

- **Italian:** clean grammar and no invented words, with about a dozen calques from English ("Una prudenza", "la mia certezza è scesa", "il barone porta numeri").
- **English:** the coverage note the validators require is "opaque" to an author even with the Italian beside it. English names of passes and tables ("Reader Experience", "Beat map", "§Belief Failures") also leaked into cross-references. The word count above doesn't catch these.
- **Main findings:** the ending is arguable. The early answer at line 77 is wrong, as the first reader also said of the same finding. The finding about the son is wrong too, because the ending asks for pity for the father; the first reader had called that one arguable.
- **Main cause:** the letter holds a late nineteenth-century narrator to modern rules about showing before judging.

These are faults in the edit's judgement more than in the language rule, so a second rule was added for them.

### A rule for judging narration, 2026-12-29

`output-policy.md` now has "Judge Narration by Its Own Mode": name the kind of narration first, don't log its habits as faults, and keep full severity for a failure on its own terms. The Italian story was edited again from scratch.

| Italian story, full edits | Told too early (line 77) | Ending explains itself (line 117) | Son too thin | Should-Fix in total |
| --- | --- | --- | --- | --- |
| Before the rule, three runs | Should-Fix in all three | Should-Fix in all three | Should-Fix in one | 5, 2 and 3 |
| First wording, run b | left to the author | Should-Fix | only as a hostile reader's objection | 1 |
| First wording, run a | left to the author | Could-Fix | not raised | 0 |

- **Run b reported no prior exposure** to the story or the change. It is one run. The finding it kept is the one the outside reader called arguable, and it quotes the earlier lines that already say what the last sentence explains.
- **Run a is weaker.** It had been shown a note saying a fix to how edits judge older narration was under test.
- **Both planted faults were caught.** A copy was given two planted faults: a summary that empties the confession, and a thought no one could have told the narrator. The edit flagged both as Must-Fix and raised no other serious finding. The rule names those two kinds of fault, which makes them easier to catch.
- **Six more runs of the unaltered story don't count.** Four used the new rule and two the old wording. None raised a serious finding, but the four that were asked had been shown the outside reader's verdict, and the other two probably had. The old wording did as well as the new under those conditions, so they show nothing about the rule.

**Final wording.** A review by Codex found places where the first version could have excused real faults: suspense lost by telling early, a narrator in the moment knowing too much, a thin figure whose actions need a motive. The rule was reworded, approved on a second look, and tested again with two new edits. Both editors reported seeing nothing about the story beforehand; they were not asked about the rule.

| Final wording, one full edit each | Told too early (line 77) | Ending (line 117) | Son too thin | Must-Fix / Should-Fix |
| --- | --- | --- | --- | --- |
| The story | considered and dropped, citing the narrator who remembers | two Should-Fix: it states the unhappiness a third time, and it uses the death as proof of a verdict | not raised | 0 / 2 |
| The copy with two planted faults | the planted summary is a Should-Fix; the plain announcement is defended | Should-Fix | not raised | 1 / 2 |

The two findings the outside reader called wrong stay gone, and both planted faults are still caught, though the emptying summary is now Should-Fix instead of Must-Fix. The arguable note on the ending is as strong as it was before the rule, and the number of Should-Fix findings on the story is no lower than in the mildest earlier run.

Only one story in one language was tried, and no outside reader has read the new letters.

## Two sentences for the README

`README.md` was held by another change when this was written, so these are not included:

> APODICTIC has been tested on short pieces in Italian, Spanish, French and German: it writes back in your language and nearly always quotes the text exactly (two German quotations had a wrong word), though some headings stay in English and you should double-check its advice on grammar and on older styles. Its automatic prose measurements are built for English, so ignore those scores in other languages.

## Left for later

- **About language:** make preflight count words in UTF-8 and recognise dialogue dashes and « » (held by PR 517); have SETEC warn when the text isn't English;
  add a caution to the copyedit command; set the page language in HTML exports; make `synthesis-coverage` fail with a message.
- **Not about language, but hit in these runs:** `pass-header` can't find its own rules file unless given the path. The instructions'
  "Adversarial Reader Stress Test" heading is rejected by `synthesis-sections`. The results-guide template cites a file its validator rejects. Opus 5.6
  is missing from the model-tag table. `specificity-floor` ignores references shorter than four characters, such as L21. `docs/argument-state-schema.md`
  is cited but not shipped.

## Method and limits

- One run per piece, Opus 5.6, fresh context, supplied intake, standard mode, no web. Seven writers wrote in their own language; the German essay's
  writer wrote in English. The refutation and spot-check steps ran inline, not in a separate context.
- The texts are 18th to early 20th century, from Project Gutenberg, with author names removed. The models probably know some of them. Modern prose might fare differently.
- The second reader is also a Claude model, and some of its "arguable" calls are themselves arguable. No native speaker has read the letters; one was read by Gemini.
- There was no English control, so misreadings can't be blamed on language alone. The before-and-after comparison is one run each.
- The percentage of English words comes from a short word list, so read it as a trend.

| Piece | Source | Added audit |
| --- | --- | --- |
| Italian story | Capuana, "Un eccentrico" (42608) | AI-prose |
| Italian argument | Mozzoni, "Il da farsi" (64899) | AI-prose |
| Spanish story | Pardo Bazán, "Sustitución" (75814) | Shelf Positioning |
| Spanish argument | Arenal, *La igualdad*, part 2, ch. 4 (52502) | Red Team |
| French story | Maupassant, "Le Gueux" (14790) | Copyedit |
| French argument | Condorcet, "Sur l'admission des femmes" (79017) | Persuasion |
| German story | Kleist, "Das Bettelweib von Locarno" (6645) | AI-prose |
| German argument | Kant, "Was ist Aufklärung?" (30821) | Argument Decision |
