"""Extras for ~70 MORE films (to reach ~150 total). Run: python scripts/compute150.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from collections import defaultdict
from app.db import supabase_admin

# New targets (not yet in film_extras)
TARGETS = [
    1891, 1892, 18, 14, 62, 63, 73, 771, 772, 100, 114, 128, 137, 165, 184,
    2105, 2108, 2649, 2668, 275, 280, 330, 345, 364, 37135, 380, 408, 4232,
    4951, 509, 510, 562, 564, 567, 578, 597, 602, 607, 620, 621, 627, 629,
    637, 679, 744, 782, 812, 8467, 854, 927, 9487, 949, 954, 9737, 10020,
    10144, 10674, 11970, 1366, 1368, 1813, 36647, 429, 242, 600, 599, 207,
    550, 424, 680, 769, 111, 871, 1091, 289, 197, 539, 10515, 601, 213,
]

films = supabase_admin.table("films").select(
    "tmdb_id,title,release_year,genres,keywords,cast_top15,crew_key,director,budget,revenue"
).execute().data or []
by_id = {f["tmdb_id"]: f for f in films}
for f in films:
    f["_g"] = frozenset(g["name"] for g in (f.get("genres") or []))

baseline = {r["term"] for r in
            supabase_admin.table("theme_baseline").select("term").execute().data or []}

have = {r["tmdb_id"] for r in
        supabase_admin.table("film_extras").select("tmdb_id").execute().data or []}
targets = [t for t in TARGETS if t in by_id and t not in have]
print(f"Targets to compute: {len(targets)}")

actor_films = defaultdict(list)
director_films = defaultdict(list)
for f in films:
    for a in (f.get("cast_top15") or []):
        if a.get("name"):
            actor_films[a["name"]].append((f["title"], f.get("release_year"), f["_g"]))
    if f.get("director"):
        director_films[f["director"]].append((f["title"], f.get("release_year"), f["_g"]))

money = [f for f in films if (f.get("budget") or 0) + (f.get("revenue") or 0) > 0]

extras = []
for tid in targets:
    f = by_id[tid]
    g = f["_g"]
    terms = g | frozenset(k["name"] for k in (f.get("keywords") or []))
    ts = round(min(len(terms & baseline)/max(len(terms),1),1.0)*100, 2) if terms else 0.0

    asugg = []
    for name, apps in actor_films.items():
        matched = [a for a in apps if a[2] & g]
        years = [a[1] for a in apps if a[1]]
        if len(matched) >= 2 and years and max(years) >= 1990:
            asugg.append({"name": name,
                "films": [{"title": m[0], "year": m[1]} for m in matched[:3]]})
    asugg = sorted(asugg, key=lambda x: -len(x["films"]))[:10]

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
print(f"Saved {len(extras)} films. Initializing reactions...")

rows = [{"tmdb_id": e["tmdb_id"], "reaction": r, "count": 0}
        for e in extras for r in ["heart","like","dislike","fire","wow"]]
for i in range(0, len(rows), 100):
    supabase_admin.table("reactions").upsert(rows[i:i+100], on_conflict="tmdb_id,reaction").execute()
print("Done.")
