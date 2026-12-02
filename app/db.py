"""
Task 3 — Supabase client initialization.
Two clients:
  - supabase_public : uses the anon/publishable key  -> route handlers (reads)
  - supabase_admin  : uses the service role key       -> import scripts only
Never prints key values.
"""
import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

_url  = os.getenv("SUPABASE_URL")
_anon = os.getenv("SUPABASE_ANON_KEY")          # sb_publishable_... key
_svc  = os.getenv("SUPABASE_SERVICE_ROLE_KEY")  # sb_secret_... key

if not _url:
    raise RuntimeError("SUPABASE_URL is missing from .env")
if not _anon:
    raise RuntimeError("SUPABASE_ANON_KEY is missing from .env")
if not _svc:
    raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY is missing from .env")

# Used in FastAPI route handlers for public reads
supabase_public: Client = create_client(_url, _anon)

# Used ONLY in server-side import scripts and admin operations
# Never pass this client to any browser-facing code
supabase_admin: Client = create_client(_url, _svc)




