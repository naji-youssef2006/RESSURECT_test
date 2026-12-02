"""
Feature 3+4 — reactions, comments, intentions (co-creation wall).
"""
import os, json
from fastapi import APIRouter, Request, Form
from fastapi.responses import JSONResponse, RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
import jinja2 as _jinja2

from app.db import supabase_public, supabase_admin

router    = APIRouter()
BASE_DIR  = os.path.dirname(os.path.dirname(__file__))
_env      = _jinja2.Environment(loader=_jinja2.FileSystemLoader(
              os.path.join(BASE_DIR, "templates")), autoescape=True, cache_size=0)
templates = Jinja2Templates(env=_env)

REACT_EMOJI = {"heart":"❤️","like":"👍","dislike":"👎","fire":"🔥","wow":"😮"}

def _user(request: Request):
    raw = request.cookies.get("user")
    if not raw: return None
    try: return json.loads(raw)
    except: return None


# ── Reactions ────────────────────────────────────────────────────────────────
@router.post("/film/{tmdb_id}/react/{reaction}")
async def react(tmdb_id: int, reaction: str):
    if reaction not in REACT_EMOJI:
        return JSONResponse({"error":"bad reaction"}, status_code=400)
    r = (supabase_admin.table("reactions")
         .select("count").eq("tmdb_id",tmdb_id).eq("reaction",reaction).limit(1).execute())
    new_count = (r.data[0]["count"]+1) if r.data else 1
    supabase_admin.table("reactions").upsert(
        {"tmdb_id":tmdb_id,"reaction":reaction,"count":new_count},
        on_conflict="tmdb_id,reaction").execute()
    return JSONResponse({"reaction":reaction,"count":new_count,"emoji":REACT_EMOJI[reaction]})


# ── Simple comments ──────────────────────────────────────────────────────────
@router.post("/film/{tmdb_id}/comment")
async def post_comment(request: Request, tmdb_id: int,
                       author: str = Form(...), body: str = Form(...)):
    u = _user(request)
    name = u["name"] if u else (author or "Anonymous").strip()[:50] or "Anonymous"
    body = (body or "").strip()[:1000]
    if body:
        supabase_admin.table("comments").insert(
            {"tmdb_id":tmdb_id,"author":name,"body":body}).execute()
    return RedirectResponse(f"/film/{tmdb_id}#comments", status_code=303)


# ── Intentions (co-creation wall) ────────────────────────────────────────────
@router.post("/film/{tmdb_id}/intention")
async def post_intention(request: Request, tmdb_id: int,
                         title: str = Form(...), body: str = Form(...)):
    u = _user(request)
    if not u or u.get("role") != "creator":
        return RedirectResponse(f"/film/{tmdb_id}#cocreate", status_code=303)
    try:
        supabase_admin.table("intentions").insert({
            "tmdb_id": tmdb_id,
            "author":  u["name"],
            "role":    u["role"],
            "title":   title.strip()[:120],
            "body":    body.strip()[:2000],
        }).execute()
    except Exception as e:
        return HTMLResponse(
            f"<h2 style='color:white;padding:2rem'>Table not ready.<br>"
            f"Please run supabase/schema_feature4.sql in Supabase SQL Editor first.</h2>"
            f"<a href='/film/{tmdb_id}' style='color:#2f6fd8;padding:2rem;display:block'>← Back</a>",
            status_code=500)
    return RedirectResponse(f"/film/{tmdb_id}#cocreate", status_code=303)


@router.post("/intention/{intention_id}/comment")
async def post_intention_comment(request: Request, intention_id: int,
                                  body: str = Form(...)):
    u = _user(request)
    name = u["name"] if u else "Anonymous"
    role = u["role"] if u else "cinephile"
    body = (body or "").strip()[:1000]
    if body:
        try:
            supabase_admin.table("intention_comments").insert({
                "intention_id": intention_id,
                "author": name, "role": role, "body": body,
            }).execute()
        except Exception:
            pass
    return RedirectResponse(f"/intention/{intention_id}#comments", status_code=303)


@router.get("/intention/{intention_id}", response_class=HTMLResponse)
async def intention_page(request: Request, intention_id: int):
    try:
        r = supabase_public.table("intentions").select("*").eq("id",intention_id).limit(1).execute()
    except Exception:
        r = None
    if not r or not r.data:
        return HTMLResponse("<h2 style='color:white;padding:2rem'>Not found.</h2>", status_code=404)
    intention = r.data[0]
    try:
        cr = supabase_public.table("intention_comments").select("*")\
             .eq("intention_id",intention_id).order("created_at").execute()
        icomments = cr.data or []
    except Exception:
        icomments = []
    film_r = supabase_public.table("films").select("title,tmdb_id")\
             .eq("tmdb_id",intention["tmdb_id"]).limit(1).execute()
    film = film_r.data[0] if film_r.data else {}
    return templates.TemplateResponse(request, "intention.html", {
        "intention": intention,
        "icomments": icomments,
        "film":      film,
        "user":      _user(request),
    })
