import logging
from datetime import UTC, datetime
from urllib.parse import quote

from auth_gateway.models.auth import OIDCMethodModel

logger = logging.getLogger("uvicorn.error")
from auth_gateway.services.identity_service import is_email_allowed
from auth_gateway.services.oidc_service import OIDCLoginError
from auth_gateway.services.password_service import verify_user_password
from auth_gateway.services.challenge_service import CHALLENGE_COOKIE_NAME, revoke_challenge_cookie
from auth_gateway.services.policy_engine import evaluate_ip_access, extract_client_ip
from auth_gateway.services.resolver import URL_SAFE_CHARACTERS, normalize_host
from auth_gateway.services.session_details import describe_session
from auth_gateway.services.totp_service import verify_totp
from auth_gateway.web.dependencies import (
    build_challenge_url,
    build_external_url,
    challenge_is_valid,
    factor_method_metadata,
    get_application_security,
    get_effective_policy,
    get_oidc_method,
    get_or_create_csrf_token,
    get_runtime_config,
    get_session,
    get_session_factors,
    get_totp_method,
    login_metadata,
    resolve_context_from_request,
    set_csrf_cookie,
    session_is_allowed,
    validate_csrf,
)
from auth_gateway.limiter import check_login_limits, get_real_client_ip, record_login_failure
from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse

router = APIRouter()

LOGIN_USERNAME_COOKIE_NAME = "auth_gateway_login_user"
LOGIN_ERRORS = {
    "invalid_password": "Invalid username or password.",
    "invalid_totp": "Invalid verification code.",
}


def _render(request: Request, template_name: str, status_code: int = 200, **context):
    templates = request.app.state.templates
    base_context = {
        "external_path": request.app.state.settings.external_path,
    }
    base_context.update(context)
    response = templates.TemplateResponse(request, template_name, base_context, status_code=status_code)
    csrf_token = context.get("csrf_token")
    if csrf_token:
        set_csrf_cookie(request, response, csrf_token)
    return response


def _redirect_with_cookie(request: Request, destination: str, session) -> RedirectResponse:
    response = RedirectResponse(destination, status_code=303)
    _set_session_cookie(request, response, session)
    return response


def _continue_with_cookie(request: Request, destination: str, session) -> HTMLResponse:
    """
    Continue after a login that ends in a redirect from another site. Browsers do not send Strict cookies in that
    chain of redirects, so the page of the gateway starts a new navigation.
    """
    response = _render(request, "continue.html", destination=quote(destination, safe=URL_SAFE_CHARACTERS))
    response.headers["Cache-Control"] = "no-store"
    _set_session_cookie(request, response, session)
    return response


def _set_session_cookie(request: Request, response, session) -> None:
    request.app.state.session_snapshot.refresh()
    application, security = get_application_security(request)
    max_age = None
    if security.persistent_session:
        max_age = int((session.expires_at - datetime.now(UTC)).total_seconds())
    response.set_cookie(
        key=request.app.state.settings.cookie_name,
        value=session.session_id,
        max_age=max_age,
        httponly=True,
        secure=request.app.state.settings.secure_cookies,
        samesite="strict",
        path="/",
    )


def _oidc_error(request: Request, next_path: str, cancelled: bool = False):
    if cancelled:
        title, message = "Sign-in cancelled", "The sign-in was cancelled at the identity provider."
    else:
        title, message = "Sign-in failed", "The sign-in could not be completed with the identity provider. Please try again."
    return _render(
        request, "error.html", status_code=400 if cancelled else 502, title=title, message=message,
        retry_url=build_external_url(request, "/login/oidc/start", next=next_path),
    )


def _create_authenticated_session(request: Request, *, username=None, email=None, subject=None, groups=None, metadata=None, factors=None, expires_in_minutes=None):
    existing_session = get_session(request)
    if existing_session:
        request.app.state.session_service.delete_session(existing_session.session_id)
    return request.app.state.session_service.issue_session(
        username=username,
        email=email,
        subject=subject,
        groups=groups,
        metadata={**login_metadata(request, username), **(metadata or {})},
        add_factors=factors,
        expires_in_minutes=expires_in_minutes,
    )


def _failed_login_redirect(request: Request, login_route: str, next_path: str, error: str, username: str | None = None):
    """
    After a failed attempt the challenge must be solved again: the current challenge cookie is revoked and the
    browser goes through the challenge back to the form, which shows the error.
    """
    application, security = get_application_security(request)
    record_login_failure(request, application.id, security)
    revoke_challenge_cookie(request.cookies.get(CHALLENGE_COOKIE_NAME))
    if security.challenge_max_number:
        destination = build_challenge_url(request, login_route, next_path, error=error)
    else:
        destination = build_external_url(request, login_route, next=next_path, error=error)
    response = RedirectResponse(destination, status_code=303)
    response.delete_cookie(CHALLENGE_COOKIE_NAME, path="/")
    if username:
        # Kept out of the URL so the username does not end up in logs and browser history
        response.set_cookie(
            key=LOGIN_USERNAME_COOKIE_NAME,
            value=username,
            max_age=300,
            httponly=True,
            secure=request.app.state.settings.secure_cookies,
            samesite="strict",
            path="/",
        )
    return response


def _csrf_error(request: Request, next_path: str, application_name: str | None = None):
    return _render(
        request,
        "error.html",
        status_code=403,
        title="Invalid form submission",
        message="The form security token is missing or invalid. Please try again.",
        next=next_path,
        application_name=application_name,
        csrf_token=get_or_create_csrf_token(request),
    )


@router.get("/", response_class=HTMLResponse)
async def session_page(request: Request):
    session = get_session(request)
    if not session or not session.auth_factors:
        return RedirectResponse(build_external_url(request, "/login"), status_code=303)
    application, security = get_application_security(request)
    return _render(
        request,
        "session.html",
        session=session,
        details=describe_session(session, security),
        application_name=application.name,
        csrf_token=get_or_create_csrf_token(request),
    )


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, next: str = "/"):
    runtime_config = get_runtime_config(request)
    session = get_session(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)

    if effective_policy.mode == "error":
        return _render(request, "error.html", status_code=500, title="Configuration error", message=effective_policy.error_message or "A policy configuration error has been detected.")
    if effective_policy.mode == "deny":
        return _render(request, "error.html", status_code=403, title="Access denied", message="This route is blocked by policy.")
    if effective_policy.mode == "bypass":
        return RedirectResponse(context.destination, status_code=303)

    if session and session_is_allowed(session, effective_policy):
        current_factors = get_session_factors(session, effective_policy)
        if effective_policy.ip_method_names:
            client_ip = extract_client_ip(get_real_client_ip(request))
            if evaluate_ip_access(runtime_config, effective_policy, client_ip):
                current_factors.add("ip")
        missing_factors = [factor for factor in effective_policy.required_factors if factor not in current_factors]
        if not missing_factors:
            return RedirectResponse(context.destination, status_code=303)
        if missing_factors == ["totp"]:
            return RedirectResponse(build_external_url(request, "/login/totp", next=context.destination), status_code=303)
        if missing_factors == ["oidc"]:
            return RedirectResponse(build_external_url(request, "/login/oidc/start", next=context.destination), status_code=303)

    available_methods = []
    if effective_policy.password_method_names:
        available_methods.append("password")
    if effective_policy.oidc_method_names:
        available_methods.append("oidc")
    if effective_policy.totp_method_names and not effective_policy.password_method_names and not effective_policy.oidc_method_names:
        available_methods.append("totp")

    if available_methods == ["password"]:
        return RedirectResponse(build_external_url(request, "/login/password", next=context.destination), status_code=303)
    if available_methods == ["oidc"]:
        return RedirectResponse(build_external_url(request, "/login/oidc/start", next=context.destination), status_code=303)
    if available_methods == ["totp"]:
        return RedirectResponse(build_external_url(request, "/login/totp", next=context.destination), status_code=303)

    return _render(
        request,
        "login.html",
        next=context.destination,
        methods=available_methods,
        application_name=context.application.name,
        policy_name=context.policy_name,
    )


@router.get("/login/password", response_class=HTMLResponse)
async def login_password_page(request: Request, next: str = "/"):
    if not challenge_is_valid(request):
        return RedirectResponse(build_challenge_url(request, "/login/password", next), status_code=303)
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    if not effective_policy.password_method_names:
        return _render(request, "error.html", status_code=400, title="Password login unavailable", message="The selected policy does not require a password step.")
    response = _render(
        request,
        "login_password.html",
        next=next,
        application_name=context.application.name,
        error=LOGIN_ERRORS.get(request.query_params.get("error", "")),
        username=request.cookies.get(LOGIN_USERNAME_COOKIE_NAME, ""),
        csrf_token=get_or_create_csrf_token(request),
    )
    response.delete_cookie(LOGIN_USERNAME_COOKIE_NAME, path="/")
    return response


@router.post("/login/password")
async def login_password_submit(
    request: Request,
    next: str = Form("/"),
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(...),
):
    application, security = get_application_security(request)
    check_login_limits(request, application.id, security, "password")
    if not challenge_is_valid(request):
        return RedirectResponse(build_challenge_url(request, "/login/password", next), status_code=303)
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    try:
        validate_csrf(request, csrf_token)
    except HTTPException:
        return _csrf_error(request, next, context.application.name)
    user = verify_user_password(username, password, runtime_config.users)

    if not user:
        logger.warning("AUTH password failed for '%s' from %s (policy: %s)", username, get_real_client_ip(request), context.policy_name)
        return _failed_login_redirect(request, "/login/password", next, "invalid_password", username=username)
    if effective_policy.allowed_users and username not in effective_policy.allowed_users:
        logger.warning("AUTH password denied for '%s' from %s: not in allowed_users (policy: %s)", username, get_real_client_ip(request), context.policy_name)
        return _render(
            request,
            "login_password.html",
            status_code=403,
            next=next,
            application_name=context.application.name,
            error="This user is not allowed by the active policy.",
            csrf_token=get_or_create_csrf_token(request),
        )

    groups = [
        group_name
        for group_name, group in runtime_config.groups.items()
        if username in group.users
    ]
    session = _create_authenticated_session(
        request,
        username=username,
        email=user.email or None,
        groups=groups,
        factors=["password"],
        expires_in_minutes=security.session_duration_minutes,
    )

    if effective_policy.totp_method_names:
        logger.info("AUTH password ok for '%s' from %s, totp required (policy: %s)", username, get_real_client_ip(request), context.policy_name)
        return _redirect_with_cookie(request, build_external_url(request, "/login/totp", next=context.destination), session)
    logger.info("AUTH login ok for '%s' from %s (policy: %s)", username, get_real_client_ip(request), context.policy_name)
    return _redirect_with_cookie(request, context.destination, session)


@router.get("/login/totp", response_class=HTMLResponse)
async def login_totp_page(request: Request, next: str = "/"):
    if not challenge_is_valid(request):
        return RedirectResponse(build_challenge_url(request, "/login/totp", next), status_code=303)
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    if not effective_policy.totp_method_names:
        return _render(request, "error.html", status_code=400, title="TOTP unavailable", message="The selected policy does not require a TOTP step.")
    if effective_policy.password_method_names:
        session = get_session(request)
        if not session or "password" not in session.auth_factors:
            return RedirectResponse(build_external_url(request, "/login/password", next=next), status_code=303)
    return _render(
        request,
        "login_totp.html",
        next=next,
        application_name=context.application.name,
        error=LOGIN_ERRORS.get(request.query_params.get("error", "")),
        csrf_token=get_or_create_csrf_token(request),
    )


@router.post("/login/totp")
async def login_totp_submit(request: Request, next: str = Form("/"), token: str = Form(...), csrf_token: str = Form(...)):
    application, security = get_application_security(request)
    check_login_limits(request, application.id, security, "totp")
    if not challenge_is_valid(request):
        return RedirectResponse(build_challenge_url(request, "/login/totp", next), status_code=303)
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    session = get_session(request)
    try:
        validate_csrf(request, csrf_token)
    except HTTPException:
        return _csrf_error(request, next, context.application.name)

    if effective_policy.password_method_names and (not session or "password" not in session.auth_factors):
        return RedirectResponse(build_external_url(request, "/login/password", next=next), status_code=303)
    if effective_policy.oidc_method_names and "oidc" not in get_session_factors(session, effective_policy):
        return RedirectResponse(build_external_url(request, "/login/oidc/start", next=next), status_code=303)

    method_name, method = get_totp_method(runtime_config, effective_policy)
    if not method_name or not method:
        return _render(request, "error.html", status_code=400, title="TOTP configuration missing", message="No usable TOTP method is configured for this policy.")

    secret = method.totp_secret or ""
    if session and session.username:
        user = runtime_config.users.get(session.username)
        if user and user.totp_secret:
            secret = user.totp_secret

    if not verify_totp(secret, token):
        logger.warning("AUTH totp failed for '%s' from %s (policy: %s)", (session.username or session.email) if session else "?", get_real_client_ip(request), context.policy_name)
        return _failed_login_redirect(request, "/login/totp", next, "invalid_totp")

    session_service = request.app.state.session_service
    refreshed_session = session_service.issue_session(
        existing_session=session,
        add_factors=["totp"],
        # Without a password or OIDC step (TOTP only), the session starts here
        metadata={**({} if session else login_metadata(request)), **factor_method_metadata(session, "totp", method_name)},
        expires_in_minutes=security.session_duration_minutes,
    )
    logger.info("AUTH login ok for '%s' from %s via %s (policy: %s)", refreshed_session.username or refreshed_session.email, get_real_client_ip(request), "+".join(refreshed_session.auth_factors), context.policy_name)
    return _redirect_with_cookie(request, context.destination, refreshed_session)


@router.get("/login/oidc/start")
async def login_oidc_start(request: Request, next: str = "/"):
    # Icons and background requests of a page without a session also end here. They must not use the login attempts nor
    # replace the login that is in progress in the browser.
    if request.headers.get("sec-fetch-mode", "navigate") != "navigate":
        return PlainTextResponse("Authentication required.", status_code=401)
    application, security = get_application_security(request)
    check_login_limits(request, application.id, security, "oidc_start")
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    method_name, method = get_oidc_method(runtime_config, effective_policy)
    if not method_name or not method:
        return _render(request, "error.html", status_code=400, title="OIDC unavailable", message="The selected policy does not require OIDC.")

    session_state = request.app.state.session_service.create_oidc_state(method_name, normalize_host(request.headers.get("host", "")), context.destination)
    redirect_uri = build_external_url(request, "/login/oidc/callback")
    try:
        return await request.app.state.oidc_service.build_authorization_redirect(
            request,
            method_name,
            method,
            redirect_uri,
            session_state.state,
            session_state.nonce,
        )
    except OIDCLoginError:
        return _oidc_error(request, context.destination)


@router.get("/login/oidc/callback")
async def login_oidc_callback(request: Request, state: str = ""):
    application, security = get_application_security(request)
    check_login_limits(request, application.id, security, "oidc_callback")
    runtime_config = get_runtime_config(request)
    oidc_state = request.app.state.session_service.consume_oidc_state(state)
    if not oidc_state:
        return _render(request, "error.html", status_code=400, title="Invalid OIDC state", message="The OIDC login state is missing or expired.", retry_url=build_external_url(request, "/login"))

    callback_host = normalize_host(request.headers.get("host", ""))
    if oidc_state.host != callback_host:
        logger.warning("OIDC callback host mismatch: expected '%s', got '%s'", oidc_state.host, callback_host)
        return _render(request, "error.html", status_code=400, title="OIDC callback host mismatch", message="The OIDC callback host does not match the original request host.")

    context = resolve_context_from_request(request, runtime_config, oidc_state.next_url)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    method = runtime_config.auth_methods.get(oidc_state.method_name)
    if not isinstance(method, OIDCMethodModel):
        return _render(request, "error.html", status_code=400, title="OIDC configuration missing", message="The referenced OIDC method is no longer available.")

    try:
        identity = await request.app.state.oidc_service.finish_callback(request, oidc_state.method_name, method)
    except OIDCLoginError as error:
        return _oidc_error(request, context.destination, cancelled=error.cancelled)
    if not is_email_allowed(method, identity.email):
        logger.warning("AUTH oidc denied for '%s' from %s: not allowed by method '%s' (policy: %s)", identity.email or "no verified email", get_real_client_ip(request), oidc_state.method_name, context.policy_name)
        return _render(request, "error.html", status_code=403, title="OIDC access denied", message="This account is not allowed to access the application.")

    session = _create_authenticated_session(
        request,
        email=identity.email,
        subject=identity.subject,
        metadata={"oidc_claims": identity.claims, **factor_method_metadata(None, "oidc", oidc_state.method_name)},
        factors=["oidc"],
        expires_in_minutes=security.session_duration_minutes,
    )
    if effective_policy.totp_method_names:
        logger.info("AUTH oidc ok for '%s' from %s, totp required (policy: %s)", identity.email, get_real_client_ip(request), context.policy_name)
        return _continue_with_cookie(request, build_external_url(request, "/login/totp", next=context.destination), session)
    logger.info("AUTH login ok for '%s' from %s via oidc (policy: %s)", identity.email, get_real_client_ip(request), context.policy_name)
    return _continue_with_cookie(request, context.destination, session)


def _safe_redirect_path(url: str | None) -> str:
    """Accept only relative paths to prevent open redirects, including protocol-relative URLs."""
    if not url:
        return "/"
    from urllib.parse import urlsplit
    path = urlsplit(url).path or "/"
    return path if path.startswith("/") else "/"


def _do_logout(request: Request, next_url: str = "/") -> RedirectResponse:
    session_cookie = request.cookies.get(request.app.state.settings.cookie_name)
    session = request.app.state.session_service.get_session(session_cookie)
    request.app.state.session_service.delete_session(session_cookie)
    request.app.state.session_snapshot.refresh()
    if session:
        logger.info("AUTH logout for '%s'", session.username or session.email or "unknown")
    response = RedirectResponse(_safe_redirect_path(next_url), status_code=303)
    response.delete_cookie(request.app.state.settings.cookie_name, path="/")
    return response


@router.get("/logout")
async def logout_get(request: Request):
    # A link must not be able to end the session: the session page asks for the confirmation (POST with CSRF)
    return RedirectResponse(build_external_url(request, "/"), status_code=303)


@router.post("/logout")
async def logout_post(request: Request, next: str = Form("/"), csrf_token: str = Form(...)):
    try:
        validate_csrf(request, csrf_token)
    except HTTPException:
        return _csrf_error(request, next)
    return _do_logout(request, next)
