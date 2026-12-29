import logging
from datetime import UTC, datetime
from urllib.parse import quote

from auth_gateway.models.auth import OIDCMethodModel
from auth_gateway.models.routes import SecurityModel

logger = logging.getLogger("uvicorn.error")
from auth_gateway.services.email_code_service import CODE_TTL_MINUTES, normalize_email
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
    get_email_code_method,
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
EMAIL_CODE_COOKIE_NAME = "auth_gateway_email_code"
LOGIN_ERRORS = {
    "invalid_password": "Invalid username or password.",
    "invalid_totp": "Invalid verification code.",
    "invalid_email": "Enter a valid email address.",
    "invalid_code": "Invalid code.",
    "expired_code": "The code is no longer valid. Request a new one.",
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


def _restart_challenge(request: Request, login_route: str, next_path: str, error: str, security: SecurityModel) -> RedirectResponse:
    revoke_challenge_cookie(request.cookies.get(CHALLENGE_COOKIE_NAME))
    if security.challenge_max_number:
        destination = build_challenge_url(request, login_route, next_path, error=error)
    else:
        destination = build_external_url(request, login_route, next=next_path, error=error)
    response = RedirectResponse(destination, status_code=303)
    response.delete_cookie(CHALLENGE_COOKIE_NAME, path="/")
    return response


def _failed_login_redirect(request: Request, login_route: str, next_path: str, error: str, username: str | None = None):
    """
    After a failed attempt the challenge must be solved again: the current challenge cookie is revoked and the
    browser goes through the challenge back to the form, which shows the error.
    """
    application, security = get_application_security(request)
    record_login_failure(request, application.id, security)
    response = _restart_challenge(request, login_route, next_path, error, security)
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
        if missing_factors == ["email_code"]:
            return RedirectResponse(build_external_url(request, "/login/email", next=context.destination), status_code=303)

    available_methods = []
    if effective_policy.password_method_names:
        available_methods.append("password")
    if effective_policy.oidc_method_names:
        available_methods.append("oidc")
    if effective_policy.email_code_method_names:
        available_methods.append("email_code")
    if effective_policy.totp_method_names and not available_methods:
        available_methods.append("totp")

    if available_methods == ["password"]:
        return RedirectResponse(build_external_url(request, "/login/password", next=context.destination), status_code=303)
    if available_methods == ["oidc"]:
        return RedirectResponse(build_external_url(request, "/login/oidc/start", next=context.destination), status_code=303)
    if available_methods == ["email_code"]:
        return RedirectResponse(build_external_url(request, "/login/email", next=context.destination), status_code=303)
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
    if not user.is_available() or (
        effective_policy.allowed_groups and username not in effective_policy.allowed_users
    ):
        logger.warning("AUTH password denied for '%s' from %s: disabled, outside its dates or not in allowed_users (policy: %s)", username, get_real_client_ip(request), context.policy_name)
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
    if effective_policy.email_code_method_names and "email_code" not in get_session_factors(session, effective_policy):
        return RedirectResponse(build_external_url(request, "/login/email", next=next), status_code=303)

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


def _get_email_code(request: Request, application_id: str, method_name: str | None):
    """Code requested by this browser for the method, while it can still be used."""
    email_code = request.app.state.email_code_service.get_code(request.cookies.get(EMAIL_CODE_COOKIE_NAME), application_id)
    return email_code if email_code and email_code.method_name == method_name else None


def _email_login_unavailable(request: Request, method_name: str | None):
    if not method_name:
        return _render(request, "error.html", status_code=400, title="Email login unavailable", message="The selected policy does not require an email code.")
    if not get_runtime_config(request).email_settings:
        logger.error("AUTH email code unavailable: the email settings are disabled or incomplete")
        return _render(request, "error.html", status_code=503, title="Email login unavailable", message="The server cannot send emails. Contact the administrator.")
    return None


@router.get("/login/email", response_class=HTMLResponse)
async def login_email_page(request: Request, next: str = "/"):
    if not challenge_is_valid(request):
        return RedirectResponse(build_challenge_url(request, "/login/email", next, error=request.query_params.get("error")), status_code=303)
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    method_name, method = get_email_code_method(runtime_config, get_effective_policy(runtime_config, context.policy_name))
    unavailable = _email_login_unavailable(request, method_name)
    if unavailable:
        return unavailable
    email_code = _get_email_code(request, context.application.id, method_name)
    return _render(
        request,
        "login_email.html",
        next=next,
        application_name=context.application.name,
        error=LOGIN_ERRORS.get(request.query_params.get("error", "")),
        email=email_code.email if email_code else "",
        csrf_token=get_or_create_csrf_token(request),
    )


@router.post("/login/email")
async def login_email_submit(request: Request, next: str = Form("/"), email: str = Form(...), csrf_token: str = Form(...)):
    application, security = get_application_security(request)
    check_login_limits(request, application.id, security, "email")
    if not challenge_is_valid(request):
        return RedirectResponse(build_challenge_url(request, "/login/email", next), status_code=303)
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    method_name, method = get_email_code_method(runtime_config, get_effective_policy(runtime_config, context.policy_name))
    unavailable = _email_login_unavailable(request, method_name)
    if unavailable:
        return unavailable
    try:
        validate_csrf(request, csrf_token)
    except HTTPException:
        return _csrf_error(request, next, context.application.name)
    normalized_email = normalize_email(email)
    if not normalized_email:
        return RedirectResponse(build_external_url(request, "/login/email", next=next, error="invalid_email"), status_code=303)

    # Every address goes through the same steps and gets the same answer, so the page does not tell which are allowed
    email_code_service = request.app.state.email_code_service
    email_code, can_send = email_code_service.request_code(
        request.cookies.get(EMAIL_CODE_COOKIE_NAME), application.id, method_name, normalized_email
    )
    if not is_email_allowed(method, normalized_email):
        logger.warning("AUTH email code refused for '%s' from %s: not allowed by method '%s' (policy: %s)", normalized_email, get_real_client_ip(request), method_name, context.policy_name)
    elif not can_send:
        logger.warning("AUTH email code not sent to '%s' from %s: hourly limit of the address reached", normalized_email, get_real_client_ip(request))
    else:
        email_code_service.send_code(
            runtime_config.email_settings, email_code, application.name, normalize_host(request.headers.get("host", ""))
        )
    response = RedirectResponse(build_external_url(request, "/login/email/code", next=next), status_code=303)
    response.set_cookie(
        key=EMAIL_CODE_COOKIE_NAME,
        value=email_code.request_id,
        max_age=CODE_TTL_MINUTES * 60,
        httponly=True,
        secure=request.app.state.settings.secure_cookies,
        samesite="strict",
        path=request.app.state.settings.external_path,
    )
    return response


@router.get("/login/email/code", response_class=HTMLResponse)
async def login_email_code_page(request: Request, next: str = "/"):
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    method_name, method = get_email_code_method(runtime_config, get_effective_policy(runtime_config, context.policy_name))
    email_code = _get_email_code(request, context.application.id, method_name)
    if not email_code:
        return RedirectResponse(build_external_url(request, "/login/email", next=next), status_code=303)
    return _render(
        request,
        "login_email_code.html",
        next=next,
        application_name=context.application.name,
        error=LOGIN_ERRORS.get(request.query_params.get("error", "")),
        email=email_code.email,
        csrf_token=get_or_create_csrf_token(request),
    )


@router.post("/login/email/code")
async def login_email_code_submit(request: Request, next: str = Form("/"), code: str = Form(...), csrf_token: str = Form(...)):
    application, security = get_application_security(request)
    check_login_limits(request, application.id, security, "email_code")
    runtime_config = get_runtime_config(request)
    context = resolve_context_from_request(request, runtime_config, next)
    effective_policy = get_effective_policy(runtime_config, context.policy_name)
    try:
        validate_csrf(request, csrf_token)
    except HTTPException:
        return _csrf_error(request, next, context.application.name)
    method_name, method = get_email_code_method(runtime_config, effective_policy)
    email_code = _get_email_code(request, application.id, method_name)
    if not email_code:
        return RedirectResponse(build_external_url(request, "/login/email", next=next, error="expired_code"), status_code=303)

    # The lists are checked again: the address may have been removed, or was never allowed and the code was guessed
    code_is_right = request.app.state.email_code_service.use_code(email_code, code)
    if not code_is_right or not is_email_allowed(method, email_code.email):
        logger.warning("AUTH email code failed for '%s' from %s (policy: %s)", email_code.email, get_real_client_ip(request), context.policy_name)
        record_login_failure(request, application.id, security)
        if _get_email_code(request, application.id, method_name):
            return RedirectResponse(build_external_url(request, "/login/email/code", next=next, error="invalid_code"), status_code=303)
        # A new code needs a new proof of work, which is harder after the failures
        return _restart_challenge(request, "/login/email", next, "expired_code", security)

    session = _create_authenticated_session(
        request,
        email=email_code.email,
        metadata=factor_method_metadata(None, "email_code", method_name),
        factors=["email_code"],
        expires_in_minutes=security.session_duration_minutes,
    )
    if effective_policy.totp_method_names:
        logger.info("AUTH email code ok for '%s' from %s, totp required (policy: %s)", email_code.email, get_real_client_ip(request), context.policy_name)
        response = _redirect_with_cookie(request, build_external_url(request, "/login/totp", next=context.destination), session)
    else:
        logger.info("AUTH login ok for '%s' from %s via email code (policy: %s)", email_code.email, get_real_client_ip(request), context.policy_name)
        response = _redirect_with_cookie(request, context.destination, session)
    response.delete_cookie(EMAIL_CODE_COOKIE_NAME, path=request.app.state.settings.external_path)
    return response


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
