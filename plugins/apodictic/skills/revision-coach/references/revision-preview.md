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

> What would I lose if I (A) cut S5, (B) move S8 after S10, or (C) compare my current order with S3 and S6 swapped?

## Option A: cut S5

| What it touches | Basis |
|---|---|
| The reader no longer learns the ferry closes if the bridge passes; S11 (bridge vote, locked Keep) and S12 presuppose it | Outline S5, S11, S12; author decision on S11 |
| `F-P2-01` names S5 as part of the sag; the cut addresses part of it | Findings Ledger |
| Whether the bridge stakes reach the reader anywhere else | **Unknown**: the outline records no other scene that states them |

**What the outline cannot tell:** whether S11 still lands without S5's setup, or whether a line elsewhere already carries the stakes.

**Smallest next check:** read S11 and S12 for any restatement of the closure.

## Option B: move S8 after S10

| What it touches | Basis |
|---|---|
| `SP-04` (night boat, then admission): the payoff would follow S10, where the reader has already seen the night boat land | Ledger SP-04 |
| `F-P8-02` (admission too early): the move addresses it | Findings Ledger |
| "the storm as the turn of the book" (Protected Element): S7 and S8 are the storm pair; the move splits them | Protected Elements |
| S9 and S10 presuppose Wren trusts Tomas enough to follow the boat; whether that trust comes from S8 | **Unknown**: the outline does not say |
| SP-04's setup position | **Unknown**: anchored only to "early chapters" |

This option places a payoff after a scene that may already answer it. That is reported as a question, not an error.

**What the outline cannot tell:** whether S10 lands harder or softer once the reader has not yet heard Tomas's admission.

**Smallest next check:** read S7, S8 and the opening of S9.

## Option C: compare current order with S3 and S6 swapped

| What it touches | Basis |
|---|---|
| `SP-03` (code, then landing times) is unaffected: S6 still precedes S9 | Ledger SP-03 |
| S4 (Tomas pockets the key) would follow the code scene instead of the night crossing; whether the key reads as suspicious without S3 first | **Unknown**: the outline records no link between S3 and S4 |
| `SP-04` setup would move later; its anchor is coarse | **Unknown** |

**What the outline cannot tell:** which order builds suspicion of Tomas better. That is the writer's call.

**Smallest next check:** read S3 and S4 together, then S6.

## What did not change

No finding state, disposition, ledger row, author decision, coaching log, session plan or `README.md` row changed. If the writer picks Option B, the coach offers Retcon Planning Door A or a session plan.

## Missing map (hostile case)

If the project had no Pass 0 outline, the coach would say: "I don't have a reverse outline for this draft, so I can't map what the cut touches. Building one is a single Core Editor pass (Pass 0), not a full read. Want me to hand off to that?" It would not sketch a map from memory.
