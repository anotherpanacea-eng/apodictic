# APODICTIC: anotherpanacea's Development Editor

A development editor for fiction **and** argument-shaped nonfiction. It reads what you wrote, diagnoses the structure of a story *or* an argument, and leaves your prose alone unless you ask.

```mermaid
flowchart TD
    S(["Type /start"]) --> Q1{"1 · What do you have?"}
    Q1 -->|A manuscript — novel, story, draft| Q2
    Q1 -->|An argument-shaped piece — op-ed, brief, testimony, essay| Q2NF
    Q1 -->|An idea or fragments| Q2
    Q1 -->|A series| Q2
    Q2NF{"2NF · What do you want with this argument?"} --> Q3NF{"3 · Anything that changes how we work?<br/>deadline · sensitive content · editing for someone else"}
    Q3NF --> LNF["Nonfiction Argument Engine<br/>→ Dialectical Clarity letter + marked-up piece"]
    Q2{"2 · What do you want?<br/>(your options depend on what you have)"} --> Q3{"3 · Anything that changes how we work?<br/>deadline · nonfiction · sensitive content · editing for someone else · writing group"}
    Q3 --> L["Your workflow<br/>→ editorial letter or structural plan"]
    L -. the Firewall:<br/>never .-> X["rewrite your prose"]
    LNF -. the Firewall:<br/>never .-> X
    style X stroke-dasharray: 5 5,color:#9ca3af
```

*Every edit starts at `/start`: three plain-language questions — the second's options depend on the first — route you to the right workflow. Nonfiction & argument work is reachable either as an up-front choice or by flagging it at the third question; both land in the Nonfiction Argument Engine. ([Walk the specific routes in the interactive route explorer](https://anotherpanacea-eng.github.io/apodictic/plugins/apodictic/route-explorer.html).)*

*[Watch the route draw itself, step by step →](https://anotherpanacea-eng.github.io/apodictic/docs/assets/drawn/apodictic-start-firewall.html) (click or press Space to advance; a [still image](docs/assets/drawn/apodictic-start-firewall.svg) too). Or [watch the 30-second clip](https://anotherpanacea-eng.github.io/apodictic/docs/assets/motion/#start).*

## Why This Exists

Every AI writing tool I tried wanted to rewrite my prose. What I wanted was what a good developmental editor does: read my manuscript, figure out what it's trying to be, and tell me where it's working and where it isn't. Structurally. Without touching my sentences.

So I built one. Then I kept building, because the same discipline applies to arguments.

## How It Works

**For fiction:** APODICTIC reads a manuscript, predicts its "contract" (genre, reader promise, controlling idea) from the text alone, then measures the work against that contract. When the inferred contract doesn't match what you intended, that mismatch is the diagnostic signal: the text isn't communicating what you think it is. It runs 11 analytical passes (reverse outline, reader experience mapping, structural diagnosis, character architecture, reveal economy, pacing analysis, and more), each calibrated to your genre. Genre modules adjust what counts as a problem. A slow opening can be a feature in literary fiction and a defect in a thriller.

*[Watch the contract check draw itself, step by step →](https://anotherpanacea-eng.github.io/apodictic/docs/assets/drawn/apodictic-contract-inference.html) (click or press Space to advance; a [still image](docs/assets/drawn/apodictic-contract-inference.svg) too).*

**For argument-shaped nonfiction** (op-eds, policy briefs, testimony, essays): APODICTIC infers the argument contract (the claim you're making, the audience you're addressing, the burden you've accepted, the stakes you've invoked), then measures the piece against it. The engine flags missing warrants, scope drift, and unmet strongest objections via **Dialectical Clarity** and its Red-Team, Persuasion, and Evidence companions. It shares the fiction side's Firewall and its diagnose → letter → marked-up-piece spine, with its own front end.

**The Firewall:** APODICTIC diagnoses problems and names *classes* of solution, including which structural elements are missing or mis-weighted. Its diagnostic workflows never draft your prose, and they never script the events, characters, dialogue, or evidence that would fill those needs. Drafting happens only when you ask for it: `/reconstruct`, from claims you approved, or a scene-level handoff, which drafts only after you confirm it. Naming that a climax needs a cost paid on the page is diagnosis. Writing that scene is your job.

## See It in Action

You don't have to install anything to see what APODICTIC produces. These open as live, rendered pages:

**Fiction samples:**

- **[A sample editorial letter →](https://anotherpanacea-eng.github.io/apodictic/sample-editorial-letter.html)** — the main deliverable: a structural diagnosis with severity-ranked findings and classes of solution, prose left untouched. ([a second example](https://anotherpanacea-eng.github.io/apodictic/sample-editorial-letter-2.html))
- **[An annotated manuscript →](https://anotherpanacea-eng.github.io/apodictic/sample-annotated-manuscript.html)** — the marked-up copy: each finding anchored in the manuscript where the problem lives, severity-tagged, and cross-linked to the letter. This is the working surface you revise at the line — comments only, never tracked prose changes. (Also exports to Obsidian, and to Word / Google Docs as native anchored comments.)
- **[A targeted audit letter →](https://anotherpanacea-eng.github.io/apodictic/sample-targeted-audit-letter.html)** — a focused single-audit deep dive.

**Nonfiction & argument samples:**

- **[A Dialectical Clarity letter →](https://anotherpanacea-eng.github.io/apodictic/sample-dialectical-clarity-letter.html)** — the argument editorial letter: claim ladder, audience burden, warrant gaps, and the strongest unmet objection, with classes of solution. Never rewrites your argument. (A whole-book development edit of the spine argument in Mark A. R. Kleiman's *When Brute Force Fails*.)
- **Marked-up op-ed** *(forthcoming)* — the argument equivalent of the annotated manuscript: each finding (missing warrant, scope drift, unmet objection) anchored in the piece, severity-tagged, cross-linked to the Dialectical Clarity letter.

Two interactive maps of the tool itself:

- **[Overview dashboard →](https://anotherpanacea-eng.github.io/apodictic/plugins/apodictic/overview-dashboard.html)** — the whole system at a glance: the router, what each pass analyzes, genre modules, audits, and the 50 plot spines.
- **[Route explorer →](https://anotherpanacea-eng.github.io/apodictic/plugins/apodictic/route-explorer.html)** — answer the same three questions `/start` asks and watch where it routes you.

*(Tip: these are rendered links. Opening the raw `.html` files directly in the GitHub file browser shows source code, not the page.)*

## Beyond Full Edits

APODICTIC isn't just for finished drafts. Both pillars — fiction and argument-shaped nonfiction — share the same diagnostic spine.

### Fiction

- **Partial manuscript diagnostic** — stuck mid-draft? APODICTIC runs on what exists without penalizing missing structure. Adds momentum tracking, stall detection, and a setup inventory showing what your draft has committed to. Synthesis focuses on what's working, what's stalling, and where to go next
- **Fragment synthesis** — scattered scenes and notes but no continuous narrative? Fragment Synthesis clusters your material, maps connections, and produces a candidate structure showing what your fragments add up to
- **Revision Coach** (`/coach`) — post-diagnostic coaching that helps you plan revision sessions without doing the revision for you. Modes include session planning (leverage-ranked priorities matched to your available time), stuck-point coaching (8-type block diagnosis with structurally-informed writing experiments), momentum tracking (session-over-session progress), deadline coaching (honest triage with revision calendar), and Try a Revision (what a cut or move you are considering would leave hanging, before you make it). Includes 7 structural prompt families, a stuck-point exercise library, nocebo inoculation, and no-prompt zones for states where more structure would make things worse
- **Series Continuity** (`/audit series-continuity`) — cross-volume consequence tracking for multi-book series. Five diagnostic channels: character state, world rules, unresolved threads, hope calibration, and intentional discontinuities. Rolling `Series_State.md` persists across volumes
- **Pre-writing pathway** for writers who have an idea but no manuscript — takes you from seed to draftable structure
- **Plot coach** with 50 structural spines across 12 families (not just three-act)
- **38 available audits** (3 universal, 20 craft, 10 genre, 5 tag) including scene function, shelf positioning, emotional craft, prose-pattern and voice calibration, worldbuilding integration, force architecture, reception risk, and intimacy/consent coverage
- **Genre calibration** across literary fiction, horror, mystery, thriller, SF/F, romance, and hybrids

### Nonfiction & Argument

- **Nonfiction Argument Engine** — for persuasive, argument-shaped nonfiction (policy briefs, op-eds, testimony, essays). Infers the argument contract (claim, audience, burden, stakes) from the text, then diagnoses where the argument breaks down: missing warrants, scope drift, unmet strongest objections. Produces an argument editorial letter and a marked-up piece with anchored findings
- **Dialectical Clarity** (`/audit dialectical`) — deep-dive argument structure audit: thesis–antithesis balance, claim ladder, rhetorical fairness, straw-position detection
- **Red-Team, Persuasion, and Evidence companions** — three focused argument companions that stress-test the argument against its strongest opposition (Red Team), audit audience fit and rhetorical force (Persuasion), and verify the evidence base under the claim ladder (Evidence)
- **Adversarial Evidence Review** (`/audit adversarial-evidence-review`) — asks, for each claim that carries weight, whether its link to the evidence would survive a hostile expert who knows the sources
- **Argument coaching** — revision coaching for arguments, with the same session-planning and stuck-point modes as the fiction coach, calibrated to argument structure
- **Citation Verification and Field Reconnaissance** research modes — internet-enabled verification of sources and scouting for counterevidence and literature gaps; especially valuable for argument-shaped nonfiction
- **Nonfiction pre-draft** (`/pre-writing`) — for writers who have an argument but not yet a draft: captures the thesis, the claim ladder, and the strongest opposing view, and seeds the `Argument_State.md` the audits later read
- **Author decisions and export** — `/adjudicate` records your approve / reject / revise decisions on a reconstructed claim graph, resumably, without drafting anything; an optional AIF export turns `Argument_State.md` into a standard argument-map graph (claims, warrants, typed objections) for mapping tools, listing every construct it could not map. *[Watch the claim-graph loop draw itself →](https://anotherpanacea-eng.github.io/apodictic/docs/assets/drawn/apodictic-claim-graph-loop.html): what `/adjudicate` decides and what `/reconstruct` may draft from ([still image](docs/assets/drawn/apodictic-claim-graph-loop.svg)). Short clip: [`/adjudicate`](https://anotherpanacea-eng.github.io/apodictic/docs/assets/motion/#adjudicate).*

**Forms it knows:** op-eds, policy briefs, legislative and agency testimony, academic arguments, open letters, white papers, advocacy pieces, legal briefs, regulatory comments, and expert affidavits, plus lens or exploratory essays when you confirm that register. Narrative nonfiction and memoir route to their own genre audits instead.

**Shared across both pillars:**

- **6 internet-enabled research modes** for citation verification, comp validation, fact-checking, field reconnaissance (counterevidence + literature gaps), genre currency, and representation context
- **Legal Risk Register** (`/legal-risk`) — flags possible defamation, privacy, and rights exposure for a lawyer's review. It flags, never adjudicates — not legal advice
- **Feedback triage and beta-reader instrument** (`/triage-feedback`, `/reader-questions`) — sort and prioritize beta-reader/editor feedback, and turn a diagnosis into targeted reader questions
- **Project addressability** (`/projects`) — list, resume, and tidy editing projects from saved diagnostic state, with Retcon Planning and State Cards
- **Manuscript-structure visualizations** plus **Diagnostic-Vocabulary** and **Editor-Scaffolding** operator modes

## Install

APODICTIC works best on strong frontier models with enough context for large-manuscript analysis. 

### Which install do I need?

Pick the row for the app you'll actually run APODICTIC in — that's the only thing that decides your path:

| You're using… | Go to | Fastest path |
|---|---|---|
| **Claude (Cowork, claude.ai)** | [Claude plugin directory](#claude-plugin-directory) | Find APODICTIC in the plugin directory and install it |
| **Antigravity** | [Antigravity (Native)](#antigravity-native) | Global plugin (`~/.gemini/config/plugins/apodictic`) or isolated workspace, then `/start` |
| **Codex** | [Codex](#codex) | Download the zip, open the `codex/` folder, install from the local marketplace |
| **ChatGPT** | [ChatGPT](#chatgpt) | Open the [APODICTIC plugin listing](https://chatgpt.com/plugins/plugins_6abdca92a1908191b989544ed495ca16) and add it |
| **Claude Code (CLI / terminal)** | [Claude Code (CLI)](#claude-code-cli) | Two `/plugin` commands |
| **Cowork (desktop app)** | [Cowork (Desktop App)](#cowork-desktop-app) | Add the marketplace from GitHub, then install |

For Claude, Antigravity, and Cowork, start a fresh session and type `/start`. In Claude Code, type `/apodictic:start`. In Codex, run `apodictic-start`; in ChatGPT, select or mention the installed APODICTIC plugin.

### Claude plugin directory

APODICTIC is listed in the Claude plugin directory. In Claude, open **Customize**, browse the plugin directory, search for **APODICTIC**, and install it. Then start a fresh session and type `/start`. The marketplace routes below still work if you prefer them.

### Antigravity (Native)

APODICTIC ships as a self-contained Antigravity plugin bundle (`plugins/apodictic/`) with its `plugin.json` manifest, icon, canonical skills, and `/command` skills (`/start`, `/audit`, `/coach`, etc.) — no separate `.agents/workflows/` files are needed. *(Requires the release after `v2.20.0`, or building from `main` with `node scripts/build-antigravity.mjs`.)*

#### Method 1: Global Installation (Recommended)
Makes APODICTIC available across all of your Antigravity workspaces (including separate manuscript folders).

1. **Get the built plugin folder:**
   - **From a release zip:** download **`apodictic-antigravity.zip`** from the [latest release](https://github.com/anotherpanacea-eng/apodictic/releases/latest) and unzip it into a folder (e.g., `apodictic-antigravity/`). The plugin is at `./plugins/apodictic` inside that unzipped folder.
   - **From source:** clone the repo and run `node scripts/build-antigravity.mjs`. The plugin is at `./antigravity/plugins/apodictic`.
2. **Install (or replace an existing version)** into Antigravity's global plugins directory (always remove an existing `apodictic` folder or symlink first so copy/link commands don't nest `apodictic/apodictic`):

**macOS / Linux (from the unzipped release folder — use `$(pwd)/antigravity/plugins/apodictic` if built from source):**
```bash
mkdir -p ~/.gemini/config/plugins
rm -rf ~/.gemini/config/plugins/apodictic
ln -s "$(pwd)/plugins/apodictic" ~/.gemini/config/plugins/apodictic
```

**Windows PowerShell (from the unzipped release folder — use `.\antigravity\plugins\apodictic` if built from source):**
```powershell
$dest = "$env:USERPROFILE\.gemini\config\plugins\apodictic"
if ((Test-Path $dest) -and ((Get-Item $dest -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) { (Get-Item $dest -Force).Delete() }
robocopy ".\plugins\apodictic" $dest /MIR
```
*(In PowerShell, `robocopy` exit codes `0`–`7` indicate success; removing any existing symlink/junction first prevents `/MIR` from writing into a link target, and `/MIR` updates in place without nesting `apodictic\apodictic`.)*

3. Start a fresh session and type `/start`. (Refresh or restart the Antigravity UI if the new plugin doesn't appear in Customizations yet.)

**Upgrading from an older Antigravity install (`<= v2.20.0`):** delete the old plugin link at `~/.gemini/antigravity/plugins/apodictic` and remove any APODICTIC `.md` workflow files you previously copied into `<workspace>/.agents/workflows/` so they don't shadow the new plugin skills.

#### Method 2: Workspace Isolation
Keeps APODICTIC scoped to a single workspace folder.

1. Download **`apodictic-antigravity.zip`** from the [latest release](https://github.com/anotherpanacea-eng/apodictic/releases/latest) and unzip it into a folder (e.g., `apodictic-antigravity/`). The workspace is prebuilt and `.agents/plugins.json` registers `plugins/apodictic` automatically.
2. Open that unzipped folder as your **workspace root**.
3. Start a fresh thread and type `/start`.

Prefer to build from source? Clone the repo, run `node scripts/build-antigravity.mjs`, and open the generated `antigravity/` folder instead.

### Codex

1. Download **`apodictic-codex-marketplace.zip`** from the [latest release](https://github.com/anotherpanacea-eng/apodictic/releases/latest) and unzip it. (No clone or build step — the workspace is prebuilt.)
2. Open the unzipped `codex/` folder as your Codex workspace root.
3. In Codex, open the Plugins view and install `APODICTIC` from the local marketplace.
4. Start a fresh thread and run `apodictic-start`.

If APODICTIC does not appear, the usual cause is opening the wrong folder. Codex must be opened on the generated `codex/` directory, not the repo root.

Prefer to build from source? Clone the repo, run `node scripts/build-codex.mjs`, and open the generated `codex/` folder instead.

### ChatGPT

APODICTIC is published in ChatGPT's plugin directory: open the [APODICTIC plugin listing](https://chatgpt.com/plugins/plugins_6abdca92a1908191b989544ed495ca16) and add it. Then, in a new ChatGPT conversation, mention `@APODICTIC` or select it from **+ > More** and ask for a developmental edit or manuscript intake.

#### Workspace import (admins)

Workspaces that prefer to pin a release can import this repository's marketplace instead. A workspace admin:

1. Opens **Workspace settings > Plugins > Add > Import marketplace**.
2. Selects GitHub as the source and enters `https://github.com/anotherpanacea-eng/apodictic`. Leave the path blank so ChatGPT finds the root `.claude-plugin/marketplace.json`. To install a fixed release, select tag `v2.12.0` or a newer release tag when available; otherwise the marketplace follows the default branch and syncs daily.
3. Reviews the import result, opens APODICTIC, and makes it **Available** or **Installed** for the intended members or roles.

Members can then install APODICTIC from **Plugins** if it was made Available. In a new ChatGPT conversation, mention `@APODICTIC` or select it from **+ > More** when those controls are shown, and ask for a developmental edit or manuscript intake. Plugin availability and controls vary by plan, workspace, and role. APODICTIC's script-dependent checks have inline instructions for hosts without a shell; test a representative edit in the target workspace before relying on full workflow parity.

See OpenAI's [plugin installation guide](https://help.openai.com/en/articles/20001256/) and [GitHub marketplace import guide](https://help.openai.com/en/articles/20001504/) for current controls.

### Claude Code & Cowork

APODICTIC also installs into Claude Code and Cowork through the plugin marketplace — pick your host below.

### Claude Code (CLI)

Run `claude` in your terminal, then enter these two commands one at a time inside Claude Code:

```
/plugin marketplace add anotherpanacea-eng/apodictic
/plugin install apodictic@apodictic
```

Then start a fresh session and type `/apodictic:start`. Claude Code puts the plugin's name in front of every plugin command, so where this README says `/start`, `/ready` or `/audit`, type `/apodictic:start`, `/apodictic:ready` or `/apodictic:audit`.

### Cowork (Desktop App)

Go to **Customize > Browse > Personal > +** and select **Add marketplace from GitHub**. Enter `anotherpanacea-eng/apodictic`, then install the plugin.

Or download `apodictic.plugin` from the [latest release](https://github.com/anotherpanacea-eng/apodictic/releases/latest) and upload it through Cowork. (Mac users: if your browser auto-unzips the download, re-zip the folder and rename it to `apodictic.plugin`.)

### Updating to a new version

For Claude Code (CLI), run both commands in your terminal. The first refreshes the marketplace listing; the second updates the installed plugin.

```bash
claude plugin marketplace update apodictic
claude plugin update apodictic@apodictic
```

For Cowork Desktop, use the marketplace's update control in the Customize panel.

**Then apply the update.** In Claude Code, run `/reload-plugins` in an open session, or restart Claude Code. In Cowork, fully quit and relaunch the app. The running process keeps the previous version loaded until then.

---

## Your First Five Minutes

1. **Install** APODICTIC for your host (see above), then start a fresh session.
2. **Type `/start`** (in Claude Code, `/apodictic:start`). It asks three plain-language questions — what you have (an idea, fragments, a partial draft, a complete draft, a series, or an argument-shaped piece like an op-ed or brief), what you want, and anything that should change how it works. For blind or batch runs, put your intake answers in `[Project]_Intake_Answers.md` before starting; the run will ask nothing and will mark what it inferred.
3. **Give it your manuscript** when it asks — paste it, or point it at the file.
4. **Read the editorial letter.** You get a structural diagnosis like the [samples above](#see-it-in-action): what's working, what isn't, ranked by severity, each with a class of solution. For an argument, the letter works from the claim, audience, and burden it inferred, and names missing warrants, scope drift, and unmet objections. It never rewrites your prose; drafting happens only in commands you run on purpose, such as `/reconstruct`. Individual audits keep their own local severity scales, and each maps onto Must-Fix, Should-Fix, or Could-Fix in the Findings Ledger. See the propagation table in [pass-dependencies.md](plugins/apodictic/skills/core-editor/references/pass-dependencies.md) (and [argument-audits-propagation.md](plugins/apodictic/skills/core-editor/references/argument-audits-propagation.md) for argument audits) for the exact mapping.

   **Expect some findings to change between runs.** We ran APODICTIC five times on each of two novels using Claude Opus 5.6. We checked each Must-Fix finding against the other four runs. The same problem came up in 70% of comparisons and was rated Must-Fix in 55%. Agreement alone can't tell you whether a finding is right. Check each one against your own read before a big revision. ([Full result](evals/results/same-book-five-times-20261222/README.md))

   **Not writing in English?** APODICTIC has been tested on short pieces in Italian, Spanish, French and German: it writes back in your language and nearly always quotes the text exactly (two German quotations had a wrong word), though some headings stay in English and you should double-check its advice on grammar and on older styles. Its automatic prose measurements are built for English, so ignore those scores in other languages. ([Full result](evals/results/non-english-20261223/README.md))

5. **Decide what's next.** The letter ends by pointing you onward — a focused `/audit`, revision planning with `/coach`, or a submission-readiness check with `/ready`. For arguments, the usual next steps are `/audit argument-red-team` or `/audit argument-evidence`, and `/research citation-verifier` before anything goes out.

Not sure where to begin? Just `/start`. When in doubt, that's the front door.

## Commands

**Start here:**
- `/start` — I have a manuscript or argument — what should I do with it?
- `/ready` — Is this ready to submit?
- `/coach` — I have a diagnosis — how do I revise?
- `/pre-writing` — I have an idea but no manuscript yet.
- `/triage-feedback` — Sort and prioritize beta-reader / editor feedback.
- `/projects` — List, resume, and tidy my editing projects.
- `/apodictic` — What can this plugin do? Where do I start?

**More tools** (run these by name when you need them):
- `/audit` — Run a specific deep-dive analysis — including argument audits (dialectical, argument-decision).
- `/research` — I need internet-assisted verification.
- `/plot-coach` — Is my plot structure working?
- `/legal-risk` — Flag legal exposure (defamation, privacy, rights) for a lawyer's review.
- `/world-bible` — Check my worldbuilding bible for self-contradiction (rules, magic costs, geography/timeline).
- `/book-index` — Draft a back-of-book index for my nonfiction book that I only have to approve.
- `/copyedit` — Copyedit my manuscript without flattening my voice.
- `/reader-questions` — Turn my diagnosis into targeted beta-reader questions.
- `/new-project` — Set up a new editing project.

**Argument drafting (advanced):**
- `/adjudicate` records your approvals on an existing reconstruction graph.
- `/reconstruct` drafts from the approved material.

## Key Terms

A few words you'll meet in the README and in your first editorial letter:

**Fiction terms:**

- **Contract** — what APODICTIC infers your manuscript is *trying to be*: its genre, the promise it makes to readers, and its controlling idea. It predicts this from the text alone, then measures the book against it. When the inferred contract doesn't match what you intended, that mismatch is the core diagnostic signal.
- **Controlling idea** — the central meaning or argument the story makes through its events. Part of the contract.
- **The Firewall** — APODICTIC diagnoses structure and names *classes* of solution (what category of fix the problem needs, and which structural elements are missing or mis-weighted), but its diagnostic workflows never draft your prose or script the specific content that fills them (drafting happens only when you ask: `/reconstruct`, from claims you approved, or a scene-level handoff, which drafts only after you confirm it) — the events, characters, dialogue, or evidence. Naming a needed element is diagnosis; inventing what fills it is yours. You're the writer; it's the analyst. Applies equally to fiction and argument-shaped nonfiction.
- **Pass** — one analytical lens over the manuscript (reverse outline, reader experience, reveal economy, and so on). A development edit runs the passes your question requires.
- **Macro block** — a group of passes organized around a writer question (e.g. "Structure Map," "Reader Dynamics"). Eight blocks in all.
- **Audit** — a specialized deep-dive beyond the core passes (genre, craft, or tag), run via `/audit`.
- **Genre module** — recalibrates what counts as a problem for your genre. A slow opening is a feature in literary fiction, a defect in a thriller.
- **Editorial letter** — the main deliverable: a structural diagnosis with severity-ranked findings, each paired with a class of solution.
- **Severity tiers** — every finding is ranked **Must-Fix**, **Should-Fix**, or **Could-Fix**. Severity is locked before any charity reframing, so it can't be quietly softened (the "Deficit Lock").
- **Spine** — a plot-structure paradigm (Hero's Journey, Mystery, Spiral, …). APODICTIC works with 50 spines across 12 families, not just three-act.
- **Reverse outline** — reconstructing what each scene *actually* does, as opposed to what you intended — the starting point for structural diagnosis.

**Argument terms** (for nonfiction & argument-shaped work):

- **Argument contract** — the nonfiction equivalent of the fiction contract: the claim you're making, the audience you're addressing, the burden of proof you've accepted, and the stakes you've invoked. APODICTIC infers this from the text and measures the piece against it.
- **Claim ladder** — the hierarchy of claims in an argument: the core thesis at the top, supporting sub-claims below it, and the evidence tiers beneath those. Dialectical Clarity maps this structure and flags where rungs are missing or unsupported.
- **Warrant** — the logical connector between a claim and its evidence. A missing warrant is the most common structural failure in argument-shaped nonfiction — the evidence is there, but the link to the claim is implicit, absent, or broken.
- **Burden** — what you've committed to proving by making your central claim. If the claim is strong, the burden is high; if the piece doesn't meet it, that's the core diagnostic finding.
- **Dialectical Clarity** — APODICTIC's argument audit: maps the claim ladder, identifies missing warrants, checks rhetorical fairness (does the piece engage the strongest version of the opposition?), and flags scope drift.
- **Scope drift** — when the argument quietly shifts its claim partway through, so the evidence at the end is supporting a different (usually weaker) claim than the one the piece opened with.

## Project Docs

- [Skills-only OpenAI plugin](docs/openai-skills-only-plugin.md) — build and test the standalone directory submission ZIP, with host-dependent limitations
- [ROADMAP.md](ROADMAP.md) — what's planned after publication
- [BIBLIOGRAPHY.md](BIBLIOGRAPHY.md) — sources and influences (~155 works cited)
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to contribute, changelog policy
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## License

This work is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

You can use, adapt, and share this framework for non-commercial purposes, with attribution and under the same license.

**Additional permission.** You may install, run, and use APODICTIC to edit or evaluate your own work, or work you are editing for someone else, including work that will be published or sold. Editors and book coaches may charge clients for editorial services they perform with it. The license puts no conditions on reports, notes, editorial letters, or revised manuscripts just because they were made with APODICTIC; it does not decide who owns them, and it grants no rights in third-party or APODICTIC material quoted in them. You still may not sell or commercially redistribute APODICTIC itself, or charge others for access to the tool. This permission applies to v2.16.0 and all later releases; the full wording is at the top of [LICENSE](LICENSE).

## Author

Joshua A. Miller, PhD

Focused audit ownership and consumer migration: [Canonical audit skill families](docs/audit-skill-families.md).


Validator tooling uses Python 3.10+: run
`python plugins/apodictic/scripts/validate.py --check-all` from a repository checkout,
or `python scripts/validate.py <command> ...` from an installed plugin. Children
reuse that interpreter. The POSIX `validate.sh` launchers remain optional
compatibility entrypoints. Missing Python or helper code cannot produce a clean
validation result. CI also runs the full gate on Windows with only Python on
`PATH`; see [Native validator migration](docs/validator-python-port.md).
