"""
Task 7 — FastAPI application entry point.
Run with: uvicorn app.main:app --reload
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

load_dotenv()

from app.routers import films as films_router
from app.routers import social as social_router
from app.routers import auth as auth_router
from app.routers import replacements as replacements_router
from app.routers import simulate as simulate_router

app = FastAPI(title="Resurrect")

BASE_DIR = os.path.dirname(__file__)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

app.include_router(auth_router.router)
app.include_router(films_router.router)
app.include_router(social_router.router)
app.include_router(replacements_router.router)
app.include_router(simulate_router.router)
replacements_router.warm_up()
