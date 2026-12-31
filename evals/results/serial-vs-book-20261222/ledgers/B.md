# Findings Ledger — Manuscript B

*Run 2026-12-22_opus56 · Full DE · single-agent, sequential*

Severity totals: 3 Must-Fix, 14 Should-Fix, 9 Could-Fix (26 findings). Severities were locked before the counter-check. Confidence values below are those after it.

Location key: Bk I or Bk II with the chapter, then the line in the snapshot `Manuscript_B_Manuscript_Snapshot_2026-12-22_opus56.md`.

## Pass 0: Reverse Outline — Ledger Entry

### Notable Findings

No separate finding. This pass supplies evidence for findings owned by other passes.

### Data Artifacts for Letter Reference

- **Scene table** — Every unit with lines, measured words and dialogue share. *(Pass 0.)*

### Cross-Pass Connections

- The gap at Bk II Ch. III feeds F-P2-05. (Connects to: Pass 2.)

### Unresolved Questions

- Is matter missing at Bk II Ch. III?

### Audit Triggers

- none

## Pass 1: Reader Experience — Ledger Entry

### Notable Findings

1. **Hetty and Mr. Carden's marriage depends on a story told elsewhere.** (F-P1-01, Should-Fix, confidence MEDIUM) The marriage is spoken of from the start as a disaster with a history: guilt, delirium, an avenging hand. When Helen finally tells it to Lorimer the narrator says only that she told the whole of it, and later refers to readers who have watched Hetty through earlier passages of her life. A reader of this book alone never learns how she won him, which is the best evidence of what she can do.
   Location: Bk I Ch. XX, L2333, Bk II Ch. I, L3989, Bk II Ch. VIII, L4545.
   Evidence: "Any readers who have watched this character through the various passages of her life"
   Fix direction: put the essential facts of the courtship into this book at the point where they raise the danger.
   Risk of the fix: a full back-story would slow Book II; a few exact facts are enough.
   *(See Pass 1, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P1-01",
 "mechanism": "The marriage is spoken of from the start as a disaster with a history: guilt, delirium, an avenging hand. When Helen finally tells it to Lorimer the narrator says only that she told the whole of it, and later refers to readers who have watched Hetty through earlier passages of her life. A reader of this book alone never learns how she won him, which is the best evidence of what she can do.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XX",
  "L2333",
  "Bk II Ch. I",
  "L3989",
  "Bk II Ch. VIII",
  "L4545"
 ],
 "evidence_quote": "Any readers who have watched this character through the various passages of her life",
 "fix_class": "put the essential facts of the courtship into this book at the point where they raise the danger",
 "risk_if_fixed": "a full back-story would slow Book II; a few exact facts are enough"
}
-->

2. **Essays delay the start of scenes.** (F-P1-02, Could-Fix, confidence HIGH) Several London chapters open or pause on general reflection: families met abroad, the staircase at a crush, the merits of a piece of music, types of dinner host. Some are sharp, but they come where the reader is waiting for a consequence.
   Location: Bk I Ch. XXII, L2399, Bk I Ch. XXXII, L3405, Bk I Ch. XXXIII, L3495, Bk II Ch. VI, L4337.
   Evidence: "Never was there such a charming union of ripe, old, but unfashionable"
   Fix direction: shorten the ones that interrupt a pending question and keep those that belong to the satire.
   Risk of the fix: the reflective voice is a period pleasure and part of the narrator's authority.
   *(See Pass 1, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P1-02",
 "mechanism": "Several London chapters open or pause on general reflection: families met abroad, the staircase at a crush, the merits of a piece of music, types of dinner host. Some are sharp, but they come where the reader is waiting for a consequence.",
 "severity": "Could-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XXII",
  "L2399",
  "Bk I Ch. XXXII",
  "L3405",
  "Bk I Ch. XXXIII",
  "L3495",
  "Bk II Ch. VI",
  "L4337"
 ],
 "evidence_quote": "Never was there such a charming union of ripe, old, but unfashionable",
 "fix_class": "shorten the ones that interrupt a pending question and keep those that belong to the satire",
 "risk_if_fixed": "the reflective voice is a period pleasure and part of the narrator's authority"
}
-->

### Data Artifacts for Letter Reference

- **Orientation and belief tables** — Where a reader loses place or trust. *(Pass 1.)*

### Cross-Pass Connections

- The stop-reading points match the display chapters. (Connects to: Pass 6, F-P2-03.)

### Unresolved Questions

- Would a first-time reader suspect the will or simply be lost?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Compression | See this pass | Indicated; not run, author declined optional audits |
| Scene Turn | See this pass | Indicated; not run, author declined optional audits |

## Pass 2: Structural Mapping — Ledger Entry

### Notable Findings

1. **The break between Aldous and Hetty never happens on the page.** (F-P2-01, Must-Fix, confidence HIGH) The relationship that drives the book from the rescue at the railway onward is ended by a second-hand report. Aldous learns at a dinner table that Hetty intercepted his letter and passed off Tennant's money as her own savings, tests her with veiled questions she does not recognise, and leaves the novel. She never learns she was found out, he never answers for what he promised her, and the reader is denied the collision the whole second half prepares.
   Location: Bk II Ch. VI, L4397, L4409, L4443, L4451, Bk II Ch. IX, L4595.
   Evidence: "it was the last time she ever saw him"
   Fix direction: give the discovery a direct consequence between the two leads, staged before or because of the poisoning, so that knowledge, obligation and desire meet in one scene.
   Risk of the fix: her not knowing she has already lost is a fine irony; a loud confrontation could flatten it into melodrama.
   *(See Pass 2, Findings and Analysis.)*
   *Counterevidence:* Bk II Ch. VI (L4441-L4451) may be meant as the confrontation in disguise: Aldous asks about “Your own little hoard” and she fails the test.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P2-01",
 "mechanism": "The relationship that drives the book from the rescue at the railway onward is ended by a second-hand report. Aldous learns at a dinner table that Hetty intercepted his letter and passed off Tennant's money as her own savings, tests her with veiled questions she does not recognise, and leaves the novel. She never learns she was found out, he never answers for what he promised her, and the reader is denied the collision the whole second half prepares.",
 "severity": "Must-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk II Ch. VI",
  "L4397",
  "L4409",
  "L4443",
  "L4451",
  "Bk II Ch. IX",
  "L4595"
 ],
 "evidence_quote": "it was the last time she ever saw him",
 "fix_class": "give the discovery a direct consequence between the two leads, staged before or because of the poisoning, so that knowledge, obligation and desire meet in one scene",
 "risk_if_fixed": "her not knowing she has already lost is a fine irony; a loud confrontation could flatten it into melodrama"
}
-->

2. **The last chapter settles the wrong questions.** (F-P2-02, Must-Fix, confidence HIGH) The book opens on Aldous's prospects, his marriage and Fenwick, but the final chapter spends about 1,700 words summarising the Carden household and ends on a legal note about the will. Miss Ormsby is last reported very ill and then forgotten, the ownership of Fenwick is left at counsel's opinion, and Aldous's changed view of both women leads to no act. The reader closes the book without an answer to the question the first chapter raised.
   Location: Bk II Ch. III, L4139, L4403, Bk II Ch. IX, L4589, L4599, L4601.
   Evidence: "It is scarcely worth while going more into these wretched details."
   Fix direction: rebuild the close around the three open promises (Aldous and Miss Ormsby, Fenwick, Hetty's reckoning), dramatise the decisive one and move or drop the legal note.
   Risk of the fix: tying everything off could blunt the cold, worldly tone that lets Hetty walk away unpunished by law.
   *(See Pass 2, Findings and Analysis.)*
   *Counterevidence:* Bk II Ch. IX (L4599) does settle Mr. Carden, Helen, Tennant and Lord John, down to “This was Mr. Tennant.” The ending may be chosen as Hetty's and not Aldous's.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P2-02",
 "mechanism": "The book opens on Aldous's prospects, his marriage and Fenwick, but the final chapter spends about 1,700 words summarising the Carden household and ends on a legal note about the will. Miss Ormsby is last reported very ill and then forgotten, the ownership of Fenwick is left at counsel's opinion, and Aldous's changed view of both women leads to no act. The reader closes the book without an answer to the question the first chapter raised.",
 "severity": "Must-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk II Ch. III",
  "L4139",
  "L4403",
  "Bk II Ch. IX",
  "L4589",
  "L4599",
  "L4601"
 ],
 "evidence_quote": "It is scarcely worth while going more into these wretched details.",
 "fix_class": "rebuild the close around the three open promises (Aldous and Miss Ormsby, Fenwick, Hetty's reckoning), dramatise the decisive one and move or drop the legal note",
 "risk_if_fixed": "tying everything off could blunt the cold, worldly tone that lets Hetty walk away unpunished by law"
}
-->

3. **The country-house half is long for what it changes.** (F-P2-03, Should-Fix, confidence HIGH) Chapters I to XVII take about 44 per cent of the book. The disinheritance, which starts the main plot, comes after about 36 per cent, and Chapters IX to XIV, some 16 per cent, are mostly dinners, charades and recitations that leave the main relationships close to where they were. The final two chapters, which hold the poisoning, its discovery and every outcome, take under 3 per cent.
   Location: Bk I Ch. IX, L907, Bk I Ch. X, L1111, Bk I Ch. XV, L1805, Bk I Ch. XVI, L1927, Bk II Ch. VIII, L4539.
   Fix direction: compress or combine the visit's set pieces around the turns they contain and spend the space on Book II.
   Risk of the fix: the leisure of the visit is part of the pleasure and makes the later cold felt; cutting too hard would lose both.
   *(See Pass 2, Findings and Analysis.)*
   *Counterevidence:* The set pieces carry turns: the mockery of the “dear little boy” in Bk I Ch. X and the Ormsbys' arrival in Bk I Ch. XII.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P2-03",
 "mechanism": "Chapters I to XVII take about 44 per cent of the book. The disinheritance, which starts the main plot, comes after about 36 per cent, and Chapters IX to XIV, some 16 per cent, are mostly dinners, charades and recitations that leave the main relationships close to where they were. The final two chapters, which hold the poisoning, its discovery and every outcome, take under 3 per cent.",
 "severity": "Should-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. IX",
  "L907",
  "Bk I Ch. X",
  "L1111",
  "Bk I Ch. XV",
  "L1805",
  "Bk I Ch. XVI",
  "L1927",
  "Bk II Ch. VIII",
  "L4539"
 ],
 "fix_class": "compress or combine the visit's set pieces around the turns they contain and spend the space on Book II",
 "risk_if_fixed": "the leisure of the visit is part of the pleasure and makes the later cold felt; cutting too hard would lose both"
}
-->

4. **Too many turns depend on chance.** (F-P2-04, Should-Fix, confidence MEDIUM) The railway accident is a fair opening accident. After it the plot also needs a will inside a gift from an enemy, the cholera death of one heir, the deaths of a widow and her unborn child, a pious ship's doctor landing that week, and a caller entering at the right moment. The turns favour Aldous without costing him anything, so his fortunes feel dealt instead of earned.
   Location: Bk I Ch. XXVII, L2985, Bk I Ch. XXXIV, L3659, Bk I Ch. XXXV, L3771, Bk II Ch. I, L3811, Bk II Ch. IX, L4595.
   Evidence: "Mr. Algernon has died of cholera."
   Fix direction: keep the opening accident and make at least two of the later turns follow from something a character has done.
   Risk of the fix: the characters' habit of crediting Providence is a running joke that needs some luck to work on.
   *(See Pass 2, Findings and Analysis.)*
   *Counterevidence:* The title is prepared at L2539 and L2771, and the arrival of the book follows from Sir Gilbert's contempt, sent “out of contempt” (L3657), so two of the turns are less arbitrary than they look.
   *Counter-check:* weakened; confidence HIGH to MEDIUM. Severity unchanged.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P2-04",
 "mechanism": "The railway accident is a fair opening accident. After it the plot also needs a will inside a gift from an enemy, the cholera death of one heir, the deaths of a widow and her unborn child, a pious ship's doctor landing that week, and a caller entering at the right moment. The turns favour Aldous without costing him anything, so his fortunes feel dealt instead of earned.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XXVII",
  "L2985",
  "Bk I Ch. XXXIV",
  "L3659",
  "Bk I Ch. XXXV",
  "L3771",
  "Bk II Ch. I",
  "L3811",
  "Bk II Ch. IX",
  "L4595"
 ],
 "evidence_quote": "Mr. Algernon has died of cholera.",
 "fix_class": "keep the opening accident and make at least two of the later turns follow from something a character has done",
 "risk_if_fixed": "the characters' habit of crediting Providence is a running joke that needs some luck to work on"
}
-->

5. **Key Book II events are referred to but not shown.** (F-P2-05, Should-Fix, confidence MEDIUM) Aldous's return, Sir Duncan's first visit and advice, the interception of the letter, the inquiry that exposes Hetty and the payment at the lock-up are all mentioned as things the reader already knows. The narrator even says we know the subject of a talk we have not been given. The reversal at Sir Duncan's table rests on evidence the reader never saw.
   Location: Bk I Ch. XXXIV, L3615, Bk II Ch. III, L4155, Bk II Ch. VI, L4395, L4397, L4407.
   Evidence: "We know what the subject of that talk was."
   Fix direction: check whether pages are missing from Bk II Ch. III; if not, stage the interception and plant the inquiry before the dinner.
   Risk of the fix: showing the interception removes the surprise at dinner and exchanges it for suspense.
   *(See Pass 2, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P2-05",
 "mechanism": "Aldous's return, Sir Duncan's first visit and advice, the interception of the letter, the inquiry that exposes Hetty and the payment at the lock-up are all mentioned as things the reader already knows. The narrator even says we know the subject of a talk we have not been given. The reversal at Sir Duncan's table rests on evidence the reader never saw.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XXXIV",
  "L3615",
  "Bk II Ch. III",
  "L4155",
  "Bk II Ch. VI",
  "L4395",
  "L4397",
  "L4407"
 ],
 "evidence_quote": "We know what the subject of that talk was.",
 "fix_class": "check whether pages are missing from Bk II Ch. III; if not, stage the interception and plant the inquiry before the dinner",
 "risk_if_fixed": "showing the interception removes the surprise at dinner and exchanges it for suspense"
}
-->

6. **Aldous's confession to Sir John is reported, not seen.** (F-P2-06, Could-Fix, confidence HIGH) The act that costs Aldous everything happens behind a door, and we hear of it from him and then from Sir John. The scene in the next chapter, where the deed is cut up, supplies much of the missing force, so the loss is limited, but the one moment when he is brave is the one we do not see.
   Location: Bk I Ch. XV, L1805, L1809, Bk I Ch. XVI, L1927.
   Evidence: "There’s been a dreadful business."
   Fix direction: consider staging a short part of the interview, or let the deed scene carry more of what was said.
   Risk of the fix: two confrontations close together could compete.
   *(See Pass 2, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P2-06",
 "mechanism": "The act that costs Aldous everything happens behind a door, and we hear of it from him and then from Sir John. The scene in the next chapter, where the deed is cut up, supplies much of the missing force, so the loss is limited, but the one moment when he is brave is the one we do not see.",
 "severity": "Could-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XV",
  "L1805",
  "L1809",
  "Bk I Ch. XVI",
  "L1927"
 ],
 "evidence_quote": "There’s been a dreadful business.",
 "fix_class": "consider staging a short part of the interview, or let the deed scene carry more of what was said",
 "risk_if_fixed": "two confrontations close together could compete"
}
-->

### Data Artifacts for Letter Reference

- **Movements table** — What changes and how much text comes before it. *(Pass 2.)*

### Cross-Pass Connections

- The missing scenes explain the thin feeling at the close. (Connects to: Pass 4, F-P4-01.)

### Unresolved Questions

- Is the silent break between the leads a choice?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Decision Pressure | See this pass | Indicated; not run, author declined optional audits |
| Scene Turn | See this pass | Indicated; not run, author declined optional audits |
| Compression | See this pass | Indicated; not run, author declined optional audits |

## Pass 3: Rhythm and Modulation — Ledger Entry

### Notable Findings

1. **Three scene types repeat with little change.** (F-P3-01, Should-Fix, confidence HIGH) Lord John drinks, insults his host and leers; a creditor or false friend humiliates Aldous; Mr. Carden denounces his wife and is led away. Each type works well once or twice, but the repeats seldom shift power or add information, so the London chapters lose tension while the reader waits for the next new fact. The narrator finally summarises one denunciation by asking whether we can imagine it.
   Location: Bk I Ch. XXII, L2411, Bk I Ch. XXIII, L2575, Bk I Ch. XXIV, L2707, Bk I Ch. XXX, L3307, Bk I Ch. XXXV, L3757, Bk II Ch. V, L4213, Bk II Ch. VII, L4459.
   Evidence: "Can we not fancy that incoherent torrent of reproach"
   Fix direction: keep the strongest instance of each type and require every repeat to change what someone knows or can do.
   Risk of the fix: the repetition conveys how wearing debt and sickness are; removing all of it would lighten both.
   *(See Pass 3, Findings and Analysis.)*
   *Counterevidence:* The denunciations do escalate, and Lord John says of one “I never, never saw such a situation”: at home, then in public, then before the doctor she is trying to win.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P3-01",
 "mechanism": "Lord John drinks, insults his host and leers; a creditor or false friend humiliates Aldous; Mr. Carden denounces his wife and is led away. Each type works well once or twice, but the repeats seldom shift power or add information, so the London chapters lose tension while the reader waits for the next new fact. The narrator finally summarises one denunciation by asking whether we can imagine it.",
 "severity": "Should-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XXII",
  "L2411",
  "Bk I Ch. XXIII",
  "L2575",
  "Bk I Ch. XXIV",
  "L2707",
  "Bk I Ch. XXX",
  "L3307",
  "Bk I Ch. XXXV",
  "L3757",
  "Bk II Ch. V",
  "L4213",
  "Bk II Ch. VII",
  "L4459"
 ],
 "evidence_quote": "Can we not fancy that incoherent torrent of reproach",
 "fix_class": "keep the strongest instance of each type and require every repeat to change what someone knows or can do",
 "risk_if_fixed": "the repetition conveys how wearing debt and sickness are; removing all of it would lighten both"
}
-->

2. **Two chapters step back in time without gain.** (F-P3-02, Could-Fix, confidence MEDIUM) The chapter on the new owner explains a quarrel Aldous has already described to Hetty, and the chapters after the Lydgate dinner go back over the same days. The reader has the outcome before the cause and gains little from the change of order.
   Location: Bk I Ch. XXI, L2391, Bk I Ch. XXVIII, L3129.
   Fix direction: put the bond interview before the visit to Harley-street, or shorten it to what the earlier account left out.
   Risk of the fix: hearing Aldous's version first does show how he tells his own story.
   *(See Pass 3, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P3-02",
 "mechanism": "The chapter on the new owner explains a quarrel Aldous has already described to Hetty, and the chapters after the Lydgate dinner go back over the same days. The reader has the outcome before the cause and gains little from the change of order.",
 "severity": "Could-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XXI",
  "L2391",
  "Bk I Ch. XXVIII",
  "L3129"
 ],
 "fix_class": "put the bond interview before the visit to Harley-street, or shorten it to what the earlier account left out",
 "risk_if_fixed": "hearing Aldous's version first does show how he tells his own story"
}
-->

### Data Artifacts for Letter Reference

- **Intensity table** — Where pressure rises and falls. *(Pass 3.)*

### Cross-Pass Connections

- The repeated scene types explain the level middle. (Connects to: Pass 6, F-P2-03.)

### Unresolved Questions

- How much of the concert would the author defend?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Compression | See this pass | Indicated; not run, author declined optional audits |

## Pass 4: Emotional Value Tracking — Ledger Entry

### Notable Findings

1. **Aldous never responds to Sir John's death.** (F-P4-01, Should-Fix, confidence MEDIUM) The night of the death is one of the best sequences in the book, and then two months pass between chapters. We never see Aldous hear the news, and when he does speak of his uncle it is only to blame him. The loss of the man who raised him has no felt aftermath, which also hides from him, and from us, how much Sir John's change of heart would have meant.
   Location: Bk I Ch. XVI, L1901, Bk I Ch. XVII, L2071, Bk I Ch. XVIII, L2103, Bk I Ch. XXI, L2377.
   Evidence: "Now a couple months have gone by since that night."
   Fix direction: give the death one brief, direct effect on Aldous, and let Hetty's later news reopen it.
   Risk of the fix: open grief could soften the brittle resentment that makes his decline convincing.
   *(See Pass 4, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P4-01",
 "mechanism": "The night of the death is one of the best sequences in the book, and then two months pass between chapters. We never see Aldous hear the news, and when he does speak of his uncle it is only to blame him. The loss of the man who raised him has no felt aftermath, which also hides from him, and from us, how much Sir John's change of heart would have meant.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XVI",
  "L1901",
  "Bk I Ch. XVII",
  "L2071",
  "Bk I Ch. XVIII",
  "L2103",
  "Bk I Ch. XXI",
  "L2377"
 ],
 "evidence_quote": "Now a couple months have gone by since that night.",
 "fix_class": "give the death one brief, direct effect on Aldous, and let Hetty's later news reopen it",
 "risk_if_fixed": "open grief could soften the brittle resentment that makes his decline convincing"
}
-->

### Data Artifacts for Letter Reference

- **Feeling table** — Movement of feeling by chapter. *(Pass 4.)*

### Cross-Pass Connections

- The absent grief lowers the value of the will. (Connects to: Pass 8, F-P8-02.)

### Unresolved Questions

- Is Aldous meant to be incapable of grief?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Emotional Craft | See this pass | Indicated; not run, author declined optional audits |

## Pass 5: Character Audit — Ledger Entry

### Notable Findings

1. **Aldous stops acting once he has fallen.** (F-P5-01, Should-Fix, confidence HIGH) His honest confession to Sir John is a real choice with a real price. After it he argues with creditors, refuses help from Tennant and Hetty, walks away from Miss Ormsby and is arrested; his restoration, his title and his knowledge of Hetty all arrive through other people. Because no later decision of his changes the plot, the nominal hero becomes an object that others lose or rescue.
   Location: Bk I Ch. XV, L1809, Bk I Ch. XXI, L2361, Bk I Ch. XXV, L2905, Bk I Ch. XXXIV, L3607, Bk II Ch. IX, L4595.
   Evidence: "I want nothing from any man. I can fight my own way."
   Fix direction: give him at least one costly decision in the London half and one in Book II whose result the plot depends on.
   Risk of the fix: his self-pity is accurate and funny; a more capable Aldous could lose the satire of the pampered heir.
   *(See Pass 5, Findings and Analysis.)*
   *Counterevidence:* His inaction may be the satire: he was “brought up to other things” (L2383) and cannot act.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P5-01",
 "mechanism": "His honest confession to Sir John is a real choice with a real price. After it he argues with creditors, refuses help from Tennant and Hetty, walks away from Miss Ormsby and is arrested; his restoration, his title and his knowledge of Hetty all arrive through other people. Because no later decision of his changes the plot, the nominal hero becomes an object that others lose or rescue.",
 "severity": "Should-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XV",
  "L1809",
  "Bk I Ch. XXI",
  "L2361",
  "Bk I Ch. XXV",
  "L2905",
  "Bk I Ch. XXXIV",
  "L3607",
  "Bk II Ch. IX",
  "L4595"
 ],
 "evidence_quote": "I want nothing from any man. I can fight my own way.",
 "fix_class": "give him at least one costly decision in the London half and one in Book II whose result the plot depends on",
 "risk_if_fixed": "his self-pity is accurate and funny; a more capable Aldous could lose the satire of the pampered heir"
}
-->

2. **Miss Ormsby is too absent to carry her half of the love story.** (F-P5-02, Should-Fix, confidence HIGH) She arrives almost a third of the way in, is seen mainly as an effect on others, and gives us her feelings chiefly in one talk with a landlady. Her one defiant choice, going to the party, is made off a misunderstanding, and after that night she falls ill offstage and is not seen again. Hetty's rivalry then has no felt opponent, and Aldous's loss of her has little weight.
   Location: Bk I Ch. XII, L1465, Bk I Ch. XXV, L2885, Bk I Ch. XXXI, L3381, Bk I Ch. XXXIII, L3479, Bk II Ch. III, L4139.
   Evidence: "I must show him I am free, and at all risks."
   Fix direction: strengthen her presence at the points where her will affects the outcome, and keep her in view through Book II.
   Risk of the fix: more time with her could slow the Hetty material, which is where the book is most alive.
   *(See Pass 5, Findings and Analysis.)*
   *Counterevidence:* She may be kept distant on purpose, so that the reader shares Aldous's mistake that she is “cold and” heartless (L3391).

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P5-02",
 "mechanism": "She arrives almost a third of the way in, is seen mainly as an effect on others, and gives us her feelings chiefly in one talk with a landlady. Her one defiant choice, going to the party, is made off a misunderstanding, and after that night she falls ill offstage and is not seen again. Hetty's rivalry then has no felt opponent, and Aldous's loss of her has little weight.",
 "severity": "Should-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XII",
  "L1465",
  "Bk I Ch. XXV",
  "L2885",
  "Bk I Ch. XXXI",
  "L3381",
  "Bk I Ch. XXXIII",
  "L3479",
  "Bk II Ch. III",
  "L4139"
 ],
 "evidence_quote": "I must show him I am free, and at all risks.",
 "fix_class": "strengthen her presence at the points where her will affects the outcome, and keep her in view through Book II",
 "risk_if_fixed": "more time with her could slow the Hetty material, which is where the book is most alive"
}
-->

3. **Hetty crosses from manoeuvre to poisoning without a visible threshold.** (F-P5-03, Should-Fix, confidence MEDIUM) For most of the book her harm is social: flattery, lies, delay. The step to sounding out Lorimer and then placing the draughts beside her husband is taken within two short chapters on a single evening. Earlier hints that she is waiting for a release exist, but the narrator describes only vexation, so the act reads as sudden instead of as the place she was always heading.
   Location: Bk I Ch. XXXV, L3757, Bk II Ch. V, L4265, Bk II Ch. VII, L4491, Bk II Ch. VIII, L4543, L4561.
   Evidence: "It was a pitiful desertion. It upset everything."
   Fix direction: place one or two earlier moments where she notices, and declines to look away from, what her husband's death would do for her.
   Risk of the fix: too much warning would spoil the shock and the narrator's dry reticence in the bedroom scene.
   *(See Pass 5, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P5-03",
 "mechanism": "For most of the book her harm is social: flattery, lies, delay. The step to sounding out Lorimer and then placing the draughts beside her husband is taken within two short chapters on a single evening. Earlier hints that she is waiting for a release exist, but the narrator describes only vexation, so the act reads as sudden instead of as the place she was always heading.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XXXV",
  "L3757",
  "Bk II Ch. V",
  "L4265",
  "Bk II Ch. VII",
  "L4491",
  "Bk II Ch. VIII",
  "L4543",
  "L4561"
 ],
 "evidence_quote": "It was a pitiful desertion. It upset everything.",
 "fix_class": "place one or two earlier moments where she notices, and declines to look away from, what her husband's death would do for her",
 "risk_if_fixed": "too much warning would spoil the shock and the narrator's dry reticence in the bedroom scene"
}
-->

4. **Lorimer comes very late to carry the climax.** (F-P5-04, Should-Fix, confidence MEDIUM) The doctor whose temptation decides the last act first appears about four fifths of the way through. He moves from open contempt to helpless attachment in a handful of meetings over a few days, and he leaves on a ship the next night. The reader has little time to value his faith before it is spent, so the struggle for him feels borrowed from another story.
   Location: Bk II Ch. I, L3811, Bk II Ch. II, L4089, Bk II Ch. V, L4327, Bk II Ch. VII, L4473, L4537.
   Evidence: "He arrived only a couple of days ago, and came to call onme."
   Fix direction: introduce him or his place in the household earlier, or merge his function with a character already known, and spread the stages of his weakening.
   Risk of the fix: his strangeness as an outsider is what makes Hetty curious about him.
   *(See Pass 5, Findings and Analysis.)*
   *Counterevidence:* His fall is staged in steps, from “the man was sincere” onward: her amusement (L3893), his apology (L4089), his public vindication by her (L4239), and the midnight talk (L4277).
   *Counter-check:* weakened; confidence HIGH to MEDIUM. Severity unchanged.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P5-04",
 "mechanism": "The doctor whose temptation decides the last act first appears about four fifths of the way through. He moves from open contempt to helpless attachment in a handful of meetings over a few days, and he leaves on a ship the next night. The reader has little time to value his faith before it is spent, so the struggle for him feels borrowed from another story.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk II Ch. I",
  "L3811",
  "Bk II Ch. II",
  "L4089",
  "Bk II Ch. V",
  "L4327",
  "Bk II Ch. VII",
  "L4473",
  "L4537"
 ],
 "evidence_quote": "He arrived only a couple of days ago, and came to call onme.",
 "fix_class": "introduce him or his place in the household earlier, or merge his function with a character already known, and spread the stages of his weakening",
 "risk_if_fixed": "his strangeness as an outsider is what makes Hetty curious about him"
}
-->

5. **Mrs. Aldous fades from a force to a listener.** (F-P5-05, Could-Fix, confidence HIGH) She is introduced as a famous political beauty who once managed a Cabinet circle. In London she is the gentle mother who soothes, and in Book II she is absent, although her son's ruin and recovery are her business too.
   Location: Bk I Ch. II, L109, Bk I Ch. XXI, L2363, Bk I Ch. XXXIV, L3607.
   Evidence: "a sort of political beauty"
   Fix direction: let her use her influence once, successfully or not, or present her more modestly at the start.
   Risk of the fix: an effective mother would weaken Aldous's isolation.
   *(See Pass 5, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P5-05",
 "mechanism": "She is introduced as a famous political beauty who once managed a Cabinet circle. In London she is the gentle mother who soothes, and in Book II she is absent, although her son's ruin and recovery are her business too.",
 "severity": "Could-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. II",
  "L109",
  "Bk I Ch. XXI",
  "L2363",
  "Bk I Ch. XXXIV",
  "L3607"
 ],
 "evidence_quote": "a sort of political beauty",
 "fix_class": "let her use her influence once, successfully or not, or present her more modestly at the start",
 "risk_if_fixed": "an effective mother would weaken Aldous's isolation"
}
-->

6. **Tennant's happy ending with Helen is not prepared.** (F-P5-06, Could-Fix, confidence HIGH) Tennant is first drawn to Hetty and works with her to help Aldous. The last page says he had long admired Helen. The two are hardly seen together, so the kindest outcome in the book arrives as information.
   Location: Bk I Ch. IX, L1077, Bk I Ch. XXVII, L3097, Bk II Ch. IX, L4599.
   Evidence: "This was Mr. Tennant."
   Fix direction: plant one or two moments in the London chapters where he notices her.
   Risk of the fix: too clear a courtship would lighten Helen's isolation.
   *(See Pass 5, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P5-06",
 "mechanism": "Tennant is first drawn to Hetty and works with her to help Aldous. The last page says he had long admired Helen. The two are hardly seen together, so the kindest outcome in the book arrives as information.",
 "severity": "Could-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. IX",
  "L1077",
  "Bk I Ch. XXVII",
  "L3097",
  "Bk II Ch. IX",
  "L4599"
 ],
 "evidence_quote": "This was Mr. Tennant.",
 "fix_class": "plant one or two moments in the London chapters where he notices her",
 "risk_if_fixed": "too clear a courtship would lighten Helen's isolation"
}
-->

### Data Artifacts for Letter Reference

- **Character cards** — Want, fear, method, change. *(Pass 5.)*

### Cross-Pass Connections

- The passive hero makes chance necessary. (Connects to: Pass 2, F-P2-04.)

### Unresolved Questions

- Who is the protagonist?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Character Architecture | See this pass | Indicated; not run, author declined optional audits |
| Female Interiority | See this pass | Indicated; not run, author declined optional audits |

## Pass 6: Scene Function — Ledger Entry

### Notable Findings

No separate finding. This pass supplies evidence for findings owned by other passes.

### Data Artifacts for Letter Reference

- **Set-up and payoff table** — What is planted and what is paid. *(Pass 6.)*

### Cross-Pass Connections

- The unpaid set-ups are the evidence for F-P8-04. (Connects to: Pass 8.)

### Unresolved Questions

- Which comic chapters matter most to the author?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Scene Turn | See this pass | Indicated; not run, author declined optional audits |

## Pass 7: POV and Voice — Ledger Entry

### Notable Findings

1. **The narrator's coyness becomes automatic.** (F-P7-01, Could-Fix, confidence MEDIUM) Asking what Hetty was thinking, or supplying a charitable guess, is the book's best comic tool. Used on almost every appearance it loses its edge, and at moments of real decision it sounds like the same joke.
   Location: Bk I Ch. XVII, L2059, Bk I Ch. XXVI, L2979, Bk II Ch. I, L3843, Bk II Ch. II, L4087.
   Evidence: "perhaps saying her prayers, and taking credit in the daily account"
   Fix direction: thin the device in ordinary scenes so that it cuts at the important ones.
   Risk of the fix: removing too many would make her transparent.
   *(See Pass 7, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P7-01",
 "mechanism": "Asking what Hetty was thinking, or supplying a charitable guess, is the book's best comic tool. Used on almost every appearance it loses its edge, and at moments of real decision it sounds like the same joke.",
 "severity": "Could-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XVII",
  "L2059",
  "Bk I Ch. XXVI",
  "L2979",
  "Bk II Ch. I",
  "L3843",
  "Bk II Ch. II",
  "L4087"
 ],
 "evidence_quote": "perhaps saying her prayers, and taking credit in the daily account",
 "fix_class": "thin the device in ordinary scenes so that it cuts at the important ones",
 "risk_if_fixed": "removing too many would make her transparent"
}
-->

2. **One quarrel changes into play-script.** (F-P7-02, Could-Fix, confidence HIGH) In the scene after the theatre the speeches of Lorimer, Aldous, Mrs. Carden and Patty are set out with names and stage directions, and the form is then dropped. It does not appear to mean anything, and it lowers the pressure of a tense scene.
   Location: Bk II Ch. V, L4233, L4235, L4247.
   Evidence: "Doctor Lorimer (quite calmly)"
   Fix direction: return the exchange to the narrator's usual form, or make the theatrical layout clearly deliberate.
   Risk of the fix: the script form does echo the play they have just left.
   *(See Pass 7, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P7-02",
 "mechanism": "In the scene after the theatre the speeches of Lorimer, Aldous, Mrs. Carden and Patty are set out with names and stage directions, and the form is then dropped. It does not appear to mean anything, and it lowers the pressure of a tense scene.",
 "severity": "Could-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk II Ch. V",
  "L4233",
  "L4235",
  "L4247"
 ],
 "evidence_quote": "Doctor Lorimer (quite calmly)",
 "fix_class": "return the exchange to the narrator's usual form, or make the theatrical layout clearly deliberate",
 "risk_if_fixed": "the script form does echo the play they have just left"
}
-->

### Data Artifacts for Letter Reference

- **Focus table** — Whose view leads where. *(Pass 7.)*

### Cross-Pass Connections

- The narrator's habit hides the threshold in F-P5-03. (Connects to: Pass 5.)

### Unresolved Questions

- Is the script layout deliberate?

### Audit Triggers

- none

## Pass 8: Reveal Economy — Ledger Entry

### Notable Findings

1. **The will that turns the plot is never made true or knowable.** (F-P8-01, Must-Fix, confidence HIGH) Sir John tells Hetty that a second, newly made will lies in the drawer. Two months later no will is found, yet the new owner is said to be administering legacies under an old one. The will that restores Aldous is a yellowed childhood document that falls out of a bequeathed book. The text never says whether Hetty took, hid, found or made it, never accounts for the new will, and no character asks. The hinge of the plot therefore reads as an error, not as a mystery.
   Location: Bk I Ch. XVII, L2049, Bk I Ch. XVIII, L2103, Bk I Ch. XXVIII, L3127, Bk I Ch. XXXIV, L3661, Bk II Ch. IX, L4601.
   Evidence: "I have another in that drawer much to the same tune"
   Fix direction: decide what actually happened to each will, make the documents agree, and let the reader learn it or be clearly invited to suspect it.
   Risk of the fix: explaining it fully could cost the useful doubt about how far Hetty would go before the poisoning.
   *(See Pass 8, Findings and Analysis.)*
   *Counterevidence:* The doubt may be deliberate: Hetty has “a smile of great” pleasure in the library (L2057) and Sir Gilbert cries “a clever forgery” (L3691).

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P8-01",
 "mechanism": "Sir John tells Hetty that a second, newly made will lies in the drawer. Two months later no will is found, yet the new owner is said to be administering legacies under an old one. The will that restores Aldous is a yellowed childhood document that falls out of a bequeathed book. The text never says whether Hetty took, hid, found or made it, never accounts for the new will, and no character asks. The hinge of the plot therefore reads as an error, not as a mystery.",
 "severity": "Must-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XVII",
  "L2049",
  "Bk I Ch. XVIII",
  "L2103",
  "Bk I Ch. XXVIII",
  "L3127",
  "Bk I Ch. XXXIV",
  "L3661",
  "Bk II Ch. IX",
  "L4601"
 ],
 "evidence_quote": "I have another in that drawer much to the same tune",
 "fix_class": "decide what actually happened to each will, make the documents agree, and let the reader learn it or be clearly invited to suspect it",
 "risk_if_fixed": "explaining it fully could cost the useful doubt about how far Hetty would go before the poisoning"
}
-->

2. **Hetty's worst silence goes unnoticed.** (F-P8-02, Should-Fix, confidence HIGH) Hetty knows on the night Sir John dies that he had relented and that another will existed, and she begins a letter to tell Aldous. The letter is never mentioned again. When he arrives ruined and bitter against the dead man she says nothing of either fact, and when she finally tells him he never asks why she waited. The strongest evidence against her is on the page but the book does not appear to know it.
   Location: Bk I Ch. XVII, L2051, L2057, Bk I Ch. XVIII, L2163, Bk I Ch. XXVII, L3021, Bk I Ch. XXXIV, L3651.
   Evidence: "The letter was to Aldous, no doubt to tell him of the joyful news"
   Fix direction: resolve the unsent letter and make her delay a visible choice with a motive and a cost.
   Risk of the fix: signalling it too early would turn her from an ambiguous friend into an open villain before the reader is ready.
   *(See Pass 8, Findings and Analysis.)*
   *Counterevidence:* Bk I Ch. XXXIV (L3647-L3651) lets her claim “I always said so,” which a sharp reader may take as proof that the book knows.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P8-02",
 "mechanism": "Hetty knows on the night Sir John dies that he had relented and that another will existed, and she begins a letter to tell Aldous. The letter is never mentioned again. When he arrives ruined and bitter against the dead man she says nothing of either fact, and when she finally tells him he never asks why she waited. The strongest evidence against her is on the page but the book does not appear to know it.",
 "severity": "Should-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XVII",
  "L2051",
  "L2057",
  "Bk I Ch. XVIII",
  "L2163",
  "Bk I Ch. XXVII",
  "L3021",
  "Bk I Ch. XXXIV",
  "L3651"
 ],
 "evidence_quote": "The letter was to Aldous, no doubt to tell him of the joyful news",
 "fix_class": "resolve the unsent letter and make her delay a visible choice with a motive and a cost",
 "risk_if_fixed": "signalling it too early would turn her from an ambiguous friend into an open villain before the reader is ready"
}
-->

3. **How Hetty knows about the draughts is not explained.** (F-P8-03, Should-Fix, confidence MEDIUM) Sir Duncan gives the bottles and the warning that two would be murder to Helen alone and tells her to say nothing. Hetty later goes straight to Helen's room, looks where they would be hidden and uses them as a weapon. Without a moment in which she learns what they are and who holds them, the crime depends on knowledge the reader has been told she was denied.
   Location: Bk II Ch. V, L4253, Bk II Ch. VIII, L4547, L4583.
   Evidence: "the best thing is to make you the guardian"
   Fix direction: let the reader see, however lightly, the moment she comes to know the dose and the keeper.
   Risk of the fix: an obvious overhearing scene would be clumsy and would give the ending away.
   *(See Pass 8, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P8-03",
 "mechanism": "Sir Duncan gives the bottles and the warning that two would be murder to Helen alone and tells her to say nothing. Hetty later goes straight to Helen's room, looks where they would be hidden and uses them as a weapon. Without a moment in which she learns what they are and who holds them, the crime depends on knowledge the reader has been told she was denied.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk II Ch. V",
  "L4253",
  "Bk II Ch. VIII",
  "L4547",
  "L4583"
 ],
 "evidence_quote": "the best thing is to make you the guardian",
 "fix_class": "let the reader see, however lightly, the moment she comes to know the dose and the keeper",
 "risk_if_fixed": "an obvious overhearing scene would be clumsy and would give the ending away"
}
-->

4. **Several planted threads are dropped.** (F-P8-04, Should-Fix, confidence HIGH) The French gentleman devoted to Miss Ormsby, the Paris past that makes Lord John call Mrs. Ormsby by another name, Sir John's election address and the candidacy that caused the quarrel, and Lord John's story of a wife he ruined all promise consequences. None arrives beyond passing leverage. The reader keeps space for debts the book does not pay.
   Location: Bk I Ch. IV, L419, Bk I Ch. XII, L1471, Bk I Ch. XVII, L1989, Bk I Ch. XXX, L3309, Bk II Ch. IX, L4599.
   Evidence: "Fanny Clarke, by the Immortal !"
   Fix direction: choose which of these threads the ending will use and cut or shrink the others.
   Risk of the fix: a crowded society novel needs loose ends; paying off all four would feel mechanical.
   *(See Pass 8, Findings and Analysis.)*
   *Counterevidence:* Lord John's knowledge of “Fanny Clarke” gives him his hold over her in Bk I Ch. XXII, and he does shut his door on Hetty in Bk II Ch. IX.

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P8-04",
 "mechanism": "The French gentleman devoted to Miss Ormsby, the Paris past that makes Lord John call Mrs. Ormsby by another name, Sir John's election address and the candidacy that caused the quarrel, and Lord John's story of a wife he ruined all promise consequences. None arrives beyond passing leverage. The reader keeps space for debts the book does not pay.",
 "severity": "Should-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. IV",
  "L419",
  "Bk I Ch. XII",
  "L1471",
  "Bk I Ch. XVII",
  "L1989",
  "Bk I Ch. XXX",
  "L3309",
  "Bk II Ch. IX",
  "L4599"
 ],
 "evidence_quote": "Fanny Clarke, by the Immortal !",
 "fix_class": "choose which of these threads the ending will use and cut or shrink the others",
 "risk_if_fixed": "a crowded society novel needs loose ends; paying off all four would feel mechanical"
}
-->

### Data Artifacts for Letter Reference

- **Who knows what** — Facts against the people who hold them. *(Pass 8.)*

### Cross-Pass Connections

- The will and the draughts share one weakness: means are not shown. (Connects to: Pass 2, F-P2-05.)

### Unresolved Questions

- What did happen to the will in the drawer?

### Audit Triggers

- none

## Pass 9: Thematic Coherence — Ledger Entry

### Notable Findings

1. **The closing judgement falls on the victim and spares the hero.** (F-P9-01, Should-Fix, confidence MEDIUM) The book's irony has aimed at a world that finds selfishness reasonable. At the end the narrator's sternest sentence is about Mr. Carden's weakness and self-will, while Aldous, who offered himself to a married woman and wrote cruelly to Miss Ormsby, goes abroad with his fortune improved and no comment. The moral weight lands away from the people the irony was built to expose.
   Location: Bk I Ch. XXXIV, L3663, Bk II Ch. III, L4151, Bk II Ch. IX, L4599, L4601.
   Evidence: "that long account of weakness and folly"
   Fix direction: decide who the final irony is aimed at and let Aldous's share of the harm be seen.
   Risk of the fix: a pointed moral would betray the narrator's habit of praising what he condemns.
   *(See Pass 9, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P9-01",
 "mechanism": "The book's irony has aimed at a world that finds selfishness reasonable. At the end the narrator's sternest sentence is about Mr. Carden's weakness and self-will, while Aldous, who offered himself to a married woman and wrote cruelly to Miss Ormsby, goes abroad with his fortune improved and no comment. The moral weight lands away from the people the irony was built to expose.",
 "severity": "Should-Fix",
 "confidence": "MEDIUM",
 "evidence_refs": [
  "Bk I Ch. XXXIV",
  "L3663",
  "Bk II Ch. III",
  "L4151",
  "Bk II Ch. IX",
  "L4599",
  "L4601"
 ],
 "evidence_quote": "that long account of weakness and folly",
 "fix_class": "decide who the final irony is aimed at and let Aldous's share of the harm be seen",
 "risk_if_fixed": "a pointed moral would betray the narrator's habit of praising what he condemns"
}
-->

2. **Stock Jewish creditors in the narrator's own voice.** (F-P9-02, Could-Fix, confidence HIGH) The jeweller's accent and the Hebrew solicitor are supplied by the narrator, not by a prejudiced character, and add nothing to Aldous's position beyond the type. The setting explains the attitude, but many present-day readers will stop there.
   Location: Bk I Ch. XXII, L2539, Bk I Ch. XXIV, L2713.
   Evidence: "the Jew jeweller, Rosenthal"
   Fix direction: decide whether the type is needed; if period prejudice is wanted, give it to a character the book is already judging.
   Risk of the fix: smoothing every period attitude would make the satire toothless.
   *(See Pass 9, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P9-02",
 "mechanism": "The jeweller's accent and the Hebrew solicitor are supplied by the narrator, not by a prejudiced character, and add nothing to Aldous's position beyond the type. The setting explains the attitude, but many present-day readers will stop there.",
 "severity": "Could-Fix",
 "confidence": "HIGH",
 "evidence_refs": [
  "Bk I Ch. XXII",
  "L2539",
  "Bk I Ch. XXIV",
  "L2713"
 ],
 "evidence_quote": "the Jew jeweller, Rosenthal",
 "fix_class": "decide whether the type is needed; if period prejudice is wanted, give it to a character the book is already judging",
 "risk_if_fixed": "smoothing every period attitude would make the satire toothless"
}
-->

### Data Artifacts for Letter Reference

- **Theme table** — State of each theme at the end. *(Pass 9.)*

### Cross-Pass Connections

- The last judgement depends on what the ending leaves out. (Connects to: Pass 2, F-P2-02.)

### Unresolved Questions

- Who is the last irony for?

### Audit Triggers

| Trigger | Evidence | Recommendation |
|---|---|---|
| Reception Risk | See this pass | Indicated; not run, author declined optional audits |

## Pass 10: Entity Tracking — Ledger Entry

### Notable Findings

1. **Miss Ormsby has two Christian names.** (F-P10-01, Could-Fix, confidence LOW) She is Alice when Aldous first mentions her and Fanny from the London chapters on. This may come from the copying of the file, so it is only a query.
   Location: Bk I Ch. I, L33, Bk I Ch. XXIV, L2725.
   Evidence: "Alice Ormsby"
   Fix direction: confirm the name and make it uniform; note that Fanny is also the name Lord John gives the mother.
   Risk of the fix: none.
   *(See Pass 10, Findings and Analysis.)*

<!-- apodictic:finding
{
 "schema": "apodictic.finding.v1",
 "id": "F-P10-01",
 "mechanism": "She is Alice when Aldous first mentions her and Fanny from the London chapters on. This may come from the copying of the file, so it is only a query.",
 "severity": "Could-Fix",
 "confidence": "LOW",
 "evidence_refs": [
  "Bk I Ch. I",
  "L33",
  "Bk I Ch. XXIV",
  "L2725"
 ],
 "evidence_quote": "Alice Ormsby",
 "fix_class": "confirm the name and make it uniform; note that Fanny is also the name Lord John gives the mother",
 "risk_if_fixed": "none"
}
-->

### Data Artifacts for Letter Reference

- **Continuity queries** — Facts that do not agree. *(Pass 10.)*

### Cross-Pass Connections

- The three wills and the draughts support F-P8-01 and F-P8-03. (Connects to: Pass 8.)

### Unresolved Questions

- Which name forms are the author's?

### Audit Triggers

- none

# Consolidation by mechanism

Severity is collated by the rule that the highest severity wins. Details and evidence stay in the pass entries above.

## Mechanism: Decisive events happen where the reader cannot see them

Collated severity: Must-Fix (highest severity wins). Convergence: (confirmed by Pass 1, Pass 2, Pass 4).

Findings: F-P2-01 (Must-Fix); F-P2-05 (Should-Fix); F-P4-01 (Should-Fix); F-P2-06 (Could-Fix).

Source: `Manuscript_B_Pass2_Structural_Mapping_2026-12-22_opus56.md`, `Manuscript_B_Pass2_Structural_Mapping_2026-12-22_opus56.md`, `Manuscript_B_Pass4_Emotional_Value_Tracking_2026-12-22_opus56.md`, `Manuscript_B_Pass2_Structural_Mapping_2026-12-22_opus56.md`.

## Mechanism: The ending answers other questions than the ones the book asked

Collated severity: Must-Fix (highest severity wins). Convergence: (confirmed by Pass 1, Pass 2, Pass 6, Pass 8, Pass 9).

Findings: F-P2-02 (Must-Fix); F-P8-04 (Should-Fix); F-P9-01 (Should-Fix).

Source: `Manuscript_B_Pass2_Structural_Mapping_2026-12-22_opus56.md`, `Manuscript_B_Pass8_Reveal_Economy_2026-12-22_opus56.md`, `Manuscript_B_Pass9_Thematic_Coherence_2026-12-22_opus56.md`.

## Mechanism: What Hetty knows, does and intends is not secured

Collated severity: Must-Fix (highest severity wins). Convergence: (confirmed by Pass 5, Pass 7, Pass 8, Pass 10).

Findings: F-P8-01 (Must-Fix); F-P8-02 (Should-Fix); F-P8-03 (Should-Fix); F-P5-03 (Should-Fix); F-P1-01 (Should-Fix).

Source: `Manuscript_B_Pass8_Reveal_Economy_2026-12-22_opus56.md`, `Manuscript_B_Pass8_Reveal_Economy_2026-12-22_opus56.md`, `Manuscript_B_Pass8_Reveal_Economy_2026-12-22_opus56.md`, `Manuscript_B_Pass5_Character_Audit_2026-12-22_opus56.md`, `Manuscript_B_Pass1_Reader_Experience_2026-12-22_opus56.md`.

## Mechanism: The lovers do not act, so chance does

Collated severity: Should-Fix (highest severity wins). Convergence: (confirmed by Pass 2, Pass 5).

Findings: F-P5-01 (Should-Fix); F-P5-02 (Should-Fix); F-P2-04 (Should-Fix); F-P5-05 (Could-Fix).

Source: `Manuscript_B_Pass5_Character_Audit_2026-12-22_opus56.md`, `Manuscript_B_Pass5_Character_Audit_2026-12-22_opus56.md`, `Manuscript_B_Pass2_Structural_Mapping_2026-12-22_opus56.md`, `Manuscript_B_Pass5_Character_Audit_2026-12-22_opus56.md`.

## Mechanism: Space is spent early and missing late

Collated severity: Should-Fix (highest severity wins). Convergence: (confirmed by Pass 0, Pass 1, Pass 2, Pass 3, Pass 6).

Findings: F-P2-03 (Should-Fix); F-P3-01 (Should-Fix); F-P5-04 (Should-Fix); F-P1-02 (Could-Fix); F-P3-02 (Could-Fix).

Source: `Manuscript_B_Pass2_Structural_Mapping_2026-12-22_opus56.md`, `Manuscript_B_Pass3_Rhythm_Modulation_2026-12-22_opus56.md`, `Manuscript_B_Pass5_Character_Audit_2026-12-22_opus56.md`, `Manuscript_B_Pass1_Reader_Experience_2026-12-22_opus56.md`, `Manuscript_B_Pass3_Rhythm_Modulation_2026-12-22_opus56.md`.

## Mechanism: Local matters

Collated severity: Could-Fix (highest severity wins). Convergence: (confirmed by single sources).

Findings: F-P7-01 (Could-Fix); F-P7-02 (Could-Fix); F-P5-06 (Could-Fix); F-P9-02 (Could-Fix); F-P10-01 (Could-Fix).

Source: `Manuscript_B_Pass7_POV_Voice_2026-12-22_opus56.md`, `Manuscript_B_Pass7_POV_Voice_2026-12-22_opus56.md`, `Manuscript_B_Pass5_Character_Audit_2026-12-22_opus56.md`, `Manuscript_B_Pass9_Thematic_Coherence_2026-12-22_opus56.md`, `Manuscript_B_Pass10_Entity_Tracking_2026-12-22_opus56.md`.

## Withdrawn findings

None. No finding was refuted in the counter-check.
