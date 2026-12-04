"""
Import MODERN PEOPLE (actors and crew of 2000-2025 films) from TMDB for the Crew Simulation,
so people like Tom Holland can be searched, suggested and simulated.
- Saved to app/data/modern_films.json: only rating, year, genres and team of each film
  (no title, no poster). No modern film is added to the site or to the database.
- Also adds the photo paths of their cast and key crew to app/data/people_photos.json.
- Safe to stop and restart: films already saved are skipped.
Run: python scripts/import_modern_films.py
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import httpx

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from dotenv import load_dotenv  # noqa: E402
load_dotenv()
from app.config import (MODERN_SIM_FROM_YEAR, MODERN_SIM_TO_YEAR,  # noqa: E402
                        MODERN_SIM_MIN_VOTES, MODERN_SIM_LIMIT, MODERN_EXTRA_LANGS,
                        MODERN_EXTRA_PER_LANG, MODERN_EXTRA_MIN_VOTES)
LANGS = os.path.join(os.path.dirname(__file__), "..", "app", "data", "film_languages.json")
from import_films import KEY_CREW_JOBS, extract_row  # noqa: E402  (same extraction as the catalogue)

API_KEY = os.getenv("TMDB_API_KEY")
BASE = "https://api.themoviedb.org/3"
OUT = os.path.join(ROOT, "app", "data", "modern_films.json")
PHOTOS = os.path.join(ROOT, "app", "data", "people_photos.json")
# People only: no title, poster or overview is stored. A film is just rating + year + genres + team.
KEEP = ("tmdb_id", "release_year", "vote_average", "genres",
        "director", "director_tmdb_id", "cast_top15", "crew_key")


def people_only(row):
    row = {k: v for k, v in row.items() if k in KEEP}
    row["cast_top15"] = [{"name": a.get("name"), "tmdb_person_id": a.get("tmdb_person_id")}
                         for a in row.get("cast_top15") or []]
    return row
WORKERS = 16
LANG_FOUND = {}   # film id -> original language, saved to film_languages.json

if not API_KEY:
    print("TMDB_API_KEY missing")
    sys.exit(1)


def get(url, params):
    for attempt in range(4):
        try:
            r = httpx.get(url, params={"api_key": API_KEY, **params}, timeout=20)
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", "2")) + 1)
                continue
            r.raise_for_status()
            return r.json()
        except Exception:
            time.sleep(1 + attempt)
    return None


def fetch(film_id):
    d = get(f"{BASE}/movie/{film_id}", {"append_to_response": "credits,keywords"})
    if d is None:
        return film_id, None, {}
    LANG_FOUND[str(film_id)] = d.get("original_language")
    row = people_only(extract_row(d))
    photos = {}
    credits = d.get("credits") or {}
    for p in (credits.get("cast") or [])[:15]:
        if p.get("profile_path"):
            photos[str(p["id"])] = p["profile_path"]
    for p in credits.get("crew") or []:
        if (p.get("job") in KEY_CREW_JOBS or p.get("job") == "Director") and p.get("profile_path"):
            photos[str(p["id"])] = p["profile_path"]
    return film_id, row, photos


def main():
    started = time.time()
    films = []
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            films = [people_only(r) for r in json.load(f)]   # strips titles saved by an older run
    done = {r["tmdb_id"] for r in films}

    # 1. list the most-voted modern films (20 per page)
    ids, page = [], 1
    while len(ids) < MODERN_SIM_LIMIT:
        d = get(f"{BASE}/discover/movie", {
            "primary_release_date.gte": f"{MODERN_SIM_FROM_YEAR}-01-01",
            "primary_release_date.lte": f"{MODERN_SIM_TO_YEAR}-12-31",
            "vote_count.gte": MODERN_SIM_MIN_VOTES, "sort_by": "vote_count.desc", "page": page})
        if not d or not d.get("results"):
            break
        ids += [r["id"] for r in d["results"]]
        if page >= d.get("total_pages", 1):
            break
        page += 1
    ids = ids[:MODERN_SIM_LIMIT]
    for lang in MODERN_EXTRA_LANGS:                    # people of non-English film industries
        got, page = [], 1
        while len(got) < MODERN_EXTRA_PER_LANG:
            d = get(f"{BASE}/discover/movie", {
                "primary_release_date.gte": f"{MODERN_SIM_FROM_YEAR}-01-01",
                "primary_release_date.lte": f"{MODERN_SIM_TO_YEAR}-12-31",
                "vote_count.gte": MODERN_EXTRA_MIN_VOTES, "with_original_language": lang,
                "sort_by": "vote_count.desc", "page": page})
            if not d or not d.get("results"):
                break
            got += [r["id"] for r in d["results"]]
            if page >= d.get("total_pages", 1):
                break
            page += 1
        ids += [i for i in got[:MODERN_EXTRA_PER_LANG] if i not in ids]
    todo = [i for i in ids if i not in done]
    print(f"Modern films listed: {len(ids)} | already saved: {len(done)} | to fetch: {len(todo)}")

    with open(PHOTOS, encoding="utf-8") as f:
        photo_data = json.load(f)

    langs = {}
    if os.path.exists(LANGS):
        with open(LANGS, encoding="utf-8") as f:
            langs = json.load(f)

    def save():
        langs.update({k: v for k, v in LANG_FOUND.items() if v})
        with open(LANGS, "w", encoding="utf-8") as f:
            json.dump(langs, f)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(films, f, ensure_ascii=False, separators=(",", ":"))
        with open(PHOTOS, "w", encoding="utf-8") as f:
            json.dump(photo_data, f)

    count = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for fut in as_completed([pool.submit(fetch, i) for i in todo]):
            film_id, row, photos = fut.result()
            if row is None or row.get("vote_average") is None:
                continue
            films.append(row)
            photo_data["photos"].update(photos)
            count += 1
            if count % 200 == 0:
                save()
                print(f"  {count}/{len(todo)} films")
    save()
    years = [r["release_year"] for r in films if r.get("release_year")]
    print(f"Done: {len(films)} modern films ({min(years)}-{max(years)}) in {time.time() - started:.0f}s")


if __name__ == "__main__":
    main()
