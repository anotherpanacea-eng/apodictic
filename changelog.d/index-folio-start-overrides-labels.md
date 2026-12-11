### Book index: page numbers when a proof's PDF labels are wrong

- `book-index locate --scheme page --folio-start N` now overrides the PDF's own page labels, which some publishers' proofs get wrong. Before, `--folio-start` was ignored whenever a PDF had labels. To keep a PDF's labels, give `--body-start` instead of `--folio-start`.
- A spot-check on a typeset open-access law book found every sampled passage on the right page, with 50 of 50 page numbers right once the override was used (module doc, Evaluation).
