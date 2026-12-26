# Offline citation extraction: local producer contract

**Status:** Built — a finite, standalone citation-surface producer. It is not a complete citation checker or a promise that every citation in a document was found.
<!-- built-when: plugins/apodictic/skills/research-verification/scripts/citation_extract.py -->

`citation_extract.py` recognizes selected citation syntax, lists citation-like surfaces it cannot read, and immediately associated
quote spans in text supplied by its caller. It uses only the Python 3.10+ standard
library and works from a bare plugin-directory copy under `python -S`. It has no
CLI, file acquisition, network/provider/model call, source resolution, source-text
verification, rendering, or persistent state. Its output does not establish that
a URL is reachable, a source exists, or a quotation matches a source.

## API and coordinates

```python
from citation_extract import CitationExtractionError, extract_citations

result = extract_citations(text, media_type="text/markdown")
```

`text` must be the caller's already LF-normalized Unicode string. The function
does not trim, re-encode, case-fold the document, or repair it. `media_type` is
exactly `text/plain` or `text/markdown`; both use the same grammar. Any other
string media type returns `unsupported_format` with no records.

Validation occurs before media-type selection, in this order: a non-string
`text` raises `TypeError("text must be str")`; a non-string `media_type`
raises `TypeError("media_type must be str")`; more than 1,000,000 Unicode
codepoints raises `CitationExtractionError("text exceeds extraction limit")`;
CR or a lone surrogate raises `CitationExtractionError("text must be LF-normalized Unicode scalar content")`.
Errors do not include the supplied text.

All spans are half-open `start,end` Python character indices in the exact
supplied string. They are not byte or UTF-16 offsets. `raw_citation_text`
equals `text[start:end]`. An adapter that needs original-byte coordinates must
compose these positions with its own normalization boundary map. For example,
UTF-8 bytes `c3a90d0a31302e313233342f61` normalize to
`"é\n10.1234/a"`; character span `[2,11)` maps through
`[0,2,4,5,6,7,8,9,10,11,12,13]` to original bytes `[4,13)`.
The producer does not emit byte offsets, files, hashes, IDs, or timestamps.

## Closed result

The top-level keys are exactly `schema_version` (integer `2`),
`grammar` (`m1-local-v2`), `status`, `coverage` (`admitted_syntax_only`),
and `citations` (list). `status` is `recognized_surfaces` if records
exist, `no_matches` for supported text with none, and `unsupported_format`
for another string media type. `no_matches` means no surface matched this
limited grammar; it is not a zero-citation or full-coverage assertion.

Each record has exactly `kind`, `status`, `reason`, `span`,
`raw_citation_text`, `normalized_citation`, `definition_span`,
`quote_span`, `claim_corridor_span`, and `attachment_method`.
`kind` is `footnote | author_year | numeric | markdown_link | url | doi | citekey |
reference`.
Record `status` is `extracted | ambiguous`; an ambiguous `reason` is
`missing_definition | multiple_definitions | unsupported_definition |
unsupported_syntax`,
and an extracted record has null reason. `normalized_citation` always has
`doi,url,title,author,year`, each string or null. Unknown values remain null:
a Markdown label is not a title. An extracted record has at least one of DOI, URL
and title; an ambiguous one has none, and only `author_year` may keep its literal
author and year. Non-null spans have only integer `start,end`
with `0 <= start < end <= len(text)`. `definition_span` is the whole
definition excluding its last LF, set for extracted `footnote`, `author_year` and
`numeric` records; it is auxiliary syntax provenance, not
proof of a source. Records are sorted by occurrence span, repeated occurrences
are retained, and spans never overlap.
Calls return fresh JSON-compatible containers.

## What is read, and what is listed as unread

The rule behind this grammar: **a citation is either tied to its own source
details or listed as ambiguous.** A caller can then show every gap. This is a
finite grammar, not a Markdown, APA, BibTeX or general prose parser, so
[some forms](#known-limits) still pass without a record.

**In-text author-year.** A year (`1000` to `2999`, optional letter, or `n.d.`,
`in press`, `forthcoming`) inside round or square brackets, with names before the
bracket (`Smith (2020)`, `Smith's (2020, p. 4)`) or inside it (`(Smith, 2020)`,
`(Smith & Jones 2020, 45)`, `(see Lee et al., 2019; Doe, 2001a, 2001b)`). The names
must equal a reference's own author list: one author, all authors, or the first
plus `et al.` when there are several. Case, initials, apostrophe style and `and`
versus `&` do not matter. The year letter does. A citation that names different
authors is `missing_definition`; it never borrows a near match. Without a
matching reference, a capitalized name beside the year is still listed. Month
names, year ranges and words such as `In` or `Table` are not names. The span covers
the whole bracket when it holds one citation, otherwise the citation's own part.

**Numbers and letter keys.** `[4]` and `[2, 5]` point to entries labelled `[4]`, `4.`
or `4)`, and `[RWC+19]` to an entry with that label.
A range such as `[2-5]` is `unsupported_syntax`.

**Reference list.** A line reading `References`, `Reference list`, `Works Cited`,
`Literature Cited`, `Bibliography` or `Sources Cited`, optionally as a heading, bold,
numbered or in capitals. A Markdown section ends at the next heading of its level;
a bare heading must be followed by entries or dated lines (a contents page is not a list) and
ends at a heading or a line such as `Appendix` or `Notes`. Each entry is one line,
plus wrapped lines: a line joins the previous one when indented, or when the
previous line looks unfinished and this one does not start an entry. In a labelled
list, lines without a label belong to the entry above. A line holding a year, DOI or
URL of its own might be the next reference, so it stands alone. The one exception is
the line that finishes a labelled entry which has no year or address yet and stops
mid-sentence. A hard-wrapped list, common in text taken from a PDF, therefore gives
more unread entries than it would if lines were joined freely.

Entries in APA, Harvard and Chicago author-date order give authors, year and title.
Vancouver entries, entries with a quoted title (MLA, IEEE) and undated-lead entries
(`Ada Lovelace and Jan van Dyck. A title. Venue, 2016.`) give a title and usually a
first author and year. A title that is doubtful, for example because the authors end
in an initial, is left unread: a wrong title would report a real source as missing. Any other entry is usable only through
a single locator. An entry with two different locators, or with neither a
locator nor a title, is unread. So is one whose locator touches a line break and may
be cut short, because half a DOI would look like a missing source, and one whose text
holds a second bracketed year or another citation mark.

**Entries no citation reached** are listed themselves with kind `reference`, so an
uncited entry, or one cited in a form that was not matched, is not lost. Rival
entries behind a `multiple_definitions` record are listed too.

**Footnotes.** `[^LABEL]` with one definition, whose body (including indented
continuation lines) is parsed as a reference entry or must hold exactly one distinct
locator. Citations inside a prose note are read as well.

**Locators.** The DOI and URL rules are unchanged: a DOI is `10.`, 4 to 9 digits,
`/` and up to 256 ASCII characters from `A-Za-z0-9._;/:+-()` with balanced
parentheses, returned in lowercase; a URL is at most 2,048 ASCII characters with a
host and no userinfo, and may contain parentheses only when it is a plain DOI URL.
Trailing `.,;:!?*` and unmatched closing brackets are removed first, in definitions
too. A DOI or URL that fails these rules is `unsupported_syntax`, never a valid
prefix. `[label](URL)` accepts an optional quoted title. These syntax rules do not
authorize any request.

**Other keys.** `[@key]`, `@key2020` and `\cite{key}` are `unsupported_syntax`.

**Skipped on purpose.** Fenced code, closed inline code spans, images, `src=`
addresses and links to local files. A stray backtick, bracket, parenthesis or
quotation mark is ordinary text and hides nothing after it.

## Location and small quote association

An extracted record other than a footnote or reference attaches to its containing
paragraph, a maximal run of nonblank lines. The corridor includes the first line's
leading whitespace and interior LF, ending before its last terminating LF. This is a
location, not a proposition; `attachment_method` is `paragraph`. Other records have a
null corridor and `none`.

Paired `"…"` and `“…”` within one paragraph, across line wraps, provide quote-content
spans without delimiters. An unclosed mark gives no span. An extracted citation
receives a preceding quote span only if the gap is spaces or tabs on one line and it
is the sole citation-like surface in its comma/semicolon/space/tab cluster. No
source-text authentication or semantic quote attribution is implied.

## Synthetic examples

```python
extract_citations("A result.[^n]\n\n[^n]: doi:10.1234/alpha\n")
# one footnote: occurrence [9,13), definition [15,38), DOI 10.1234/alpha

extract_citations("A result (Smith, 2020).\n\nReferences\n"
                  "Smith, A. (2020). Alpha. doi:10.1234/alpha\n")
# one author_year: occurrence [9,22), definition [36,78),
# title Alpha, paragraph [0,23)

extract_citations("“A result” [study](https://example.org/a).\n")
# one markdown_link: occurrence [11,41), quote content [1,9),
# paragraph [0,42); label "study" is not a title
```

## The safety net

After the forms above are read, every bracketed year or decade, bracketed number,
footnote mark and citation key in the raw text, notes included, that has no record is
listed as `unsupported_syntax`. Code, images, link addresses and the text of a listed
reference entry are left out. This step does not parse names, so a form the grammar
misses still reaches the reader as unread. It lets go only of a bracket that is plainly
a date (`(March 2020)`, `(1939-1945)`, `(2020)` after a word such as `in`). An aside such
as `(by 2020 it was gone)` is listed.

A match must also be certain: the name in the text must be the complete author string
of one reference, and the year must be equal. Given names or initials must agree with
the printed ones. If a capitalized word, a joining word or a mark touches the name and
could belong to it (`Judge and Smith (2020)`, `Alice Smith (2020)` against `Smith, A.`,
`In Paris, Smith (2020)`), the record is `missing_definition`. Only a short closed list
of function words, such as `As` and `However`, may precede it. A needless manual check
costs less than a citation wrongly shown as checked.

## Known limits

These pass without a record at the citation itself: author-page citations (`(Smith 45)`),
superscript numbers, years outside any bracket (`Smith 2020`), `(2020a, b)` after the
first letter, a bracket that never closes, and legal citations. The matching reference
entry, when the document has a recognized list, is still listed. A name
written without a capital directly before a matched one (`hooks Smith (2020)`) looks like
prose, so that is read as Smith.

Some readable entries are left unread on purpose, because a guess could look up the wrong
work: a title that ends in a lone letter, `U.S.` or `Inc.` before the next sentence
(`Uses of vitamin D. Journal of X`), a question followed only by a publisher (`Why us? New York:
Basic Books`), a short quoted run with no punctuation after it, a list of names that does not close with "and" in an
undated-lead entry (`B. Klaus, Robot Vision. Cambridge: MIT Press`), and an entry or note
that holds two references. A DOI written with a Markdown escape (`1234\_6`) is unread too.

A no-match result never proves absence, and this API emits no
recall estimate, confidence, claim judgment, source-health or access result, or
citation-integrity rating.
