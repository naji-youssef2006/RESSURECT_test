"""
Minimal login — stores name/role in a cookie. No real auth.
"""
import os
from fastapi import APIRouter, Request, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import jinja2 as _jinja2, json

router = APIRouter()
BASE_DIR  = os.path.dirname(os.path.dirname(__file__))
_env      = _jinja2.Environment(loader=_jinja2.FileSystemLoader(
              os.path.join(BASE_DIR, "templates")), autoescape=True, cache_size=0)
templates = Jinja2Templates(env=_env)

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if request.cookies.get("user"):
        return RedirectResponse("/")
    return templates.TemplateResponse(request, "login.html", {})

@router.post("/login")
async def login_post(
    request:   Request,
    firstname: str = Form(...),
    lastname:  str = Form(...),
    email:     str = Form(...),
    password:  str = Form(...),
    role:      str = Form(...),
):
    user = json.dumps({
        "name": f"{firstname.strip()} {lastname.strip()}",
        "email": email.strip(),
        "role": role if role in ("cinephile","creator") else "cinephile",
    })
    resp = RedirectResponse("/", status_code=303)
    # Behind Vercel's proxy the request is HTTPS: mark the cookie Secure there.
    secure = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    resp.set_cookie("user", user, max_age=60*60*24*7, httponly=False,
                    samesite="lax", secure=secure)
    return resp

@router.get("/logout")
async def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("user")
    return resp
