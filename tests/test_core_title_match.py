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

    def test_a_hit_by_another_author_or_from_another_year_does_not_resolve(self):
        title = "An Invented Study of Nothing"
        for author, year in (("Ann Other", 2020), ("Ann Nobody", 1999)):
            with self.subTest(author=author, year=year):
                result = self.resolve({"title": title, "authors": [{"name": author}], "yearPublished": year})
                self.assertEqual(result["resolution_status"], "not-found")

    def test_a_matching_hit_still_resolves(self):
        result = self.resolve({"title": "An Invented Study of Nothing",
                               "authors": [{"name": "Ann Nobody"}], "yearPublished": 2020})
        self.assertEqual((result["source_tier"], result["metadata"]["authors"]),
                         ("core", ["Ann Nobody"]))


if __name__ == "__main__":
    unittest.main()
