### Citation reading and lookup

The shared citation reader now follows everyday citation forms: `Smith (2020)`,
`(Smith & Jones, 2020, p. 4)`, `(Lee et al., 2019; Doe, 2001)` and numbered `[4]`. It
reads reference entries with several authors, several initials, wrapped lines or no DOI.
Anything that looks like a citation but can't be read is listed as unread, and reference
entries that no citation reached are listed too. A match counts only
when the complete author string and the year agree; anything else is reported as unmatched. Result grammar `m1-local-v2`, schema 2.

Lookups by title no longer accept the first CORE search hit unchecked. Before this, an
invented title could be reported as found. Author matching also copes with particles,
accents and organization names, and
no longer takes one organization for another that shares its last word.
