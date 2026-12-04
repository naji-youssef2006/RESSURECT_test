"""
Original language of every film (catalogue + modern people data), so suggestions for an
Indian film come from the Indian film industry, a French film from the French one, etc.
TMDB discover lists already contain "original_language": ~200 calls, about a minute.
Output: app/data/film_languages.json  ->  {"tmdb_id": "hi", ...}
Run: python scripts/fetch_languages.py
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import httpx

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402
load_dotenv()
from app.config import (CLASSIC_BEFORE_YEAR, MIN_VOTE_COUNT, MODERN_SIM_FROM_YEAR,  # noqa: E402
                        MODERN_SIM_TO_YEAR, MODERN_SIM_MIN_VOTES)

API_KEY = os.getenv("TMDB_API_KEY")
OUT = os.path.join(ROOT, "app", "data", "film_languages.json")
SETS = [  # the same filters as the two imports
    {"primary_release_date.lte": f"{CLASSIC_BEFORE_YEAR - 1}-12-31", "vote_count.gte": MIN_VOTE_COUNT},
    {"primary_release_date.gte": f"{MODERN_SIM_FROM_YEAR}-01-01",
     "primary_release_date.lte": f"{MODERN_SIM_TO_YEAR}-12-31", "vote_count.gte": MODERN_SIM_MIN_VOTES},
]


def page(filters, n):
    for attempt in range(4):
        try:
            r = httpx.get("https://api.themoviedb.org/3/discover/movie", timeout=20, params={
                "api_key": API_KEY, "sort_by": "vote_count.desc", "page": n, **filters})
            if r.status_code == 429:
                time.sleep(2)
                continue
            r.raise_for_status()
            return r.json()
        except Exception:
            time.sleep(1 + attempt)
    return {}


def main():
    started, langs = time.time(), {}
    for filters in SETS:
        total = min(page(filters, 1).get("total_pages", 1), 500)       # TMDB serves 500 pages max
        with ThreadPoolExecutor(max_workers=8) as pool:
            for d in pool.map(lambda n: page(filters, n), range(1, total + 1)):
                for r in d.get("results", []):
                    if r.get("original_language"):
                        langs[str(r["id"])] = r["original_language"]
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(langs, f)
    top = {}
    for v in langs.values():
        top[v] = top.get(v, 0) + 1
    print(f"{len(langs)} films, {time.time() - started:.0f}s. Top languages:",
          sorted(top.items(), key=lambda x: -x[1])[:8])


if __name__ == "__main__":
    main()
