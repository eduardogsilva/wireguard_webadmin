import ipaddress
import math
import time

from fastapi import Request
from limits import RateLimitItemPerHour, RateLimitItemPerMinute
from limits.storage import MemoryStorage
from limits.strategies import MovingWindowRateLimiter

from auth_gateway.models.routes import SecurityModel
from auth_gateway.models.runtime import RuntimeConfig
from auth_gateway.services.resolver import resolve_security

CHALLENGE_MAX_NUMBER_CEILING = 7_000_000
FAILURE_MEMORY_SECONDS = 900  # 15 minutes
# A single wrong password is common, so the increased challenge is only published after it
MIN_PUBLISHED_FAILURES = 2
CODE_EMAILS_PER_HOUR = 5

_rate_limiter = MovingWindowRateLimiter(MemoryStorage())
# Consecutive login failures by application and client, with the time of the last one
_recent_failures: dict[tuple[str, str], tuple[int, float]] = {}
# Clients that reached the hourly limit by application, with the time of the last failure
_limited_clients: dict[tuple[str, str], float] = {}


class LoginLimitExceeded(Exception):
    def __init__(self, retry_after: int):
        super().__init__("Login limit exceeded")
        self.retry_after = retry_after


def _is_trusted_proxy(peer: str) -> bool:
    """Caddy reaches the gateway over a Docker network, so only private and loopback peers can forward the client."""
    try:
        address = ipaddress.ip_address(peer)
    except ValueError:
        return False
    return address.is_private or address.is_loopback


def get_real_client_ip(request: Request) -> str:
    peer = request.client.host if request.client else ""
    forwarded_for = request.headers.get("x-forwarded-for", "")
    if forwarded_for and _is_trusted_proxy(peer):
        return forwarded_for.split(",")[0].strip()
    return peer or "unknown"


def get_rate_limit_key(request: Request) -> str:
    """Client address used by the rate limit. IPv6 clients usually own a whole /64, so it counts as one address."""
    client = get_real_client_ip(request)
    try:
        address = ipaddress.ip_address(client)
    except ValueError:
        return client
    if address.version == 6:
        if address.ipv4_mapped:
            return str(address.ipv4_mapped)
        return str(ipaddress.ip_network(f"{address}/64", strict=False))
    return str(address)


def _limit_exceeded(limit, *identifiers: str) -> LoginLimitExceeded:
    reset_time = _rate_limiter.get_window_stats(limit, *identifiers).reset_time
    return LoginLimitExceeded(max(1, math.ceil(reset_time - time.time())))


def check_login_limits(request: Request, application_id: str, security: SecurityModel, step: str) -> None:
    """Count a login attempt and refuse it when the client reached one of the limits of the application."""
    client = get_rate_limit_key(request)
    if security.failures_per_hour:
        failure_limit = RateLimitItemPerHour(security.failures_per_hour)
        if not _rate_limiter.test(failure_limit, application_id, client):
            raise _limit_exceeded(failure_limit, application_id, client)
    attempt_limit = RateLimitItemPerMinute(security.attempts_per_minute)
    if not _rate_limiter.hit(attempt_limit, application_id, step, client):
        raise _limit_exceeded(attempt_limit, application_id, step, client)


def record_login_failure(request: Request, application_id: str, security: SecurityModel) -> None:
    """Count a wrong password or code for the hourly limit and for the difficulty of the next challenge."""
    client = get_rate_limit_key(request)
    now = time.time()
    if security.failures_per_hour:
        failure_limit = RateLimitItemPerHour(security.failures_per_hour)
        _rate_limiter.hit(failure_limit, application_id, client)
        if not _rate_limiter.test(failure_limit, application_id, client):
            _limited_clients[(application_id, client)] = now

    for key, (failures, failed_at) in list(_recent_failures.items()):
        if now - failed_at > FAILURE_MEMORY_SECONDS:
            _recent_failures.pop(key, None)
    failures, failed_at = _recent_failures.get((application_id, client), (0, now))
    _recent_failures[(application_id, client)] = (failures + 1, now)


def get_challenge_max_number(request: Request, application_id: str, security: SecurityModel) -> int:
    failures, failed_at = _recent_failures.get((application_id, get_rate_limit_key(request)), (0, 0))
    return _increase_challenge(security, failures, failed_at)


def _increase_challenge(security: SecurityModel, failures: int, failed_at: float) -> int:
    """Size of the proof of work: doubled by each recent failure, up to the ceiling."""
    max_number = security.challenge_max_number
    if not max_number or not security.challenge_progressive:
        return max_number
    if time.time() - failed_at > FAILURE_MEMORY_SECONDS:
        return max_number
    # The exponent is limited because the ceiling is always reached before it
    return max(max_number, min(max_number * 2 ** min(failures, 10), CHALLENGE_MAX_NUMBER_CEILING))


def get_increased_challenges(runtime_config: RuntimeConfig) -> list[tuple]:
    """Clients with a harder proof of work: ((application, client), multiplier, failures, last failure, end)."""
    increased = []
    for key, (failures, failed_at) in list(_recent_failures.items()):
        security = resolve_security(runtime_config, key[0])
        max_number = _increase_challenge(security, failures, failed_at)
        if failures >= MIN_PUBLISHED_FAILURES and max_number > security.challenge_max_number:
            multiplier = round(max_number / security.challenge_max_number, 1)
            increased.append((key, multiplier, failures, failed_at, failed_at + FAILURE_MEMORY_SECONDS))
    return increased


def get_limited_clients(runtime_config: RuntimeConfig) -> list[tuple]:
    """Clients refused by the hourly limit: ((application, client), failures, last failure, end)."""
    limited = []
    for key, limited_at in list(_limited_clients.items()):
        failures_per_hour = resolve_security(runtime_config, key[0]).failures_per_hour
        failure_limit = RateLimitItemPerHour(failures_per_hour) if failures_per_hour else None
        if not failure_limit or _rate_limiter.test(failure_limit, *key):
            _limited_clients.pop(key, None)
            continue
        limited.append((key, failures_per_hour, limited_at, _rate_limiter.get_window_stats(failure_limit, *key).reset_time))
    return limited


def clear_login_failures(application_id: str, client: str, security: SecurityModel) -> None:
    if security.failures_per_hour:
        _rate_limiter.clear(RateLimitItemPerHour(security.failures_per_hour), application_id, client)
    _limited_clients.pop((application_id, client), None)
    _recent_failures.pop((application_id, client), None)


def _code_email_identifiers(application_id: str, email: str) -> tuple[str, str, str]:
    # name+tag@domain reaches the same mailbox as name@domain
    name, separator, domain = email.rpartition("@")
    return "email_code", application_id, f"{name.partition('+')[0]}@{domain}"


def allow_code_email(application_id: str, email: str) -> bool:
    """Count a login code requested for the address, whoever asked for it, so nobody can fill its mailbox."""
    return _rate_limiter.hit(RateLimitItemPerHour(CODE_EMAILS_PER_HOUR), *_code_email_identifiers(application_id, email))


def clear_code_emails(application_id: str, email: str) -> None:
    _rate_limiter.clear(RateLimitItemPerHour(CODE_EMAILS_PER_HOUR), *_code_email_identifiers(application_id, email))
