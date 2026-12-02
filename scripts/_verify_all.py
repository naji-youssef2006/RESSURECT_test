import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin
f = supabase_admin.table("films").select("tmdb_id", count="exact").execute().count
e = supabase_admin.table("film_extras").select("tmdb_id", count="exact").execute().count
r = supabase_admin.table("reactions").select("tmdb_id", count="exact").execute().count
print(f"Films: {f} | Extras: {e} | Reactions rows: {r}")
print("COMPLETE" if e >= f else f"MISSING {f-e}")
