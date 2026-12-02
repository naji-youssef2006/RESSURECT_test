"""
F2-2 — Build theme baseline, compute theme scores, store in film_extras.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from collections import Counter
from app.db import supabase_admin

# 1. Build baseline from modern films
rows = supabase_admin.table("modern_films").select("genres,keywords").execute().data or []
print(f"Modern films loaded: {len(rows)}")

genre_names, counter = set(), Counter()
for row in rows:
    for g in (row.get("genres") or []):
        genre_names.add(g["name"])
        counter[g["name"]] += 1
    for k in (row.get("keywords") or []):
        counter[k["name"]] += 1

baseline_data = [
    {"term": t, "frequency": f, "term_type": "genre" if t in genre_names else "keyword"}
    for t, f in counter.items()
]
supabase_admin.table("theme_baseline").upsert(baseline_data, on_conflict="term").execute()
print(f"Baseline saved: {len(baseline_data)} terms")
for t in sorted(baseline_data, key=lambda x: -x["frequency"])[:5]:
    print(f"  {t['term']} ({t['frequency']})")

# 2. Score every classic film
baseline_set = {d["term"] for d in baseline_data}
films = supabase_admin.table("films").select("tmdb_id,genres,keywords").execute().data or []
print(f"Scoring {len(films)} classic films...")

scores = {}
for film in films:
    terms = {g["name"] for g in (film.get("genres") or [])} | \
            {k["name"] for k in (film.get("keywords") or [])}
    scores[film["tmdb_id"]] = round(
        min(len(terms & baseline_set) / max(len(terms), 1), 1.0) * 100, 2
    ) if terms else 0.0

# 3. Upsert into film_extras in chunks of 100
items = [{"tmdb_id": tid, "theme_score": s} for tid, s in scores.items()]
for i in range(0, len(items), 100):
    chunk = items[i:i+100]
    try:
        supabase_admin.table("film_extras").upsert(chunk, on_conflict="tmdb_id").execute()
    except Exception as e:
        # theme_score column may not exist yet — fall back silently, we'll handle in route
        print(f"  [WARN] chunk {i}: {e}")
    if (i + 100) % 500 == 0 or i + 100 >= len(items):
        print(f"  saved {min(i+100, len(items))}/{len(items)}")

vals = list(scores.values())
print(f"Score range: {min(vals):.1f} – {max(vals):.1f}")
print("Done.")
