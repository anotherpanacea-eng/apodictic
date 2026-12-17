# A shorter command list up front (spec)

**Status:** proposed, not built. Fleet card AP-CMD (goal AP-G10), admitted 2026-12-17. Source: deep question p52 (2026-12-17), where all three answering models (Gemini Neon High, GPT Astra 6.3 High, Fable 5.2 High) independently said the visible surface is too large.
<!-- built-when: release-registry.json contains "surface": "front" -->

**Owner rulings:**
- 2026-12-17: admitted "Show fewer commands: a short writer-facing set up front, the rest behind /apodictic".

**Done bar (from the card):** README, `/apodictic` and the directory listing lead with about 6 to 9 commands; the rest stay working but are listed as advanced; no command is removed.

**Build fields:** `tier: SIMPLE`, builder Claude (Sonnet or Opus class), one cross-vendor review. Registry field, one generator change, three prose surfaces. No validator.

## What exists today

- 18 commands, each with `category` (`entry`, `diagnostic`, `focused`, `setup`), `status` and a `writerQuestion` in `release-registry.json`.
- `scripts/release-generate.mjs` `buildGroupedCommandList()` renders four groups ("Start here", "Diagnostic workflows", "Focused tools", "Setup") into the root README `## Commands` block and the plugin README. Every command gets equal weight; 13 of 18 land in "Focused tools".
- The 2026-07 surface trim took the list from 16 to 13 (ROADMAP § Writer-Question Surface Hardening, item 1). It has since grown back to 18.
- `/apodictic` is the capability index and lists by workflow stage.

## The change

1. **One new registry field per command:** `"surface": "front" | "more"`. Generators read it; nothing else does.
2. **Front set (proposed, 7):** `/start`, `/ready`, `/coach`, `/pre-writing`, `/triage-feedback`, `/projects`, `/apodictic`. Each answers a question a first-time writer brings. Everything else is `more`.
3. **Generated lists** (root README, plugin README) render the front set as "Start here" with its `writerQuestion`, then one "More tools" group, sorted by category, with a one-line lead: "Reach these through `/start` or by name when you need them."
4. **`/apodictic`** opens with the front set, then the rest under "More tools by stage". Its stage grouping stays.
5. **`/adjudicate` and `/reconstruct`** move under a "More tools" sub-heading "Argument drafting (advanced)", with a line that they work on an approved claim graph from the argument engine. Neon High found `/adjudicate` has no command that produces its input ledger; this spec only labels them and does not change them.
6. **Directory listing copy** (plugin.json description is generated) is unchanged in counts; the listing's prose lead names the front set.

**What it cannot do.** Host slash menus (Claude, Codex, Antigravity) list every command file. Only removing a command hides it there, and the card rules out removal. So the change is about what the writer reads first, not what the menu shows.

## Out of scope

- Merging commands (Neon High: fold `/new-project` into `/start`, merge `/triage-feedback` and `/reader-questions`). Each merge breaks a name users may have typed; owner question 2.
- Freezing or pruning audits. All three models said stop adding audits; that is a working rule, not this card.

## Acceptance

- `node scripts/release-generate.mjs` regenerates both READMEs with the front set first and no command missing (18 in, 18 out).
- `/apodictic` lists the same front set in the same order as the registry.
- `validate.sh --check-all` green; inventory-parity check still passes.

## Owner questions

1. **The front set.** Proposed seven above. Fable High argued for six doors; Neon High for about nine. Keep, add (`/audit`, `/reader-questions`), or drop any?
2. **Merges.** Leave all 18 names working (recommended), or take one merge (`/new-project` into `/start`) in this card?
