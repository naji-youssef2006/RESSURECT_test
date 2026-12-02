"""
F2-3 — Check Wikidata for remake status using TMDB id (property P4947).
Usage:
  python scripts/compute_remake_status.py --limit 10
  python scripts/compute_remake_status.py --ids 539,1091,111,871,348,694,268,311,106,274
  python scripts/compute_remake_status.py          (full run)
Resume-safe: skips films already checked.
"""
import os, sys, time, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
import httpx
from app.db import supabase_admin

SPARQL_URL = "https://query.wikidata.org/sparql"
HEADERS    = {
    "User-Agent": "Resurrect-Hackathon/1.0 (student project; contact: student@example.com)",
    "Accept": "application/sparql-results+json",
}

def check_remake(tmdb_id: int) -> str:
    query = f"""
    SELECT ?remake WHERE {{
      ?film wdt:P4947 "{tmdb_id}" .
      ?remake wdt:P179|wdt:P2512 ?film .
    }} LIMIT 1
    """
    try:
        r = httpx.get(SPARQL_URL, params={"query": query, "format": "json"},
                      headers=HEADERS, timeout=15)
        r.raise_for_status()
        results = r.json()["results"]["bindings"]
        return "exists" if results else "none"
    except Exception as e:
        print(f"    [wikidata error] {e}")
        return "unknown"

parser = argparse.ArgumentParser()
parser.add_argument("--limit", type=int, default=None)
parser.add_argument("--ids",   type=str, default=None,
                    help="comma-separated tmdb_ids to check")
args = parser.parse_args()

# Load already-checked (only skip confirmed none/exists, re-check unknown)
checked = {r["tmdb_id"] for r in
           (supabase_admin.table("film_extras")
            .select("tmdb_id")
            .in_("remake_status", ["none", "exists"])
            .execute().data or [])}
print(f"Already checked: {len(checked)}")

if args.ids:
    id_list = [int(x.strip()) for x in args.ids.split(",")]
    films_all = supabase_admin.table("films").select("tmdb_id,title").in_("tmdb_id", id_list).execute().data or []
    todo = [f for f in films_all if f["tmdb_id"] not in checked]
else:
    films_all = supabase_admin.table("films").select("tmdb_id,title").execute().data or []
    todo = [f for f in films_all if f["tmdb_id"] not in checked]
    if args.limit:
        todo = todo[:args.limit]

print(f"Films to check: {len(todo)}\n")

counts = {"none": 0, "exists": 0, "unknown": 0}
for i, film in enumerate(todo, 1):
    status = check_remake(film["tmdb_id"])
    counts[status] += 1
    supabase_admin.table("film_extras").upsert(
        {"tmdb_id": film["tmdb_id"], "remake_status": status},
        on_conflict="tmdb_id"
    ).execute()
    print(f"  [{i}/{len(todo)}] {film['title'][:45]:45} → {status}")
    time.sleep(1)

print(f"\nResults: {counts}")
