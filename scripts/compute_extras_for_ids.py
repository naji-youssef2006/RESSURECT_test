"""
Compute extras (suggestions, similar films, theme score) for a list of films
using real data already in the database. Much faster than manual seeding.
Also initializes reaction rows.
Run: python scripts/compute_extras_for_ids.py
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from collections import defaultdict
from app.db import supabase_admin

# Target films: the top-voted classics visible on the home page
TARGET_IDS = [
    13, 11, 105, 85, 87, 89, 101, 103, 111, 114, 128, 137, 165, 184, 196,
    1891, 1892, 1893, 18, 14, 62, 63, 73, 771, 772, 100, 115, 162, 1637,
    2105, 2108, 218, 2649, 2668, 274, 275, 280, 28, 329, 330, 345, 348,
    364, 37135, 37165, 380, 389, 4011, 408, 4232, 489, 4951, 497, 500,
    509, 510, 562, 564, 567, 578, 597, 602, 603, 607, 620, 621, 627, 629,
    637, 679, 694, 744, 745, 782, 807, 812, 8467, 854, 857, 862, 863, 8587,
    8844, 927, 9487, 949, 954, 9552, 9737, 10020, 10144, 10674, 11970,
    1366, 1368, 1813, 36647, 429, 4232, 11224, 620, 242, 364,
]

# ── Load all films once ───────────────────────────────────────────────────────
print("Loading films...")
films = supabase_admin.table("films").select(
    "tmdb_id,title,release_year,genres,keywords,cast_top15,crew_key,director,budget,revenue"
).execute().data or []
print(f"Loaded {len(films)} films")

baseline = {r["term"] for r in
            supabase_admin.table("theme_baseline").select("term").execute().data or []}

by_id = {f["tmdb_id"]: f for f in films}
for f in films:
    f["_g"] = frozenset(g["name"] for g in (f.get("genres") or []))

# actor index
actor_idx = defaultdict(list)
for f in films:
    for a in (f.get("cast_top15") or []):
        if a.get("name"):
            actor_idx[a["name"]].append({"title": f["title"], "year": f.get("release_year"), "g": f["_g"]})

# crew index
crew_idx = defaultdict(list)
for f in films:
    if f.get("director"):
        crew_idx[("Director", f["director"])].append({"title": f["title"], "year": f.get("release_year"), "g": f["_g"]})
    for p in (f.get("crew_key") or []):
        if p.get("name") and p.get("job"):
            crew_idx[(p["job"], p["name"])].append({"title": f["title"], "year": f.get("release_year"), "g": f["_g"]})

money_films = [f for f in films if (f.get("budget") or 0) + (f.get("revenue") or 0) > 0]

# Deceased actors approximation: actors whose latest film in DB is before 1990
# (crude but honest: we just rank, and the UI filters by 'deceased' flag we can't
#  know for real — so we keep everyone, and mark very-old-only actors)
def last_year(name, idx):
    years = [a["year"] for a in idx.get(name, []) if a["year"]]
    return max(years) if years else 0

print("Computing...")
extras = []
for tid in TARGET_IDS:
    f = by_id.get(tid)
    if not f:
        continue
    my_g  = f["_g"]
    terms = my_g | frozenset(k["name"] for k in (f.get("keywords") or []))
    ts = round(min(len(terms & baseline) / max(len(terms), 1), 1.0) * 100, 2) if terms else 0.0

    asugg = []
    for name, apps in actor_idx.items():
        matched = [a for a in apps if a["g"] & my_g]
        if len(matched) >= 2 and last_year(name, actor_idx) >= 1990:
            asugg.append({"name": name,
                          "films": [{"title": a["title"], "year": a["year"]} for a in matched[:3]]})
    asugg = sorted(asugg, key=lambda x: -len(x["films"]))[:10]

    cbj = defaultdict(list)
    for (job, name), apps in crew_idx.items():
        matched = [a for a in apps if a["g"] & my_g]
        if matched and last_year(name, crew_idx) >= 1990:
            cbj[job].append({"name": name, "job": job,
                             "films": [{"title": a["title"], "year": a["year"]} for a in matched[:3]]})
    csugg = []
    for job, people in cbj.items():
        csugg.extend(sorted(people, key=lambda x: -len(x["films"]))[:2])

    sim = []
    for other in money_films:
        if other["tmdb_id"] == tid: continue
        if len(other["_g"] & my_g) >= 2:
            sim.append({"title": other["title"], "year": other.get("release_year"),
                        "budget": other.get("budget") or 0, "revenue": other.get("revenue") or 0})
        if len(sim) >= 5: break

    extras.append({
        "tmdb_id": tid,
        "remake_status": "unknown",
        "cast_suggestions": {"theme_score": ts, "actors": asugg},
        "crew_suggestions": csugg,
        "similar_remakes": sim,
    })

print(f"Saving {len(extras)} films...")
for i in range(0, len(extras), 50):
    supabase_admin.table("film_extras").upsert(extras[i:i+50], on_conflict="tmdb_id").execute()
    print(f"  {min(i+50, len(extras))}/{len(extras)}")

# Initialize reaction rows for all target films so the wall shows
print("Initializing reactions...")
for e in extras:
    tid = e["tmdb_id"]
    for reaction in ["heart","like","dislike","fire","wow"]:
        try:
            supabase_admin.table("reactions").upsert(
                {"tmdb_id": tid, "reaction": reaction, "count": 0},
                on_conflict="tmdb_id,reaction").execute()
        except Exception:
            pass

print("Done.")
