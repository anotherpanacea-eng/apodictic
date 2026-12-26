"""Black-box tests for the finite offline citation extraction contract."""

import builtins
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch


MODULE = (Path(__file__).resolve().parents[1] / "plugins" / "apodictic"
          / "skills" / "research-verification" / "scripts" / "citation_extract.py")
SPEC = importlib.util.spec_from_file_location("citation_extract", MODULE)
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)

TOP_KEYS = {"schema_version", "grammar", "status", "coverage", "citations"}
RECORD_KEYS = {"kind", "status", "reason", "span", "raw_citation_text",
               "normalized_citation", "definition_span", "quote_span",
               "claim_corridor_span", "attachment_method"}
NORMAL_KEYS = {"doi", "url", "title", "author", "year"}


def result(records, status=None):
    return {"schema_version": 2, "grammar": "m1-local-v2",
            "status": status or ("recognized_surfaces" if records else "no_matches"),
            "coverage": "admitted_syntax_only", "citations": records}


def read(text, **options):
    """The result without the list of unread surfaces, which UnreadTests covers."""
    output = api.extract_citations(text, **options)
    output["citations"] = [row for row in output["citations"]
                           if row["reason"] != "unsupported_syntax" and row["kind"] != "reference"]
    if output["status"] == "recognized_surfaces" and not output["citations"]:
        output["status"] = "no_matches"
    return output


def record(kind, text, start, end, *, doi=None, url=None, title=None,
           author=None, year=None, definition=None, quote=None, corridor=None,
           status="extracted", reason=None):
    span = lambda pair: None if pair is None else {
        "start": pair[0], "end": pair[1]}
    return {
        "kind": kind, "status": status, "reason": reason,
        "span": {"start": start, "end": end},
        "raw_citation_text": text[start:end],
        "normalized_citation": {"doi": doi, "url": url, "title": title,
                                "author": author, "year": year},
        "definition_span": span(definition), "quote_span": span(quote),
        "claim_corridor_span": span(corridor),
        "attachment_method": "paragraph" if corridor else "none",
    }


class CitationExtractionTests(unittest.TestCase):
    def assert_spans(self, text, output):
        self.assertEqual(set(output), TOP_KEYS)
        self.assertEqual(output["coverage"], "admitted_syntax_only")
        self.assertEqual(output["citations"], sorted(
            output["citations"], key=lambda row: (
                row["span"]["start"], row["span"]["end"])))
        last_end = 0
        for row in output["citations"]:
            self.assertEqual(set(row), RECORD_KEYS)
            self.assertEqual(set(row["normalized_citation"]), NORMAL_KEYS)
            start, end = row["span"]["start"], row["span"]["end"]
            self.assertTrue(0 <= start < end <= len(text))
            self.assertGreaterEqual(start, last_end)
            self.assertEqual(row["raw_citation_text"], text[start:end])
            last_end = end
            for name in ("definition_span", "quote_span", "claim_corridor_span"):
                if row[name] is not None:
                    span = row[name]
                    self.assertEqual(set(span), {"start", "end"})
                    self.assertTrue(0 <= span["start"] < span["end"] <= len(text))
                    self.assertTrue(text[span["start"]:span["end"]])
        json.dumps(output)

    def test_four_exact_goldens(self):
        footnote = "A result.[^n]\n\n[^n]: doi:10.1234/alpha\n"
        author = ("A result (Smith, 2020).\n\nReferences\n"
                  "Smith, A. (2020). Alpha. doi:10.1234/alpha\n")
        link = "“A result” [study](https://example.org/a).\n"
        none = "In the discussion (Smith, 2020), the date is mentioned.\n"
        expectations = (
            (footnote, result([record("footnote", footnote, 9, 13,
                                      doi="10.1234/alpha", definition=(15, 38))])),
            (author, result([record("author_year", author, 9, 22,
                                    doi="10.1234/alpha", title="Alpha",
                                    author="Smith", year="2020",
                                    definition=(36, 78), corridor=(0, 23))])),
            (link, result([record("markdown_link", link, 11, 41,
                                  url="https://example.org/a", quote=(1, 9),
                                  corridor=(0, 42))])),
            (none, result([])),
        )
        for text, expected in expectations:
            with self.subTest(text=text):
                self.assertEqual(read(text), expected)
                self.assertEqual(read(text, media_type="text/plain"),
                                 expected)
                self.assert_spans(text, expected)

    def test_closed_status_and_fresh_results(self):
        self.assertEqual(read(""), result([]))
        self.assertEqual(read("10.1234/a", media_type="text/html"),
                         result([], "unsupported_format"))
        first = read("10.1234/a")
        first["citations"][0]["normalized_citation"]["doi"] = "mutated"
        first["citations"].append({})
        self.assertEqual(read("10.1234/a")["citations"][0]
                         ["normalized_citation"]["doi"], "10.1234/a")
        self.assertEqual(len(read("10.1234/a")["citations"]), 1)

    def test_boundary_validation_order_and_source_free_errors(self):
        cases = [
            (None, None, TypeError, "text must be str"),
            ("10.1234/a", None, TypeError, "media_type must be str"),
            ("x" * 1_000_001, "text/html", api.CitationExtractionError,
             "text exceeds extraction limit"),
            ("secret\rtext", "text/html", api.CitationExtractionError,
             "text must be LF-normalized Unicode scalar content"),
            ("secret\ud800", "text/plain", api.CitationExtractionError,
             "text must be LF-normalized Unicode scalar content"),
        ]
        for text, media_type, exc, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(exc, "^" + message + "$"):
                    read(text, media_type=media_type)
        self.assertEqual(read("x" * 1_000_000), result([]))

    def test_bare_locators_repeats_and_unicode_corridors(self):
        text = "É😀 10.1234/Alpha, 10.1234/Alpha.\n \t\nHTTPS://Example.org/A"
        output = read(text)
        self.assertEqual([r["kind"] for r in output["citations"]],
                         ["doi", "doi", "url"])
        self.assertEqual([r["normalized_citation"]["doi"] for r in
                          output["citations"][:2]], ["10.1234/alpha"] * 2)
        self.assertEqual(output["citations"][2]["normalized_citation"]["url"],
                         "HTTPS://Example.org/A")
        self.assertEqual(output["citations"][0]["claim_corridor_span"],
                         {"start": 0, "end": text.index("\n")})
        self.assertEqual(output["citations"][2]["claim_corridor_span"],
                         {"start": text.index("HTTPS"), "end": len(text)})
        self.assert_spans(text, output)

    def test_footnote_ambiguity_and_definitions(self):
        cases = [
            ("x [^n]", "missing_definition"),
            ("x [^n]\n\n[^n]: doi:10.1234/a\n[^n]: doi:10.1234/a",
             "multiple_definitions"),
            ("x [^n]\n\n[^n]:  doi:10.1234/a", "unsupported_definition"),
            ("x [^n]\n\n[^n]: doi:10.1234/a\n    continuation",
             "unsupported_definition"),
        ]
        for text, reason in cases:
            with self.subTest(reason=reason):
                rows = read(text)["citations"]
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["reason"], reason)
                self.assertEqual(rows[0]["status"], "ambiguous")
                self.assertEqual(rows[0]["normalized_citation"],
                                 dict.fromkeys(NORMAL_KEYS))
                self.assertIsNone(rows[0]["definition_span"])
                self.assertIsNone(rows[0]["quote_span"])
                self.assertIsNone(rows[0]["claim_corridor_span"])
                self.assertEqual(rows[0]["attachment_method"], "none")
        for text in ("[^bad label]: https://example.org/a",
                     "[^" + "a" * 33 + "]: https://example.org/a",
                     " [^n]: https://example.org/a",
                     "[ref]: https://example.org/a",
                     "[ref]:\n    https://example.org/a"):
            with self.subTest(definition=text):
                self.assertEqual(read(text)["citations"], [])
        text = "x [^a][^b]\n\n[^a]: 10.1234/a\n[^b]: 10.1234/b"
        rows = read(text)["citations"]
        self.assertEqual([r["raw_citation_text"] for r in rows], ["[^a]", "[^b]"])
        self.assertEqual([r["normalized_citation"]["doi"] for r in rows],
                         ["10.1234/a", "10.1234/b"])

    def test_author_year_exact_keys_and_supported_entry(self):
        text = ("(Émile, 2020a) (Émile, 2020)\n\nReferences\n"
                "Émile, A. (2020a). A. complex title. 10.1234/A\n")
        rows = read(text)["citations"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["normalized_citation"],
                         {"doi": "10.1234/a", "url": None,
                          "title": "A. complex title", "author": "Émile",
                          "year": "2020a"})
        for entries, reason in (
            ("Smith, A. (2020). Alpha. 10.1234/a\n"
             "Smith, B. (2020). Beta. 10.1234/b", "multiple_definitions"),
            ("Smith, A. (2020). unsupported", "unsupported_definition"),
        ):
            source = "(Smith, 2020)\n\nReferences\n" + entries
            row = read(source)["citations"][0]
            self.assertEqual((row["status"], row["reason"]),
                             ("ambiguous", reason))
            self.assertEqual(row["normalized_citation"],
                             {"doi": None, "url": None, "title": None,
                              "author": "Smith", "year": "2020"})
            self.assertIsNone(row["definition_span"])
            self.assertIsNone(row["claim_corridor_span"])
        for text in ("(Smith, 2020)", "Smith (2020)",
                     "(Smith, 2020a)\n\nReferences\nSmith, A. (2020). X. 10.1234/a",
                     "(smith, 2020)\n\nReferences\nSmith, A. (2020). X. 10.1234/a",
                     "(Smith, 2020)\n\n## Bibliography\nSmith, A. (2020). X."):
            self.assertEqual(read(text)["citations"], [])

    def test_code_brackets_and_opaque_fallback(self):
        malformed = (
            "[x](bad(inner) https://example.org/a)",
            "[[x]text](https://example.org/a)",
            "[broken https://example.org/x",
            "[LABEL][ID https://example.org/x",
            "[x](https://example.org/a\\) https://example.org/b)",
            "\\[study](https://example.org/a)",
            "\\doi:10.1234/a;https://example.org/x",
            "![x](https://example.org/a)",
            "[x](https://example.org/a https://example.org/b)",
            "[x](https://example.org/a",
            "[x](https://example.org/a(b))",
            "[x](https://user:pass@example.org/a)",
            "[x](https://example.org:/a)",
            "[x](https://example.org/a')",
            "http://example.org/a[broken]",
            "10.1234/a%2Fb",
            "https://example.org/a{bad}",
            "10.1234/a(b",
            "10.1234/a(((b)))",
        )
        for text in malformed:
            with self.subTest(text=text):
                self.assertEqual(read(text)["citations"], [])
        for text in ("\x60\x60\x60\n10.1234/a\n\x60\x60\x60",
                     "~~~ title\nhttps://example.org/a\n~~~",
                     "  \x60\x60\x60\x60\n10.1234/a\n  \x60\x60\x60",
                     "before \x60code 10.1234/a\x60 after",
                     "before \x60\x60code 10.1234/a\x60 after",
                     "before \x60unclosed 10.1234/a"):
            with self.subTest(code=text):
                self.assertEqual(read(text)["citations"], [])
        self.assertEqual(len(read(
            "\\\\10.1234/a")["citations"]), 1)

    def test_code_masked_bracket_closer_cannot_expose_destination(self):
        later = "https://example.org/b"
        for earlier in ("[x `]`](https://example.org/a)",
                        "[x `foo`](https://example.org/a)",
                        "[x](https://example.org/`)`)"):
            with self.subTest(earlier=earlier):
                text = earlier + " " + later
                self.assertEqual([row["raw_citation_text"] for row in
                                  read(text)["citations"]], [later])

    def test_doi_parentheses_and_whole_locator_rules(self):
        doi = "10.1016/s0140-6736(97)11096-0"
        for text, kind in (
            (doi, "doi"),
            ("[^n]\n\n[^n]: " + doi, "footnote"),
            ("(Smith, 2020)\n\nReferences\nSmith, A. (2020). X. " + doi,
             "author_year"),
            ("[paper](https://doi.org/" + doi + ")", "markdown_link"),
            ("10.1234/a(b(c)d)", "doi"),
        ):
            with self.subTest(text=text):
                rows = read(text)["citations"]
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["kind"], kind)
                self.assertEqual(rows[0]["normalized_citation"]["doi"],
                                 doi if doi in text else "10.1234/a(b(c)d)")
        text = "10.1234/a). https://example.org/a]"
        self.assertEqual([r["raw_citation_text"] for r in
                          read(text)["citations"]],
                         ["10.1234/a", "https://example.org/a"])
        for text in ("10.1234/a(b(c(d)e)f)", "10.1234/a(b",
                     "[x](https://doi.org/10.1234/a(b)",
                     "https://example.org/a(b)",
                     "https://doi.org:443/10.1234/a(b)"):
            with self.subTest(invalid=text):
                self.assertEqual(read(text)["citations"], [])
        unsupported = read(
            "[^n]\n\n[^n]: 10.1234/a)")["citations"]
        self.assertEqual(len(unsupported), 1)
        self.assertEqual((unsupported[0]["status"], unsupported[0]["reason"]),
                         ("ambiguous", "unsupported_definition"))

    def test_quote_association_and_clusters(self):
        for text, expected in (
            ('"q" [a](https://a.example)', (1, 2)),
            ('“q” [a](https://a.example)', (1, 2)),
            ('"q"[a](https://a.example)', (1, 2)),
            ('"q", [a](https://a.example)', None),
            ('"q" words [a](https://a.example)', None),
            ('"q" [a](https://a.example); [b](https://b.example)', None),
            ('"q" [a](https://a.example); [b][ref]', None),
            ('"q" [a](https://a.example); (Smith, 2020)', None),
            ('"q" [a](https://a.example).', (1, 2)),
        ):
            with self.subTest(text=text):
                rows = read(text)["citations"]
                self.assertGreaterEqual(len(rows), 1)
                actual = rows[0]["quote_span"]
                self.assertEqual(actual, None if expected is None else
                                 {"start": expected[0], "end": expected[1]})
        for text in ('"10.1234/a"', '“10.1234/a”',
                     '"q https://a.example', '“q" https://a.example',
                     '"" 10.1234/a'):
            rows = read(text)["citations"]
            self.assertTrue(all(r["quote_span"] is None for r in rows))
            if text.startswith(('"10.', '“10.')):
                self.assertEqual(rows, [])
        text = '"q"\n[a](https://a.example)'
        self.assertIsNone(read(text)["citations"][0]["quote_span"])
        text = '"q" [^a]\n\n[^a]: 10.1234/a'
        row = read(text)["citations"][0]
        self.assertEqual(row["quote_span"], {"start": 1, "end": 2})
        self.assertEqual(row["attachment_method"], "none")

    def test_long_escape_run_inside_quote_is_bounded(self):
        slashes = "\\" * 20_000
        url = "https://example.org/a"
        text = '"' + slashes + '" ' + url
        rows = read(text)["citations"]
        self.assertEqual([row["raw_citation_text"] for row in rows], [url])
        self.assertEqual(rows[0]["quote_span"],
                         {"start": 1, "end": 1 + len(slashes)})

    def test_external_character_to_byte_boundaries(self):
        cases = (
            ("c3a90d0a31302e313233342f61", "é\n10.1234/a",
             (0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13),
             (2, 11), (4, 13),
             "2b765b0ef7c67496e7910bb391737c23eecb89fa7a8a85d3e8b609d864804ca9"),
            ("f09f988065cc810d31302e313233342f61", "😀e\u0301\n10.1234/a",
             (0, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17),
             (4, 13), (8, 17),
             "fd810b2c25b69e2eb15eeb7cde4ae98faf42ea5527242f94fd7b07d250ff20e1"),
        )
        for source_hex, text, boundary, chars, byte_span, raw_hash in cases:
            with self.subTest(chars=chars):
                raw = bytes.fromhex(source_hex)
                self.assertEqual(hashlib.sha256(raw).hexdigest(), raw_hash)
                output = read(text)
                self.assertEqual(len(output["citations"]), 1)
                span = output["citations"][0]["span"]
                self.assertEqual((span["start"], span["end"]), chars)
                self.assertEqual((boundary[span["start"]], boundary[span["end"]]),
                                 byte_span)
                self.assertEqual(raw[byte_span[0]:byte_span[1]], b"10.1234/a")
                self.assert_spans(text, output)

    def test_dense_delimiters_and_long_input(self):
        for text in ("[" * 100_000 + " https://example.org/x",
                     "[x](" * 20_000 + " https://example.org/x",
                     "\x60\x60\x60\n" + "x" * 100_000 + " 10.1234/a"):
            self.assertEqual(read(text)["citations"], [])
        text = ("[x](bad) " * 10_000) + "https://example.org/ok"
        rows = read(text)["citations"]
        self.assertEqual([row["raw_citation_text"] for row in rows],
                         ["https://example.org/ok"])
        self.assertEqual(read("x" * 1_000_000), result([]))

    def test_bare_copy_import_and_no_runtime_io(self):
        script = ("import sys; sys.path.insert(0, sys.argv[1]); "
                  "from citation_extract import extract_citations; "
                  "assert extract_citations('10.1234/a')['citations'][0]"
                  "['raw_citation_text'] == '10.1234/a'")
        completed = subprocess.run(
            [sys.executable, "-S", "-c", script, str(MODULE.parent)],
            capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        with patch.object(builtins, "open", side_effect=AssertionError("file")), \
             patch.object(socket, "socket", side_effect=AssertionError("socket")), \
             patch.object(subprocess, "run", side_effect=AssertionError("process")):
            output = read(
                '"q" [paper](https://doi.org/10.1234/a)')
        self.assertEqual(len(output["citations"]), 1)


def listed(text):
    return [(row["kind"], row["status"], row["raw_citation_text"])
            for row in api.extract_citations(text)["citations"]]


SMITH = "Smith, A. (2020). One. Press."


class UnreadTests(unittest.TestCase):
    """What the grammar does not read is listed, and never tied to a source."""

    def test_common_forms_are_listed_with_no_source(self):
        for form, kind in (("Smith (2020)", "author_year"), ("Smith and Jones (2020, p. 4)", "author_year"),
                           ("(Smith & Jones, 2020)", "author_year"), ("(Lee et al., 2019)", "author_year"),
                           ("[Smith, 2020]", "author_year"), ("(Smith, 2020)", "author_year"),
                           ("(\u738b, 2019)", "author_year"), ("(Smith, n.d.)", "author_year"),
                           ("[4]", "numeric"), ("[2, 5]", "numeric"), ("[RWC+19]", "numeric"),
                           ("[@doe99, p. 3]", "citekey"), ("\\cite{doe99}", "citekey")):
            with self.subTest(form=form):
                text = f"As in {form}.\n\n# References\n\n{SMITH}\n[4] Doe, J. (2001). Two. Press."
                rows = api.extract_citations(text)["citations"]
                self.assertEqual([(row["kind"], row["raw_citation_text"]) for row in rows],
                                 [(kind, form), ("reference", SMITH),
                                  ("reference", "[4] Doe, J. (2001). Two. Press.")])
                for row in rows:
                    self.assertEqual(row["status"], "ambiguous")
                    self.assertEqual(set(row["normalized_citation"].values()), {None})
                    self.assertIsNone(row["definition_span"])

    def test_each_part_of_a_group_is_listed(self):
        self.assertEqual([raw for _, _, raw in listed("x (Lee et al., 2019; Doe, 2001a) y")],
                         ["Lee et al., 2019", "Doe, 2001a"])

    def test_reproduced_wrong_ties_stay_untied(self):
        cases = (
            "x [14]\n\n# References\n\n[1] Zed, Q. (2001). Z. P.\n[14] Smith, A. Alpha. Oxford University Press\n"
            "National Institute of Standards and Technology (2019). Beta. doi:10.1234/beta",
            "x [^a]\n\n[^a]: Smith, A. 2020. Alpha. Compare (Jones, 2019, doi:10.1234/beta).",
            "(An Wang, 2020)\n\n# References\n\nWang, Bo (2020). Alpha. Press.",
            "J. T. Smith (2020)\n\n# References\n\nSmith, J. Robert (2020). Alpha. Press.",
            "Judge and Smith (2020)\n\n# References\n\n" + SMITH,
            "![4]()\n\n# References\n\n[4] " + SMITH)
        for text in cases:
            with self.subTest(text=text):
                for row in api.extract_citations(text)["citations"]:
                    normalized = row["normalized_citation"]
                    self.assertEqual([normalized[key] for key in ("title", "author", "year")], [None] * 3)
                    if row["status"] == "extracted":
                        self.assertEqual((row["kind"], row["raw_citation_text"]), ("doi", "doi:10.1234/beta"))
        self.assertEqual([kind for kind, _, _ in listed(cases[-1])], ["reference"])

    def test_text_the_grammar_passes_over_is_still_listed(self):
        for text, raw in (
                ("a \u201cquoted (Doe, 2001) line\u201d", "(Doe, 2001)"),
                ("a stray [bracket, then (Doe, 2001)", "(Doe, 2001)"),
                ("a stray ` tick, then (Doe, 2001)", "(Doe, 2001)"),
                ('<a href="https://example.org/a">x</a>', "https://example.org/a"),
                ("[one (2) two](https://example.org/a)", "https://example.org/a"),
                ("[^a]: Doe says so (2001).", "(2001)"),
                ("[^a]: As Lee, [^b] says.", "[^b]"),
                ("- See (Doe,\n2001)", "(Doe,\n2001)")):
            with self.subTest(text=text):
                self.assertEqual([row[1:] for row in listed(text)], [("ambiguous", raw)])

    def test_every_line_of_a_reference_list_is_accounted_for(self):
        text = ("(Smith, 2020)\n\n## References\n\nSmith, A. (2020). Alpha. doi:10.1234/a\n"
                "Lee, C. (2019). Gamma. doi:10.1234/c\nHomer. The Iliad.\n\n## Appendix\n\nPlain prose.")
        self.assertEqual(listed(text), [
            ("author_year", "extracted", "(Smith, 2020)"),
            ("reference", "ambiguous", "Lee, C. (2019). Gamma. doi:10.1234/c"),
            ("reference", "ambiguous", "Homer. The Iliad.")])
        for heading in ("References", "**Works Cited**", "7. References", "BIBLIOGRAPHY", "### Sources cited"):
            with self.subTest(heading=heading):
                self.assertEqual(listed(f"{heading}\n\nHomer. The Iliad."),
                                 [("reference", "ambiguous", "Homer. The Iliad.")])
        self.assertEqual(listed("# References\n\nSee `x` in Lee, C. (2019). Gamma."),
                         [("reference", "ambiguous", "See `x` in Lee, C. (2019). Gamma.")])
        self.assertEqual(listed("# References\n\nLee, C. (2019). Gamma. https://doi.org/10.1234/c"),
                         [("url", "extracted", "https://doi.org/10.1234/c")])
        self.assertIn(("author_year", "ambiguous", "(2019)"), [
            (kind, status, raw[-6:]) for kind, status, raw in
            listed("# References\n\nLee, C. (2019). Gamma. Doe, J. (2001). Beta. https://doi.org/10.1234/c")])

    def test_dates_code_and_pictures_are_not_listed(self):
        for text in ("(March 2020)", "(1939-1945)", "in (2020)", "(by early 2020)", "`(Smith, 2020)`", "f(x)[i]",
                     "```\n[4] (Smith, 2020)\n```", "![4](a.png)", "![a](https://example.org/2020/a.png)",
                     '<img src="https://example.org/a.png">', "[a](files/2020/b.pdf)", "a@b.org", "@someone"):
            with self.subTest(text=text):
                self.assertEqual(listed("x " + text if text[0] != "`" else text), [])

    def test_listing_changes_nothing_that_was_read(self):
        source = "\u201cA result\u201d (Smith, 2020), (Doe, 2001).\n\n## References\n\nSmith, A. (2020). Alpha. doi:10.1234/a"
        (row,) = read(source)["citations"]
        self.assertEqual(row["normalized_citation"]["doi"], "10.1234/a")
        self.assertEqual(listed(source)[1], ("author_year", "ambiguous", "(Doe, 2001)"))

    def test_nothing_that_looks_like_a_citation_goes_unlisted(self):
        """Counts surfaces with patterns that share nothing with the extractor."""
        surface = re.compile(r"[(\[][^()\[\]]*?\b(?:1[5-9]|20)[0-9]{2}[a-z]?\b[^()\[\]]*[)\]]"
                             r"|\[ ?[0-9]{1,3}[^\[\]\n]*\]|\[\^\w+\](?!:)|(?<!\w)@\w+")
        forms = ("(Smith, 2020)", "(Smith,\n2020)", "Smith (2020)", "(Smith, 2020; WHO, 2021)", "hooks (1994)",
                 "(Smith et al. 2020: 14)", "(cf. SMITH 2020)", "(*Alpha beta*, 2020)", "([Smith], 2020)",
                 "(3M 2020)", "(Smith, 2020s)", "(May, 2020)", "[4]", "[4, p. 12]", "[ 4 ]", "[4,7 ]", "[^a]",
                 "[^missing]", "[@doe99]", "@doe2020", "[Smith 2020]", "[@key](Smith, 2020)",
                 "(Smith, 2020, doi:10.1234/a)", "(Smith, https://example.org/a, 2020)")
        frames = ("{}", "As in {}: the claim.", "**{}**", "> x {}\n> y", "\u201cA quote\u201d {}.",
                  "\u201cIn {} it\u201d", "a [stray {} b", "a ` {} b", "[^b]\n\n[^b]: See {}, and Jones (2019).")
        for form in forms:
            for frame in frames:
                for tail in ("", "\n\n# References\n\n" + SMITH):
                    body = frame.format(form)
                    text = body + "\n\n[^a]: Doe, J. (2001). Two. Press." + tail
                    spans = [(row["span"]["start"], row["span"]["end"])
                             for row in api.extract_citations(text)["citations"]]
                    with self.subTest(text=text):
                        for found in surface.finditer(body):
                            for mark in re.finditer(r"\b(?:1[5-9]|20)[0-9]{2}|(?<=\[) ?[0-9^]|@", found.group()):
                                at = found.start() + mark.end() - 1
                                self.assertTrue(any(a <= at < b for a, b in spans), text[at:])


if __name__ == "__main__":
    unittest.main()
