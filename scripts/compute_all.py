"""
Compute Feature 2 data. Fast pandas version.
Run: python scripts/compute_all.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from collections import defaultdict
import pandas as pd
from app.db import supabase_admin

# ── load ──────────────────────────────────────────────────────────────────────
films = supabase_admin.table("films").select("*").execute().data or []
print(f"Films: {len(films)}")
baseline = {r["term"] for r in supabase_admin.table("theme_baseline").select("term").execute().data or []}

# ── pre-compute genre set per film ────────────────────────────────────────────
for f in films:
    f["_genres"] = frozenset(g["name"] for g in (f.get("genres") or []))
    f["_terms"]  = f["_genres"] | frozenset(k["name"] for k in (f.get("keywords") or []))

# ── actor index: name -> list of {title, year, genres} ───────────────────────
actor_idx = defaultdict(list)
for f in films:
    for a in (f.get("cast_top15") or []):
        if a.get("name"):
            actor_idx[a["name"]].append({"title": f["title"], "year": f.get("release_year"), "g": f["_genres"]})

# ── crew index: (job,name) -> list of {title, year, genres} ──────────────────
crew_idx = defaultdict(list)
for f in films:
    if f.get("director"):
        crew_idx[("Director", f["director"])].append({"title": f["title"], "year": f.get("release_year"), "g": f["_genres"]})
    for p in (f.get("crew_key") or []):
        if p.get("name") and p.get("job"):
            crew_idx[(p["job"], p["name"])].append({"title": f["title"], "year": f.get("release_year"), "g": f["_genres"]})

# ── film index for similar remakes (only films with money data) ───────────────
money_films = [f for f in films if (f.get("budget") or 0) + (f.get("revenue") or 0) > 0]
print(f"Films with budget/revenue data: {len(money_films)}")

# ── compute per film ──────────────────────────────────────────────────────────
print("Computing...")
extras = []
for f in films:
    tid      = f["tmdb_id"]
    my_g     = f["_genres"]
    my_terms = f["_terms"]

    # theme score
    ts = round(min(len(my_terms & baseline) / max(len(my_terms), 1), 1.0) * 100, 2) if my_terms else 0.0

    # cast suggestions
    asugg = []
    for name, apps in actor_idx.items():
        matched = [a for a in apps if a["g"] & my_g]
        if len(matched) >= 2:
            asugg.append({"name": name, "films": [{"title": a["title"], "year": a["year"]} for a in matched[:3]]})
    asugg = sorted(asugg, key=lambda x: -len(x["films"]))[:10]

    # crew suggestions
    cbj = defaultdict(list)
    for (job, name), apps in crew_idx.items():
        matched = [a for a in apps if a["g"] & my_g]
        if matched:
            cbj[job].append({"name": name, "job": job, "films": [{"title": a["title"], "year": a["year"]} for a in matched[:3]]})
    csugg = []
    for job, people in cbj.items():
        csugg.extend(sorted(people, key=lambda x: -len(x["films"]))[:3])

    # similar remakes (only from money_films, max 5)
    sim = []
    for other in money_films:
        if other["tmdb_id"] == tid:
            continue
        if len(other["_genres"] & my_g) >= 2:
            sim.append({"title": other["title"], "year": other.get("release_year"),
                        "budget": other.get("budget") or 0, "revenue": other.get("revenue") or 0})
        if len(sim) >= 5:
            break

    extras.append({
        "tmdb_id":          tid,
        "remake_status":    "unknown",
        "cast_suggestions": {"theme_score": ts, "actors": asugg},
        "crew_suggestions": csugg,
        "similar_remakes":  sim,
    })

# ── save ──────────────────────────────────────────────────────────────────────
print(f"Saving {len(extras)} rows...")
for i in range(0, len(extras), 100):
    supabase_admin.table("film_extras").upsert(extras[i:i+100], on_conflict="tmdb_id").execute()
    print(f"  {min(i+100,len(extras))}/{len(extras)}")
print("Done.")
