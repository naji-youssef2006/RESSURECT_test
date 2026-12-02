# Resurrect

**Kiroween 2026 Hackathon — Category: Resurrection**

Resurrect is a platform that brings classic films back to life. Each film has a page where people share ideas to remake it in a modern way. Investors and filmmakers can post calls for ideas, select the best ones, and contact the most inspiring contributors.

---

## Honesty Notice

This notice appears in the app and applies to all users:

- This app gives **ideas to think about**. It does **not** predict box-office success.
- It does **not** give financial advice.
- It does **not** say who owns the rights of any film.
- It does **not** promise jobs or any connection with film studios or publishers.
- Ideas posted on this platform are public. The platform **guarantees no rights** on any idea.

---

## Stack

- **Backend:** Python, FastAPI, Jinja2 templates
- **Database & Auth:** Supabase (PostgreSQL)
- **Film data:** TMDB API
- **Frontend:** HTML, CSS, a little JavaScript (no heavy framework)

---

## Setup

1. Copy `.env.example` to `.env` and fill in your keys.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the SQL in `supabase/schema.sql` in your Supabase SQL Editor.
4. Run the import script: `python scripts/import_films.py`
5. Start the app: `uvicorn app.main:app --reload`

---

## Deploy on Vercel

The app is a FastAPI app; Vercel finds it through `pyproject.toml` (`app.main:app`),
reads `requirements.txt`, and uses Python 3.13 (`.python-version`).

1. Push the repo to GitHub (the `.env` file is ignored and must never be pushed).
2. On vercel.com: **Add New > Project**, import the repo. Framework: FastAPI (auto-detected).
3. In **Settings > Environment Variables**, add these 3 variables (Production, Preview, Development):
   - `SUPABASE_URL` (the bare project URL, nothing after `.supabase.co`)
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY` (secret, server-side only)
4. Click **Deploy**. Open the `*.vercel.app` link.

`TMDB_API_KEY` is only needed by the scripts in `scripts/`, not by the website.

---

## Data source

This product uses the TMDB API but is not endorsed or certified by TMDB.

---

## License

MIT — see LICENSE file.
