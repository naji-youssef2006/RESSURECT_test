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
