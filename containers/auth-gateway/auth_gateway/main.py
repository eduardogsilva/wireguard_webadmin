import asyncio
import hashlib
import logging
import math
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from auth_gateway.config_loader import RuntimeConfigStore
from auth_gateway.limiter import LoginLimitExceeded, get_real_client_ip
from auth_gateway.services.email_code_service import EmailCodeService
from auth_gateway.services.oidc_service import OIDCService
from auth_gateway.services.restriction_snapshot import RestrictionSnapshot
from auth_gateway.services.session_service import SessionService
from auth_gateway.services.session_snapshot import SNAPSHOT_INTERVAL_SECONDS, SessionSnapshot
from auth_gateway.settings import settings
from auth_gateway.storage.sqlite import SQLiteStorage
from auth_gateway.web.auth_routes import router as auth_router
from auth_gateway.web.challenge_routes import router as challenge_router
from auth_gateway.web.dependencies import ClientBlocked, refuse_blocked_client
from auth_gateway.web.login_routes import router as login_router

BASE_DIR = Path(__file__).resolve().parent
_access_logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    storage = SQLiteStorage(settings.database_path)
    app.state.settings = settings
    app.state.config_store = RuntimeConfigStore(settings.config_dir)
    app.state.session_service = SessionService(storage, settings.session_default_minutes, settings.oidc_state_ttl_minutes)
    app.state.oidc_service = OIDCService()
    app.state.email_code_service = EmailCodeService(storage)
    app.state.templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
    app.state.session_snapshot = SessionSnapshot(storage, app.state.config_store, settings.config_dir / "state" / "sessions.json")
    app.state.restriction_snapshot = RestrictionSnapshot(app.state.config_store, settings.config_dir / "state" / "restrictions.json")
    snapshot_tasks = [
        asyncio.create_task(_refresh_snapshot(snapshot))
        for snapshot in (app.state.session_snapshot, app.state.restriction_snapshot)
    ]
    yield
    for snapshot_task in snapshot_tasks:
        snapshot_task.cancel()


async def _refresh_snapshot(snapshot: SessionSnapshot | RestrictionSnapshot):
    # Sessions and restrictions also end without a request (expiration, revocation, release)
    while True:
        try:
            await asyncio.to_thread(snapshot.refresh)
        except Exception as error:
            _access_logger.warning("%s failed: %s", type(snapshot).__name__, error)
        await asyncio.sleep(SNAPSHOT_INTERVAL_SECONDS)


app = FastAPI(
    title="Auth Gateway",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


async def _rate_limit_handler(request: Request, exc: LoginLimitExceeded) -> HTMLResponse:
    username = None
    try:
        form = await request.form()
        username = form.get("username")
    except Exception:
        pass
    client = get_real_client_ip(request)
    if username:
        _access_logger.warning("AUTH rate limit exceeded for '%s' on %s from %s", username, request.url.path, client)
    else:
        _access_logger.warning("AUTH rate limit exceeded on %s from %s", request.url.path, client)

    templates = request.app.state.templates
    external_path = request.app.state.settings.external_path
    return templates.TemplateResponse(
        request,
        "ratelimit.html",
        {
            "external_path": external_path,
            "back_url": f"{external_path}{request.url.path}",
            "wait_minutes": math.ceil(exc.retry_after / 60),
        },
        status_code=429,
        headers={"Retry-After": str(exc.retry_after)},
    )


app.add_exception_handler(LoginLimitExceeded, _rate_limit_handler)


async def _client_blocked_handler(request: Request, exc: ClientBlocked) -> HTMLResponse:
    return request.app.state.templates.TemplateResponse(
        request,
        "error.html",
        {
            "external_path": request.app.state.settings.external_path,
            "title": "Access denied",
            "message": "Access from your network is temporarily blocked.",
        },
        status_code=403,
    )


app.add_exception_handler(ClientBlocked, _client_blocked_handler)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    is_challenge = request.url.path == "/challenge"
    script_src = "'self'" if is_challenge else "'none'"
    worker_src = "worker-src 'self' blob:; " if is_challenge else ""
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        f"default-src 'self'; script-src {script_src}; style-src 'self'; "
        f"img-src 'self' data:; {worker_src}frame-ancestors 'none'"
    )
    return response


@app.middleware("http")
async def access_log(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    if request.url.path == "/auth/check" and response.status_code == 200:
        return response
    ms = (time.monotonic() - start) * 1000
    client = get_real_client_ip(request)
    _access_logger.info('%s - "%s %s" %d (%.0fms)', client, request.method, request.url.path, response.status_code, ms)
    return response


# Only keeps the login in progress at the OIDC provider. SameSite=Lax because the provider sends the browser back from
# another site; the cookie of the authenticated session is a different one and stays Strict.
app.add_middleware(
    SessionMiddleware,
    secret_key=hashlib.sha256(f"oidc-login:{settings.challenge_secret}".encode()).hexdigest(),
    session_cookie="auth_gateway_oidc",
    max_age=settings.oidc_state_ttl_minutes * 60,
    path=settings.external_path,
    same_site="lax",
    https_only=settings.secure_cookies,
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.include_router(auth_router)
app.include_router(challenge_router, dependencies=[Depends(refuse_blocked_client)])
app.include_router(login_router, dependencies=[Depends(refuse_blocked_client)])


@app.get("/health")
async def healthcheck():
    return {"status": "ok"}
