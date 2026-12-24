# Planted-flaw passages for the specialized audits

Short complete pieces (most 1,100 to 1,400 words) in pairs. `flawed.md` has one structural flaw that the named audit
should catch; `clean.md` is the same piece without it. `key.md` gives the flaw, where it shows, what counts as a hit,
and the fair remarks a reader might make on the clean version. All text is synthetic, written by Claude Opus 5.6.

Two audits need more than one file, so their twins are folders: `adversarial-evidence` (an op-ed and its four companion files) and `pov-voice` (four
chapters by two narrators).

Fourteen audits have a second pair, written after the first round. Results and method are in three reports:
`../../results/audit-planted-flaws-20261222/README.md`, `../../results/audit-planted-flaws-2-20261222/README.md` and
`../../results/audit-planted-flaws-3-20261223/README.md`. These are data for occasional runs. No validator or CI step
reads them. A reader being tested must not see `key.md`, the twin, or this file.
The names here give the answer away, so copy each passage into its own folder under a neutral name first. The recorded runs did this: each
reader got `manuscript.md` (or `chapter-1.md` to `chapter-4.md`) in a numbered folder.
