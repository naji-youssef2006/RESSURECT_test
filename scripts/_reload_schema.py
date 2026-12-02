import os, sys, httpx
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin

# Just check if the tables now respond
for table in ["intentions", "intention_comments"]:
    try:
        r = supabase_admin.table(table).select("*").limit(1).execute()
        print(f"{table}: OK ({len(r.data)} rows)")
    except Exception as e:
        print(f"{table}: ERROR — {e}")
