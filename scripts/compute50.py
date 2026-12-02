"""Fast extras for 50 films. Run: python scripts/compute50.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from collections import defaultdict
from app.db import supabase_admin

TARGETS = [13,11,105,85,89,101,103,218,329,348,37165,862,8587,497,694,274,
           857,28,500,275,629,597,637,489,807,562,63,185,162,745,14,73,
           600,510,812,8844,10020,9479,602,627,10674,389,564,954,620,429,744,9487,330,4951]

films = supabase_admin.table("films").select(
    "tmdb_id,title,release_year,genres,keywords,cast_top15,crew_key,director,budget,revenue"
).execute().data or []
by_id = {f["tmdb_id"]: f for f in films}
for f in films:
    f["_g"] = frozenset(g["name"] for g in (f.get("genres") or []))

baseline = {r["term"] for r in
            supabase_admin.table("theme_baseline").select("term").execute().data or []}

# Build actor / director lookups ONCE
actor_films = defaultdict(list)   # name -> list of (title, year, genres)
director_films = defaultdict(list)
for f in films:
    for a in (f.get("cast_top15") or []):
        if a.get("name"):
            actor_films[a["name"]].append((f["title"], f.get("release_year"), f["_g"]))
    if f.get("director"):
        director_films[f["director"]].append((f["title"], f.get("release_year"), f["_g"]))

money = [f for f in films if (f.get("budget") or 0) + (f.get("revenue") or 0) > 0]

extras = []
for tid in TARGETS:
    f = by_id.get(tid)
    if not f: continue
    g = f["_g"]
    terms = g | frozenset(k["name"] for k in (f.get("keywords") or []))
    ts = round(min(len(terms & baseline)/max(len(terms),1),1.0)*100, 2) if terms else 0.0

    # cast: actors with >=2 same-genre films, active (max year >= 1990)
    asugg = []
    for name, apps in actor_films.items():
        if not any(a[2] & g for a in apps): continue
        matched = [a for a in apps if a[2] & g]
        years = [a[1] for a in apps if a[1]]
        if len(matched) >= 2 and years and max(years) >= 1990:
            asugg.append({"name": name,
                "films": [{"title": m[0], "year": m[1]} for m in matched[:3]]})
    asugg = sorted(asugg, key=lambda x: -len(x["films"]))[:10]

    # crew: directors only (fast), active
    csugg = []
    for name, apps in director_films.items():
        matched = [a for a in apps if a[2] & g]
        years = [a[1] for a in apps if a[1]]
        if matched and years and max(years) >= 1990:
            csugg.append({"name": name, "job": "Director",
                "films": [{"title": m[0], "year": m[1]} for m in matched[:3]]})
    csugg = sorted(csugg, key=lambda x: -len(x["films"]))[:5]

    sim = []
    for o in money:
        if o["tmdb_id"] == tid: continue
        if len(o["_g"] & g) >= 2:
            sim.append({"title": o["title"], "year": o.get("release_year"),
                        "budget": o.get("budget") or 0, "revenue": o.get("revenue") or 0})
        if len(sim) >= 5: break

    extras.append({"tmdb_id": tid, "remake_status": "unknown",
        "cast_suggestions": {"theme_score": ts, "actors": asugg},
        "crew_suggestions": csugg, "similar_remakes": sim})

for i in range(0, len(extras), 25):
    supabase_admin.table("film_extras").upsert(extras[i:i+25], on_conflict="tmdb_id").execute()

for e in extras:
    for r in ["heart","like","dislike","fire","wow"]:
        supabase_admin.table("reactions").upsert(
            {"tmdb_id": e["tmdb_id"], "reaction": r, "count": 0},
            on_conflict="tmdb_id,reaction").execute()

print(f"Done: {len(extras)} films")
