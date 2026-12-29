"""
Login of the VPN Portal. It uses the methods, users and groups of the Gatekeeper, never the users of this panel, and
has its own cookie: the sessions of the panel and of the App Gateway are not valid here, nor the opposite.
"""
import binascii
import hashlib
import logging
import re
import threading
from datetime import timedelta
from functools import lru_cache
from secrets import compare_digest, randbelow, token_urlsafe

import pyotp
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from django.db import IntegrityError, connection, transaction
from django.db.models import F
from django.utils import timezone

from gatekeeper.forms import TOTP_MIN_SECRET_BITS, totp_secret_length_bits
from gatekeeper.models import GatekeeperUser, IDENTITY_AUTH_TYPES
from vpn_portal.access import account_has_access, get_credential_fingerprint
from vpn_portal.limits import allow_email, clear_emails, get_client_ip
from vpn_portal.models import PortalAttempt, PortalLogin, VpnProfile
from wgwadmlibrary.tools import send_email

logger = logging.getLogger(__name__)

COOKIE_PATH = '/portal/'
# Time to finish a login that was started, which is also the validity of the code sent by email
STEP_DURATION = timedelta(minutes=10)
MAX_CODE_ATTEMPTS = 5
MAX_PASSWORD_LENGTH = 1024
# Codes accepted before and after the current one, for clocks that are not exact
TOTP_WINDOW = 1


def get_portal_profiles():
    """Profiles with a page: active and with a method that tells who the user is."""
    return VpnProfile.objects.filter(active=True, methods__auth_type__in=IDENTITY_AUTH_TYPES).distinct()


def get_identity_method(profile):
    return profile.methods.filter(auth_type__in=IDENTITY_AUTH_TYPES).first()


def get_totp_method(profile):
    return profile.methods.filter(auth_type='totp').first()


def is_https(request):
    return request.is_secure() or request.headers.get('X-Forwarded-Proto') == 'https'


# Cookie and steps of the login

def _cookie_name(profile):
    return f'vpn_portal_{profile.slug}'


def _token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def find_login(request, profile):
    """Login of this browser in the profile, finished or not."""
    token = request.COOKIES.get(_cookie_name(profile))
    if not token:
        return None
    return PortalLogin.objects.filter(
        profile=profile, token_hash=_token_hash(token), expires_at__gt=timezone.now()
    ).first()


def get_identity(request, profile):
    """Finished login of this browser, while the profile accepts the account and its credentials are the same."""
    portal_login = find_login(request, profile)
    if not portal_login or not portal_login.login_at:
        return None
    if portal_login.credential != get_credential_fingerprint(profile, portal_login.owner_type, portal_login.owner):
        return None
    if not account_has_access(profile, portal_login.owner_type, portal_login.owner, portal_login.method):
        return None
    return portal_login


def set_login_cookie(request, response, portal_login):
    """Give a new token to the login. It changes in every step, so a token known before the login is worth nothing."""
    token = token_urlsafe(32)
    portal_login.token_hash = _token_hash(token)
    portal_login.save()
    response.set_cookie(
        _cookie_name(portal_login.profile), token, path=COOKIE_PATH, httponly=True, secure=is_https(request),
        samesite='Lax',
    )


def start_login(request, profile, **fields):
    """New login, which replaces the one this browser had in the profile."""
    end_login(request, profile)
    return PortalLogin(
        profile=profile, client_ip=get_client_ip(request) or None, expires_at=timezone.now() + STEP_DURATION,
        renewing=request.GET.get('renew') == '1', **fields
    )


def end_login(request, profile):
    portal_login = find_login(request, profile)
    if portal_login:
        portal_login.delete()


def delete_login_cookie(response, profile):
    response.delete_cookie(_cookie_name(profile), path=COOKIE_PATH, samesite='Lax')


def identify(portal_login, owner_type, owner, method):
    """The user proved who they are. The login is finished, unless the profile also asks for the TOTP."""
    profile = portal_login.profile
    portal_login.owner_type = owner_type
    portal_login.owner = owner
    portal_login.method = method
    portal_login.credential = get_credential_fingerprint(profile, owner_type, owner)
    portal_login.email_code = ''
    if get_totp_method(profile):
        portal_login.waiting_totp = True
        portal_login.expires_at = timezone.now() + STEP_DURATION
    else:
        finish_login(portal_login)


def finish_login(portal_login):
    now = timezone.now()
    portal_login.waiting_totp = False
    portal_login.login_at = now
    portal_login.expires_at = now + timedelta(hours=portal_login.profile.session_duration)
    logger.info("VPN Portal login of '%s' from %s in the profile '%s'", portal_login.owner, portal_login.client_ip,
                portal_login.profile.slug)


# Password and TOTP

@lru_cache
def _unused_password_hash():
    """Checked when the user does not exist, so the time of the answer does not tell which users exist."""
    return PasswordHasher().hash('unused-password')


def verify_password(username, password):
    """User of the Gatekeeper with this password, or None."""
    if not password or len(password) > MAX_PASSWORD_LENGTH:
        return None
    user = GatekeeperUser.objects.filter(username=username).exclude(password='').first()
    try:
        PasswordHasher().verify(user.password if user else _unused_password_hash(), password)
    except (VerificationError, InvalidHashError):
        return None
    return user


def _totp_secret(portal_login):
    """Local users can have their own secret. The other accounts use the one of the method."""
    if portal_login.owner_type == 'username':
        user = GatekeeperUser.objects.filter(username=portal_login.owner).first()
        if user and user.totp_secret:
            return user.totp_secret.strip()
    method = get_totp_method(portal_login.profile)
    return method.totp_secret.strip() if method else ''


def verify_totp(portal_login, submitted_code):
    secret = _totp_secret(portal_login)
    code = re.sub(r'\s', '', submitted_code)
    try:
        if not secret or totp_secret_length_bits(secret) < TOTP_MIN_SECRET_BITS:
            raise ValueError
    except (binascii.Error, ValueError):
        logger.warning('VPN Portal: the TOTP secret is missing or shorter than %d bits', TOTP_MIN_SECRET_BITS)
        return False

    totp = pyotp.TOTP(secret)
    current_step = totp.timecode(timezone.now())
    for step in range(current_step - TOTP_WINDOW, current_step + TOTP_WINDOW + 1):
        if compare_digest(code.encode(), totp.generate_otp(step).encode()):
            # A code works only once
            try:
                with transaction.atomic():
                    PortalAttempt.objects.create(
                        kind='used_totp', key=hashlib.sha256(f'{secret}\0{step}'.encode()).hexdigest()
                    )
            except IntegrityError:
                return False
            return True
    return False


# Code sent by email

def request_email_code(request, profile, method, email):
    """
    Login that waits for the code of the address. Asking again in the same browser renews the same code, so any of the
    messages works, and keeps the wrong attempts. The answer never tells whether the address is allowed.
    """
    portal_login = find_login(request, profile)
    same_address = portal_login and portal_login.email_code and portal_login.owner == email
    if not same_address or portal_login.code_attempts >= MAX_CODE_ATTEMPTS:
        portal_login = start_login(
            request, profile, owner_type='email', owner=email, email_code=f'{randbelow(1_000_000):06d}'
        )
    if not method.allows_email(email):
        logger.warning("VPN Portal: email code refused for '%s', not allowed by '%s'", email, method.name)
    elif not allow_email(email):
        logger.warning("VPN Portal: email code not sent to '%s', hourly limit reached", email)
    else:
        portal_login.expires_at = timezone.now() + STEP_DURATION
        send_in_background(email, profile.name, portal_login.email_code, request.get_host())
    return portal_login


def send_in_background(email, profile_name, code, host):
    """Waiting for the SMTP server would tell which addresses are allowed."""
    threading.Thread(target=_send_email_code, args=(email, profile_name, code, host), daemon=True).start()


def _send_email_code(email, profile_name, code, host):
    minutes = int(STEP_DURATION.total_seconds() // 60)
    try:
        status, message = send_email(
            email,
            ' '.join(f'Sign-in code for {profile_name}'.split()),
            f'Your sign-in code is: {code}\n\n'
            f'Enter it on the sign-in page at {host}. It is valid for {minutes} minutes.\n\n'
            'If you did not request this code, you can ignore this message. Do not share the code with anyone.\n',
        )
        if status != 'success':
            logger.error("VPN Portal: email code not sent to '%s': %s", email, message)
            # A failure of the server must not use the messages of the address
            clear_emails(email)
    finally:
        connection.close()


def use_email_code(portal_login, submitted_code):
    """Count the attempt before checking the code, so simultaneous attempts cannot go over the limit."""
    if not PortalLogin.objects.filter(
        pk=portal_login.pk, code_attempts__lt=MAX_CODE_ATTEMPTS
    ).exclude(email_code='').update(code_attempts=F('code_attempts') + 1):
        return False
    code = re.sub(r'[\s-]', '', submitted_code)
    if not compare_digest(code.encode(), portal_login.email_code.encode()):
        return False
    # Only one request can use the code
    if not PortalLogin.objects.filter(pk=portal_login.pk).exclude(email_code='').update(email_code=''):
        return False
    clear_emails(portal_login.owner)
    return True
