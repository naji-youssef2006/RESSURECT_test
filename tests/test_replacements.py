"""
Stage 2: /api/replacements now also returns person_id (nothing else changed).
Uses a tiny fake index, no database.
"""
import os
import sys
import unittest
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.routers import replacements as repl  # noqa: E402

DRAMA = frozenset({"Drama"})


def film(i, title, year):
    return {"id": i, "title": title, "year": year, "g": DRAMA}


OLD = ("actor", "", "Old Star")
NEW = ("actor", "", "New Star")
FAKE_INDEX = {
    "people": defaultdict(list, {
        OLD: [film(1, "A", 1970), film(2, "B", 1980)],
        NEW: [film(3, "C", 1996), film(4, "D", 1999)],
    }),
    "members": {1: {OLD}},
    "ids": {OLD: 111, NEW: 777},
}


class TestReplacementsPersonId(unittest.TestCase):
    def setUp(self):
        self._original = repl.get_index
        repl.get_index = lambda: FAKE_INDEX

    def tearDown(self):
        repl.get_index = self._original

    def test_each_replacement_has_person_id_and_the_old_fields(self):
        found = repl.find_replacements(1, "actor", "Old Star", "")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["name"], "New Star")
        self.assertEqual(found[0]["person_id"], 777)
        self.assertIn("why", found[0])
        self.assertIn("photo", found[0])
        self.assertEqual(found[0]["n_films"], 2)                 # New Star has 2 films
        self.assertEqual(found[0]["reliability"], "Few films")


if __name__ == "__main__":
    unittest.main()
