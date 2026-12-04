"""
Task 1 — Central config file.
Change these two values to adjust the film catalog without touching any other file.
"""

# Import films released strictly before this year
CLASSIC_BEFORE_YEAR: int = 2000

# Skip films with fewer votes than this on TMDB
MIN_VOTE_COUNT: int = 500

# Modern films batch for theme baseline
MODERN_FILMS_YEAR_FROM:  int = 2021
MODERN_FILMS_YEAR_TO:    int = 2024
MODERN_FILMS_BATCH_SIZE: int = 50
MODERN_FILMS_MIN_VOTES:  int = 200

# Modern films for the Crew Simulation (modern actors and crew, e.g. Tom Holland).
# Stored in app/data/modern_films.json; the site catalogue stays pre-2000.
MODERN_SIM_FROM_YEAR: int = 2000
MODERN_SIM_TO_YEAR:   int = 2025
MODERN_SIM_MIN_VOTES: int = 1000
MODERN_SIM_LIMIT:     int = 2000
# Extra people from non-English film industries (so an Indian film gets Indian suggestions)
MODERN_EXTRA_LANGS:     list = ["hi", "ta", "te", "ko", "fr", "es", "ja"]
MODERN_EXTRA_PER_LANG:  int = 100
MODERN_EXTRA_MIN_VOTES: int = 150
