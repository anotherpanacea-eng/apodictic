# A shorter command list up front (spec)

**Status:** built 2026-12-17 (this PR). Fleet card AP-CMD (goal AP-G10), admitted 2026-12-17. Source: deep question p52 (2026-12-17), where all three answering models (Gemini Neon High, GPT Astra 6.3 High, Fable 5.2 High) independently said the visible surface is too large.
<!-- built-when: release-registry.json has a surface field on every command -->

**Owner rulings:**
- 2026-12-17: admitted "Show fewer commands: a short writer-facing set up front, the rest behind /apodictic".
- 2026-12-17: the front set of seven below is approved, and no commands are merged.

**Done bar (from the card):** README, `/apodictic` and the directory listing lead with about 6 to 9 commands; the rest stay working but are listed as advanced; no command is removed.

**Build fields:** `tier: SIMPLE`, builder Claude (Sonnet or Opus class), one cross-vendor review. Registry field, one generator change, three prose surfaces. No validator.

## What exists today

- 18 commands, each with `category` (`entry`, `diagnostic`, `focused`, `setup`), `status` and a `writerQuestion` in `release-registry.json`.
- `scripts/release-generate.mjs` `buildGroupedCommandList()` renders four groups ("Start here", "Diagnostic workflows", "Focused tools", "Setup") into the root README `## Commands` block and the plugin README. Every command gets equal weight; 12 of 18 land in "Focused tools".
- The 2026-06 surface trim (merged June 13, `9fd1c161`) took the list from 16 to 13 (ROADMAP § Writer-Question Surface Hardening, item 1). It has since grown back to 18.
- `/apodictic` is the capability index and lists by workflow stage.

## The change

1. **One new registry field per command:** `"surface": "front" | "more"`. Generators read it; nothing else does. Reorder the registry entries so the front set appears in the approved order; generators keep registry order.
2. **Front set (approved 2026-12-17, 7):** `/start`, `/ready`, `/coach`, `/pre-writing`, `/triage-feedback`, `/projects`, `/apodictic`. Each answers a question a first-time writer brings. Everything else is `more`.
3. **Generated lists** (root README, plugin README) render the front set as "Start here" with its `writerQuestion`, then one "More tools" group, sorted by category, with a one-line lead: "Run these by name when you need them."
4. **`/apodictic`** opens with the front set, then the rest under "More tools by stage". Its stage grouping stays.
5. **`/adjudicate` and `/reconstruct`** move under a "More tools" sub-heading "Argument drafting (advanced)", with one line each: `/adjudicate` records the author's approvals on an existing reconstruction graph; `/reconstruct` drafts from the approved material. Neon High found `/adjudicate` has no command that produces its input ledger; this spec only labels them and does not change them.
6. **Generated descriptions.** `buildPluginDescription()` writes one description into four manifests; change it to name the front set, keeping the counts.

**What it cannot do.** Host slash menus (Claude, Codex, Antigravity) list every command file. Only removing a command hides it there, and the card rules out removal. So the change is about what the writer reads first, not what the menu shows.

## Out of scope

- Merging commands (Neon High: fold `/new-project` into `/start`, merge `/triage-feedback` and `/reader-questions`). Each merge breaks a name users may have typed. Ruled out 2026-12-17.
- Freezing or pruning audits. All three models said stop adding audits; that is a working rule, not this card.

## Acceptance

- `node scripts/release-generate.mjs` regenerates both READMEs with the front set first and no command missing (18 in, 18 out).
- `/apodictic` lists the same front set in the same order as the registry.
- `node scripts/release-generate.mjs --check` passes, and the four generated manifest descriptions name the front set.
- `validate.sh --check-all` green. (The inventory-parity check was retired; compare command names and grouping by hand.)

## Owner questions

None open. Both were answered 2026-12-17 (see Owner rulings).
