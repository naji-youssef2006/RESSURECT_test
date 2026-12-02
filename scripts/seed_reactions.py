"""Initialize reaction rows for every film that has extras."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin

tids = [r["tmdb_id"] for r in
        supabase_admin.table("film_extras").select("tmdb_id").execute().data or []]
print(f"{len(tids)} films with extras")

rows = [{"tmdb_id": t, "reaction": r, "count": 0}
        for t in tids for r in ["heart","like","dislike","fire","wow"]]
for i in range(0, len(rows), 100):
    supabase_admin.table("reactions").upsert(rows[i:i+100], on_conflict="tmdb_id,reaction").execute()
print("Reactions initialized.")
