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


def readings(text):
    return [(row["kind"], row["reason"], row["raw_citation_text"])
            for row in api.extract_citations(text)["citations"]]


REFERENCES = """
References

Smith, A. (2020). Alpha beta: A story (2nd ed.). Oxford University Press.
Smith, A. B., & Jones, C. (2020). Who decides? Journal of Y, 4(2), 10-19. https://doi.org/10.1234/beta.
Lee, A., Kim, B., & Park, C. (2019). Gamma delta. *Journal of Z, 1*(1), 1-2.
van der Berg, J. (2018a). One thing. J, 1, 2.
van der Berg, J. (2018b). Another thing. J, 1, 2.
World Health Organization. (2021). Global report. https://example.org/report
"""


class CitationFormTests(unittest.TestCase):
    """Every citation is either tied to its own reference or listed as unread."""

    def titles(self, sentence):
        rows = api.extract_citations(sentence + "\n" + REFERENCES)["citations"]
        return [(row["raw_citation_text"], row["normalized_citation"]["title"])
                for row in rows if row["kind"] != "reference"]

    def test_common_author_year_forms_reach_their_own_reference(self):
        cases = {
            "As Smith (2020) argues": [("Smith (2020)", "Alpha beta: A story")],
            "in Smith's (2020) view": [("Smith's (2020)", "Alpha beta: A story")],
            "x (Smith, 2020, p. 4)": [("(Smith, 2020, p. 4)", "Alpha beta: A story")],
            "x (Smith 2020, 45)": [("(Smith 2020, 45)", "Alpha beta: A story")],
            "x (see, e.g., Smith, 2020)": [("(see, e.g., Smith, 2020)", "Alpha beta: A story")],
            "x (Smith & Jones, 2020)": [("(Smith & Jones, 2020)", "Who decides?")],
            "Smith and Jones (2020, p. 9) say": [("Smith and Jones (2020, p. 9)", "Who decides?")],
            "x (Lee et al., 2019)": [("(Lee et al., 2019)", "Gamma delta")],
            "Lee, Kim, and Park (2019) say": [("Lee, Kim, and Park (2019)", "Gamma delta")],
            "However, Lee and colleagues (2019)": [("Lee and colleagues (2019)", "Gamma delta")],
            "x (World Health Organization, 2021)":
                [("(World Health Organization, 2021)", "Global report")],
            "x (Smith, 2020; Lee et al., 2019)":
                [("Smith, 2020", "Alpha beta: A story"), ("Lee et al., 2019", "Gamma delta")],
            "x (van der Berg, 2018a, 2018b)":
                [("van der Berg, 2018a", "One thing"), ("2018b", "Another thing")],
            "x Smith\n(2020) wraps": [("Smith\n(2020)", "Alpha beta: A story")],
        }
        for sentence, expected in cases.items():
            with self.subTest(sentence=sentence):
                self.assertEqual(self.titles(sentence), expected)

    def test_a_citation_never_borrows_a_different_author_list(self):
        for sentence, raw in (
            ("Adams and Smith (2020) say", "Adams and Smith (2020)"),
            ("x (Adams, Smith, & Jones, 2020)", "(Adams, Smith, & Jones, 2020)"),
            ("x (Berg, 2018a)", "(Berg, 2018a)"),
            ("x (Smith, 2020a)", "(Smith, 2020a)"),
            ("x (Lee, 2019)", "(Lee, 2019)"),
        ):
            with self.subTest(sentence=sentence):
                rows = readings(sentence + "\n" + REFERENCES)
                self.assertEqual(rows[0], ("author_year", "missing_definition", raw))

    def test_a_name_or_body_the_reference_lacks_blocks_the_match(self):
        for entry, sentences in (
            ("Smith, A. (2019). One. Press.",
             ("Jones/Smith (2019)", "Jones\u2013Smith (2019)", "(Jones + Smith, 2019)",
              "(Jones, Lee, Smith 2019)", "(Jones, A., Smith, B., 2019)", "Jones und Smith (2019)")),
            ("Health. (2019). One. Press.",
             ("(Ministry of Health, 2019)", "(National Institute of Health, 2019)")),
        ):
            for sentence in sentences:
                with self.subTest(sentence=sentence):
                    rows = readings(f"{sentence} said.\n\n# References\n\n{entry}")
                    self.assertEqual([row[1] for row in rows], ["missing_definition", None])
        for sentence, entry in (("Because WHO (2020)", "WHO. (2020). One. Press."),
                                ("(Quoted in Smith, 2019)", "Smith, A. (2019). One. Press."),
                                ("(World Health Organization [WHO], 2020)",
                                 "World Health Organization. (2020). One. Press.")):
            with self.subTest(sentence=sentence):
                (row,) = readings(f"{sentence} said.\n\n# References\n\n{entry}")
                self.assertIsNone(row[1])

    def test_a_later_year_after_a_page_number_is_kept(self):
        for sentence in ("(Jones 2018, 4; 2021, 7)", "(Jones, 2018, p. 4; 2021, p. 7)",
                         "Jones (2018, p. 4; 2021, p. 7)", "(Jones 2018, 45, 2021, 12)",
                         "(Jones 2018, 45 and 2021, 12)", "(Jones 2018, ch. 4, 2021, ch. 3)",
                         "(Jones 2018, emphasis added; 2021)"):
            with self.subTest(sentence=sentence):
                rows = readings(f"{sentence}\n\n# References\n\nJones, A. (2018). One. Press.")
                self.assertEqual([row[1:] for row in rows][1:], [("missing_definition", "2021")])
                self.assertIsNone(rows[0][1])

    def test_references_run_together_are_split_or_left_unread(self):
        for entries in ("Lee K. Long article name. Nature. 2019;1:1-2\nKim J. Second article. Nature. 2018;1:3-4",
                        "SMITH, JOHN. The Way. London: Sage, 2011\nDOE, JANE. A Path. London: Sage, 2014"):
            with self.subTest(entries=entries):
                rows = readings("# References\n\n" + entries)
                self.assertEqual(rows, [("reference", None, line) for line in entries.split("\n")])
        first = "Smith, A. (2019). One thing. Sage"
        for merged in (first + "\nWHO Regional Office (2018) Two thing. Press",
                       first + "\nBBC (n.d.) Two thing. BBC", first + "\n3M. (2016). Two thing. 3M",
                       first + "\n\u201cTwo Thing.\u201d The Economist, 3 May 2016",
                       first + ". World Bank. (2020). Beta. Press.",
                       "Lee K. Alpha. BMJ. 2019;1:1-2. Doe K. Beta. BMJ. 2020;1:3-4."):
            with self.subTest(merged=merged):
                rows = readings("# References\n\n" + merged)
                if "\n" in merged:
                    self.assertEqual([row[2] for row in rows], merged.split("\n"))
                else:
                    self.assertEqual(rows, [("reference", "unsupported_definition", merged)])
        both = "Moe, E. (1995). Haven. Press. Noe, J. (1994). Third thing. Press."
        self.assertEqual(readings(f"(Moe, 1995)\n\n# References\n\n{both}"),
                         [("author_year", "unsupported_definition", "(Moe, 1995)"),
                          ("reference", "unsupported_definition", both)])
        rows = readings("A[^b].\n\n[^b]: Smith, A. (2020). Alpha. Press; Doe, B. (2019). Beta. Press.")
        self.assertEqual([row[1:] for row in rows],
                         [("unsupported_definition", "[^b]"), ("missing_definition", "Smith, A. (2020)"),
                          ("missing_definition", "Doe, B. (2019)")])

    def test_titles_end_where_the_reference_says(self):
        for entry, title in (
            ("[1] B. Klaus, Robot Vision. Cambridge, MA, USA: MIT Press, 1986.", None),
            ("[1] A. Turing, Computing Machinery. Oxford University Press, 1950.", None),
            ("Bell, Daniel, The Coming Society. New York: Basic Books, 1973.", None),
            ("Bell, Daniel. The Coming Society. New York: Basic Books, 1973.", "The Coming Society"),
            ("Doe, J. (2011). Uses of vitamin D. Journal of Health, 3(1), 4-9.", None),
            ("Doe, J. (2011). Brown v. Board of Education revisited. Penguin.",
             "Brown v. Board of Education revisited"),
            ("Doe, Jane. 2015. Why us? New York: Basic Books.", None),
            ("1. Doe J. Life of E. B. White. J Things. 2015;12(3):41-60.", None),
            ("Doe, J. (2011). The U.S. economy grows. Penguin.", "The U.S. economy grows"),
            ("Doe, J. (2018). \u201cUlysses\u201d and \u201cDubliners\u201d compared. Press.",
             "\u201cUlysses\u201d and \u201cDubliners\u201d compared"),
            ("Doe, Jane. \u201cHow a \u201cMan on the Street\u201d Spread.\u201d Journal 3 (2011): 4.",
             "How a \u201cMan on the Street\u201d Spread"),
            ("Doe, Jane. \u201cReading \u2018The Waste Land.\u2019\u201d Modern Philology, vol. 12, 2015, pp. 4-6.",
             "Reading \u2018The Waste Land.\u2019"),
            ("Doe, J. (2015) \u2018Urban heat and housing\u2019 Housing Studies, 12(3), pp. 41-60.",
             "Urban heat and housing"),
            ("J. Doe, \u201cUrban heat\u201d, in Proc. Workshop \u201cCities and Climate,\u201d 2015, pp. 1-9.",
             "Urban heat"),
            ("Garc\u00eda M\u00e1rquez, Gabriel. One Hundred Years of Solitude. Harper, 1970.",
             "One Hundred Years of Solitude"),
            ("Doe, J. (2021). Trends in admissions for\nchildren with flu and RSV. BMJ, 3, 1-4.",
             "Trends in admissions for children with flu and RSV"),
            ("Doe, J. (2021). Trends in admissions for\nCOVID, influenza and RSV. BMJ, 3, 1-4.", None),
            ("Doe, J. (2021) A thing about cells in eLife, 12(3), pp. 41-60.", None),
            ("Doe, J. (2019). 'Tis a pity: the rock 'n' roll years. Press.",
             "'Tis a pity: the rock 'n' roll years"),
        ):
            with self.subTest(entry=entry):
                (row,) = api.extract_citations("# References\n\n" + entry)["citations"]
                self.assertEqual((row["normalized_citation"]["title"], row["status"]),
                                 (title, "extracted" if title else "ambiguous"))

    def test_an_escaped_or_second_doi_is_not_used(self):
        text = "x https://doi.org/10.1007/978-3-030-1234\\_6 y"
        self.assertEqual(readings(text), [("url", "unsupported_syntax", text[2:-2])])
        rows = readings("# References\n\nDoe, A. (2004). Alpha. J, 2(3), 3. https://doi.org/10.1234/b\n"
                        "https://doi.org/10.9999/preprint")
        self.assertEqual([row[1] for row in rows], ["unsupported_definition", None])  # two lines, two records
        rows = readings("# References\n\nDoe, A. (2004). Alpha. https://doi.org/10.1234/b https://example.org/x")
        self.assertEqual([row[1] for row in rows], ["unsupported_definition"])

    def test_nothing_that_looks_like_a_citation_goes_unlisted(self):
        """Counts surfaces with patterns that share nothing with the extractor's parsing."""
        surface = re.compile(r"[(\[][^()\[\]]*?\b(?:1[5-9]|20)[0-9]{2}[a-z]?\b[^()\[\]]*[)\]]"
                             r"|\[[0-9]{1,3}[^\[\]\n]*\]|\[\^\w+\](?!:)|(?<!\w)@\w+")
        forms = ("(Smith, 2020)", "(Smith, 2020 )", "(Smith,\n2020)", "(Smith, 2020;\nWHO, 2021)", "Smith (2020)",
                 "WHO (2021)", "(WHO, 2021)", "(Smith, 2020; WHO, 2021)", "hooks (1994)", "(hooks 1994)",
                 "Kelly and Smith (2020)", "(Smith et al. 2020: 14)", "(Smith 2020 passim)", "(cf. SMITH 2020)",
                 "(\u738b, 2019)", "(*Alpha beta*, 2020)", "(Alpha 2020, 4; 2021, 7)", "([Smith], 2020)",
                 "(iFixit, 2020)", "(3M 2020)", "(U.N. 2020)", "*Emma* (1815)", "[4]", "[4, p. 12]", "[see 4]",
                 "[4; 7]", "[4 ]", "[ 4 ]", "[4,7 ]", "(Smith, 2020s)", "(Judge 2020)", "(May, 2020)", "[^a]", "[^missing]", "[@doe99]", "@doe2020", "[Smith 2020]")
        for form in forms:
            for frame in ("{}", "As noted in {}: the claim.", "x {}. y", "**{}**", "> x {}\n> y", "- x {}, y",
                          "\u201cA quote\u201d {}.", "[^b]\n\n[^b]: See {}, and Jones (2019)."):
                for tail in ("", "\n\n# References\n\nSmith, A. (2020). One. Press."):
                    text = frame.format(form) + "\n\n[^a]: Doe, J. (2001). Two. Press." + tail
                    body = text[:len(frame.format(form))]
                    spans = [(row["span"]["start"], row["span"]["end"])
                             for row in api.extract_citations(text)["citations"]]
                    with self.subTest(text=text):
                        for found in surface.finditer(body):
                            for year in re.finditer(r"\b(?:1[5-9]|20)[0-9]{2}|(?<=\[)[0-9^]|@", found.group()):
                                at = found.start() + year.start()
                                self.assertTrue(any(a <= at < b for a, b in spans), text[at:])

    def test_an_uncertain_match_is_not_a_match(self):
        entry = "\n\n# References\n\nSmith, A. (2020). One. Press."
        for sentence in ("(Kelly & Smith, 2020)", "Kelly and Smith (2020)", "Jones, Smith (2020)",
                         "Bob Smith (2020)", "Alice Smith (2020)", "Judge and Smith (2020)",
                         "Justice and Smith (2020)", "hooks and Smith (2020)", "Critics of Smith (2020)",
                         "Jones\u2014Smith (2020)", "Jones \u2013 Smith (2020)", "Jones with Smith (2020)",
                         "Jones or Smith (2020)", "Jones et al., Smith (2020)", "Jones| Smith (2020)", "(Q. Smith, 2020)", "(Smith, B., 2020)", "hooks & Smith (2020)"):
            with self.subTest(sentence=sentence):
                self.assertEqual([row[1] for row in readings(sentence + " x." + entry)],
                                 ["missing_definition", None])
        full = "\n\n# References\n\nSmith, Alan. 2020. One. Press."
        self.assertEqual([row[1] for row in readings("Alan Smith (2020) x." + full)], [None])
        self.assertEqual([row[1] for row in readings("Alice Smith (2020) x." + full)], ["missing_definition", None])
        for sentence in ("(A. Smith, 2020)", "However, Smith (2020)", "As Smith (2020)", "work by Smith (2020)",
                         "(as cited in Smith, 2020)", "And Smith (2020)", "\u201cYes.\u201d Smith (2020)"):
            with self.subTest(sentence=sentence):
                self.assertEqual([row[1] for row in readings(sentence + " x." + entry)], [None])

    def test_a_reference_never_takes_the_next_ones_doi(self):
        rows = readings("# References\n\nSmith, A. (2020). Alpha. https://example.org/\n"
                        "Doe, J. (2019). Beta. doi:10.1234/beta")
        self.assertEqual([row[1] for row in rows], [None, None])
        for second in ("World Health Organization (2019). Beta. doi:10.1234/beta",
                       "Beta report 2019 doi:10.1234/beta", "the beta report, doi:10.1234/beta"):
            for first in ("Smith, A. (2020). Alpha. https://example.org/", "Smith, A. (2020). Alpha. Sage",
                          "Smith, A. (2020). Alpha. In"):
                with self.subTest(first=first, second=second):
                    rows = api.extract_citations(f"# References\n\n{first}\n{second}")["citations"]
                    self.assertEqual([row["raw_citation_text"] for row in rows], [first, second])
                    self.assertIsNone(rows[0]["normalized_citation"]["doi"])
        rows = api.extract_citations("x [^a]\n\n[^a]: Smith et al. (2020) argue otherwise. See Jones (2019).")
        self.assertEqual([(row["raw_citation_text"], row["normalized_citation"]["title"], row["status"])
                          for row in rows["citations"]],
                         [("[^a]", None, "ambiguous"), ("Smith et al. (2020)", None, "ambiguous"),
                          ("Jones (2019)", None, "ambiguous")])

    def test_a_line_with_its_own_year_or_address_finishes_only_a_cut_labelled_entry(self):
        def titles(second, first="Smith, A. Alpha. Journal of"):
            rows = api.extract_citations(f"[2]\n\n# References\n\n[1] Zed, Q. (2001). Z. P.\n[2] {first}\n{second}")
            return [(row["raw_citation_text"][:9], row["normalized_citation"]["doi"]) for row in rows["citations"]]
        self.assertEqual(titles("Things and other matters, volume twelve, 2020. doi:10.1234/a")[0], ("[2]", "10.1234/a"))
        for second in ("World Health Organization (2019). Beta. doi:10.1234/b", "(Doe) Beta doi:10.1234/b",
                       "doe j. beta. 2019. doi:10.1234/b", "de Beta, C. 2019. doi:10.1234/b"):
            with self.subTest(second=second):
                rows = titles(second)
                self.assertEqual(rows[0], ("[2]", None))
                self.assertIn(second[:9], [raw for raw, _ in rows])
        self.assertEqual(titles("things in many other places, doi:10.1234/b", "Smith, A. (2020). Alpha. In")[0],
                         ("[2]", None))

    def test_marks_inside_a_note_or_entry_are_not_hidden(self):
        for extra in ("Compare [Jones, 2020].", "Compare [4].", "Compare [^b].", "Compare [@key].", "(Doe, 2001)"):
            with self.subTest(extra=extra):
                rows = readings(f"x [^a]\n\n[^a]: Smith, A. (2020). Alpha. {extra}")
                self.assertEqual(rows[0], ("footnote", "unsupported_definition", "[^a]"))
                self.assertTrue(any(raw.strip("()") in extra and raw != "[^a]" for _, _, raw in rows))
                line = f"Smith, A. (2019). Alpha. {extra}"
                self.assertIn(("reference", "unsupported_definition", line),
                              readings(f"(Smith, 2019)\n\n# References\n\n{line}"))

    def test_images_and_a_bracket_after_a_mark(self):
        listed = "\n\n# References\n\n[4] Smith, A. (2020). One. Press."
        self.assertEqual([row[0] for row in readings("![4](fig.png (Example))" + listed)], ["reference"])
        self.assertEqual([row[2] for row in readings("[@key](Smith, 2020) y")], ["[@key]", "(Smith, 2020)"])
        self.assertEqual(readings("x [ 4 ]" + listed), [("numeric", None, "[ 4 ]")])

    def test_dates_and_plain_prose_are_not_citations(self):
        for text in ("In Paris (March 2020) we met.", "World War II (1939\u20131945) ended.",
                     "It rose (in 2020) again.", "In (2020) it fell.", "Since 2020 it fell.",
                     "(3 May 2020)", "It fell (by early 2020)."):
            with self.subTest(text=text):
                self.assertEqual(readings(text), [])

    def test_unreadable_forms_are_listed(self):
        for text, kind in (("x [@doe99, p. 3]", "citekey"), ("@smith2020 says", "citekey"),
                           ("x \\citep[3]{foo2020}", "citekey"), ("x [1-3]", "numeric"),
                           ('x ("Climate change," 2020)', "author_year"),
                           ("x (hooks, 1994)", "author_year")):
            with self.subTest(text=text):
                rows = readings(text)
                self.assertEqual([row[0] for row in rows], [kind])
                self.assertIsNotNone(rows[0][1])

    def test_every_reference_entry_is_accounted_for(self):
        text = "Only (Smith, 2020).\n" + REFERENCES + "Homer. The Iliad.\n"
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([row["kind"] for row in rows], ["author_year"] + ["reference"] * 6)
        self.assertEqual([row["normalized_citation"]["title"] for row in rows[1:]],
                         ["Who decides?", "Gamma delta", "One thing", "Another thing",
                          None, None])  # an address before an odd line may be cut short
        self.assertEqual([row["reason"] for row in rows[-2:]], ["unsupported_definition"] * 2)

    def test_numbered_lists_in_other_styles(self):
        text = ("x [1], [2, 3], [9]\n\nREFERENCES\n"
                '[1] J. Smith and K. Jones, "Deep things," J. Sea, vol. 3, pp. 1-9, 2018.\n'
                "[2] Miller J, Park SK. Vaccine outcomes. N Engl J Med. 2019;12(3):1-20.\n"
                '[3] Brown, Tom. "On Method." Mind, vol. 12, 2001, pp. 1-9.\n')
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([(row["raw_citation_text"], row["reason"],
                           *(row["normalized_citation"][key] for key in ("title", "author", "year")))
                          for row in rows],
                         [("[1]", None, "Deep things", "Smith", "2018"),
                          ("2", None, "Vaccine outcomes", "Miller", "2019"),
                          ("3", None, "On Method", "Brown", "2001"),
                          ("[9]", "missing_definition", None, None, None)])

    def test_given_name_first_and_alphabetic_labels(self):
        text = ("x [LS+15, Cho16], Lin et al. (2017)\n\nReferences\n"
                "[Cho16] Ada Chollet. Deep nets. arXiv preprint arXiv:1610.02357, 2016.\n"
                "[LS+15] Minh Luong, Quoc V. Le, and Ana van Dyck. Long titles that\n"
                "wrap. In Proceedings of X, pages 1-9, 2015.\n"
                "[LFS17] Zhou Lin, Mo Feng, and Cy Santos. A sentence. J. Y, 1:2, 2017.\n")
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([(row["raw_citation_text"], *(row["normalized_citation"][key]
                                                      for key in ("title", "author", "year")))
                          for row in rows],
                         [("LS+15", "Long titles that wrap", "Luong", "2015"),
                          ("Cho16", "Deep nets", "Ada Chollet", "2016"),
                          ("Lin et al. (2017)", "A sentence", "Lin", "2017")])

    def test_a_doubtful_title_is_unread_rather_than_looked_up(self):
        for entry in ("Khan, Saif, and Cal Flynn.Keeping Up. Center for Security, 2020.",
                      "Shapiro, Jacob N. Measuring Effects. Some Press, 2021.",
                      "Doe, A. (2020). In Proceedings of the Fifth Meeting. ACM.",
                      "Doe, A. (2020). https://example.org/a https://example.org/b."):
            with self.subTest(entry=entry):
                self.assertEqual(readings("\n\nReferences\n" + entry + "\n"),
                                 [("reference", "unsupported_definition", entry)])

    def test_a_doi_cut_by_a_line_break_is_not_looked_up(self):
        text = ("(Smith, 2020)\n\nReferences\nSmith, A. (2020). A long title that\n"
                "wraps here. Journal, 3, 1-9. https://doi.org/10.1234/ab-\ncd.5\n"
                "Lee, B. (2019). Next. J, 1, 2.\n")
        rows = api.extract_citations(text)["citations"]
        # The wrapped line has an address of its own, so it is not joined to the entry.
        self.assertEqual([(row["raw_citation_text"][:12], row["reason"]) for row in rows],
                         [("(Smith, 2020", "unsupported_definition"),
                          ("wraps here. ", "unsupported_definition"), ("Lee, B. (201", None)])
        self.assertEqual([row["normalized_citation"]["doi"] for row in rows], [None] * 3)

    def test_text_around_the_reference_list_is_still_read(self):
        text = ("Contents\nReferences\nBody\n\nx (Lee, 2019)\n\n## References\n\n"
                "Lee, B. (2019). Next. J, 1, 2.\n\n## Appendix\n\nLate (Doe, 2001).\n")
        self.assertEqual(readings(text), [
            ("author_year", None, "(Lee, 2019)"),
            ("author_year", "missing_definition", "(Doe, 2001)")])

    def test_notes_with_prose_keep_their_own_citations(self):
        text = ("x[^a]\n\n[^a]: See Doe (2004), but compare doi:10.1234/zz.\n"
                "[^b]: Smith, A., & Doe, B. (2001). A title. Journal, 3, 4.\n")
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([(row["kind"], row["reason"]) for row in rows],
                         [("footnote", None), ("author_year", "missing_definition"),
                          ("reference", None)])
        self.assertEqual(rows[0]["normalized_citation"],
                         {"doi": "10.1234/zz", "url": None, "title": None,
                          "author": None, "year": None})
        self.assertEqual(rows[2]["normalized_citation"]["title"], "A title")

    def test_quotes_that_wrap_or_contain_citations(self):
        text = '"A quote that\nwraps" (Smith, 2020). "Inside (Lee, 2019)" too.'
        rows = api.extract_citations(text + "\n" + REFERENCES)["citations"]
        self.assertEqual([row["raw_citation_text"] for row in rows[:2]],
                         ["(Smith, 2020)", "(Lee, 2019)"])
        self.assertEqual(rows[0]["quote_span"], {"start": 1, "end": 19})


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
        unlisted = "In the discussion (Smith, 2020), the date is mentioned.\n"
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
            (unlisted, result([record("author_year", unlisted, 18, 31, author="Smith",
                                      year="2020", status="ambiguous",
                                      reason="missing_definition")])),
        )
        for text, expected in expectations:
            with self.subTest(text=text):
                self.assertEqual(api.extract_citations(text), expected)
                self.assertEqual(api.extract_citations(text, media_type="text/plain"),
                                 expected)
                self.assert_spans(text, expected)

    def test_closed_status_and_fresh_results(self):
        self.assertEqual(api.extract_citations(""), result([]))
        self.assertEqual(api.extract_citations("10.1234/a", media_type="text/html"),
                         result([], "unsupported_format"))
        first = api.extract_citations("10.1234/a")
        first["citations"][0]["normalized_citation"]["doi"] = "mutated"
        first["citations"].append({})
        self.assertEqual(api.extract_citations("10.1234/a")["citations"][0]
                         ["normalized_citation"]["doi"], "10.1234/a")
        self.assertEqual(len(api.extract_citations("10.1234/a")["citations"]), 1)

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
                    api.extract_citations(text, media_type=media_type)
        self.assertEqual(api.extract_citations("x" * 1_000_000), result([]))

    def test_bare_locators_repeats_and_unicode_corridors(self):
        text = "É😀 10.1234/Alpha, 10.1234/Alpha.\n \t\nHTTPS://Example.org/A"
        output = api.extract_citations(text)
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
            ("x [^n]\n\n[^n]: A remark without a source.",
             "unsupported_definition"),
        ]
        for text, reason in cases:
            with self.subTest(reason=reason):
                rows = api.extract_citations(text)["citations"]
                # Rival definitions are each listed, since either may be the source.
                self.assertEqual([row["kind"] for row in rows[1:]],
                                 ["reference"] * (2 if reason == "multiple_definitions" else 0))
                self.assertEqual(rows[0]["reason"], reason)
                self.assertEqual(rows[0]["status"], "ambiguous")
                self.assertEqual(rows[0]["normalized_citation"],
                                 dict.fromkeys(NORMAL_KEYS))
                self.assertIsNone(rows[0]["definition_span"])
                self.assertIsNone(rows[0]["quote_span"])
                self.assertIsNone(rows[0]["claim_corridor_span"])
                self.assertEqual(rows[0]["attachment_method"], "none")
        for text in ("[^bad label]: https://example.org/a",
                     "[ref]: https://example.org/a",
                     "[ref]:\n    https://example.org/a"):
            with self.subTest(definition=text):
                self.assertEqual(readings(text), [("url", None, "https://example.org/a")])
        text = "x [^a][^b]\n\n[^a]: 10.1234/a\n[^b]: 10.1234/b"
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([r["raw_citation_text"] for r in rows], ["[^a]", "[^b]"])
        self.assertEqual([r["normalized_citation"]["doi"] for r in rows],
                         ["10.1234/a", "10.1234/b"])

    def test_author_year_exact_keys_and_supported_entry(self):
        text = ("(Émile, 2020a) (Émile, 2020)\n\nReferences\n"
                "Émile, A. (2020a). A. complex title. 10.1234/A\n")
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([row["reason"] for row in rows], [None, "missing_definition"])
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
            row = api.extract_citations(source)["citations"][0]
            self.assertEqual((row["status"], row["reason"]),
                             ("ambiguous", reason))
            self.assertEqual(row["normalized_citation"],
                             {"doi": None, "url": None, "title": None,
                              "author": "Smith", "year": "2020"})
            self.assertIsNone(row["definition_span"])
            self.assertIsNone(row["claim_corridor_span"])

    def test_code_and_images_are_not_citations(self):
        for text in ("\x60\x60\x60\n10.1234/a\n\x60\x60\x60",
                     "~~~ title\nhttps://example.org/a\n~~~",
                     "  \x60\x60\x60\x60\n10.1234/a\n  \x60\x60\x60",
                     "before \x60code 10.1234/a\x60 after",
                     "\x60(Smith, 2020)\x60",
                     "![x](https://example.org/a)",
                     '<img src="https://example.org/a.png">'):
            with self.subTest(text=text):
                self.assertEqual(readings(text), [])

    def test_malformed_locators_are_listed_as_unread(self):
        for text in ("10.1234/a%2Fb", "https://example.org/a{bad}", "10.1234/a(b",
                     "10.1234/a(((b)))", "https://example.org/a(b)",
                     "https://doi.org:443/10.1234/a(b)", "\\doi:10.1234/a",
                     "[x](https://example.org/a(b))",
                     "[x](https://user:pass@example.org/a)"):
            with self.subTest(text=text):
                rows = readings(text)
                self.assertEqual([row[1] for row in rows], ["unsupported_syntax"])

    def test_stray_punctuation_does_not_hide_the_rest_of_the_line(self):
        for lead in ("a [stray bracket ", "a [nested [x] text] ", "a \x60 stray tick ",
                     'a 5" stray quote ', "a \u201cunclosed quote ", "a (stray paren "):
            with self.subTest(lead=lead):
                self.assertEqual(readings(lead + "(Smith, 2020) https://example.org/a"),
                                 [("author_year", "missing_definition", "(Smith, 2020)"),
                                  ("url", None, "https://example.org/a")])

    def test_code_masked_bracket_closer_cannot_expose_destination(self):
        later = "https://example.org/b"
        for earlier in ("[x `]`](local.md)", "[x `foo`](local.md)", "[x](local`)`)"):
            with self.subTest(earlier=earlier):
                self.assertEqual(readings(earlier + " " + later), [("url", None, later)])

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
                rows = api.extract_citations(text)["citations"]
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["kind"], kind)
                self.assertEqual(rows[0]["normalized_citation"]["doi"],
                                 doi if doi in text else "10.1234/a(b(c)d)")
        text = "10.1234/a). https://example.org/a]"
        self.assertEqual([r["raw_citation_text"] for r in
                          api.extract_citations(text)["citations"]],
                         ["10.1234/a", "https://example.org/a"])
        # Trailing punctuation belongs to the sentence, not to the DOI.
        for body in ("10.1234/a.", "10.1234/a)", "https://doi.org/10.1234/a.",
                     "doi: 10.1234/a.", "<https://doi.org/10.1234/a>"):
            with self.subTest(body=body):
                row = api.extract_citations("x [^n]\n\n[^n]: " + body)["citations"][0]
                self.assertEqual(row["normalized_citation"]["doi"], "10.1234/a")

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
                rows = api.extract_citations(text)["citations"]
                self.assertGreaterEqual(len(rows), 1)
                actual = rows[0]["quote_span"]
                self.assertEqual(actual, None if expected is None else
                                 {"start": expected[0], "end": expected[1]})
        for text in ('"10.1234/a"', '“10.1234/a”',
                     '"q https://a.example', '“q" https://a.example',
                     '"" 10.1234/a'):
            rows = api.extract_citations(text)["citations"]
            self.assertTrue(all(r["quote_span"] is None for r in rows))
            self.assertEqual(len(rows), 1)
        text = '"q"\n[a](https://a.example)'
        self.assertIsNone(api.extract_citations(text)["citations"][0]["quote_span"])
        text = '"q" [^a]\n\n[^a]: 10.1234/a'
        row = api.extract_citations(text)["citations"][0]
        self.assertEqual(row["quote_span"], {"start": 1, "end": 2})
        self.assertEqual(row["attachment_method"], "none")

    def test_long_escape_run_inside_quote_is_bounded(self):
        slashes = "\\" * 20_000
        url = "https://example.org/a"
        text = '"' + slashes + '" ' + url
        rows = api.extract_citations(text)["citations"]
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
                output = api.extract_citations(text)
                self.assertEqual(len(output["citations"]), 1)
                span = output["citations"][0]["span"]
                self.assertEqual((span["start"], span["end"]), chars)
                self.assertEqual((boundary[span["start"]], boundary[span["end"]]),
                                 byte_span)
                self.assertEqual(raw[byte_span[0]:byte_span[1]], b"10.1234/a")
                self.assert_spans(text, output)

    def test_dense_delimiters_and_long_input(self):
        url = "https://example.org/x"
        for text, expected in (
            ("[" * 100_000 + " " + url, [url]),
            ("[x](" * 20_000 + " " + url, [url]),
            ("(" * 100_000 + " " + url, [url]),
            ("References\n" * 20_000 + url, [url]),
            ("\x60\x60\x60\n" + "x" * 100_000 + " 10.1234/a", []),
        ):
            self.assertEqual([row[2] for row in readings(text)], expected)
        text = ("[x](bad) " * 10_000) + "https://example.org/ok"
        rows = api.extract_citations(text)["citations"]
        self.assertEqual([row["raw_citation_text"] for row in rows],
                         ["https://example.org/ok"])
        self.assertEqual(api.extract_citations("x" * 1_000_000), result([]))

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
            output = api.extract_citations(
                '"q" [paper](https://doi.org/10.1234/a)')
        self.assertEqual(len(output["citations"]), 1)


if __name__ == "__main__":
    unittest.main()
