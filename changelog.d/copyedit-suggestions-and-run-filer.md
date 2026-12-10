### Copyedit suggestions, run filing and drafted-prose warnings

- `/copyedit` can now offer suggested rewrites alongside queries. You pick which to apply, and the picks export as CriticMarkup. Settled spellings, quotations and marked dialogue are protected, and a rewrite that would change what happens in the scene comes back as a query for you to write instead.
- A finished run can be filed into the project's runs folder with `file_run.py`, which verifies every part before it copies.
- The letter, fix classes, triage dispositions and revision plans now warn when they draft lines or script events for you, instead of naming the problem. The letter check runs at the pre-delivery spot-check.
- Hybrid runs: fixed two run-gate and refutation validator defects, and corrected the hybrid reference wording on spot-check cost and refuter confidence.
- The counter-check step now says who fills each finding's confidence after refutation (the synthesis agent, since the counter-checker is blind to it), and the spot-check's cost note no longer calls it minimal for hybrid runs.
