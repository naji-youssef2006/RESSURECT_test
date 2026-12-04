"""
Crew Simulation API. The maths is in app/simulation.py; this file only loads the data
once, checks the input and returns JSON.

GET  /api/people/search?q=&role=   -> up to 10 people for the "+ Other" picker
POST /api/simulate                 -> {"film_id": int, "crew": [{person_id, role, character?}]}
"""
import heapq
import threading

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app import simulation as sim
from app.db import supabase_public
from app.people_photos import photo_url
from app.modern_data import modern_rows, film_languages

router = APIRouter()

SEARCH_LIMIT = 10
CHARACTER_MAX = 40
FILM_COLUMNS = ("tmdb_id,title,release_year,vote_average,genres,"
                "director,director_tmdb_id,cast_top15,crew_key")

_lock = threading.Lock()
_data = None   # the dataset, built once and kept in memory


# ---------------------------------------------------------------- data ----
def load_dataset():
    """Read all films from the database (1000 rows per request) and build the dataset."""
    rows, offset = [], 0
    while True:
        chunk = (supabase_public.table("films").select(FILM_COLUMNS)
                 .range(offset, offset + 999).execute().data or [])
        rows.extend(chunk)
        if len(chunk) < 1000:
            break
        offset += 1000
    known = {r["tmdb_id"] for r in rows}
    rows += [r for r in modern_rows() if r["tmdb_id"] not in known]   # modern films 2000-2025
    return sim.build_dataset(rows, film_languages())


def get_data():
    global _data
    if _data is None:
        with _lock:
            if _data is None:
                _data = load_dataset()
    return _data


def _names(data):
    """(person_id, lower-case name) list, built once and stored inside the dataset."""
    if "_names" not in data:
        data["_names"] = [(pid, p["name"].casefold()) for pid, p in data["people"].items()]
    return data["_names"]


def _error(message, status=400):
    return JSONResponse({"error": message}, status_code=status)


def _clean_character(value):
    """Optional character name: display only, never used in any score."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Character must be text.")
    text = "".join(ch for ch in value if ch.isprintable()).strip()
    if len(text) > CHARACTER_MAX:
        raise ValueError(f"Character names are limited to {CHARACTER_MAX} characters.")
    return text or None


# -------------------------------------------------------------- search ----
@router.get("/api/people/search")
def people_search(q: str = Query(default=""), role: str = Query(default="")):
    if role not in sim.ROLES:
        return _error("Unknown role.")
    needle = q.strip().casefold()
    if not needle:
        return JSONResponse({"people": []})
    try:
        data = get_data()
    except Exception:
        return _error("Film data is unavailable right now. Please try again.", 503)

    hits = []
    for pid, name_cf in _names(data):
        pos = name_cf.find(needle)
        if pos < 0:
            continue
        n = len(data["people"][pid]["roles"].get(role, ()))
        # people who worked in this role first, then names starting with the text, then most films
        hits.append((0 if n else 1, 0 if pos == 0 else 1, -n, name_cf, pid))

    people = []
    for _, _, neg_n, _, pid in heapq.nsmallest(SEARCH_LIMIT, hits):
        n = -neg_n
        people.append({
            "person_id": pid, "name": data["people"][pid]["name"],
            "photo": photo_url(pid) or None,
            "n_films": n, "reliability": sim.reliability_label(n),
        })
    return JSONResponse({"people": people})


# ------------------------------------------------------------ simulate ----
@router.post("/api/simulate")
async def api_simulate(request: Request):
    try:
        body = await request.json()
    except Exception:
        return _error("Send a JSON body.")
    if not isinstance(body, dict):
        return _error("Send a JSON object with a crew.")
    crew, film_id = body.get("crew"), body.get("film_id")

    try:
        data = get_data()
    except Exception:
        return _error("Film data is unavailable right now. Please try again.", 503)

    # the film being remade gives the genres for the genre fit
    genres, film = set(), None
    if film_id is not None:
        try:
            film_id = int(film_id)
        except (TypeError, ValueError):
            return _error("film_id must be a number.")
        if film_id not in data["ratings"]:
            return _error("Unknown film.")
        genres = sim.genres_of(data, film_id)
        film = {"film_id": film_id, "title": data["titles"][film_id]}

    try:
        sim.validate_crew(crew, data)                     # duplicates, size, unknown ids
        characters = {}
        for item in crew:
            text = _clean_character(item.get("character"))
            if text and item["role"] == "Actor":
                characters[int(item["person_id"])] = text
        result = sim.simulate(crew, data, genres)
    except ValueError as e:
        return _error(str(e))

    for d in result["people_details"]:                    # echo only; scores never use it
        d["character"] = characters.get(d["person_id"])
    result["film"] = film
    result["film_genres"] = sorted(genres)
    return JSONResponse(result)


@router.post("/api/suggest-crew")
async def api_suggest_crew(request: Request):
    """{"film_id": int, "slots": [{"role": str, "person_id": int or null}]}
    Slots with a person_id are locked; only empty slots are filled. Never runs the simulation."""
    try:
        body = await request.json()
    except Exception:
        return _error("Send a JSON body.")
    if not isinstance(body, dict):
        return _error("Send a JSON object with film_id and slots.")
    try:
        data = get_data()
    except Exception:
        return _error("Film data is unavailable right now. Please try again.", 503)
    try:
        film_id = int(body.get("film_id"))
    except (TypeError, ValueError):
        return _error("film_id is required.")
    if film_id not in data["ratings"]:
        return _error("Unknown film.")
    try:
        out = sim.suggest_crew(data, body.get("slots"), sim.genres_of(data, film_id), film_id)
    except ValueError as e:
        return _error(str(e))
    for c in out["crew"]:
        c["photo"] = (photo_url(c["person_id"]) or None) if c["person_id"] else None
    return JSONResponse(out)
