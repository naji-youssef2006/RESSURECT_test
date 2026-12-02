import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin
r = supabase_admin.table("film_extras").select("tmdb_id", count="exact").execute()
print("film_extras rows:", r.count)
r2 = supabase_admin.table("reactions").select("tmdb_id", count="exact").execute()
print("reactions rows:", r2.count)
