# Supplied intake for blind and batch runs — spec (apodictic)

**Status:** **Built 2026-12-14. Acceptance passed 2026-12-27** (three cases on the policy-brief fixture, worked through to the contract by an Opus 5.6 seat; no diagnosis passes run). The two caveats of the 2026-12-15 run are closed: an answers file can now carry GOAL and EXECUTION MODE, and the fiction residue in run-core questions 22-25 and the pass headers is gone. Card AP-BLIND.
**Estimate:** one prose PR, about 40 lines across five files. No validator, schema or new artifact type; the answers file reuses the contract's own headings.
**Provenance:** an author's report of 2026-12-11 after a 2.16.0 run on a book-length argument (private email; summarized here, not quoted), plus defect 2 of the AP-ANP acceptance run of 2026-12-10 (intake and contract still fiction-only). Line references are to `main` at `2cb03a7`.

---

## The problem

To keep several readings independent, the author could not let the engine put intake questions to the writer mid-session. He skipped the intake and ran audits directly as a reading procedure. That worked, but it lost what intake gives a run: the contract, the confirmed form, and the provenance of each answer. There is no documented way to hand over the intake answers before a run and have it ask nothing.

Separately, the AP-ANP acceptance run found the intake has no argument variant: a literal run asks a policy-brief author for a protagonist, an inciting incident and a midpoint. Both acceptance runs skipped those questions by judgment. A supplied-answers file needs argument headings to exist, so the two fixes are one change.

## What `main` does today

- Intake always runs: `skills/core-editor/SKILL.md:66-68`. Router fields (`artifact`, `goal`, `concern`, `constraints`, `operator`) count as pre-filled and skip redundant questions. Nothing covers the contract questions themselves.
- Contract draft and questions are fiction-only: `run-core.md:28-41` (GENRE, HEAT LEVEL, ENDING TYPE …) and `:75-101` (protagonist, wants, "The Lie", inciting incident, midpoint, climax). Narrative nonfiction has an optional extra block (`:45`); argument runs have none. `contract-template.md:66-90` "Key Intake Answers" is the same fiction list.
- Argument intake asks for writer confirmation in three places: a `generative` (lens or exploratory) register, AT6 address, and AT4 testimony purpose (`skills/nonfiction-argument-engine/SKILL.md:131-140`).
- Non-interactive fallbacks that already exist: the uncertainty interview is skipped on a non-interactive host (`intake-interview.md:17-19`); Pass 7 builds a POV map itself and labels it "not author-confirmed" (`run-full.md:142`). Their provenance labeling is the convention this spec reuses.
- Other questions a run can ask: execution mode for manuscripts over 40k words (`intake-router-runtime.md` §2b, with a default per goal at `:134` and `:152`) and a declined Hard Prerequisite fork (`pass-dependencies.md:218`).
- `/start` resumes with zero questions only when a contract already exists (`commands/start.md:37`).

## Smallest change

1. **Argument intake headings (`nonfiction-argument-engine/SKILL.md` §1, about 12 lines).** One short block the intake drafts from the text and then confirms, in place of the fiction schema and questions:

   ```
   FORM / AT: [op-ed, policy brief, … ; AT code]
   AUDIENCE: [who must be moved, and their starting posture]
   STAKES: [ordinary / high-stakes]
   CENTRAL CLAIM (C0): [one sentence, drafted from the text]
   PURPOSE: [advance a claim / address (AT6) / be heard (AT4)]
   REGISTER: [asserted / generative (lens or exploratory)]
   NOT ARGUING: [the anti-claim]
   NON-NEGOTIABLES / KNOWN PROBLEMS / DRAFT STAGE
   ```

   PURPOSE and REGISTER are where the existing confirmations are recorded.
2. **Fiction questions off on argument runs (`run-core.md`, 1 line).** At the top of §Hypothesis-Driven Intake Questions: on an argument-shaped run, use the block in `nonfiction-argument-engine/SKILL.md` §1 instead of the Contract Schema fields and Questions 1-21, and the missing fiction fields are never a finding. Mirror it in `contract-template.md` with a one-line pointer under Key Intake Answers.
3. **Supplied intake (`intake-router-runtime.md`, new short §8, about 15 lines; one pointer line in `core-editor/SKILL.md` §1).** If the writer gives a `[Project]_Intake_Answers.md` (or pastes one) using either heading set:
   - The run asks no intake questions. The contract is still drafted from the text, and each field is marked **author-supplied** or **inferred, not author-confirmed**.
   - A `generative` register, AT6, or an AT4 "be heard" purpose counts as confirmed only when the file states it. Otherwise the asserted default applies, labeled as inferred.
   - The uncertainty interview is not asked; its queries go into the contract as unresolved questions.
   - Execution mode takes the §2b default for the stated goal unless the file names one.
   - A declined Hard Prerequisite takes path (b): the run downgrades, records the blind-spot disclosure, and says so in the letter. It runs the prerequisite only if the file says to.
4. **Say it where writers look (about 4 lines).** `commands/start.md` and the README: for blind or batch runs, put the answers in `[Project]_Intake_Answers.md` before starting; the run will ask nothing and will mark what it inferred.
5. One `changelog.d/` fragment.

## Behavior it protects

- A blind or batch run of a full diagnosis completes without asking the writer anything, and the contract shows which answers came from the writer and which the run inferred.
- A lens reading (the author's AT5 case) keeps its full burden on cash-outs, and is never assumed without the writer's word.
- A policy-brief or op-ed author is never asked for a protagonist, a midpoint or a climax.

## Deletion test

- **No schema or validator.** The answers file uses the contract's own headings; `contract-check` still covers the resulting contract.
- **No new mode flag.** The mode is triggered by the file's presence. Without the file, intake behaves as today.
- **Item 2 without item 3** would fix only the AP-ANP defect. **Item 3 without item 1** would leave argument writers no headings to fill in.

## Acceptance check

Manual runs on the AP-ANP policy-brief fixture (`evals/fixtures/argument-benchmark/policy-brief-uncompared/broken/fixture.md`), read by hand and recorded in the build PR:

1. With a complete `[Project]_Intake_Answers.md`: the run asks nothing, the contract carries no fiction fields, and every field reads author-supplied.
2. With REGISTER and PURPOSE left out: the run asks nothing, records the asserted default and an advancing-a-claim purpose, and labels both inferred, not author-confirmed.
3. Without the file, on an interactive host: intake asks the argument block, not the fiction questions.

## Owner decisions (2026-12-13)

1. **Declined Hard Prerequisite under supplied intake:** downgrade and say so (path (b) with the disclosure); the run never blocks.
2. **File name:** `[Project]_Intake_Answers.md`, labeled with the project like other run artifacts.
