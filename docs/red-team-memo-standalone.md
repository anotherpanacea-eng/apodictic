# Red Team memo readable on its own — spec (apodictic)

**Status:** **Built 2026-12-14; acceptance passed 2026-12-15** (policy-brief fixture, Opus 5.5 seat; criteria 1 to 4 pass. The Ledger legend that read as escalating C0 rows was reworded: a triggered gate needs one Must-Fix finding on C0, which is an existing Must-Fix C0 row or one added finding, and leaves every row's tier as ranked.) Card AP-RTM.
**Estimate:** one prose PR, about 45 lines across five files. No validator, schema, gate or CI change.
**Provenance:** an author's report of 2026-12-11 after a 2.16.0 run on a book-length argument (private email; summarized here, not quoted). Line references are to `main` at `2cb03a7`.

---

## The problem

The author merged APODICTIC's findings with other reviewers' and handed the Red Team's hard-gate decision to an independent reviewer. Three things got in the way, all in the memo the writer actually reads:

1. **Two severity scales, no bridge on the page.** The Findings Ledger speaks Must-Fix / Should-Fix / Could-Fix; the memo speaks Fatal / Major / Manageable / Cosmetic. The mapping exists, but only in reference files, and the two copies disagree. Merging produced at least one real ambiguity about how serious a finding was.
2. **A gate can't be re-checked from the memo.** The Hard Gate Report is a free-text slot. The reviewer needed the skill, `Argument_State.md` and validator output to see why a gate fired.
3. **Nothing says what is mechanical.** Other audits have validators; Red Team has none, and the memo doesn't say which steps are judgment and which are arithmetic.

## What `main` does today

- Severity scale with "editorial implication": `skills/argument-audits/references/craft/argument-red-team.md:52-59`. Fatal → Must-Fix, Major → Should-Fix, **Manageable → "Could-Fix in high-consequence contexts"**, Cosmetic → note only.
- Propagation onto the ledger: `skills/core-editor/references/argument-audits-propagation.md:34-36`. Fatal → Must-Fix, Major → Should-Fix, **Manageable → Could-Fix (unconditional)**. No Cosmetic row. No row for the hard gates, although `argument-red-team.md:265` says they "escalate to Must-Fix regardless of other findings". `:95` already states that audit-local scales map onto the canonical scale and are not extra tiers.
- Ranking: tiers are audience-relative and ranked by exploitability (`argument-red-team.md:189-190`). The §10.4 table (`:284-299`) and the memo's ranking (`:340-343`) print only the RT tier.
- Hard gates HG-RT1 to HG-RT4 (`:263-272`) are arithmetic over the ranking: a Fatal on C0 with no Unexploited Defense; three or more Fatals across RT codes; RT10 on C0 rated "author would struggle"; RT1 and RT7 together. The ranking records RT code, tier, Distinguish class and blast radius (`:180-185`) but not which claim a row targets, and the memo never quotes C0. The Hard Gate Report is `[Gates triggered with explanation, or "No hard gates triggered."]` (`:373-374`).
- Mechanical checks in the argument family: only the AGD Move Audit has one (`validate.py argument-agd`; `skills/argument-audits/SKILL.md:39-41`). Nothing scripted reads a Red Team memo or §10.4.
- Packaging: root `LICENSE` (2,015 bytes) and `plugins/apodictic/LICENSE` (2,668 bytes) carry the same additional permission but different CC summary text and copyright years. `scripts/build-codex.mjs:696` copies the root one into the Codex and OpenAI packages; the Claude and Antigravity packages ship the plugin copy.

## Smallest change

1. **One mapping, shown in the memo (`argument-red-team.md`, about 10 lines).**
   - §3 severity table: Manageable → Could-Fix (drop "in high-consequence contexts"); Cosmetic → no ledger entry.
   - Add a **Ledger** column to the §10.4 table and to the memo's Vulnerability Ranking, plus one legend line under each: "Tier is the adversary's view for the stated audience. Ledger is the editorial severity for the contract's target audience; a triggered hard gate makes the C0 finding Must-Fix."
2. **Propagation table agrees (`argument-audits-propagation.md`, 2 rows).** Add "Any HG-RT gate triggered → Must-Fix on the C0 finding" and "RT-flag at Cosmetic → no ledger entry".
3. **Gate evidence the reader can recompute (`argument-red-team.md` §5 Step 5 and §9, about 15 lines).**
   - Step 5 records a sixth field per vulnerability: **Target**, `C0` or a subclaim ID from `Argument_State.md` (the §1 cash-out ID on an ADDRESS run). Same column in both ranking tables. Cross-examination questions are numbered (CX1, CX2 …) and keep their difficulty rating.
   - The memo header quotes C0 verbatim from `Argument_State.md` §2 (Claim Architecture).
   - The Hard Gate Report becomes a fixed table with every §8 gate (HG-RT1 to HG-RT7), always present: Gate · Condition · Inputs (ranking row numbers, CX number) · Result (TRIGGERED / NOT TRIGGERED). The §10.4 "Hard gates triggered" line stays.
   - One sentence for hand-off: "To let another reviewer re-check the gates, send this memo. To let them re-judge the tiers, add `Argument_State.md` and the Manuscript Snapshot."
4. **Say what is mechanical (about 8 lines).**
   - `argument-audits/SKILL.md`: a **Mechanical check** column in the protocol table. AGD: `validate.py argument-agd`. The others: none (judgment).
   - `argument-red-team.md` §8: three lines. Judgment: adversary profile, vulnerabilities, tiers, Distinguish class. Arithmetic anyone can recompute from the memo: counts, HG-RT1 to HG-RT4 and HG-RT6; HG-RT5 and HG-RT7 rest on a judgment but name their rows. Checked by script: nothing in this audit.
5. **README (2 sentences)** under the editorial-letter step: audits keep local scales; each maps onto Must-Fix / Should-Fix / Could-Fix in the ledger; pointer to the propagation table. The Results Guide stays severity-free (its firewall bans these tokens).
6. **LICENSE dedup (2 lines).** Make root `LICENSE` byte-identical to `plugins/apodictic/LICENSE`, and have `build-codex.mjs:696` copy the plugin file.
7. One `changelog.d/` fragment.

## Behavior it protects

- A writer merging the memo with another reviewer's notes sees one editorial severity per vulnerability, and both mapping tables give the same answer.
- A reviewer with only the memo can confirm or dispute each hard-gate result: which rows, which claim, which CX question.
- The writer can tell at a glance that Red Team output is judgment, with no script behind it.
- Every package ships the same LICENSE text.

## Deletion test

- **No validator.** A Red Team checker would mostly re-check table shape. The gates become hand-checkable from item 3, which is what the report asked for. If a gate result is disputed in practice, a small recompute over the fixed table is the next step, as its own card.
- **No export bundle.** The project folder already holds the memo, `Argument_State.md`, Contract and Snapshot; item 3's hand-off sentence names them.
- **No new severity field.** The Ledger column is the single severity the writer needs, and it reuses the ledger's own scale.

## Acceptance check

A manual Red Team run on `evals/fixtures/argument-benchmark/policy-brief-uncompared/broken/fixture.md` (Dialectical Clarity first, to populate `Argument_State.md`), read by hand and recorded in the build PR:

1. Every ranking row has a Tier, a Ledger value and a Target; Manageable rows read Could-Fix and Cosmetic rows carry no ledger value.
2. All seven gates appear in the Hard Gate Report, and recomputing each from the memo alone gives the recorded result.
3. `validate.sh --check-all` green (the prose and table edits touch no validator, but the registry and dashboards read skill files).
4. `unzip -p` on a locally built Codex archive shows the same LICENSE as `plugins/apodictic/LICENSE`.

## Owner decisions (2026-12-13)

1. **Manageable:** always Could-Fix, matching the propagation table.
2. **Gate on a subclaim:** any triggered HG-RT gate lands its Must-Fix on C0.
