"""
Person photos. Only the TMDB path is stored (app/data/people_photos.json);
the full image URL is built when the page is shown, like for film posters.
"""
import json
import os

_PATH = os.path.join(os.path.dirname(__file__), "data", "people_photos.json")
_photos = None
_BASE = "https://image.tmdb.org/t/p/w185"


def _load():
    global _photos
    if _photos is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _photos = json.load(f).get("photos", {})
        except Exception:
            _photos = {}
    return _photos


def photo_url(person_id):
    """Full image URL for a TMDB person id, or '' if we have no photo."""
    if not person_id:
        return ""
    p = _load().get(str(person_id))
    return f"{_BASE}{p}" if p else ""
