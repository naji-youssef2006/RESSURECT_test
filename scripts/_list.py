import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin
extras = supabase_admin.table("film_extras").select("tmdb_id").execute().data
tids = [e["tmdb_id"] for e in extras]
out = []
for i in range(0, len(tids), 50):
    chunk = tids[i:i+50]
    q = f"tmdb_id.in.({','.join(map(str, chunk))})"
    rows = supabase_admin.table("films").select("tmdb_id,title,release_year").or_(q).order("release_year").execute().data or []
    out.extend(rows)
for f in sorted(out, key=lambda x: (x.get("release_year") or 0)):
    print(f"{f['release_year']}  {f['title']}")
print("TOTAL:", len(out))
