"""
Tasks 8-11 — Film routes.
  GET /                          Home page (hero + row stubs)
  GET /api/row/{slug}            JSON: 20 films for one row (loaded by JS)
  GET /film/{tmdb_id}            Film detail page
  GET /search                    Search + filter page
  GET /category/{slug}           See-all page for a category
"""
import math
import os
import time as _time
from typing import Optional

import json as _json
import jinja2 as _jinja2
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse

# ── simple in-memory cache ───────────────────────────────────────────────────
_CACHE = {}
_TTL = 300  # seconds

def _cache_get(key):
    item = _CACHE.get(key)
    if item and _time.time() - item[0] < _TTL:
        return item[1]
    return None

def _cache_set(key, value):
    _CACHE[key] = (_time.time(), value)
from fastapi.templating import Jinja2Templates

from app.db import supabase_public

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

# cache_size=0 avoids a Jinja2 3.1.6 / Starlette 1.10 LRU-cache bug
# where a dict passed as globals becomes an unhashable cache key.
_jinja_env = _jinja2.Environment(
    loader=_jinja2.FileSystemLoader(os.path.join(BASE_DIR, "templates")),
    autoescape=True,
    cache_size=0,
)

def _format_number(value):
    try:
        return f"{int(value):,}"
    except Exception:
        return value

_jinja_env.filters["format_number"] = _format_number

from app.people_photos import photo_url as _photo_url
_jinja_env.globals["photo"] = _photo_url
_jinja_env.filters["fromjson"] = _json.loads

templates = Jinja2Templates(env=_jinja_env)

PER_PAGE = 20

# ── Row definitions ───────────────────────────────────────────────────────────

GENRE_ROWS = [
    "Horror", "Science Fiction", "Drama", "Comedy",
    "Thriller", "Romance", "Animation", "Adventure", "Crime",
]

DECADE_ROWS = [
    ("1990s",           1990, 1999),
    ("1980s",           1980, 1989),
    ("1970s",           1970, 1979),
    ("1960s and older", 1900, 1969),
]

ALL_ROWS = (
    [("top-rated",  "Top rated classics"),
     ("most-voted", "Most voted")]
  + [(f"genre-{g.lower().replace(' ', '-')}", g) for g in GENRE_ROWS]
  + [(f"decade-{lbl.lower().replace(' ', '-').replace('and-older', '+')}", lbl)
     for lbl, _, _ in DECADE_ROWS]
)

KNOWN_GENRES = GENRE_ROWS + [
    "Action", "Fantasy", "History", "Music", "Mystery", "War", "Western"
]


def _build_query(slug: str):
    """Return (query, label) for a slug, or (None, None) if unknown."""
    base = supabase_public.table("films").select(
        "tmdb_id, title, release_year, poster_path, vote_average"
    )

    if slug == "top-rated":
        return base.order("vote_average", desc=True), "Top rated classics"

    if slug == "most-voted":
        return base.order("vote_count", desc=True), "Most voted"

    if slug.startswith("genre-"):
        genre_slug = slug[len("genre-"):]
        for g in GENRE_ROWS:
            if g.lower().replace(" ", "-") == genre_slug:
                return (
                    base.contains("genres", _json.dumps([{"name": g}]))
                        .order("vote_average", desc=True),
                    g,
                )
        return None, None

    if slug.startswith("decade-"):
        for lbl, y_from, y_to in DECADE_ROWS:
            dec_slug = f"decade-{lbl.lower().replace(' ', '-').replace('and-older', '+')}"
            if slug == dec_slug:
                return (
                    base.gte("release_year", y_from)
                        .lte("release_year", y_to)
                        .order("vote_average", desc=True),
                    lbl,
                )
        return None, None

    return None, None


def _build_counted_query(slug: str):
    """Same as _build_query but selects with count='exact'."""
    base = supabase_public.table("films").select(
        "tmdb_id, title, release_year, poster_path, vote_average",
        count="exact",
    )

    if slug == "top-rated":
        return base.order("vote_average", desc=True), "Top rated classics"

    if slug == "most-voted":
        return base.order("vote_count", desc=True), "Most voted"

    if slug.startswith("genre-"):
        genre_slug = slug[len("genre-"):]
        for g in GENRE_ROWS:
            if g.lower().replace(" ", "-") == genre_slug:
                return (
                    base.contains("genres", _json.dumps([{"name": g}]))
                        .order("vote_average", desc=True),
                    g,
                )
        return None, None

    if slug.startswith("decade-"):
        for lbl, y_from, y_to in DECADE_ROWS:
            dec_slug = f"decade-{lbl.lower().replace(' ', '-').replace('and-older', '+')}"
            if slug == dec_slug:
                return (
                    base.gte("release_year", y_from)
                        .lte("release_year", y_to)
                        .order("vote_average", desc=True),
                    lbl,
                )
        return None, None

    return None, None


# ── Home page ─────────────────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    featured = _cache_get("hero")
    if featured is None:
        feat = (
            supabase_public.table("films")
            .select("tmdb_id, title, release_year, overview, poster_path, backdrop_path")
            .not_.is_("backdrop_path", "null")
            .order("vote_average", desc=True)
            .limit(1)
            .execute()
        )
        featured = feat.data[0] if feat.data else None
        _cache_set("hero", featured if featured is not None else "none")
    if featured == "none":
        featured = None

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "featured":  featured,
            "rows":      [{"slug": s, "label": l} for s, l in ALL_ROWS],
            "row_slugs": [s for s, _ in ALL_ROWS],
        },
    )


# ── Row JSON API ──────────────────────────────────────────────────────────────

@router.get("/api/row/{slug}")
async def row_api(slug: str):
    cached = _cache_get(f"row:{slug}")
    if cached is not None:
        return JSONResponse(cached)
    query, label = _build_query(slug)
    if query is None:
        return JSONResponse({"films": [], "label": slug})
    result = query.limit(PER_PAGE).execute()
    payload = {"films": result.data or [], "label": label}
    _cache_set(f"row:{slug}", payload)
    return JSONResponse(payload)


# ── Film detail ───────────────────────────────────────────────────────────────

@router.get("/film/{tmdb_id}", response_class=HTMLResponse)
async def film_detail(request: Request, tmdb_id: int):
    film = _cache_get(f"film:{tmdb_id}")
    if film is None:
        result = (
            supabase_public.table("films")
            .select("*")
            .eq("tmdb_id", tmdb_id)
            .limit(1)
            .execute()
        )
        if not result.data:
            return HTMLResponse(
                "<h2 style='color:white;padding:4rem'>Film not found.</h2>",
                status_code=404,
            )
        film = result.data[0]
        _cache_set(f"film:{tmdb_id}", film)

    extras = _cache_get(f"extras:{tmdb_id}")
    if extras is None:
        extras_result = (
            supabase_public.table("film_extras")
            .select("*")
            .eq("tmdb_id", tmdb_id)
            .limit(1)
            .execute()
        )
        extras = extras_result.data[0] if extras_result.data else None
        _cache_set(f"extras:{tmdb_id}", extras if extras is not None else "none")
    if extras == "none":
        extras = None

    # comments + reactions (shown for any film that has reaction rows)
    comments  = []
    reactions = {}
    try:
        cr = supabase_public.table("comments").select("author,body,created_at")\
             .eq("tmdb_id", tmdb_id).order("created_at", desc=False).execute()
        comments = cr.data or []
    except Exception:
        pass
    try:
        reactions = _cache_get(f"react:{tmdb_id}")
        if reactions is None:
            rr = supabase_public.table("reactions").select("reaction,count")\
                 .eq("tmdb_id", tmdb_id).execute()
            reactions = {r["reaction"]: r["count"] for r in (rr.data or [])}
            _cache_set(f"react:{tmdb_id}", reactions)
    except Exception:
        reactions = {}

    # ── Resurrection Score (improved) ──────────────────────────────────────────
    import math

    # Quality: vote_average already 0-10, normalise to 0-100.
    # Credibility boost: log10(vote_count) normalised against 1M votes ceiling.
    # Result: a film with 8.5/10 and 500k votes → ~92; with 6.5/10 and 1k votes → ~55
    quality_score = 0
    if film.get("vote_average") and film.get("vote_count"):
        avg   = float(film["vote_average"])
        votes = int(film["vote_count"])
        # credibility weight: 0.6 at 500 votes, 1.0 at 1M votes
        cred  = min(math.log10(max(votes, 10)) / 6.0, 1.0)
        quality_score = round(((avg / 10) * 0.7 + cred * 0.3) * 100, 1)

    # Age: older = more potential for a fresh remake.
    # 25 years old → 50 pts; 60+ years old → 100 pts (capped)
    age_score = 0
    if film.get("release_year"):
        age = 2025 - int(film["release_year"])
        age_score = round(min(age / 60.0, 1.0) * 100, 1)

    # Theme modernity: stored as overlap with modern genres/keywords baseline (0-100)
    theme_score = 0
    if extras and extras.get("cast_suggestions") and isinstance(extras["cast_suggestions"], dict):
        raw_theme = extras["cast_suggestions"].get("theme_score", 0)
        # Scale up: raw overlap rarely exceeds 40%, remap 0-40 → 0-100
        theme_score = round(min(raw_theme / 40.0, 1.0) * 100, 1)
        actors = extras["cast_suggestions"].get("actors", [])
    else:
        actors = []

    # get user from cookie
    def _user(r):
        raw = r.cookies.get("user")
        if not raw: return None
        try: return __import__("json").loads(raw)
        except: return None
    user = _user(request)

    # intentions for co-creation wall
    try:
        int_r = supabase_public.table("intentions").select("*")\
                .eq("tmdb_id", tmdb_id).order("created_at", desc=True).execute()
        intentions = int_r.data or []
    except Exception:
        intentions = []

    # ── Simple score explanation (plain language) ────────────────────────────
    score_explanations = []
    if film.get("vote_average"):
        if quality_score >= 75:
            score_explanations.append(
                f"The original is a highly respected film ({film['vote_average']}/10 from "
                f"{film.get('vote_count', 0):,} voters). People still love it, so a remake "
                f"starts with a strong reputation.")
        elif quality_score >= 50:
            score_explanations.append(
                f"The original is a well-known film ({film['vote_average']}/10). Not a "
                f"masterpiece, but audiences remember it.")
        else:
            score_explanations.append(
                f"The original got mixed reviews ({film['vote_average']}/10). A remake "
                f"could fix what went wrong.")

    if film.get("release_year"):
        age = 2025 - int(film["release_year"])
        gen = "several generations have never seen it on a big screen" if age > 50 \
              else "a new generation has grown up since it came out"
        score_explanations.append(
            f"It is {age} years old — {gen}, which makes a modern version feel fresh.")

    if theme_score >= 60:
        score_explanations.append(
            "Its genres and themes match well with what audiences watch today, "
            "so a remake would feel relevant, not nostalgic.")
    elif theme_score >= 30:
        score_explanations.append(
            "Some of its themes still work today, others feel dated — a remake "
            "would need to modernize parts of the story.")
    else:
        score_explanations.append(
            "Its themes feel dated compared to today's films. A remake would have "
            "to reinvent the core idea to connect with modern audiences.")

    if extras and extras.get("remake_status") == "none":
        score_explanations.append(
            "No official remake was found in Wikidata, so this ground is still free.")
    elif extras and extras.get("remake_status") == "exists":
        score_explanations.append(
            "An official remake already exists — any new version would compete with it.")
    else:
        score_explanations.append(
            "We could not confirm whether a remake exists (Wikidata has no data), "
            "so this part stays 'unknown'.")

    return templates.TemplateResponse(
        request,
        "film_detail.html",
        {
            "film":           film,
            "extras":         extras,
            "actors":         actors,
            "quality_score":  quality_score,
            "age_score":      age_score,
            "theme_score":    theme_score,
            "comments":       comments,
            "reactions":      reactions,
            "user":           user,
            "intentions":     intentions,
            "explanations":   score_explanations,
        },
    )


# ── Search ────────────────────────────────────────────────────────────────────

@router.get("/search", response_class=HTMLResponse)
async def search(
    request:   Request,
    q:         Optional[str] = Query(default=""),
    genre:     Optional[str] = Query(default=""),
    year_from: Optional[int] = Query(default=None),
    year_to:   Optional[int] = Query(default=None),
    page:      int           = Query(default=1, ge=1),
):
    base = supabase_public.table("films").select(
        "tmdb_id, title, release_year, poster_path, vote_average",
        count="exact",
    )
    if q:
        base = base.ilike("title", f"%{q}%")
    if genre:
        base = base.contains("genres", _json.dumps([{"name": genre}]))
    if year_from:
        base = base.gte("release_year", year_from)
    if year_to:
        base = base.lte("release_year", year_to)

    base   = base.order("vote_average", desc=True)
    offset = (page - 1) * PER_PAGE
    result = base.range(offset, offset + PER_PAGE - 1).execute()

    total       = result.count or 0
    total_pages = max(1, math.ceil(total / PER_PAGE))

    return templates.TemplateResponse(
        request,
        "search.html",
        {
            "films":          result.data or [],
            "query":          q,
            "selected_genre": genre,
            "year_from":      year_from,
            "year_to":        year_to,
            "page":           page,
            "per_page":       PER_PAGE,
            "total":          total,
            "total_pages":    total_pages,
            "genres":         sorted(KNOWN_GENRES),
            "search_query":   q,
        },
    )


# ── Category (see all) ────────────────────────────────────────────────────────

@router.get("/category/{slug}", response_class=HTMLResponse)
async def category(
    request: Request,
    slug:    str,
    page:    int = Query(default=1, ge=1),
):
    query, label = _build_counted_query(slug)
    if query is None:
        return HTMLResponse(
            "<h2 style='color:white;padding:4rem'>Category not found.</h2>",
            status_code=404,
        )

    offset = (page - 1) * PER_PAGE
    result = query.range(offset, offset + PER_PAGE - 1).execute()

    total       = result.count or 0
    total_pages = max(1, math.ceil(total / PER_PAGE))

    return templates.TemplateResponse(
        request,
        "category.html",
        {
            "slug":        slug,
            "label":       label,
            "films":       result.data or [],
            "page":        page,
            "per_page":    PER_PAGE,
            "total":       total,
            "total_pages": total_pages,
        },
    )
