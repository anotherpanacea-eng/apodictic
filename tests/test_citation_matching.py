"""A title search must match the cited work, not merely return something."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

SCRIPTS = (Path(__file__).resolve().parents[1] / "plugins" / "apodictic"
           / "skills" / "research-verification" / "scripts")
sys.path.insert(0, str(SCRIPTS))

import academic_apis as api  # noqa: E402
from fuzzy_match import best_match  # noqa: E402
from provenance import ProvenanceStore  # noqa: E402
from response_cache import ResponseCache  # noqa: E402


class CoreSearchTests(unittest.TestCase):
    def resolve(self, hit):
        def fetch(url, *_args, **_kwargs):
            if "core.ac.uk" in url:
                return {"results": [hit]}
            if "crossref" in url:
                return {"message": {"items": []}}
            return {"data": []} if "semanticscholar" in url else {"results": []}

        with patch.object(api, "_fetch_json_network", fetch), patch.object(api.time, "sleep"):
            return api.resolve_citation(
                {"ref_id": "r", "title": "An invented study of nothing", "author": "Nobody",
                 "year": "2020"}, ResponseCache(), ProvenanceStore())

    def test_an_unrelated_first_hit_does_not_resolve_an_invented_title(self):
        result = self.resolve({"title": "Soil bacteria in Norway", "authors": [{"name": "A. Real"}],
                               "yearPublished": 2011})
        self.assertFalse(result["resolved"])
        self.assertEqual(result["resolution_status"], "not-found")

    def test_a_matching_hit_still_resolves(self):
        result = self.resolve({"title": "An Invented Study of Nothing",
                               "authors": [{"name": "Ann Nobody"}], "yearPublished": 2020})
        self.assertEqual((result["source_tier"], result["metadata"]["authors"]),
                         ("core", ["Ann Nobody"]))


class AuthorMatchTests(unittest.TestCase):
    def matches(self, cited, **author):
        return best_match("A title", cited, "2020",
                          [{"title": ["A title"], "author": [author]}]) is not None

    def test_the_same_author_in_provider_spelling(self):
        self.assertTrue(self.matches("van der Berg", family="van der Berg", given="Jan"))
        self.assertTrue(self.matches("van der Berg", family="Berg", given="Jan"))
        self.assertTrue(self.matches("Garcia Marquez", family="Garc\u00eda M\u00e1rquez", given="G."))
        self.assertTrue(self.matches("O\u2019Neil", family="O'Neil", given="C."))
        self.assertTrue(self.matches("World Health Organization", name="World Health Organization"))
        self.assertTrue(self.matches("U.S. Department of Health & Human Services",
                                     name="United States Department of Health and Human Services"))
        self.assertTrue(self.matches("Organisation for Economic Co-operation and Development",
                                     name="Organization for Economic Cooperation and Development"))
        self.assertTrue(self.matches("World Health Organization",
                                     name="World Health Organization (WHO)"))
        for surname in ("Service", "Bank", "Bureau", "Nations"):  # also words in organizations
            with self.subTest(surname=surname):
                self.assertTrue(self.matches(surname, name=f"Elman R. {surname}"))

    def test_a_different_author_still_fails(self):
        self.assertFalse(self.matches("Smith", family="Jones", given="A."))
        self.assertFalse(self.matches("van der Berg", family="Bergman", given="A."))
        for cited, found in (("World Health Organization", "International Labour Organization"),
                             ("American Psychological Association", "American Medical Association"),
                             ("Department of Education", "Ministry of Education"),
                             ("York University", "New York University"),
                             ("University of California (Berkeley)", "University of California (Davis)"),
                             ("University of California (Berkeley)", "University of California"),
                             ("Federal Reserve Bank", "European Central Bank")):
            with self.subTest(cited=cited):
                self.assertFalse(self.matches(cited, name=found))


if __name__ == "__main__":
    unittest.main()
