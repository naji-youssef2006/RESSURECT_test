"""
Live check of the two endpoints with the 5 example crews (real data, no heavy test).
Run:  python scripts/smoke_simulate.py      (run find_example_crews.py first)
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")      # names like "Tōru" must print on any console
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402
load_dotenv()
sys.path.insert(0, os.path.join(ROOT, "tests"))
from fastapi import FastAPI  # noqa: E402
from asgi_helper import SyncClient  # noqa: E402
from app.routers import simulate as api  # noqa: E402

with open(os.path.join(ROOT, "app", "data", "example_crews.json"), encoding="utf-8") as f:
    examples = json.load(f)

app = FastAPI()
app.include_router(api.router)
client = SyncClient(app)

t = time.time()
api.get_data()
print(f"Data loaded in {time.time() - t:.1f}s\n")

failures = 0
for i, ex in enumerate(examples, 1):
    crew = [{"person_id": p["person_id"], "role": p["role"]} for p in ex["crew"]]
    t = time.time()
    r = client.post("/api/simulate", json={"film_id": ex["film_id"], "crew": crew})
    ms = (time.time() - t) * 1000
    if r.status_code != 200:
        print(f"{i}. {ex['film_title']}: HTTP {r.status_code} {r.text[:200]}")
        failures += 1
        continue
    d = r.json()
    ok = (0 <= d["final_score"] <= 100 and d["p10"] <= d["p50"] <= d["p90"]
          and 0 <= d["prob_7"] <= 1 and sum(b["count"] for b in d["histogram"]) == d["runs"])
    failures += 0 if ok else 1
    print(f"{i}. {ex['film_title']} ({ex['year']}) -> final {d['final_score']} {d['label']} "
          f"(base {d['base_score']}, chemistry {d['chemistry_bonus']:+}), "
          f"rating {d['p10']}-{d['p90']}, P(>=7) {d['prob_7']:.0%}, "
          f"pairs {d['coverage']['pairs_with_history']}/{d['coverage']['total_pairs']}, "
          f"{ms:.0f} ms  {'OK' if ok else 'CHECK FAILED'}")
    for pd in d["people_details"]:
        print(f"     {pd['role']:16} {pd['name']:24} films {pd['n_films']:2}  in genre {pd['genre_films']:2}"
              f"  individual {pd['individual_score']:5}  {pd['reliability']}")
    # the director must be findable with the search endpoint
    director = next(p for p in ex["crew"] if p["role"] == "Director") if any(
        p["role"] == "Director" for p in ex["crew"]) else ex["crew"][0]
    s = client.get("/api/people/search", params={"q": director["name"].upper(), "role": director["role"]})
    found = any(p["person_id"] == director["person_id"] for p in s.json()["people"])
    failures += 0 if found else 1
    print(f"     search '{director['name'].upper()}' as {director['role']}: "
          f"{'found' if found else 'NOT FOUND'}\n")

print("Suggest best crew (first person locked, the other slots empty):")
for ex in examples:
    slots = [{"role": p["role"], "person_id": p["person_id"] if i == 0 else None}
             for i, p in enumerate(ex["crew"])]
    t = time.time()
    r = client.post("/api/suggest-crew", json={"film_id": ex["film_id"], "slots": slots})
    secs = time.time() - t
    if r.status_code != 200:
        print(f"  {ex['film_title']}: HTTP {r.status_code} {r.text[:200]}")
        failures += 1
        continue
    d = r.json()
    ids = [c["person_id"] for c in d["crew"] if c["person_id"]]
    ok = (d["crew"][0]["person_id"] == slots[0]["person_id"] and len(ids) == len(set(ids))
          and secs < 3 and d["final_score"] >= d["start_score"])
    failures += 0 if ok else 1
    print(f"  {ex['film_title']}: start {d['start_score']} -> final {d['final_score']} "
          f"in {secs:.2f}s  {'OK' if ok else 'CHECK FAILED'}")
    print("     " + ", ".join(f"{c['role']}: {c['name']}" for c in d["crew"]))

print("\nALL OK" if failures == 0 else f"\n{failures} problem(s)")
sys.exit(1 if failures else 0)
