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
from app.simulation import reliability_label
from app.modern_data import modern_rows, film_languages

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
    films += modern_rows()          # modern films (2000-2025): modern people can be suggested
    people = defaultdict(list)      # (kind, job, name) -> [film dicts]
    members = defaultdict(set)      # film_id -> {(kind, job, name)}
    person_ids = {}                 # (kind, job, name) -> TMDB person id (for the photo)
    for f in films:
        g = frozenset(x["name"] for x in (f.get("genres") or []))
        info = {"id": f["tmdb_id"], "title": f.get("title") or "a modern film",
                "year": f.get("release_year"), "g": g}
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
    # films made by the original team: people who worked on them are from the same industry
    network = {f["id"] for k in in_this_film for f in people.get(k, ())}
    langs = film_languages()
    film_lang = langs.get(film_id)

    def main_lang(films):
        count = {}
        for f in films:
            if langs.get(f["id"]):
                count[langs[f["id"]]] = count.get(langs[f["id"]], 0) + 1
        return max(count, key=lambda k: (count[k], k)) if count else None

    def collect(require_later):
        out = []
        for ckey, cfilms in people.items():
            if ckey[0] != kind or ckey[1] != key[1] or ckey == key or ckey in in_this_film:
                continue
            c_first, c_last = _years(cfilms)
            local = bool(film_lang) and film_lang != "en" and main_lang(cfilms) == film_lang
            if c_last < 1995 and not local:          # keep people still working recently
                continue
            if require_later and c_first <= t_first:  # must have started after the original
                continue
            same = bool(film_lang) and main_lang(cfilms) == film_lang
            matched = [f for f in cfilms if f["g"] & t_genres]
            # non-English film: someone from the same film industry needs only 1 matching film
            if len(matched) < (1 if same and film_lang != "en" else 2):
                continue
            links = sum(1 for f in cfilms if f["id"] in network)
            score = (len(matched) * 2 + sum(len(f["g"] & t_genres) for f in matched)
                     + (c_last - 1990) / 10 + 8 * min(links, 3)   # close to the original team
                     + (100 if same else 0))                      # same language / industry first
            out.append((score, ckey, matched, c_first, c_last, len(cfilms)))
        out.sort(key=lambda x: -x[0])
        return out[:6]

    found = collect(True)
    later = True
    if len(found) < 3:
        found = collect(False)
        later = False

    results = []
    for score, ckey, matched, c_first, c_last, n_total in found:
        titles = ", ".join(f"{m['title']} ({m['year']})" for m in matched[:3])
        role = "Acted" if kind == "actor" else f"Worked as {ckey[1]}"
        why = (f"{role} in {titles}. Same genres as {name}'s work ({', '.join(sorted(t_genres))}). "
               + (f"Started later (first film {c_first} vs {t_first})." if later
                  else f"Still active (latest film {c_last})."))
        pid = idx["ids"].get(ckey)
        results.append({"name": ckey[2], "why": why,
                        "photo": photo_url(pid),
                        "person_id": pid,       # added for the Crew Simulation picker
                        "n_films": n_total,     # films in this role (same count the simulation uses)
                        "reliability": reliability_label(n_total)})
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
