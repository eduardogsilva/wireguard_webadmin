from urllib.parse import urlsplit

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from auth_gateway.limiter import get_challenge_max_number
from auth_gateway.services.challenge_service import (
    CHALLENGE_COOKIE_NAME,
    generate_altcha_challenge,
    generate_challenge_cookie,
    verify_altcha_solution,
)
from auth_gateway.web.dependencies import get_application_security

router = APIRouter()


def _safe_next(url: str | None, external_path: str) -> str:
    if not url:
        return f"{external_path}/login"
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return f"{external_path}/login"
    path = parts.path or "/"
    if not path.startswith("/"):
        return f"{external_path}/login"
    return f"{path}?{parts.query}" if parts.query else path


@router.get("/challenge", response_class=HTMLResponse)
async def challenge_page(request: Request, next: str = "/"):
    external_path = request.app.state.settings.external_path
    application, security = get_application_security(request)
    if not security.challenge_max_number:
        return RedirectResponse(_safe_next(next, external_path), status_code=303)
    return request.app.state.templates.TemplateResponse(
        request,
        "challenge.html",
        {"external_path": external_path, "next": next},
    )


@router.get("/challenge/data")
async def challenge_data(request: Request):
    hmac_key = request.app.state.settings.challenge_secret
    application, security = get_application_security(request)
    # Minimum of 1 for a page opened right before the verification was disabled
    max_number = max(1, get_challenge_max_number(request, application.id, security))
    challenge = generate_altcha_challenge(hmac_key, application.id, max_number)
    return JSONResponse(challenge)


@router.post("/challenge/verify")
async def challenge_verify(request: Request, next: str = Form("/"), altcha: str = Form(...)):
    hmac_key = request.app.state.settings.challenge_secret
    external_path = request.app.state.settings.external_path

    application, security = get_application_security(request)
    if not verify_altcha_solution(altcha, hmac_key, application.id):
        return request.app.state.templates.TemplateResponse(
            request,
            "challenge.html",
            {"external_path": external_path, "next": next, "error": True},
            status_code=400,
        )

    cookie_value = generate_challenge_cookie(hmac_key, application.id)
    safe_next = _safe_next(next, external_path)
    response = RedirectResponse(safe_next, status_code=303)
    response.set_cookie(
        key=CHALLENGE_COOKIE_NAME,
        value=cookie_value,
        httponly=True,
        secure=request.app.state.settings.secure_cookies,
        samesite="strict",
        path="/",
        max_age=300,
    )
    return response
