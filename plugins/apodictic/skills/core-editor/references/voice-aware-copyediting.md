# Voice-Aware Copyedit: a copyeditor that knows what to leave alone

*Reference module for the APODICTIC Core Editor. Increments 1 and 2: a style sheet, a voice ledger,
and a pass that raises queries, typo-scale suggestions and one-sentence rewrites. The tool never edits
the manuscript: every fix is a suggestion the author accepts, and accepted picks export to a
CriticMarkup copy. Spec: `docs/voice-aware-copyediting.md`. Validator:
`python scripts/validate.py copyedit <run_folder>`. Harvest: `python scripts/copyedit.py harvest
<snapshot>`. Export: `python scripts/copyedit.py export <run_folder>`. Worked example:
`example-copyedit/`.*

---

## The design center

Inconsistency is the signal; deviation is not. A form the book uses one way throughout may be voice.
A form the book uses two ways is worth a question. The pass asks; the author decides; the decision
goes on the style sheet or the voice ledger and is not asked again.

## The standing never-flag list

These are superstitions no competent copyeditor enforces on a voice. Raise none of them, in any
register, at any level:

1. A sentence that opens with a conjunction (*And*, *But*, *Or*, *So*).
2. A split infinitive.
3. A sentence that ends in a preposition.
4. Singular *they*.
5. A sentence fragment.
6. Contractions, including in serious prose.

The validator's W1 catches an item whose `reason` invokes one of these, best-effort. This list, in
the pass prompt, is the real guard.

## Register profile

The register sets which mechanical conventions apply. It comes from intake (form and genre) plus one
author setting:

- **Style authority.** Book-length work: Chicago-style conventions. Op-eds and journalism: AP-style
  conventions. Academic forms: the discipline's style when named. State each convention in your own
  words; quote no style manual.
- **Register tolerance.** Literary fiction, genre fiction, memoir, op-ed, academic argument and
  testimony each relax some conventions by default. For example, a comma splice in literary
  narration is a query only when the book handles splices inconsistently. Serial-comma consistency
  is checked everywhere.

## Phase 0: snapshot

Reuse the annotated-manuscript snapshot, `[Project]_Manuscript_Snapshot_[runlabel].md`. Paragraphs
are blank-line-separated blocks numbered from 1 (headings count); a `# ` heading starts a chapter.
Offsets are UTF-8 byte offsets over the raw snapshot, including any BOM and CRLF bytes.
Blank lines may contain spaces or tabs. Never change the snapshot.

## Phase 1: style sheet and ledger harvest (one review)

1. Run `python scripts/copyedit.py harvest [Project]_Manuscript_Snapshot_[runlabel].md`. It lists
   competing forms with counts and paragraphs: compounds (*email* / *e-mail*, *alright* / *all
   right*), mid-sentence capitalization (*god* / *God*), *-ise* / *-ize* and *-our* / *-or* pairs.
   It proposes nothing.
2. Read the manuscript for what the harvest cannot see: dialect spelling, unmarked dialogue,
   deliberate fragments, house spellings, names (from the Continuity Bible when one exists).
3. Give the author one **style-sheet review**: each competing-forms item with its counts and two or
   three examples in context, and each proposed ledger entry with its evidence. Ask; do not choose.
4. Write `[Project]_Style_Sheet.md` in the project root: the author's style decisions in prose, one
   `<!-- apodictic:style_decision {...} -->` block per competing-forms decision
   (`apodictic.style_decision.v1`: `id` `SD-01`…, `choice`, `variants`, `status` `proposed` or
   `confirmed`, `run`, optional `note`), and one `<!-- apodictic:voice_ledger {...} -->` block per ledger entry
   (`apodictic.voice_ledger.v1`): `id` (`VL-01`…), `form` (a literal string), `scope`, `origin`,
   `evidence`, `run`, optional `note`.
   - `origin: author` for what the author confirmed or stetted; `inferred` for what you propose and
     the author has not confirmed.
   - `scope` is `book`, `chapter:<n>`, `paragraphs:<a>-<b>`, `instance:<item id>` (enforceable: the
     validator binds an author entry inside it), or `speaker:<name>` / `zone:<zone>` (declared: the
     validator can only require the label). When the author declares a speaker or zone scope, the
     first note it labels asks whether to narrow it to a chapter or paragraph range.

The ledger persists across runs, so a stet holds for the next draft.

## Intervention levels

The author picks how far the pass goes, for the whole run or per kind. Every level shows at least one
real instance.

1. **Name the class.** A query: the class and one example.
2. **Ask how to handle it.** A query with counts and an example.
3. **One suggested fix.** The level-2 question plus one worked `suggest` (or `rewrite`) on the first
   instance, with the class's other instances listed in `instances`.
4. **Suggest fixes for all.** One fix per instance. Only level-4 fixes can be taken by bulk
   acceptance.

Defaults: level 3 for mechanical kinds, level 2 for `clarity` and `stepped_on_move`. The query-only
kinds (`agreement`, `usage`, `fact_consistency`, `voice_check`) stop at level 2 whatever the setting.

## Phase 2: the pass

One paragraph at a time, with the neighbouring paragraphs as read-only context. Read the style
sheet, the ledger, the register profile and the paragraph's zone (dialogue and quotation only where
quotation marks or block quotes mark them; verse inside a verse block; anything else only if the
author declared it).

Precedence is fixed:

1. **Settled is settled.** A form under an `author` entry in an enforceable scope that covers the
   paragraph is never raised and never changed. The author answered. A rewrite may carry the form
   through unchanged.
2. **Possible voice is labelled.** A note touching an `inferred` entry, a declared entry or a marked
   quotation names it in `ledger_refs` (or carries the zone in `zone`), and the reason says it may be
   voice. The author's chosen level still applies, but labelled items stay out of bulk acceptance
   unless the author opts in.
3. **Unknown departures are `voice_check` queries.** When something looks like an error but may be
   voice, ask. Never suggest a fix for it.

Write each item as an `apodictic.copyedit_item.v1` block in
`[Project]_Copyedit_Queries_[runlabel].md`, with a heading per item and the question in prose below
the block:

- `id` `P<paragraph>.<n>`, where the paragraph is that of the first span; numbering is fixed once.
- `kind`: mechanical `spelling`, `consistency`, `punctuation_mechanics`, `word_confusion`,
  `style_sheet`; rewrite `clarity`, `stepped_on_move`; query-only `agreement`, `usage`,
  `fact_consistency`, `voice_check`.
- `disposition`:
  - `query` (level 1 or 2): `instances` lists every span, each `{start_byte, end_byte, original}`
    with `original` copied exactly from the snapshot and inside one paragraph. No `replacement`, or
    `replacement: null`.
  - `suggest` (a mechanical kind, level 3 or 4): `span` `{start_byte, end_byte}`, `original` and
    `replacement`. Typo scale: at most three tokens changed, inside one sentence.
  - `rewrite` (`clarity` or `stepped_on_move` only, level 3 or 4): the same fields; the replacement
    rewrites, cuts or splits one sentence, or merges two into exactly one. A rewrite reorders, tightens or
    disambiguates what the paragraph already says: at most two content words that appear nowhere in
    the paragraph, and no longer than 1.5 times the original or four words more, whichever is larger.
    A nonempty rewrite keeps the paragraph's meaning and its uncertainty: the same actors, actions,
    outcomes, and causal and descriptive details. If the clearer version would add or change a detail,
    or pick one meaning the paragraph leaves open, raise a level-2 query with no replacement text and
    let the author write it.
    Cutting the sentence that steps on
    the move is a rewrite with `replacement: ""`, as long as the paragraph keeps some text. Name the
    move in `reason` and phrase `reason` as the question to the author.
  - A level-3 item may list the class's other spans in `instances`.
- A replacement never holds a line break, and replacement text lives only in `replacement`: a
  `reason` may quote the snapshot or the item's own replacement, never new prose.
- `consistency` and `style_sheet` fixes name a style decision in `style_ref` and replace with its
  `choice`. While the decision is `proposed`, only one level-3 worked suggestion may use it; the
  author's acceptance confirms the decision, and level-4 suggestions for the rest follow at the next
  pass.
- `zone`: `narration`, `dialogue`, `quotation`, `verse` or `declared`; `ledger_refs`; `reason`.

## Gate before finalizing

`python scripts/validate.py copyedit <run_folder>` (add `--strict` for CI). It resolves the items
file, then by run label its snapshot, picks file and export, and the style sheet in the folder or its
parent.

- **E1** schema, unique ids, the id names its first span's paragraph, each disposition has its shape
  and level, and no query-only kind carries a fix.
- **E2** every `original` is the snapshot's bytes at its offsets, on code-point boundaries, inside
  one paragraph.
- **E3** no item re-raises or changes a form the author settled in an enforceable scope (a fix is
  judged by its paragraph, so a span that cuts into the form or merges text into it counts); an item
  touching an inferred or declared entry carries the label. Markdown block quotes require
  `quotation`; paired straight or curly double quotes, curly single quotes, guillemets or low-high
  quotes within a line require `dialogue` or `quotation`.
  Other zones, including verse and unmarked dialogue, rely on the pass or declared ledger entries.
- **E4** a replacement differs from its original (after NFC normalization), holds no line break
  (U+2028/U+2029 and the other `splitlines` breaks included), and leaves its paragraph showing some
  text (NBSP or zero-width characters alone count as empty).
- **E5** a `suggest` changes at most three tokens in one sentence; only `clarity` and
  `stepped_on_move` rewrite, within the sentence limit, adding at most two content words absent from
  the paragraph and growing to at most max(1.5x, +4) words; no `reason` quotes more than three words
  that are not in the snapshot or the item's own replacement.
- **E6** a `consistency` or `style_sheet` fix matches its style decision; a proposed decision gets one
  level-3 suggestion; no fix of any kind removes a confirmed choice or brings back one of its variants.
- **E7** the picks name existing fixes, and the picks for a paragraph neither overlap, empty it, nor together change an author-settled form or go against a confirmed style decision.
- **E8** the snapshot and the Copyedit_Queries file still match the picks binding, and the export is the snapshot plus exactly the
  picked replacements.
- **W1** best-effort never-flag reasons (ERROR under `--strict`).

## Phase 3: author review and export

Show the author a numbered list, grouped by kind, one item at a time by default. The author accepts
or rejects each fix and answers each query.

- A stet becomes an `author` ledger entry with the scope the author gives (this instance, this
  chapter, this speaker, the whole book). A chosen form becomes a style decision with `status:
  confirmed`.
- Record the picks as one `apodictic.copyedit_picks.v1` block in
  `[Project]_Copyedit_Picks_[runlabel].md`: `run`, `snapshot_sha256` (the snapshot's sha256),
  `items_sha256` (the sha256 of the Copyedit_Queries file the author picked from), `accept`
  (ids taken one at a time), and optionally `bulk` and `reject`.
- **Bulk acceptance is opt-in, at the author's own responsibility.** Add a `bulk` rule only when the
  author asks for one ("accept every spelling suggestion", "everything in chapter 3"). Each rule is
  `{"kind": <a fix kind or "any">, "chapter": <n or null>, "include_labelled": <bool>}`; it takes
  level-4 fixes only, and possible-voice items only when `include_labelled` is true. `reject`
  removes ids from bulk. Silence applies nothing.
- Run `python scripts/copyedit.py export <run_folder>`. It writes
  `[Project]_Copyedit_Export_[runlabel].md`: the snapshot with each picked fix marked in CriticMarkup
  (`{~~old~>new~~}`, or `{--old--}` for a cut). The snapshot stays as it was. The export refuses
  while the gate shows an ERROR. With picks in place, the E3 ledger checks and E6 judge only the
  fixes the picks accept, so a rejected fix the author stetted does not block the rest; accepting a
  fix against that stet still refuses.

The voice post-check (W2) and DOCX tracked-changes export arrive in Increment 3 (spec §Increment
plan).

## State and output locations

Per `output-structure.md` §Folder Architecture: the snapshot, style sheet and queries file live in
the project root; archive the run's files into `runs/YYYY-MM-DD_{model}_{type}/` on completion.
Never write to the plugin repo.
