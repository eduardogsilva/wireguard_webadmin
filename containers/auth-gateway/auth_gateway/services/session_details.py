import re
from datetime import UTC, datetime

from auth_gateway.models.routes import SecurityModel
from auth_gateway.models.session import SessionRecord

# Checked in this order: Edge and Opera also identify themselves as Chrome, and Chrome as Safari
BROWSERS = (
    ("Edge", r"\bEdg(e|A|iOS)?/"),
    ("Opera", r"\bOPR/"),
    ("Samsung Internet", r"\bSamsungBrowser/"),
    ("Firefox", r"\b(Firefox|FxiOS)/"),
    ("Chrome", r"\b(Chrome|CriOS)/"),
    ("Safari", r"\bSafari/"),
)
# Android also identifies itself as Linux, and iPhone and iPad as Mac OS X
SYSTEMS = (
    ("Android", r"\bAndroid\b"),
    ("iPhone", r"\biPhone\b"),
    ("iPad", r"\biPad\b"),
    ("Windows", r"\bWindows\b"),
    ("macOS", r"\bMac OS X\b"),
    ("ChromeOS", r"\bCrOS\b"),
    ("Linux", r"\bLinux\b"),
)


def _find_name(patterns: tuple, user_agent: str) -> str | None:
    return next((name for name, pattern in patterns if re.search(pattern, user_agent)), None)


def describe_browser(user_agent: str) -> str:
    """Short name such as "Firefox on Windows", or the start of the user agent when it is not a known browser."""
    browser = _find_name(BROWSERS, user_agent)
    system = _find_name(SYSTEMS, user_agent)
    if browser and system:
        return f"{browser} on {system}"
    return browser or user_agent[:60]


def format_duration(total_minutes: int) -> str:
    """The two largest units of a duration, such as "2 d 3 h" or "45 min"."""
    days, minutes = divmod(max(0, total_minutes), 1440)
    hours, minutes = divmod(minutes, 60)
    parts = [f"{value} {unit}" for value, unit in ((days, "d"), (hours, "h"), (minutes, "min")) if value]
    return " ".join(parts[:2]) or "less than 1 min"


def format_time(value: datetime) -> str:
    """Time in the timezone of the server."""
    return value.astimezone().strftime("%Y-%m-%d %H:%M %Z")


def describe_session(session: SessionRecord, security: SecurityModel) -> dict:
    """Session data shown to its own user. Nothing about the policy that would help to get around it."""
    remaining = session.expires_at - datetime.now(UTC)
    return {
        "started_at": format_time(session.created_at),
        "expires_at": format_time(session.expires_at),
        "expires_in": format_duration(int(remaining.total_seconds() // 60)),
        "idle_timeout": format_duration(security.idle_timeout_minutes) if security.idle_timeout_minutes else "",
        "client_ip": session.metadata.get("client_ip", ""),
        "browser": describe_browser(session.metadata.get("user_agent", "")),
    }
