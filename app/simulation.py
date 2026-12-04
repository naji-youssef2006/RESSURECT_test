"""
Crew Simulation. Pure Python (math, random, statistics). No database access here.
The app loads film rows and passes them to build_dataset(); everything else is maths.
Formulas in plain English: .kiro/steering/scoring-method.md

Scoring in short:
  individual score (0-100, per person)  ->  base score = their average
  + a small chemistry bonus (-10..+10)  ->  final score
"""
import math
import random
import statistics
from itertools import combinations

SEED = 42          # fixed seed: the same crew always gives the same result
RUNS = 1000        # Monte Carlo runs
PRIOR_N = 5        # shrinkage: a person counts like 5 extra "average" films
GENRE_PRIOR = 3    # genre fit: the person's overall level counts like 3 extra films
PAIR_PRIOR = 3     # pair lift is shrunk by m / (m + 3)
CHEM_WEIGHT = 3    # chemistry bonus = 3 x (sum of pair lifts) ...
CHEM_CAP = 10      # ... limited to -10 .. +10 points
SCORE_SCALE = 40   # score points per standard deviation: 50 + SCORE_SCALE x (distance from average)
NOISE_STD = 0.5    # film-to-film randomness, in rating points
GOOD_RATING = 7.0  # the "reaches 7.0 or more" threshold
MIN_SLOTS, MAX_SLOTS = 2, 100   # no real crew limit; 100 only protects the server
BINS = 10          # histogram bins

# Simulator roles. Where each one lives in the films table:
#   Actor -> cast_top15, Director -> director, the others -> crew_key "job".
ROLES = ["Actor", "Director", "Cinematographer", "Composer", "Writer", "Editor", "Producer"]
JOB_TO_ROLE = {
    "Director of Photography": "Cinematographer",
    "Original Music Composer": "Composer",
    "Screenplay": "Writer",
    "Editor": "Editor",
    "Producer": "Producer",
}


# ---------------------------------------------------------------- data ----
def build_dataset(film_rows, languages=None):
    """Turn film rows (as stored in the films table) into the lookups we need.
    A person's films are counted PER ROLE (a director's directing record, etc.)."""
    ratings, titles, years, genres, people = {}, {}, {}, {}, {}

    def add(pid, name, role, film_id):
        if not pid or not name:
            return
        p = people.setdefault(int(pid), {"name": name, "roles": {}})
        p["roles"].setdefault(role, set()).add(film_id)

    for f in film_rows:
        if f.get("vote_average") is None:
            continue
        fid = f["tmdb_id"]
        ratings[fid] = float(f["vote_average"])
        titles[fid] = f.get("title") or ""
        years[fid] = f.get("release_year")
        genres[fid] = frozenset(g["name"] for g in (f.get("genres") or []) if g.get("name"))
        for a in f.get("cast_top15") or []:
            add(a.get("tmdb_person_id"), a.get("name"), "Actor", fid)
        add(f.get("director_tmdb_id"), f.get("director"), "Director", fid)
        for c in f.get("crew_key") or []:
            role = JOB_TO_ROLE.get(c.get("job"))
            if role:
                add(c.get("tmdb_person_id"), c.get("name"), role, fid)

    values = list(ratings.values())
    return {
        "ratings": ratings, "titles": titles, "years": years, "genres": genres,
        "people": people, "langs": dict(languages or {}),   # film id -> original language
        "global_avg": statistics.fmean(values) if values else 0.0,
        "global_std": statistics.pstdev(values) if len(values) > 1 else 0.0,
    }


def genres_of(data, film_id):
    """Genre names of one film (the film being remade)."""
    return set(data["genres"].get(film_id, ()))


# ---------------------------------------------------------- validation ----
def validate_crew(crew, data=None):
    """Check the crew and return a clean list of (person_id, role). Raises ValueError.
    Extra keys (like an optional "character") are ignored here: they never affect scores."""
    if not isinstance(crew, list):
        raise ValueError("The crew must be a list.")
    if len(crew) < MIN_SLOTS:
        raise ValueError(f"Pick at least {MIN_SLOTS} people.")
    if len(crew) > MAX_SLOTS:
        raise ValueError(f"A crew has at most {MAX_SLOTS} people.")
    members, seen = [], set()
    for item in crew:
        try:
            pid, role = int(item["person_id"]), item["role"]
        except (KeyError, TypeError, ValueError):
            raise ValueError("Each crew member needs a person_id and a role.")
        if role not in ROLES:
            raise ValueError(f"Unknown role: {role}")
        if pid in seen:
            raise ValueError("The same person cannot be used twice.")
        if data is not None and pid not in data["people"]:
            raise ValueError(f"Unknown person id: {pid}")
        seen.add(pid)
        members.append((pid, role))
    return members


# ------------------------------------------------------------ formulas ----
def clamp(x, low, high):
    return max(low, min(high, x))


def adjusted_average(n, person_avg, global_avg, prior=PRIOR_N):
    """(a) Shrinkage: few films -> pulled toward the global average."""
    if n == 0 or person_avg is None:
        return global_avg
    return (n * person_avg + prior * global_avg) / (n + prior)


def genre_adjusted_average(g, genre_avg, adjusted, prior=GENRE_PRIOR):
    """(a) Genre fit: blend the genre-matching films with the overall adjusted level."""
    if g == 0 or genre_avg is None:
        return adjusted
    return (g * genre_avg + prior * adjusted) / (g + prior)


def individual_score(genre_adjusted, global_avg, global_std):
    """(a) 0-100 score of one person. No history -> exactly 50."""
    if global_std <= 0:
        return 50.0
    return clamp(50 + SCORE_SCALE * (genre_adjusted - global_avg) / global_std, 0, 100)


def reliability_label(n):
    if n < 3:
        return "Few films"
    if n < 8:
        return "Enough films"
    return "Many films"


def person_stats(data, person_id, role, film_genres=()):
    """Everything we know about one person in one role, for the film being remade."""
    film_genres = set(film_genres)
    person = data["people"].get(person_id)
    film_ids = frozenset(person["roles"].get(role, ())) if person else frozenset()
    ratings = data["ratings"]
    n = len(film_ids)
    avg = statistics.fmean(ratings[f] for f in film_ids) if n else None
    adjusted = adjusted_average(n, avg, data["global_avg"])

    # films of this person (in this role) that share at least one genre with the remade film
    genre_ids = [f for f in film_ids if data["genres"].get(f, frozenset()) & film_genres]
    g = len(genre_ids)
    genre_avg = statistics.fmean(ratings[f] for f in genre_ids) if g else None
    genre_adjusted = genre_adjusted_average(g, genre_avg, adjusted)

    return {
        "person_id": person_id, "name": person["name"] if person else "", "role": role,
        "n": n, "avg": avg, "adjusted": adjusted,
        "genre_films": g, "genre_avg": genre_avg, "genre_adjusted": genre_adjusted,
        "individual": individual_score(genre_adjusted, data["global_avg"], data["global_std"]),
        "reliability": reliability_label(n), "film_ids": film_ids,
    }


def _lift(data, a, b, shared):
    """(c) lift = (pair_avg - expected) x m / (m + 3). Returns (pair_avg, lift)."""
    m = len(shared)
    if m == 0:
        return None, 0.0
    pair_avg = statistics.fmean(data["ratings"][f] for f in shared)
    expected = (a["adjusted"] + b["adjusted"]) / 2
    return pair_avg, (pair_avg - expected) * m / (m + PAIR_PRIOR)


def pair_stats(data, a, b):
    """(c) Synergy lift for one pair of person_stats(). Uses the ADJUSTED averages."""
    shared = a["film_ids"] & b["film_ids"]
    m = len(shared)
    expected = (a["adjusted"] + b["adjusted"]) / 2
    pair_avg, lift = _lift(data, a, b, shared)
    titles = []
    for f in sorted(shared, key=lambda f: (data["years"].get(f) or 0, data["titles"][f])):
        year = data["years"].get(f)
        name = data["titles"][f] or "a modern film"     # modern films have no stored title
        titles.append(f"{name} ({year})" if year else name)
    return {"a": a, "b": b, "m": m, "pair_avg": pair_avg,
            "expected": expected, "lift": lift, "shared_titles": titles}


def chemistry_bonus(lifts):
    """(c) Small bonus in score points: 3 x (sum of lifts), limited to -10..+10.
    Pairs with no shared film have lift 0, so they add nothing and cost nothing."""
    return clamp(CHEM_WEIGHT * sum(lifts), -CHEM_CAP, CHEM_CAP)


def label_for(score):
    """(d) below 40 Low, 40 to 65 Medium, above 65 High."""
    if score < 40:
        return "Low"
    if score <= 65:
        return "Medium"
    return "High"


def percentile(sorted_values, q):
    """q between 0 and 1, linear interpolation on an already sorted list."""
    pos = (len(sorted_values) - 1) * q
    low, high = math.floor(pos), math.ceil(pos)
    if low == high:
        return sorted_values[int(pos)]
    return sorted_values[low] * (high - pos) + sorted_values[high] * (pos - low)


def histogram(sorted_values, bins=BINS):
    """Equal-width bins between the smallest and the largest simulated rating."""
    low, high = sorted_values[0], sorted_values[-1]
    width = (high - low) / bins or 1.0 / bins
    counts = [0] * bins
    for v in sorted_values:
        counts[min(int((v - low) / width), bins - 1)] += 1
    return [{"from": round(low + i * width, 2), "to": round(low + (i + 1) * width, 2),
             "count": c} for i, c in enumerate(counts)]


def monte_carlo(stats, bonus, global_std, runs=RUNS, seed=SEED):
    """(e) Simulate `runs` films with this crew. Returns the sorted ratings."""
    rng = random.Random(seed)  # local generator: no global state, always repeatable
    spreads = [global_std / math.sqrt(s["n"] + PRIOR_N) for s in stats]
    chemistry_rating = bonus * global_std / SCORE_SCALE   # score points -> rating points
    ratings = []
    for _ in range(runs):
        skills = [rng.gauss(s["genre_adjusted"], sd) for s, sd in zip(stats, spreads)]
        noise = rng.gauss(0, NOISE_STD)
        ratings.append(clamp(statistics.fmean(skills) + chemistry_rating + noise, 1, 10))
    ratings.sort()
    return ratings


def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def build_factors(stats, pairs):
    """Top 3 positive and top 3 negative factors, all in points of the final score.
    A person's share = (individual score - 50) / crew size. A pair's share = 3 x its lift."""
    items = []
    for s in stats:
        v = (s["individual"] - 50) / len(stats)
        items.append((v, f"{s['role']} {s['name']}: {v:+.1f} points "
                         f"({_plural(s['n'], 'film')} in this role)"))
    for p in pairs:
        if p["m"] > 0:
            a, b = p["a"], p["b"]
            v = CHEM_WEIGHT * p["lift"]
            items.append((v, f"{a['role']} {a['name']} + {b['role']} {b['name']}: "
                             f"{v:+.1f} points ({_plural(p['m'], 'shared film')})"))
    positive = sorted((i for i in items if round(i[0], 1) > 0), key=lambda i: -i[0])[:3]
    negative = sorted((i for i in items if round(i[0], 1) < 0), key=lambda i: i[0])[:3]
    return {"positive": [{"value": round(v, 1), "text": t} for v, t in positive],
            "negative": [{"value": round(v, 1), "text": t} for v, t in negative]}


def explain(stats, pairs, base, bonus, p10, p90, prob_7, has_genres):
    """About 4 plain-English lines: why this score and how it was computed."""
    best = max(stats, key=lambda s: (s["individual"], -s["person_id"]))
    worst = min(stats, key=lambda s: (s["individual"], s["person_id"]))
    where = "in this film's genres" if has_genres else "in this role"
    lines = [
        f"Base score {base:.1f}: the average of the {len(stats)} individual scores "
        f"(50 = an average film, above 50 = better past films).",
        f"Strongest: {best['role']} {best['name']} ({best['individual']:.0f}), "
        f"{_plural(best['n'], 'film')} in this role, {best['genre_films']} {where}. "
        f"Weakest: {worst['role']} {worst['name']} ({worst['individual']:.0f}), "
        f"{_plural(worst['n'], 'film')} in this role.",
    ]
    met = [p for p in pairs if p["m"] > 0]
    if met:
        top = max(met, key=lambda p: (abs(p["lift"]), p["m"]))
        lines.append(
            f"Chemistry {bonus:+.1f}: {len(met)} of {len(pairs)} pairs worked together before. "
            f"Biggest effect: {top['a']['name']} + {top['b']['name']}, "
            f"{_plural(top['m'], 'shared film')} rated {top['pair_avg']:.1f} "
            f"vs {top['expected']:.1f} expected.")
    else:
        lines.append("Chemistry +0.0: nobody in this crew has worked together before, "
                     "so there is no bonus and no penalty.")
    few = sum(1 for s in stats if s["n"] < 3)
    why_range = (f"wide, because {few} {'person has' if few == 1 else 'people have'} few films"
                 if few else "fairly narrow, because everyone has a track record")
    lines.append(f"In {RUNS} simulated films, 80% land between {p10:.1f} and {p90:.1f} and "
                 f"{prob_7:.0%} reach 7.0 or more. The range is {why_range}.")
    return lines


# ------------------------------------------------------------ main call ----
def simulate(crew, data, film_genres=(), runs=RUNS, seed=SEED):
    """crew = [{"person_id": int, "role": str}, ...]  ->  result dict (JSON-ready).
    film_genres = genre names of the film being remade (used for the genre fit)."""
    members = validate_crew(crew, data)
    if not data["ratings"]:
        raise ValueError("No film data available.")
    # Canonical order: the result never depends on the order the user picked people in.
    members.sort(key=lambda m: (ROLES.index(m[1]), m[0]))
    stats = [person_stats(data, pid, role, film_genres) for pid, role in members]
    pairs = [pair_stats(data, a, b) for a, b in combinations(stats, 2)]

    base = statistics.fmean(s["individual"] for s in stats)         # (b)
    bonus = chemistry_bonus(p["lift"] for p in pairs)               # (c)
    final = clamp(base + bonus, 0, 100)                             # (d)
    with_history = sum(1 for p in pairs if p["m"] > 0)

    sims = monte_carlo(stats, bonus, data["global_std"], runs, seed)
    p10, p90 = percentile(sims, 0.10), percentile(sims, 0.90)
    prob_7 = sum(1 for r in sims if r >= GOOD_RATING) / len(sims)
    who = lambda s: {"person_id": s["person_id"], "name": s["name"], "role": s["role"]}
    return {
        "explanation": explain(stats, pairs, base, bonus, p10, p90, prob_7, bool(film_genres)),
        "final_score": round(final, 1),
        "label": label_for(final),
        "base_score": round(base, 1),
        "chemistry_bonus": round(bonus, 2),
        "coverage": {"pairs_with_history": with_history, "total_pairs": len(pairs),
                     "ratio": round(with_history / len(pairs), 3)},
        "mean": round(statistics.fmean(sims), 2),
        "p10": round(percentile(sims, 0.10), 2),
        "p50": round(percentile(sims, 0.50), 2),
        "p90": round(percentile(sims, 0.90), 2),
        "prob_7": round(sum(1 for r in sims if r >= GOOD_RATING) / len(sims), 3),
        "histogram": histogram(sims),
        "people_details": [{
            **who(s), "n_films": s["n"], "genre_films": s["genre_films"],
            "avg_rating": None if s["avg"] is None else round(s["avg"], 2),
            "adjusted": round(s["adjusted"], 2),
            "genre_adjusted": round(s["genre_adjusted"], 2),
            "individual_score": round(s["individual"], 1),
            "reliability": s["reliability"],
        } for s in stats],
        "pair_details": [{
            "a": who(p["a"]), "b": who(p["b"]), "m": p["m"],
            "shared_films": p["shared_titles"],
            "pair_avg": None if p["pair_avg"] is None else round(p["pair_avg"], 2),
            "expected": round(p["expected"], 2), "lift": round(p["lift"], 3),
        } for p in pairs],
        "factors": build_factors(stats, pairs),
        "global_avg": round(data["global_avg"], 2),
        "global_std": round(data["global_std"], 2),
        "runs": runs,
    }


# ------------------------------------------------------ suggest a crew ----
MIN_POOL_FILMS = 3   # a candidate needs 3+ films in the role ...
ACTIVE_YEARS = 15    # ... and a film in the last 15 years OF THE DATA (see candidate_pool)
POOL_SIZE = 30       # best candidates kept per role
MAX_ROUNDS = 5       # local-improvement rounds


def quick_score(data, stats):
    """Final score (b + c + d) without Monte Carlo or text: fast enough for a search."""
    base = statistics.fmean(s["individual"] for s in stats)
    lifts = (_lift(data, a, b, a["film_ids"] & b["film_ids"])[1] for a, b in combinations(stats, 2))
    return clamp(base + chemistry_bonus(lifts), 0, 100)


def film_people(data, film_id):
    """Person ids who worked on one film (any role)."""
    idx = data.get("_film_people")
    if idx is None:
        idx = {}
        for pid, p in data["people"].items():
            for films in p["roles"].values():
                for f in films:
                    idx.setdefault(f, set()).add(pid)
        data["_film_people"] = idx
    return idx.get(film_id, set())


def network_films(data, film_id):
    """Every film made by the people of the original film (their whole careers).
    Someone who worked on these films is "close" to the original team: same industry,
    same country, same language (an Indian film gets Indian people, etc.)."""
    cache = data.setdefault("_net", {})
    if film_id not in cache:
        net = set()
        for pid in film_people(data, film_id):
            for films in data["people"][pid]["roles"].values():
                net |= films
        cache[film_id] = frozenset(net)
    return cache[film_id]


def person_language(data, pid):
    """Most common original language of a person's films (None if unknown)."""
    cache = data.setdefault("_plang", {})
    if pid not in cache:
        count = {}
        for films in data["people"][pid]["roles"].values():
            for f in films:
                lang = data["langs"].get(f)
                if lang:
                    count[lang] = count.get(lang, 0) + 1
        cache[pid] = max(count, key=lambda k: (count[k], k)) if count else None
    return cache[pid]


def candidate_pool(data, role, film_genres=(), size=POOL_SIZE, film_id=None):
    """The `size` best people for a role, for ONE film.
    Order: closest to the original team first (links = films shared with its network),
    then people who worked in the film's genres, then the best genre_adjusted.
    Needs 3+ films in the role and one film in the last 15 years of the data.
    The original team itself is excluded (a remake gets new people)."""
    key = (role, frozenset(film_genres), film_id)
    cache = data.setdefault("_pools", {})
    if key not in cache:
        years = [y for y in data["years"].values() if y]
        oldest_ok = (max(years) if years else 0) - ACTIVE_YEARS + 1
        net = network_films(data, film_id) if film_id is not None else frozenset()
        original = film_people(data, film_id) if film_id is not None else set()
        film_lang = data["langs"].get(film_id)
        # non-English film: people of the same film industry with 1+ films are allowed
        small_industry = bool(film_lang) and film_lang != "en"
        pool = []
        for pid, person in data["people"].items():
            films = person["roles"].get(role)
            if not films or pid in original:
                continue
            same = bool(film_lang) and person_language(data, pid) == film_lang
            local = small_industry and same            # same non-English film industry
            if len(films) < (1 if local else MIN_POOL_FILMS):
                continue
            if not local and max(data["years"].get(f) or 0 for f in films) < oldest_ok:
                continue
            s = person_stats(data, pid, role, film_genres)
            s["same_language"] = same
            s["links"] = len(set().union(*person["roles"].values()) & net) if net else 0
            pool.append(s)
        # same language first, then closest to the original team, then genre, then quality
        pool.sort(key=lambda s: (-s["same_language"], -min(s["links"], 3), -(s["genre_films"] > 0),
                                 -s["genre_adjusted"], s["person_id"]))
        cache[key] = pool[:size]
    return cache[key]


def suggest_crew(data, slots, film_genres=(), film_id=None):
    """slots = [{"role": str, "person_id": int or None}]. Slots with a person are LOCKED.
    Greedy start (best candidate per empty slot), then swaps that raise the final score."""
    if not isinstance(slots, list) or not 1 <= len(slots) <= MAX_SLOTS:
        raise ValueError(f"Send 1 to {MAX_SLOTS} slots.")
    film_genres = set(film_genres)
    roles, chosen, locked, used = [], [], [], set()
    for item in slots:
        try:
            role, pid = item["role"], item.get("person_id")
        except (KeyError, TypeError, AttributeError):
            raise ValueError("Each slot needs a role.")
        if role not in ROLES:
            raise ValueError(f"Unknown role: {role}")
        roles.append(role)
        if pid is None:
            chosen.append(None)
            locked.append(False)
            continue
        try:
            pid = int(pid)
        except (TypeError, ValueError):
            raise ValueError("person_id must be a number or null.")
        if pid not in data["people"]:
            raise ValueError(f"Unknown person id: {pid}")
        if pid in used:
            raise ValueError("The same person cannot be used twice.")
        used.add(pid)
        chosen.append(person_stats(data, pid, role, film_genres))
        locked.append(True)
    empty = [i for i, c in enumerate(chosen) if c is None]
    if not empty:
        raise ValueError("No empty slot to fill.")

    for i in empty:                                    # 1. greedy start
        for cand in candidate_pool(data, roles[i], film_genres, film_id=film_id):
            if cand["person_id"] not in used:
                chosen[i] = cand
                used.add(cand["person_id"])
                break

    memo = {}

    def lift(a, b):                                    # cached pair lift
        key = (a["person_id"], a["role"], b["person_id"], b["role"])
        if key not in memo:
            memo[key] = _lift(data, a, b, a["film_ids"] & b["film_ids"])[1]
        return memo[key]

    def score():
        people = [c for c in chosen if c is not None]
        return quick_score(data, people) if people else 0.0

    start, rounds = score(), 0
    for _ in range(MAX_ROUNDS):                        # 2. local improvement
        rounds += 1
        improved = False
        for i in empty:
            if chosen[i] is None:
                continue
            others = [c for j, c in enumerate(chosen) if c is not None and j != i]
            n = len(others) + 1
            # swapping slot i only changes the pairs that involve it: fast even for big crews
            rest_ind = sum(c["individual"] for c in others)
            rest_lift = sum(lift(a, b) for a, b in combinations(others, 2))

            def value(p):
                own = sum(lift(p, o) for o in others)
                return clamp((rest_ind + p["individual"]) / n + chemistry_bonus([rest_lift + own]), 0, 100)

            best, best_cand = value(chosen[i]), None
            taken = {c["person_id"] for c in others}
            for cand in candidate_pool(data, roles[i], film_genres, film_id=film_id):
                if cand["person_id"] in taken or cand["person_id"] == chosen[i]["person_id"]:
                    continue
                s = value(cand)
                if s > best + 1e-9:
                    best, best_cand = s, cand
            if best_cand is not None:
                chosen[i] = best_cand
                improved = True
        if not improved:
            break

    return {
        "crew": [{"person_id": c["person_id"] if c else None, "role": roles[i], "locked": locked[i],
                  "name": c["name"] if c else None, "n_films": c["n"] if c else None,
                  "reliability": c["reliability"] if c else None} for i, c in enumerate(chosen)],
        "final_score": round(score(), 1), "start_score": round(start, 1), "rounds": rounds,
        "unfilled": [i for i, c in enumerate(chosen) if c is None],
    }
