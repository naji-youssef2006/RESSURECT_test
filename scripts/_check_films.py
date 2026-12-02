import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin

r = supabase_admin.table("film_extras").select("tmdb_id").execute()
have = {x["tmdb_id"] for x in r.data}
print("HAVE:", sorted(have))

films = supabase_admin.table("films").select("tmdb_id,title,release_year,genres").order("vote_count", desc=True).limit(120).execute()
for f in films.data:
    if f["tmdb_id"] not in have:
        genres = [g["name"] for g in (f.get("genres") or [])]
        print(f"NEED  {f['tmdb_id']:8} {f['release_year']}  {f['title'][:40]:40} {genres[:2]}")
