"""
Build 5 example crews for the demo, from real data. One crew per film.
1. Rank films by the size of their EXPERIENCED crew (people with 2+ films in their role).
2. Take the best films, skipping near-copies (same people in sequels).
3. From each film pick 4-5 people with different roles, maximising pairs that share 2+ films.
Run:  python scripts/find_example_crews.py      (one data fetch, a few seconds)
Output: app/data/example_crews.json
"""
import json
import os
import sys
import time
from collections import defaultdict
from itertools import combinations

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402
load_dotenv()
from app import simulation as sim  # noqa: E402
from app.routers.simulate import load_dataset  # noqa: E402

OUT = os.path.join(ROOT, "app", "data", "example_crews.json")
HOW_MANY = 5
POOL_PER_ROLE = 2        # candidates kept per role, for each film


def build_crew(data, film_id, members):
    """Best 4-5 person crew inside one film, or None."""
    by_role = defaultdict(list)
    for pid, role, n in members[film_id]:
        if n >= 2:                                   # experienced in this role
            by_role[role].append((-n, pid))
    pool = {}                                        # person_id -> (role, films in role)
    for role, found in by_role.items():
        for neg_n, pid in sorted(found)[:POOL_PER_ROLE]:
            if pid not in pool or -neg_n > pool[pid][1]:
                pool[pid] = (role, -neg_n)
    ids = sorted(pool)
    stats = {pid: sim.person_stats(data, pid, pool[pid][0]) for pid in ids}

    best = None
    for k in (5, 4):
        for combo in combinations(ids, k):
            roles = [pool[p][0] for p in combo]
            if len(set(roles)) < min(4, k) or roles.count("Actor") > 2:
                continue                              # keep a real mix of roles
            shared = [len(stats[a]["film_ids"] & stats[b]["film_ids"])
                      for a, b in combinations(combo, 2)]
            if sum(1 for m in shared if m > 0) < 2:
                continue                              # need 2+ pairs with shared films
            score = (sum(1 for m in shared if m >= 2), sum(stats[p]["n"] for p in combo))
            if best is None or score > best[0]:
                best = (score, combo, shared)
        if best:
            break
    return None if best is None else (best, stats, pool)


def main():
    started = time.time()
    data = load_dataset()
    print(f"Loaded {len(data['ratings'])} films, {len(data['people'])} people "
          f"in {time.time() - started:.1f}s")

    # film -> [(person_id, role, films of that person in that role)]
    members = defaultdict(list)
    for pid, person in data["people"].items():
        for role, film_ids in person["roles"].items():
            for f in film_ids:
                members[f].append((pid, role, len(film_ids)))

    def rank(film_id):
        experienced = [m for m in members[film_id] if m[2] >= 2]
        return (len(experienced), sum(m[2] for m in experienced), -film_id)

    chosen, used = [], set()
    for film_id in sorted(members, key=rank, reverse=True):
        built = build_crew(data, film_id, members)
        if built is None:
            continue
        (score, combo, shared), stats, pool = built
        if len(used & set(combo)) > 1:                # skip near-copies (sequels)
            continue
        used |= set(combo)
        crew = sorted(combo, key=lambda p: (sim.ROLES.index(pool[p][0]), p))
        chosen.append({
            "film_id": film_id, "film_title": data["titles"][film_id],
            "year": data["years"][film_id], "genres": sorted(data["genres"][film_id]),
            "crew": [{"person_id": p, "name": stats[p]["name"], "role": pool[p][0],
                      "n_films": stats[p]["n"]} for p in crew],
        })
        print(f"\nExample {len(chosen)}: {data['titles'][film_id]} ({data['years'][film_id]}) "
              f"[{', '.join(sorted(data['genres'][film_id]))}]")
        for p in crew:
            print(f"   {pool[p][0]:16} {stats[p]['name']}  ({stats[p]['n']} films in this role)")
        print(f"   pairs with shared films: {sum(1 for m in shared if m > 0)} of {len(shared)}"
              f" ({sum(1 for m in shared if m >= 2)} share 2+ films)")
        if len(chosen) == HOW_MANY:
            break

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(chosen, f, indent=1, ensure_ascii=False)
    print(f"\nSaved {len(chosen)} crews to app/data/example_crews.json "
          f"in {time.time() - started:.1f}s")


if __name__ == "__main__":
    main()
