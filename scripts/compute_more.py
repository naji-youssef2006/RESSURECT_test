"""Add extras for the NEXT 60 most-voted films that still lack them."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from collections import defaultdict
from app.db import supabase_admin

def fetch_all(table, cols):
    rows, off = [], 0
    while True:
        chunk = supabase_admin.table(table).select(cols).range(off, off+999).execute().data or []
        rows.extend(chunk)
        if len(chunk) < 1000: break
        off += 1000
    return rows

films = fetch_all("films",
    "tmdb_id,title,release_year,genres,keywords,cast_top15,crew_key,director,budget,revenue")
print(f"Loaded {len(films)} films (paginated)")
films.sort(key=lambda f: -(f.get("vote_count") or 0))
by_id = {f["tmdb_id"]: f for f in films}
for f in films:
    f["_g"] = frozenset(g["name"] for g in (f.get("genres") or []))

baseline = {r["term"] for r in
            supabase_admin.table("theme_baseline").select("term").execute().data or []}
have = {r["tmdb_id"] for r in fetch_all("film_extras", "tmdb_id")}

targets = [f["tmdb_id"] for f in films if f["tmdb_id"] not in have][:1200]
print(f"New targets: {len(targets)}")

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
            asugg.append({"name": name, "films": [{"title": m[0], "year": m[1]} for m in matched[:3]]})
    asugg = sorted(asugg, key=lambda x: -len(x["films"]))[:10]
    csugg = []
    for name, apps in director_films.items():
        matched = [a for a in apps if a[2] & g]
        years = [a[1] for a in apps if a[1]]
        if matched and years and max(years) >= 1990:
            csugg.append({"name": name, "job": "Director", "films": [{"title": m[0], "year": m[1]} for m in matched[:3]]})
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
print(f"Saved {len(extras)}. Reactions...")
rows = [{"tmdb_id": e["tmdb_id"], "reaction": r, "count": 0}
        for e in extras for r in ["heart","like","dislike","fire","wow"]]
for i in range(0, len(rows), 100):
    supabase_admin.table("reactions").upsert(rows[i:i+100], on_conflict="tmdb_id,reaction").execute()
print("Done.")
