import logging

from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from accounts.challenge import challenge_is_solved
from vpn_portal.access import account_has_access
from vpn_portal.forms import PortalCodeForm, PortalEmailForm, PortalPasswordForm
from vpn_portal.limits import allow_attempt, clear_failures, get_client_ip, reserve_failure
from vpn_portal.login import (
    MAX_CODE_ATTEMPTS, delete_login_cookie, end_login, find_login, finish_login, get_identity, get_identity_method,
    get_portal_profiles, identify, is_https, request_email_code, set_login_cookie, start_login, use_email_code,
    verify_password, verify_totp,
)
from vpn_portal.models import PortalLogin
from vpn_portal.oidc import OIDCError, build_authorization_url, get_verified_email
from wireguard_tools.models import EmailSettings

logger = logging.getLogger(__name__)

# The other steps belong to a login that was already started, which has its own limit of attempts
CHALLENGE_STEPS = ('password', 'email')
IDENTITY_STEPS = {
    'local_password': 'password',
    'oidc': 'oidc',
    'email_code': 'email',
}


def _login_url(vpn_profile, renewing):
    return reverse('vpn_portal_login', args=[vpn_profile.slug]) + ('?renew=1' if renewing else '')


def _current_step(vpn_profile, portal_login):
    """What the user has to do now: a login that was started goes on, any other starts with the method."""
    if portal_login and portal_login.waiting_totp:
        return 'totp'
    if portal_login and portal_login.email_code:
        return 'code'
    return IDENTITY_STEPS[get_identity_method(vpn_profile).auth_type]


def _render_login(request, vpn_profile, portal_login, error='', status=200, renewing=None):
    if renewing is None:
        renewing = request.GET.get('renew') == '1'
    return render(request, 'vpn_portal/portal/login.html', {
        'vpn_profile': vpn_profile,
        'step': _current_step(vpn_profile, portal_login),
        'portal_login': portal_login,
        'login_url': _login_url(vpn_profile, renewing),
        'username': request.POST.get('username', ''),
        'error': error,
    }, status=status)


def _go_on(request, portal_login):
    """Next step, or the page of the profile when the login is finished."""
    vpn_profile = portal_login.profile
    if portal_login.login_at:
        destination = vpn_profile.portal_path + ('?renew=1' if portal_login.renewing else '')
    else:
        destination = _login_url(vpn_profile, portal_login.renewing)
    response = redirect(destination)
    set_login_cookie(request, response, portal_login)
    return response


def _too_many_attempts(request, vpn_profile, portal_login):
    logger.warning("VPN Portal: too many login attempts from %s in the profile '%s'", get_client_ip(request),
                   vpn_profile.slug)
    return _render_login(request, vpn_profile, portal_login, _('Too many attempts. Wait a moment and try again.'), 429)


def _submit_password(request, vpn_profile, portal_login):
    form = PortalPasswordForm(request.POST)
    error = _('Incorrect username or password.')
    if not form.is_valid():
        return _render_login(request, vpn_profile, portal_login, error)
    username = form.cleaned_data['username']
    failures = reserve_failure(request, f'user:{username}')
    if failures is None:
        return _too_many_attempts(request, vpn_profile, portal_login)
    if not verify_password(username, form.cleaned_data['password']):
        logger.warning("VPN Portal: wrong password for '%s' from %s", username, get_client_ip(request))
        return _render_login(request, vpn_profile, portal_login, error)
    clear_failures(failures)
    if not account_has_access(vpn_profile, 'username', username, 'password'):
        return _render_login(
            request, vpn_profile, portal_login, _('Your account is not allowed to access this page.'), 403
        )
    portal_login = start_login(request, vpn_profile)
    identify(portal_login, 'username', username, 'password')
    return _go_on(request, portal_login)


def _submit_email(request, vpn_profile, portal_login):
    form = PortalEmailForm(request.POST)
    if not form.is_valid():
        return _render_login(request, vpn_profile, portal_login, _('Enter a valid email address.'))
    if not EmailSettings.objects.filter(name='email_settings', enabled=True).exists():
        return _render_login(
            request, vpn_profile, portal_login,
            _('The server cannot send emails right now. Contact your administrator.'), 503
        )
    if not allow_attempt(request):
        return _too_many_attempts(request, vpn_profile, portal_login)
    method = get_identity_method(vpn_profile)
    return _go_on(request, request_email_code(request, vpn_profile, method, form.cleaned_data['email']))


def _submit_code(request, vpn_profile, portal_login):
    form = PortalCodeForm(request.POST)
    error = _('Incorrect code.')
    if not form.is_valid():
        return _render_login(request, vpn_profile, portal_login, error)
    failures = reserve_failure(request, f'email:{portal_login.owner}')
    if failures is None:
        return _too_many_attempts(request, vpn_profile, portal_login)
    # The address may not be allowed: the page never tells it, and the code could have been guessed
    if not use_email_code(portal_login, form.cleaned_data['code']) or not account_has_access(
        vpn_profile, 'email', portal_login.owner, 'email_code'
    ):
        logger.warning("VPN Portal: wrong email code for '%s' from %s", portal_login.owner, get_client_ip(request))
        portal_login.refresh_from_db()
        if not portal_login.email_code or portal_login.code_attempts >= MAX_CODE_ATTEMPTS:
            portal_login.delete()
            return _render_login(request, vpn_profile, None, _('This code is no longer valid. Request a new one.'))
        return _render_login(request, vpn_profile, portal_login, error)
    clear_failures(failures)
    identify(portal_login, 'email', portal_login.owner, 'email_code')
    return _go_on(request, portal_login)


def _submit_totp(request, vpn_profile, portal_login):
    form = PortalCodeForm(request.POST)
    error = _('Incorrect code.')
    if not form.is_valid():
        return _render_login(request, vpn_profile, portal_login, error)
    failures = reserve_failure(request, f'totp:{portal_login.owner}')
    if failures is None:
        return _too_many_attempts(request, vpn_profile, portal_login)
    if not verify_totp(portal_login, form.cleaned_data['code']):
        logger.warning("VPN Portal: wrong TOTP code for '%s' from %s", portal_login.owner, get_client_ip(request))
        return _render_login(request, vpn_profile, portal_login, error)
    clear_failures(failures)
    finish_login(portal_login)
    return _go_on(request, portal_login)


def _oidc_redirect_uri(request):
    scheme = 'https' if is_https(request) else 'http'
    return f"{scheme}://{request.get_host()}{reverse('vpn_portal_oidc_callback')}"


def _submit_oidc(request, vpn_profile, portal_login):
    if not allow_attempt(request):
        return _too_many_attempts(request, vpn_profile, portal_login)
    try:
        authorization_url, state, nonce, verifier = build_authorization_url(
            get_identity_method(vpn_profile), _oidc_redirect_uri(request)
        )
    except OIDCError:
        return _render_login(
            request, vpn_profile, portal_login,
            _('The sign-in provider is unavailable. Try again or contact your administrator.'), 502
        )
    portal_login = start_login(
        request, vpn_profile, oidc_state=state, oidc_nonce=nonce, oidc_verifier=verifier
    )
    response = redirect(authorization_url)
    set_login_cookie(request, response, portal_login)
    return response


SUBMIT_STEPS = {
    'password': _submit_password,
    'email': _submit_email,
    'code': _submit_code,
    'totp': _submit_totp,
    'oidc': _submit_oidc,
}


@never_cache
def view_portal_login(request, slug):
    vpn_profile = get_portal_profiles().filter(slug=slug).first()
    if not vpn_profile:
        return render(request, 'vpn_portal/portal/denied.html', status=403)
    portal_login = find_login(request, vpn_profile)

    if request.method != 'POST':
        if request.GET.get('renew') != '1' and get_identity(request, vpn_profile):
            return redirect(vpn_profile.portal_path)
        return _render_login(request, vpn_profile, portal_login)

    submitted_step = request.POST.get('step')
    if submitted_step == 'restart':
        end_login(request, vpn_profile)
        return redirect(_login_url(vpn_profile, request.GET.get('renew') == '1'))
    step = _current_step(vpn_profile, portal_login)
    # The same code can be sent again while the page waits for it
    if submitted_step != step and not (submitted_step == 'email' and step == 'code'):
        return _render_login(request, vpn_profile, portal_login, _('Your sign-in has expired. Try again.'))
    if submitted_step in CHALLENGE_STEPS and not challenge_is_solved(request, 'portal'):
        return _render_login(
            request, vpn_profile, portal_login, _('We could not verify your browser. Try again.'), 400
        )
    return SUBMIT_STEPS[submitted_step](request, vpn_profile, portal_login)


@never_cache
def view_portal_oidc_callback(request):
    """Return of the provider. The state finds the login, which must have been started by this browser."""
    state = request.GET.get('state')
    portal_login = PortalLogin.objects.filter(oidc_state=state).select_related('profile').first() if state else None
    if not portal_login or find_login(request, portal_login.profile) != portal_login:
        return render(request, 'vpn_portal/portal/denied.html', {'expired_login': True}, status=400)
    vpn_profile = portal_login.profile
    method = get_identity_method(vpn_profile)
    # The state works only once
    if not PortalLogin.objects.filter(pk=portal_login.pk, oidc_state=state).update(oidc_state=''):
        return render(request, 'vpn_portal/portal/denied.html', {'expired_login': True}, status=400)
    portal_login.oidc_state = ''
    if not vpn_profile.active or not method or method.auth_type != 'oidc':
        return render(request, 'vpn_portal/portal/denied.html', status=403)

    renewing = portal_login.renewing
    if not request.GET.get('code'):
        logger.warning("VPN Portal: the OIDC provider returned '%s'", request.GET.get('error', '')[:100])
        portal_login.delete()
        return _render_login(request, vpn_profile, None, _('Sign-in was canceled.'), 400, renewing)
    try:
        email = get_verified_email(
            method, _oidc_redirect_uri(request), request.GET['code'], portal_login.oidc_nonce,
            portal_login.oidc_verifier
        )
    except OIDCError:
        portal_login.delete()
        return _render_login(
            request, vpn_profile, None, _('Sign-in could not be completed. Try again.'), 502, renewing
        )
    if not email or not account_has_access(vpn_profile, 'email', email, 'oidc'):
        logger.warning("VPN Portal: OIDC account refused in the profile '%s': %s", vpn_profile.slug,
                       email or 'without a verified email')
        portal_login.delete()
        return _render_login(
            request, vpn_profile, None, _('Your account is not allowed to access this page.'), 403, renewing
        )
    portal_login.oidc_nonce = portal_login.oidc_verifier = ''
    identify(portal_login, 'email', email, 'oidc')
    return _go_on(request, portal_login)


@never_cache
def view_portal_logout(request, slug):
    vpn_profile = get_portal_profiles().filter(slug=slug).first()
    if not vpn_profile:
        return render(request, 'vpn_portal/portal/denied.html', status=403)
    response = redirect('vpn_portal_login', slug=slug)
    if request.method == 'POST':
        end_login(request, vpn_profile)
        delete_login_cookie(response, vpn_profile)
    return response
