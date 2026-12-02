"""
Fetch profile photo paths (not images) for the cast and key crew of every film.
One TMDB call per film: GET /movie/{id}/credits  (profile_path is in the response).
Saves app/data/people_photos.json  ->  {"photos": {person_id: "/path.jpg"}, "done": [film ids]}
Safe to stop and restart: films already in "done" are skipped.
Run: python scripts/fetch_people_photos.py
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import httpx
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv()
from app.db import supabase_admin

API_KEY = os.getenv("TMDB_API_KEY")
OUT = os.path.join(os.path.dirname(__file__), "..", "app", "data", "people_photos.json")
KEY_JOBS = {"Director", "Screenplay", "Producer", "Director of Photography",
            "Original Music Composer", "Editor", "Production Design",
            "Costume Design", "Visual Effects Supervisor"}
WORKERS = 16

if not API_KEY:
    print("TMDB_API_KEY missing")
    sys.exit(1)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
data = {"photos": {}, "done": []}
if os.path.exists(OUT):
    with open(OUT, encoding="utf-8") as f:
        data = json.load(f)
photos = data["photos"]
done = set(data["done"])


def save():
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"photos": photos, "done": sorted(done)}, f)


# all film ids (paginated, Supabase returns max 1000 rows per request)
ids, off = [], 0
while True:
    chunk = supabase_admin.table("films").select("tmdb_id").range(off, off + 999).execute().data or []
    ids += [r["tmdb_id"] for r in chunk]
    if len(chunk) < 1000:
        break
    off += 1000
todo = [i for i in ids if i not in done]
print(f"Films: {len(ids)} | already done: {len(done)} | to fetch: {len(todo)}")


def fetch(film_id):
    for attempt in range(4):
        try:
            r = httpx.get(f"https://api.themoviedb.org/3/movie/{film_id}/credits",
                          params={"api_key": API_KEY}, timeout=20)
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", "2")) + 1)
                continue
            r.raise_for_status()
            j = r.json()
            found = {}
            for p in (j.get("cast") or [])[:15]:
                if p.get("profile_path"):
                    found[str(p["id"])] = p["profile_path"]
            for p in (j.get("crew") or []):
                if p.get("job") in KEY_JOBS and p.get("profile_path"):
                    found[str(p["id"])] = p["profile_path"]
            return film_id, found
        except Exception:
            time.sleep(1 + attempt)
    return film_id, None


count = 0
with ThreadPoolExecutor(max_workers=WORKERS) as pool:
    futures = [pool.submit(fetch, i) for i in todo]
    for fut in as_completed(futures):
        film_id, found = fut.result()
        if found is None:
            continue
        photos.update(found)
        done.add(film_id)
        count += 1
        if count % 200 == 0:
            save()
            print(f"  {count}/{len(todo)} films | {len(photos)} photos")

save()
print(f"Done. {len(done)} films processed, {len(photos)} people with a photo.")
