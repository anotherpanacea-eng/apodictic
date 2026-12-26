"""A CORE title search must match the cited work, as every other search does."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

SCRIPTS = (Path(__file__).resolve().parents[1] / "plugins" / "apodictic"
           / "skills" / "research-verification" / "scripts")
sys.path.insert(0, str(SCRIPTS))

import academic_apis as api  # noqa: E402
from provenance import ProvenanceStore  # noqa: E402
from response_cache import ResponseCache  # noqa: E402


TITLE = "An invented study of nothing"


def hit(title, name="Ann Nobody", year=2020, **extra):
    return {"title": title, "authors": [{"name": name}], "yearPublished": year, **extra}


class CoreSearchTests(unittest.TestCase):
    def resolve(self, *hits, title=TITLE, author="Nobody"):
        def fetch(url, *_args, **_kwargs):
            if "core.ac.uk" in url:
                return {"results": list(hits)}
            if "crossref" in url:
                return {"message": {"items": []}}
            return {"data": []} if "semanticscholar" in url else {"results": []}

        with patch.object(api, "_fetch_json_network", fetch), patch.object(api.time, "sleep"):
            return api.resolve_citation({"ref_id": "r", "title": title, "author": author, "year": "2020"},
                                        ResponseCache(), ProvenanceStore())

    def found(self, cited, *titles):
        result = self.resolve(*map(hit, titles), title=cited)
        return result["metadata"]["title"] if result["resolved"] else None

    def test_an_unrelated_first_hit_does_not_resolve_an_invented_title(self):
        result = self.resolve(hit("Soil bacteria in Norway", "A. Real", 2011))
        self.assertFalse(result["resolved"])
        self.assertEqual(result["resolution_status"], "not-found")

    def test_another_author_or_year_does_not_resolve(self):
        for other in (hit(TITLE, "Ann Other"), hit(TITLE, year=1999)):
            with self.subTest(other=other):
                self.assertEqual(self.resolve(other)["resolution_status"], "not-found")

    def test_a_match_keeps_only_title_authors_and_year(self):
        result = self.resolve(hit("An Invented Study of Nothing", abstract="Text."))
        self.assertEqual((result["source_tier"], result["confidence"]), ("core", "abstract-only verified"))
        self.assertEqual(result["metadata"], {"title": "An Invented Study of Nothing",
                                              "authors": ["Ann Nobody"], "year": "2020"})

    def test_a_missing_year_is_allowed(self):
        self.assertTrue(self.resolve(hit(TITLE, year=None))["resolved"])

    def test_similar_spelling_is_not_the_same_title(self):
        for cited, other in (("Do cats eat mice?", "Do rats eat rice?"), ("C++", "C#"), ("C", "C++"),
                             ("Urban heat", "Urban health"), ("Vitamin D", "Vitamin B"),
                             ("Version 2.0", "Version 20"), ("Trade in 1914", "Trade in 1915"),
                             ("A* search", "A search"), ("Notes on law", "On law notes"),
                             ("Law: a history", "Law: a theory"), ("The 10\u00b2 rule", "The 102 rule"), ("The 10<sup>2</sup> rule", "The 102 rule"),
                             ("A*", "A"), ("Growth at -5 \u00b0C", "Growth at 5 \u00b0C"),
                             ("Growth at \u22125 \u00b0C", "Growth at 5 \u00b0C"), ("Odds of 1/2", "Odds of 1.2")):
            with self.subTest(cited=cited, other=other):
                self.assertIsNone(self.found(cited, other))
                self.assertIsNone(self.found(other, cited))

    def test_the_same_title_in_other_typography_matches(self):
        for cited, other in (("U.S.S.R.", "USSR"), ("The U.S. economy", "The US Economy"), ("Caf\u00e9 life", "Cafe life"),
                             ("Heat & light", "Heat &amp;amp; light"), ("Heat and light", "Heat &amp; Light"),
                             ("Ma\u00dfe", "MASSE"), ("Self-help \u2013 a guide", "Self help: A Guide"),
                             ("The workers\u2019 union", "The workers' union"), ("H2O in soil", "H<sub>2</sub>O in soil"),
                             ("*Emma*", "<i>Emma</i>"), ("Reading *Emma* today", "Reading Emma Today"),
                             ("Growth at -5 \u00b0C", "Growth at \u22125 \u00b0C"), ("**A***", "A*"),
                             ("Learning C++", "Learning C++."), ("S\u00f8ren", "Soren")):
            with self.subTest(cited=cited, other=other):
                self.assertEqual(self.found(cited, other), other)
                self.assertEqual(self.found(other, cited), cited)

    def test_a_subtitle_may_be_missing_on_one_side(self):
        boston, paris = "Urban Heat: A Study of Boston", "Urban heat \u2014 Paris"
        self.assertEqual(self.found("Urban Heat", boston), boston)
        self.assertEqual(self.found(boston, "Urban health", "Urban heat"), "Urban heat")
        self.assertIsNone(self.found(boston, paris))
        self.assertIsNone(self.found("Urban Heat", "Urban heat in Boston"))

    def test_the_first_result_that_passes_is_taken(self):
        for cited, *titles in (("A*", "A*: A Survey", "A"), ("Urban Heat", "Urban Heat: Boston", "Urban heat"),
                               ("Growth at -5 \u00b0C", "Growth at -5 \u00b0C: A Study", "Growth at 5 \u00b0C")):
            with self.subTest(cited=cited):
                self.assertEqual(self.found(cited, *titles), titles[0])
        self.assertEqual(self.found("A*", "A", "A*: A Survey"), "A*: A Survey")

    def test_a_right_first_author_is_kept_and_a_wrong_one_passed_over(self):
        for cited, right, wrong in (("Smith J-P", "Jean-Paul Smith", "Jones J-P"), ("Smith J.A", "John Smith", "Jones J.A."),
                                    ("Garcia Marquez", "Gabriel Garc\u00eda-M\u00e1rquez", "Ana Garcia"),
                                    ("Smith", "Ann Smith", "Jones, John"), ("Wei", "Jane Wei", "Ann Li")):
            for names in ((right, wrong), (wrong, right)):
                with self.subTest(cited=cited, names=names):
                    result = self.resolve(*(hit(TITLE, name) for name in names), author=cited)
                    self.assertEqual(result["metadata"]["authors"], [right])

    def test_a_full_stop_after_joined_initials_is_not_a_name(self):
        right = hit(TITLE, "John Oliver Smith")
        self.assertTrue(self.resolve(right, author="Smith JO.")["resolved"])
        result = self.resolve(right, hit(TITLE, "Jo Jones"), author="Smith JO.")
        self.assertEqual(result["metadata"]["authors"], ["John Oliver Smith"])

    def test_family_names_agree_however_the_name_is_printed(self):
        for cited, name in (("Smith", "Smith, John"), ("Smith", "John Smith"), ("Smith", "Smith JA"),
                            ("Smith, J.", "John Smith Jr."), ("John Smith", "SMITH, J."), ("SMITH JA", "John Smith"),
                            ("King, M. L.", "Martin Luther King, Jr."), ("Martin Luther King, Jr.", "King, M. L."),
                            ("Smith", "John Smith, III"), ("John Smith III", "Smith, J."), ("Smith et al.", "Smith, J."),
                            ("Garc\u00eda M\u00e1rquez", "Gabriel Garcia Marquez"), ("van der Berg", "Berg, Jan van der"),
                            ("van der Berg, J.", "Jan van der Berg"), ("O\u2019Neil", "Cathy O'Neil"),
                            ("Smith-Jones", "Ann Smith-Jones"), ("Smith-Jones", "Ann Smith Jones"),
                            ("WEI LI", "Li, Wei"), ("Li", "Wei LI"), ("Wei LI", "Li, W."), ("\u738b", "\u738b")):
            with self.subTest(cited=cited, name=name):
                self.assertTrue(self.resolve(hit(TITLE, name), author=cited)["resolved"])
        for cited, name in (("Smith", "Smithson, J."), ("Smith-Jones", "Ann Jones"), ("Berg", "Bergman, A."),
                            ("Smith J-P", "Jones J-P"), ("Smith, J.", "J. Jones")):
            with self.subTest(cited=cited, name=name):
                self.assertFalse(self.resolve(hit(TITLE, name), author=cited)["resolved"])


if __name__ == "__main__":
    unittest.main()
