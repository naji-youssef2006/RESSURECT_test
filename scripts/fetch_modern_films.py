"""
F2-1 — Fetch ~300 recent films (2021-2024) from TMDB for the theme baseline.
Resume-safe: skips tmdb_ids already in modern_films.
Run: python scripts/fetch_modern_films.py
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()

import httpx
from app.config import MODERN_FILMS_YEAR_FROM, MODERN_FILMS_YEAR_TO, \
                       MODERN_FILMS_BATCH_SIZE, MODERN_FILMS_MIN_VOTES
from app.db import supabase_admin

API_KEY  = os.getenv("TMDB_API_KEY")
BASE_URL = "https://api.themoviedb.org/3"

# existing ids
existing = {r["tmdb_id"] for r in
            supabase_admin.table("modern_films").select("tmdb_id").execute().data or []}
print(f"Already in modern_films: {len(existing)}")

collected = []
page = 1
while len(collected) < MODERN_FILMS_BATCH_SIZE:
    r = httpx.get(f"{BASE_URL}/discover/movie", params={
        "api_key": API_KEY,
        "primary_release_date.gte": f"{MODERN_FILMS_YEAR_FROM}-01-01",
        "primary_release_date.lte": f"{MODERN_FILMS_YEAR_TO}-12-31",
        "vote_count.gte": MODERN_FILMS_MIN_VOTES,
        "sort_by": "vote_count.desc",
        "page": page,
    }, timeout=15)
    r.raise_for_status()
    data = r.json()
    results = data.get("results", [])
    if not results:
        break
    for film in results:
        if film["id"] not in existing:
            collected.append(film["id"])
    if page >= data.get("total_pages", 1):
        break
    page += 1
    time.sleep(0.25)

collected = collected[:MODERN_FILMS_BATCH_SIZE]
print(f"Films to fetch details for: {len(collected)}")

imported = 0
for i, tmdb_id in enumerate(collected, 1):
    try:
        d = httpx.get(f"{BASE_URL}/movie/{tmdb_id}", params={
            "api_key": API_KEY,
            "append_to_response": "keywords",
        }, timeout=15)
        d.raise_for_status()
        film = d.json()
        rd = film.get("release_date", "")
        row = {
            "tmdb_id":      film["id"],
            "title":        film.get("title", ""),
            "release_year": int(rd[:4]) if len(rd) >= 4 else None,
            "genres":       [{"id": g["id"], "name": g["name"]} for g in film.get("genres", [])],
            "keywords":     [{"id": k["id"], "name": k["name"]}
                             for k in (film.get("keywords") or {}).get("keywords", [])],
        }
        supabase_admin.table("modern_films").upsert(row, on_conflict="tmdb_id").execute()
        imported += 1
        if i % 50 == 0:
            print(f"  {i}/{len(collected)} fetched")
    except Exception as e:
        print(f"  [WARN] tmdb_id={tmdb_id}: {e}")
    time.sleep(0.25)

total = supabase_admin.table("modern_films").select("tmdb_id", count="exact").execute().count
print(f"Done. Total rows in modern_films: {total}")
