import hashlib
from dataclasses import dataclass
from datetime import datetime, timedelta

from django.utils import timezone

from gatekeeper.models import GatekeeperUser

# Method of the login and its type in the Gatekeeper
LOGIN_METHOD_TYPES = {
    'password': 'local_password',
    'oidc': 'oidc',
    'email_code': 'email_code',
}


@dataclass
class AccessWindow:
    is_open: bool
    # When a closed window opens, or None if it does not open again
    opens_at: datetime | None = None
    # When an open window closes, or None without a limit
    closes_at: datetime | None = None


def get_access_window(profile, now=None):
    """Whether the validity and the schedule of the profile allow sessions now, and until when."""
    now = now or timezone.now()
    if profile.valid_to and now >= profile.valid_to:
        return AccessWindow(is_open=False)

    # Before the start of the validity the schedule is the one of that moment
    start = max(now, profile.valid_from) if profile.valid_from else now
    schedule = profile.schedule_profile
    schedule_open, schedule_change = (True, None)
    if schedule and schedule.active:
        schedule_open, schedule_change = schedule.state_at(start)

    if start > now or not schedule_open:
        opens_at = start if schedule_open else schedule_change
        if opens_at and profile.valid_to and opens_at >= profile.valid_to:
            opens_at = None
        return AccessWindow(is_open=False, opens_at=opens_at)
    limits = [limit for limit in (schedule_change, profile.valid_to) if limit]
    return AccessWindow(is_open=True, closes_at=min(limits) if limits else None)


def get_account_expiry(profile, identity):
    """When the account of a login loses the access in the Gatekeeper, or None without a limit."""
    if identity.owner_type == 'username':
        user = GatekeeperUser.objects.filter(username=identity.owner).first()
        return user.valid_to if user else None
    limits = [
        method.get_email_expiry(identity.owner) for method in profile.methods.all()
        if method.auth_type == LOGIN_METHOD_TYPES.get(identity.method) and method.allows_email(identity.owner)
    ]
    return max(limits) if limits and all(limits) else None


def get_session_expiry(profile, login_at, now=None, account_expiry=None):
    """
    End of a session started or renewed now: the first of the duration, counted from the login, the schedule, the
    validity of the profile and the one of the account. None when a session cannot start, because the login is too old
    or the access is closed.
    """
    now = now or timezone.now()
    expires_at = login_at + timedelta(hours=profile.session_duration)
    window = get_access_window(profile, now)
    expires_at = min(limit for limit in (expires_at, window.closes_at, account_expiry) if limit)
    return expires_at if window.is_open and expires_at > now else None


def get_credential_fingerprint(profile, owner_type, owner):
    """Changes with the methods of the profile and with the password or the TOTP secret of a local user."""
    credentials = [str(method.uuid) for method in profile.methods.order_by('uuid')]
    if owner_type == 'username':
        user = GatekeeperUser.objects.filter(username=owner).first()
        if user:
            credentials += [user.password, user.totp_secret]
    return hashlib.sha256('\0'.join(credentials).encode()).hexdigest()[:32]


def account_has_access(profile, owner_type, owner, login_method):
    """
    Whether the profile accepts the account. It is checked in the login, in every page and while a session is active.
    """
    if not profile.active:
        return False
    methods = [
        method for method in profile.methods.all()
        if method.auth_type == LOGIN_METHOD_TYPES.get(login_method)
    ]
    if not methods:
        return False
    if owner_type == 'username':
        user = GatekeeperUser.objects.filter(username=owner, groups__in=profile.groups.all()).first()
        return bool(user and user.is_available)
    return any(method.allows_email(owner) for method in methods)


def session_has_access(session):
    """Whether an active session can go on. The methods and the credentials must be the ones of the login."""
    device = session.device
    if not device or device.status != 'approved':
        return False
    if session.credential != get_credential_fingerprint(session.profile, device.owner_type, device.owner):
        return False
    return account_has_access(session.profile, device.owner_type, device.owner, session.login_method)
