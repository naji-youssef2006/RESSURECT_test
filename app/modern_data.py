"""
Modern films (2000-2025) used ONLY by the Crew Simulation and the replacement ideas,
so modern actors and crew can be picked. Filled by scripts/import_modern_films.py.
Same fields as the films table. The site catalogue (pre-2000 classics) is not changed.
"""
import json
import os

_PATH = os.path.join(os.path.dirname(__file__), "data", "modern_films.json")
_rows = None


def modern_rows():
    """List of film rows, or [] if the file does not exist yet."""
    global _rows
    if _rows is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _rows = json.load(f)
        except (OSError, ValueError):
            _rows = []
    return _rows


_LANG_PATH = os.path.join(os.path.dirname(__file__), "data", "film_languages.json")
_langs = None


def film_languages():
    """{film_id (int): original language code}, filled by scripts/fetch_languages.py."""
    global _langs
    if _langs is None:
        try:
            with open(_LANG_PATH, encoding="utf-8") as f:
                _langs = {int(k): v for k, v in json.load(f).items()}
        except (OSError, ValueError):
            _langs = {}
    return _langs
