"""
Stage 2 tests: the two endpoints, with a small in-memory dataset (no database, fast).
Run from the project root:  python -m unittest discover -s tests -v
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from fastapi import FastAPI  # noqa: E402
from app import simulation as sim  # noqa: E402
from app.routers import simulate as api  # noqa: E402
from asgi_helper import SyncClient  # noqa: E402
from test_simulation import CREW, make_data, member  # noqa: E402

DATA = make_data()
APP = FastAPI()
APP.include_router(api.router)

RESULT_KEYS = {"final_score", "label", "base_score", "chemistry_bonus", "coverage", "mean",
               "p10", "p50", "p90", "prob_7", "histogram", "people_details",
               "pair_details", "factors", "film_genres"}


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self._original = api.get_data
        api.get_data = lambda: DATA          # no database in tests
        self.client = SyncClient(APP)

    def tearDown(self):
        api.get_data = self._original

    def simulate(self, crew, film_id=1):
        return self.client.post("/api/simulate", json={"film_id": film_id, "crew": crew})


class TestSearch(ApiTestCase):
    def test_case_insensitive_and_prefix(self):
        r = self.client.get("/api/people/search", params={"q": "PeRsOn 30", "role": "Actor"})
        self.assertEqual(r.status_code, 200)
        people = r.json()["people"]
        self.assertEqual([p["person_id"] for p in people], [300, 301])
        for key in ("person_id", "name", "photo", "n_films", "reliability"):
            self.assertIn(key, people[0])

    def test_people_who_worked_in_the_role_come_first(self):
        people = self.client.get("/api/people/search",
                                 params={"q": "person", "role": "Actor"}).json()["people"]
        self.assertEqual([p["person_id"] for p in people[:2]], [300, 301])
        self.assertEqual([p["n_films"] for p in people[:2]], [4, 3])
        self.assertTrue(all(p["n_films"] == 0 for p in people[2:]))
        self.assertEqual(people[0]["reliability"], "Enough films")
        self.assertEqual(people[-1]["reliability"], "Few films")

    def test_empty_search_and_no_result(self):
        for q in ("", "   ", "zzzz-nobody"):
            r = self.client.get("/api/people/search", params={"q": q, "role": "Actor"})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json(), {"people": []})

    def test_unknown_role_is_rejected(self):
        r = self.client.get("/api/people/search", params={"q": "person", "role": "Dancer"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("error", r.json())

    def test_at_most_10_results(self):
        rows = [{"tmdb_id": 1, "title": "Big cast", "release_year": 2000, "vote_average": 7.0,
                 "genres": [], "director": None, "director_tmdb_id": None, "crew_key": [],
                 "cast_top15": [{"name": f"Star {i}", "tmdb_person_id": 5000 + i} for i in range(15)]}]
        big = sim.build_dataset(rows)
        api.get_data = lambda: big
        people = self.client.get("/api/people/search",
                                 params={"q": "star", "role": "Actor"}).json()["people"]
        self.assertEqual(len(people), 10)


class TestSimulate(ApiTestCase):
    def test_valid_crew_returns_the_full_result(self):
        crew = [dict(c) for c in CREW]
        crew[2]["character"] = "Hulk"                      # person 300, an Actor
        r = self.simulate(crew)
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertTrue(RESULT_KEYS <= set(d), RESULT_KEYS - set(d))
        self.assertTrue(0 <= d["final_score"] <= 100)
        self.assertEqual(d["film_genres"], ["Crime", "Drama"])
        self.assertEqual(d["film"], {"film_id": 1, "title": "Film 1"})
        by_id = {p["person_id"]: p for p in d["people_details"]}
        self.assertEqual(by_id[300]["character"], "Hulk")
        self.assertIsNone(by_id[301]["character"])
        for key in ("role", "n_films", "genre_films", "avg_rating", "adjusted",
                    "individual_score", "reliability"):
            self.assertIn(key, by_id[100])
        for key in ("shared_films", "pair_avg", "expected", "lift"):
            self.assertIn(key, d["pair_details"][0])

    def test_rejects_duplicates(self):
        r = self.simulate([member(100, "Director"), member(100, "Actor")])
        self.assertEqual(r.status_code, 400)
        self.assertIn("twice", r.json()["error"])

    def test_rejects_fewer_than_two_people(self):
        for crew in ([], [member(100, "Director")]):
            r = self.simulate(crew)
            self.assertEqual(r.status_code, 400)
            self.assertIn("at least 2", r.json()["error"])

    def test_big_crews_allowed_but_not_over_100(self):
        r = self.simulate([member(i, "Actor") for i in range(101)])
        self.assertEqual(r.status_code, 400)
        self.assertIn("at most 100", r.json()["error"])

    def test_rejects_unknown_person_role_film_and_bad_input(self):
        r = self.simulate([member(100, "Director"), member(999999, "Actor")])
        self.assertIn("Unknown person", r.json()["error"])
        r = self.simulate([member(100, "Director"), member(200, "Dancer")])
        self.assertIn("Unknown role", r.json()["error"])
        r = self.simulate(CREW, film_id=12345)
        self.assertEqual((r.status_code, r.json()["error"]), (400, "Unknown film."))
        r = self.simulate("not a list")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/simulate", content="not json",
                             headers={"content-type": "application/json"})
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/simulate", json=[1, 2])
        self.assertEqual(r.status_code, 400)

    def test_character_longer_than_40_is_rejected(self):
        crew = [dict(c) for c in CREW]
        crew[2]["character"] = "x" * 41
        r = self.simulate(crew)
        self.assertEqual(r.status_code, 400)
        self.assertIn("40", r.json()["error"])

    def test_character_never_changes_a_score(self):
        def scores(character):
            crew = [dict(c) for c in CREW]
            if character is not None:
                crew[2]["character"] = character
            d = self.simulate(crew).json()
            for p in d["people_details"]:
                p.pop("character")
            return d
        base = scores(None)
        self.assertEqual(scores("Hulk"), base)
        self.assertEqual(scores("<script>alert(1)</script>"), base)

    def test_no_film_id_skips_the_genre_fit(self):
        r = self.client.post("/api/simulate", json={"crew": CREW})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["film_genres"], [])
        self.assertIsNone(r.json()["film"])


class TestSuggest(ApiTestCase):
    def suggest(self, body):
        return self.client.post("/api/suggest-crew", json=body)

    def test_fills_only_the_empty_slots(self):
        slots = [{"role": "Director", "person_id": 100}, {"role": "Composer", "person_id": None},
                 {"role": "Actor", "person_id": None}]
        r = self.suggest({"film_id": 3, "slots": slots})   # film 3: composer 200 is not in it
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual([c["person_id"] for c in d["crew"]][:2], [100, 200])
        self.assertTrue(d["crew"][0]["locked"])
        self.assertIn(d["crew"][2]["person_id"], (300, 301))
        for key in ("name", "photo", "n_films", "reliability", "role"):
            self.assertIn(key, d["crew"][1])
        self.assertGreaterEqual(d["final_score"], d["start_score"])

    def test_bad_requests_are_rejected(self):
        ok = [{"role": "Director", "person_id": None}]
        self.assertEqual(self.suggest({"slots": ok}).status_code, 400)                 # no film_id
        self.assertEqual(self.suggest({"film_id": 12345, "slots": ok}).status_code, 400)
        full = [{"role": "Director", "person_id": 100}]
        self.assertIn("No empty slot", self.suggest({"film_id": 1, "slots": full}).json()["error"])
        dup = [{"role": "Actor", "person_id": 300}, {"role": "Director", "person_id": 300}]
        self.assertIn("twice", self.suggest({"film_id": 1, "slots": dup}).json()["error"])
        r = self.client.post("/api/suggest-crew", content="nope",
                             headers={"content-type": "application/json"})
        self.assertEqual(r.status_code, 400)


class TestExampleCrewsFile(unittest.TestCase):
    def test_file_has_5_valid_crews(self):
        path = os.path.join(os.path.dirname(__file__), "..", "app", "data", "example_crews.json")
        self.assertTrue(os.path.exists(path), "run scripts/find_example_crews.py first")
        with open(path, encoding="utf-8") as f:
            crews = json.load(f)
        self.assertEqual(len(crews), 5)
        for ex in crews:
            self.assertIn(len(ex["crew"]), (4, 5))
            ids = [p["person_id"] for p in ex["crew"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(all(p["role"] in sim.ROLES for p in ex["crew"]))
            self.assertGreaterEqual(len({p["role"] for p in ex["crew"]}), 4 if len(ids) == 5 else 3)
            self.assertTrue(ex["film_title"] and ex["film_id"])


if __name__ == "__main__":
    unittest.main()
