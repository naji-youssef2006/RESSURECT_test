"""
Replacement ideas: click a member of the original film (actor, director, crew)
and get people who could replace them. Uses only data already in our database.
GET /api/replacements?film_id=&type=actor|crew&name=&job=
"""
import threading
from collections import defaultdict

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from app.db import supabase_public
from app.people_photos import photo_url

router = APIRouter()

_lock = threading.Lock()
_index = None          # built once, kept in memory
_cache = {}            # (film_id, type, name, job) -> result


def _fetch_all(cols):
    rows, off = [], 0
    while True:
        chunk = (supabase_public.table("films").select(cols)
                 .range(off, off + 999).execute().data or [])
        rows.extend(chunk)
        if len(chunk) < 1000:
            break
        off += 1000
    return rows


def _build_index():
    films = _fetch_all("tmdb_id,title,release_year,genres,cast_top15,crew_key,director,director_tmdb_id")
    people = defaultdict(list)      # (kind, job, name) -> [film dicts]
    members = defaultdict(set)      # film_id -> {(kind, job, name)}
    person_ids = {}                 # (kind, job, name) -> TMDB person id (for the photo)
    for f in films:
        g = frozenset(x["name"] for x in (f.get("genres") or []))
        info = {"id": f["tmdb_id"], "title": f["title"], "year": f.get("release_year"), "g": g}
        keys = []
        for a in (f.get("cast_top15") or []):
            if a.get("name"):
                keys.append((("actor", "", a["name"]), a.get("tmdb_person_id")))
        if f.get("director"):
            keys.append((("crew", "Director", f["director"]), f.get("director_tmdb_id")))
        for p in (f.get("crew_key") or []):
            if p.get("name") and p.get("job"):
                keys.append((("crew", p["job"], p["name"]), p.get("tmdb_person_id")))
        for k, pid in keys:
            people[k].append(info)
            members[f["tmdb_id"]].add(k)
            if pid and k not in person_ids:
                person_ids[k] = pid
    return {"people": people, "members": members, "ids": person_ids}


def get_index():
    global _index
    if _index is None:
        with _lock:
            if _index is None:
                _index = _build_index()
    return _index


def warm_up():
    """Build the index in the background so the first click is fast."""
    threading.Thread(target=get_index, daemon=True).start()


def _years(films):
    ys = [f["year"] for f in films if f["year"]]
    return (min(ys), max(ys)) if ys else (0, 0)


def find_replacements(film_id, kind, name, job):
    idx = get_index()
    people, members = idx["people"], idx["members"]

    key = (kind, "" if kind == "actor" else job, name)
    target_films = people.get(key)
    if not target_films:
        return []

    # genres that characterise the target's work
    counts = defaultdict(int)
    for f in target_films:
        for g in f["g"]:
            counts[g] += 1
    ranked = sorted(counts.items(), key=lambda x: -x[1])
    t_genres = {g for g, _ in ranked[:3]}
    t_first, t_last = _years(target_films)
    in_this_film = members.get(film_id, set())

    def collect(require_later):
        out = []
        for ckey, cfilms in people.items():
            if ckey[0] != kind or ckey[1] != key[1] or ckey == key or ckey in in_this_film:
                continue
            c_first, c_last = _years(cfilms)
            if c_last < 1995:                       # keep people still working recently
                continue
            if require_later and c_first <= t_first:  # must have started after the original
                continue
            matched = [f for f in cfilms if f["g"] & t_genres]
            if len(matched) < 2:
                continue
            score = len(matched) * 2 + sum(len(f["g"] & t_genres) for f in matched) + (c_last - 1990) / 10
            out.append((score, ckey, matched, c_first, c_last))
        out.sort(key=lambda x: -x[0])
        return out[:6]

    found = collect(True)
    later = True
    if len(found) < 3:
        found = collect(False)
        later = False

    results = []
    for score, ckey, matched, c_first, c_last in found:
        titles = ", ".join(f"{m['title']} ({m['year']})" for m in matched[:3])
        role = "Acted" if kind == "actor" else f"Worked as {ckey[1]}"
        why = (f"{role} in {titles}. Same genres as {name}'s work ({', '.join(sorted(t_genres))}). "
               + (f"Started later (first film {c_first} vs {t_first})." if later
                  else f"Still active (latest film {c_last})."))
        results.append({"name": ckey[2], "why": why,
                        "photo": photo_url(idx["ids"].get(ckey))})
    return results


@router.get("/api/replacements")
async def replacements(film_id: int = Query(...), type: str = Query(...),
                       name: str = Query(...), job: str = Query(default="")):
    if type not in ("actor", "crew"):
        return JSONResponse({"replacements": []}, status_code=400)
    ck = (film_id, type, name, job)
    if ck not in _cache:
        _cache[ck] = find_replacements(film_id, type, name, job)
    return JSONResponse({"replacements": _cache[ck]})
