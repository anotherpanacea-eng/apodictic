# Try a Revision: worked example

Synthetic project, invented for this example (no real manuscript). It shows the output of revision-coach §11 for a cut, a move and a compare. The coach writes nothing to the project; everything below is said in the conversation.

## The map the coach reads

**Pass 0 reverse outline (12 scenes):**

| Scene | What happens | What the reader learns |
|---|---|---|
| S1 | Wren finds the ferry ledger in her late father's desk | The ledger lists crossings that never happened |
| S2 | Wren meets Tomas, the ferry's mechanic | Tomas knew her father |
| S3 | Night crossing; Wren sees a second boat without lights | Someone runs the river at night |
| S4 | Tomas fixes the engine and pockets a brass key | Tomas hides something |
| S5 | Town meeting about the bridge vote | The ferry closes if the bridge passes |
| S6 | Wren reads the ledger's coded column | The code matches tide tables |
| S7 | Storm; the ferry runs aground | |
| S8 | Wren and Tomas wait out the storm | Tomas admits he and her father ran the night boat |
| S9 | Wren tests the code on a real tide | The code gives landing times |
| S10 | The night boat lands; Wren follows | The cargo is people, not goods |
| S11 | Bridge vote | |
| S12 | Wren takes the ferry out with the key | |

**Setup–Payoff Ledger:**

| Id | Setup | Payoff | Anchor |
|---|---|---|---|
| SP-01 | S1 ledger lists crossings that never happened | S10 the cargo | S1, S10 |
| SP-02 | S4 brass key | S12 Wren uses the key | S4, S12 |
| SP-03 | S6 code matches tide tables | S9 code gives landing times | S6, S9 |
| SP-04 | S3 boat without lights | S8 admission | "early chapters", S8 |

SP-04's setup anchor is coarse ("early chapters"), as the ledger allows.

**Findings Ledger (open):** `F-P2-01` middle sags in S5 to S7 (Must-Fix); `F-P8-02` the S8 admission comes before the reader has reason to doubt Tomas (Should-Fix).

**Protected Elements (prose list, no ids):** "the father's handwriting in the ledger"; "the storm as the turn of the book".

**Author decisions:** S11 (bridge vote) is Keep, locked.

## Request

> What would I lose if I (A) cut S5, (B) move S9 before S6, or (C) compare my current order with S3 and S6 swapped?

## Option A: cut S5

| What it touches | Basis |
|---|---|
| S5 is where the outline records that the ferry closes if the bridge passes. S11 (bridge vote) is a locked Keep; does the vote still carry stakes without S5? | Outline S5; author decision on S11 |
| `F-P2-01` names S5 as part of the middle sag. The cut may reduce it; the outline cannot show that it resolves it | Findings Ledger |
| Whether any other scene states the closure | **Unknown**: the outline records none, which is not the same as none existing |
| Whether S12 depends on the closure | **Unknown**: the outline does not link them |

**What the outline cannot tell:** whether S11 lands without S5's setup.

**Smallest next check:** read S11 and S12 for any restatement of the closure.

## Option B: move S9 before S6

| What it touches | Basis |
|---|---|
| `SP-03`: S9 (the code gives landing times) is the payoff of S6 (the code matches tide tables). The move puts the payoff before its setup. Can the reader follow the landing times before learning the code? | Ledger SP-03 |
| S9's "what the reader learns" would come before S7 and S8, the storm pair named in "the storm as the turn of the book" (Protected Element). Does the turn still sit where it did? | Outline; Protected Elements |
| Whether S9 stands on its own without S6 | **Unknown**: the outline records what the reader learns, not what the scene assumes |

This is the hostile case: a payoff placed before its setup. It is reported as a question, never as an error, because the writer may want the reader to see the result before the method.

**What the outline cannot tell:** whether reversing the order reads as a deliberate mystery or as a gap.

**Smallest next check:** read S9 on its own, then S6.

## Option C: compare current order with S3 and S6 swapped

| What it touches | Basis |
|---|---|
| `SP-03` (S6 code, then S9 landing times) keeps its order: S6 would still precede S9 | Ledger SP-03 |
| S4 (Tomas pockets the key) would follow the code scene instead of the night crossing. Does the key read as suspicious without S3 first? | **Unknown**: the outline records no link between S3 and S4 |
| `SP-04` (boat without lights, then the admission) | **Unknown**: its setup is anchored only to "early chapters", so the outline cannot say whether the swap moves it |

**What the outline cannot tell:** which order builds suspicion of Tomas better. That is the writer's call.

**Smallest next check:** read S3 and S4 together, then S6.

## What did not change

No finding state, disposition, ledger row, author decision, coaching log, session plan or `README.md` row changed. If the writer picks an option, the coach offers Retcon Planning Door A or a session plan.

## Missing map (hostile case)

If the project had no Pass 0 outline, the coach would say: "I don't have a reverse outline for this draft, so I can't map what the cut touches. Building one is a Core Editor Pass 0 run, one full-manuscript mapping pass. Want me to hand off to that?" It waits for a yes, and it would not sketch a map from memory.
