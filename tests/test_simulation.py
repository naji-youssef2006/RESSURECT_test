"""
Tests for app/simulation.py. Run from the project root:
    python -m unittest discover -s tests -v
The film rows below are a tiny TEST FIXTURE (not app data) so the maths is checkable by hand.
"""
import os
import random
import statistics
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import simulation as sim  # noqa: E402

RATINGS = {1: 8.0, 2: 7.5, 3: 6.0, 4: 9.0, 5: 5.0, 6: 7.0, 7: 6.5, 8: 8.5, 9: 4.0, 10: 7.2}
GENRES = {1: ["Drama", "Crime"], 2: ["Drama"], 3: ["Comedy"], 4: ["Drama", "Thriller"],
          5: ["Comedy"], 6: ["Action"], 7: ["Action", "Comedy"], 8: ["Thriller"],
          9: ["Comedy"], 10: ["Drama"]}
G = sum(RATINGS.values()) / len(RATINGS)                 # global average = 6.87
STD = statistics.pstdev(RATINGS.values())                # global standard deviation
DIRECTOR = {100: [1, 2, 3, 4]}
COMPOSER = {200: [1, 2, 5]}
ACTORS = {300: [1, 3, 6, 7], 301: [2, 4, 8]}
WRITER = {400: [5, 9]}
PRODUCER = {600: [10]}        # person 600 has NO acting film
DRAMA = {"Drama"}             # genres of the film being remade


def make_data():
    rows = []
    for fid, rating in RATINGS.items():
        row = {"tmdb_id": fid, "title": f"Film {fid}", "release_year": 1980 + fid,
               "vote_average": rating, "director": None, "director_tmdb_id": None,
               "genres": [{"id": i, "name": n} for i, n in enumerate(GENRES[fid])],
               "cast_top15": [], "crew_key": []}
        for pid, films in DIRECTOR.items():
            if fid in films:
                row["director"], row["director_tmdb_id"] = f"Person {pid}", pid
        for pid, films in ACTORS.items():
            if fid in films:
                row["cast_top15"].append({"name": f"Person {pid}", "tmdb_person_id": pid})
        for table, job in ((COMPOSER, "Original Music Composer"),
                           (WRITER, "Screenplay"), (PRODUCER, "Producer")):
            for pid, films in table.items():
                if fid in films:
                    row["crew_key"].append(
                        {"name": f"Person {pid}", "tmdb_person_id": pid, "job": job})
        rows.append(row)
    return sim.build_dataset(rows)


def member(pid, role):
    return {"person_id": pid, "role": role}


CREW = [member(100, "Director"), member(200, "Composer"),
        member(300, "Actor"), member(301, "Actor")]


def ind(genre_adjusted):
    """Individual score written out by hand (formula a)."""
    return 50 + sim.SCORE_SCALE * (genre_adjusted - G) / STD


class TestIndividualScore(unittest.TestCase):
    def setUp(self):
        self.data = make_data()

    def test_global_average(self):
        self.assertAlmostEqual(self.data["global_avg"], G)

    def test_adjusted_average_formula(self):
        # n=5, avg 8, global 6 -> (5*8 + 5*6) / 10 = 7.0
        self.assertAlmostEqual(sim.adjusted_average(5, 8.0, 6.0), 7.0)

    def test_person_with_zero_films_gets_50(self):
        s = sim.person_stats(self.data, 600, "Actor", DRAMA)   # producer only, never an actor
        self.assertEqual(s["n"], 0)
        self.assertAlmostEqual(s["adjusted"], G)
        self.assertEqual(s["individual"], 50)

    def test_genre_fit_by_hand(self):
        # Director 100: films 1,2,3,4. Drama films: 1, 2, 4 -> g = 3
        s = sim.person_stats(self.data, 100, "Director", DRAMA)
        adjusted = (4 * (8.0 + 7.5 + 6.0 + 9.0) / 4 + 5 * G) / (4 + 5)
        genre_avg = (8.0 + 7.5 + 9.0) / 3
        genre_adjusted = (3 * genre_avg + 3 * adjusted) / (3 + 3)
        self.assertEqual(s["n"], 4)
        self.assertEqual(s["genre_films"], 3)
        self.assertAlmostEqual(s["adjusted"], adjusted)
        self.assertAlmostEqual(s["genre_adjusted"], genre_adjusted)
        self.assertAlmostEqual(s["individual"], ind(genre_adjusted))
        self.assertGreater(s["individual"], 50)       # experienced + right genre

    def test_no_genre_match_falls_back_to_adjusted(self):
        s = sim.person_stats(self.data, 400, "Writer", DRAMA)  # only Comedy films
        self.assertEqual(s["genre_films"], 0)
        self.assertAlmostEqual(s["genre_adjusted"], s["adjusted"])
        s2 = sim.person_stats(self.data, 100, "Director")      # no genre given at all
        self.assertEqual(s2["genre_films"], 0)
        self.assertAlmostEqual(s2["genre_adjusted"], s2["adjusted"])

    def test_individual_score_is_clamped(self):
        self.assertEqual(sim.individual_score(100, G, STD), 100)
        self.assertEqual(sim.individual_score(-100, G, STD), 0)
        self.assertEqual(sim.individual_score(G, G, 0), 50)    # no spread -> neutral

    def test_genres_of(self):
        self.assertEqual(sim.genres_of(self.data, 1), {"Drama", "Crime"})
        self.assertEqual(sim.genres_of(self.data, 99999), set())


class TestChemistryBonus(unittest.TestCase):
    def setUp(self):
        self.data = make_data()

    def test_pair_with_no_shared_films_has_zero_lift(self):
        a = sim.person_stats(self.data, 100, "Director")       # films 1-4
        b = sim.person_stats(self.data, 400, "Writer")         # films 5, 9
        pair = sim.pair_stats(self.data, a, b)
        self.assertEqual(pair["m"], 0)
        self.assertEqual(pair["lift"], 0.0)
        self.assertEqual(pair["shared_titles"], [])

    def test_pair_lift_formula(self):
        a = sim.person_stats(self.data, 100, "Director")       # shares films 1 and 2 with 200
        b = sim.person_stats(self.data, 200, "Composer")
        pair = sim.pair_stats(self.data, a, b)
        adj_a = (4 * (8.0 + 7.5 + 6.0 + 9.0) / 4 + 5 * G) / 9
        adj_b = (3 * (8.0 + 7.5 + 5.0) / 3 + 5 * G) / 8
        lift = ((8.0 + 7.5) / 2 - (adj_a + adj_b) / 2) * 2 / (2 + 3)
        self.assertEqual(pair["m"], 2)
        self.assertAlmostEqual(pair["lift"], lift)
        self.assertEqual(pair["shared_titles"], ["Film 1 (1981)", "Film 2 (1982)"])

    def test_bonus_is_capped_and_neutral(self):
        self.assertEqual(sim.chemistry_bonus([100]), 10)
        self.assertEqual(sim.chemistry_bonus([-100]), -10)
        self.assertEqual(sim.chemistry_bonus([]), 0)
        self.assertAlmostEqual(sim.chemistry_bonus([0.5, 0.25]), 2.25)   # 3 x 0.75

    def test_no_shared_films_means_bonus_zero(self):
        r = sim.simulate([member(100, "Director"), member(400, "Writer")], self.data, DRAMA)
        self.assertEqual(r["chemistry_bonus"], 0)
        self.assertEqual(r["coverage"]["pairs_with_history"], 0)
        self.assertEqual(r["final_score"], round(r["base_score"], 1))

    def test_bonus_for_two_people_with_shared_films(self):
        r = sim.simulate([member(100, "Director"), member(200, "Composer")], self.data, DRAMA)
        adj_a = (4 * (8.0 + 7.5 + 6.0 + 9.0) / 4 + 5 * G) / 9
        adj_b = (3 * (8.0 + 7.5 + 5.0) / 3 + 5 * G) / 8
        lift = ((8.0 + 7.5) / 2 - (adj_a + adj_b) / 2) * 2 / 5
        self.assertAlmostEqual(r["chemistry_bonus"], 3 * lift, delta=0.01)
        self.assertEqual(r["coverage"]["pairs_with_history"], 1)


class TestFinalScore(unittest.TestCase):
    def setUp(self):
        self.data = make_data()

    def test_labels(self):
        self.assertEqual(sim.label_for(39.9), "Low")
        self.assertEqual(sim.label_for(40), "Medium")
        self.assertEqual(sim.label_for(65), "Medium")
        self.assertEqual(sim.label_for(65.1), "High")

    def test_final_score_by_hand(self):
        # no shared films -> final = base = average of the two individual scores
        r = sim.simulate([member(100, "Director"), member(400, "Writer")], self.data, DRAMA)
        adj_100 = (4 * (8.0 + 7.5 + 6.0 + 9.0) / 4 + 5 * G) / 9
        gadj_100 = (3 * ((8.0 + 7.5 + 9.0) / 3) + 3 * adj_100) / 6
        adj_400 = (2 * (5.0 + 4.0) / 2 + 5 * G) / 7        # no Drama film -> genre_adj = adj
        expected = (ind(gadj_100) + ind(adj_400)) / 2
        self.assertAlmostEqual(r["final_score"], expected, delta=0.05)

    def test_final_score_always_between_0_and_100(self):
        crews = [
            CREW,
            [member(100, "Director"), member(400, "Writer")],
            [member(600, "Actor"), member(301, "Actor")],
            [member(200, "Composer"), member(300, "Actor"), member(400, "Writer")],
        ]
        for crew in crews:
            for genres in (DRAMA, {"Comedy"}, set()):
                score = sim.simulate(crew, self.data, genres)["final_score"]
                self.assertGreaterEqual(score, 0)
                self.assertLessEqual(score, 100)

    def test_different_crews_without_shared_films_get_different_scores(self):
        a = sim.simulate([member(100, "Director"), member(400, "Writer")], self.data, DRAMA)
        b = sim.simulate([member(300, "Actor"), member(400, "Writer")], self.data, DRAMA)
        self.assertEqual(a["chemistry_bonus"], 0)
        self.assertEqual(b["chemistry_bonus"], 0)
        self.assertNotEqual(a["final_score"], b["final_score"])

    def test_crew_order_does_not_change_result(self):
        base = sim.simulate(CREW, self.data, DRAMA)
        rng = random.Random(1)
        for _ in range(5):
            shuffled = CREW[:]
            rng.shuffle(shuffled)
            self.assertEqual(sim.simulate(shuffled, self.data, DRAMA), base)

    def test_same_input_same_monte_carlo_output(self):
        self.assertEqual(sim.simulate(CREW, self.data, DRAMA), sim.simulate(CREW, self.data, DRAMA))

    def test_percentiles_are_ordered(self):
        r = sim.simulate(CREW, self.data, DRAMA)
        self.assertLessEqual(r["p10"], r["p50"])
        self.assertLessEqual(r["p50"], r["p90"])

    def test_histogram_probability_coverage_and_factors(self):
        r = sim.simulate(CREW, self.data, DRAMA)
        self.assertEqual(len(r["histogram"]), 10)
        self.assertEqual(sum(b["count"] for b in r["histogram"]), 1000)
        self.assertTrue(0 <= r["prob_7"] <= 1)
        self.assertEqual(r["coverage"]["total_pairs"], 6)          # 4 people -> 6 pairs
        self.assertEqual(r["coverage"]["pairs_with_history"], 5)   # only 300 + 301 never met
        self.assertLessEqual(len(r["factors"]["positive"]), 3)
        self.assertLessEqual(len(r["factors"]["negative"]), 3)
        self.assertEqual(len(r["people_details"]), 4)
        self.assertEqual(len(r["pair_details"]), 6)

    def test_validation(self):
        ok = member(100, "Director")
        with self.assertRaisesRegex(ValueError, "at least 2"):
            sim.validate_crew([ok], self.data)
        with self.assertRaisesRegex(ValueError, "twice"):
            sim.validate_crew([ok, member(100, "Actor")], self.data)
        with self.assertRaisesRegex(ValueError, "Unknown role"):
            sim.validate_crew([ok, member(200, "Dancer")], self.data)
        with self.assertRaisesRegex(ValueError, "Unknown person"):
            sim.validate_crew([ok, member(999999, "Actor")], self.data)
        self.assertEqual(len(sim.validate_crew([member(i, "Actor") for i in range(1, 31)])), 30)  # big crews OK
        with self.assertRaisesRegex(ValueError, "at most 100"):
            sim.validate_crew([member(i, "Actor") for i in range(101)])


class TestExplanationAndModernFilms(unittest.TestCase):
    def test_explanation_has_4_lines_with_the_numbers(self):
        r = sim.simulate(CREW, make_data(), DRAMA)
        lines = r["explanation"]
        self.assertEqual(len(lines), 4)
        self.assertIn(f"{r['base_score']:.1f}", lines[0])
        self.assertIn("Chemistry", lines[2])
        self.assertIn(f"{r['p10']:.1f}", lines[3])

    def test_explanation_without_shared_films(self):
        r = sim.simulate([member(100, "Director"), member(400, "Writer")], make_data(), DRAMA)
        self.assertIn("nobody in this crew has worked together", r["explanation"][2])

    def test_modern_film_without_title_is_shown_as_a_modern_film(self):
        rows = [{"tmdb_id": 9001, "release_year": 2017, "vote_average": 7.4, "genres": [],
                 "director": "D", "director_tmdb_id": 1,
                 "cast_top15": [{"name": "Tom Holland", "tmdb_person_id": 2}], "crew_key": []}]
        data = sim.build_dataset(rows)                          # no "title" key at all
        r = sim.simulate([member(1, "Director"), member(2, "Actor")], data)
        self.assertEqual(r["pair_details"][0]["shared_films"], ["a modern film (2017)"])


class TestScoreScale(unittest.TestCase):
    def test_scale_is_40_and_used_by_the_individual_score(self):
        self.assertEqual(sim.SCORE_SCALE, 40)
        # one standard deviation above average = 50 + SCORE_SCALE
        self.assertAlmostEqual(sim.individual_score(G + STD, G, STD), 90)
        self.assertAlmostEqual(sim.individual_score(G - STD, G, STD), 10)


class TestSuggestCrew(unittest.TestCase):
    def setUp(self):
        self.data = make_data()

    @staticmethod
    def slots(*items):
        return [{"role": r, "person_id": p} for r, p in items]

    def test_pool_needs_3_films_in_the_role(self):
        self.assertEqual(sim.candidate_pool(self.data, "Writer", DRAMA), [])   # writer 400: 2 films
        ids = {s["person_id"] for s in sim.candidate_pool(self.data, "Actor", DRAMA)}
        self.assertEqual(ids, {300, 301})

    def test_locked_slots_never_change_and_no_duplicates(self):
        slots = self.slots(("Director", 100), ("Composer", None), ("Actor", None), ("Actor", None))
        out = sim.suggest_crew(self.data, slots, DRAMA)
        crew = out["crew"]
        ids = [c["person_id"] for c in crew]
        self.assertEqual(ids[0], 100)
        self.assertTrue(crew[0]["locked"])
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids[1], 200)
        self.assertEqual(set(ids[2:]), {300, 301})
        self.assertEqual([c["role"] for c in crew], [s["role"] for s in slots])
        self.assertGreaterEqual(out["final_score"], out["start_score"])

    def test_a_locked_person_is_never_suggested_again(self):
        out = sim.suggest_crew(self.data, self.slots(("Actor", 300), ("Actor", None)), DRAMA)
        self.assertEqual([c["person_id"] for c in out["crew"]], [300, 301])

    def test_slot_stays_empty_when_nobody_qualifies(self):
        out = sim.suggest_crew(self.data, self.slots(("Director", 100), ("Writer", None)), DRAMA)
        self.assertIsNone(out["crew"][1]["person_id"])
        self.assertEqual(out["unfilled"], [1])
        three = sim.suggest_crew(self.data, self.slots(("Actor", None), ("Actor", None), ("Actor", None)), DRAMA)
        ids = [c["person_id"] for c in three["crew"] if c["person_id"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(three["unfilled"], [2])

    def test_suggested_score_matches_the_simulation(self):
        out = sim.suggest_crew(self.data, self.slots(("Director", 100), ("Composer", None),
                                                     ("Actor", None)), DRAMA)
        crew = [{"person_id": c["person_id"], "role": c["role"]} for c in out["crew"]]
        self.assertAlmostEqual(sim.simulate(crew, self.data, DRAMA)["final_score"],
                               out["final_score"], delta=0.05)

    def test_bad_input_is_rejected(self):
        for slots, text in [
            (self.slots(("Actor", 300), ("Actor", 300)), "twice"),
            (self.slots(("Actor", 300), ("Director", 100)), "No empty slot"),
            (self.slots(("Actor", 999999), ("Director", None)), "Unknown person"),
            (self.slots(("Dancer", None)), "Unknown role"),
            ([], "1 to 100"),
            (self.slots(*[("Actor", None)] * 101), "1 to 100"),
        ]:
            with self.assertRaisesRegex(ValueError, text):
                sim.suggest_crew(self.data, slots, DRAMA)


if __name__ == "__main__":
    unittest.main()
