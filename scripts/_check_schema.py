import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin
r = supabase_admin.table("film_extras").select("*").limit(1).execute()
print("film_extras columns:", list(r.data[0].keys()) if r.data else "empty table")
r2 = supabase_admin.table("theme_baseline").select("*").limit(3).execute()
print("theme_baseline sample:", r2.data)
