import base64
from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from cluster.models import ClusterSettings
from vpn_invite.models import InviteSettings
from vpn_portal.access import get_access_window, get_account_expiry, get_session_expiry
from vpn_portal.forms import PortalDeviceForm
from vpn_portal.functions import (
    create_device_peer, end_sessions, register_device, remove_device, renew_sessions, replace_configuration,
    start_session, take_configuration,
)
from vpn_portal.login import get_identity, get_portal_profiles
from vpn_portal.models import VpnDevice
from wgrrd.functions import peer_rrd_path
from wgrrd.views import traffic_history_response
from wireguard_tools.functions import get_config_servers
from wireguard_tools.views import generate_qrcode_image, get_worker_server_address

# The WireGuard clients use the name of the file as the name of the tunnel, with this limit
TUNNEL_NAME_MAX_LENGTH = 15
# Smaller differences come from the time between the login and the click
RENEWAL_MARGIN = timedelta(minutes=1)


def portal_login_required(view):
    """
    Pages opened with the login of the portal, never with a user of this panel.
    """
    @wraps(view)
    @never_cache
    def wrapper(request, slug, *args, **kwargs):
        vpn_profile = get_portal_profiles().filter(slug=slug).first()
        if not vpn_profile:
            return render(request, 'vpn_portal/portal/denied.html', status=403)
        identity = get_identity(request, vpn_profile)
        if not identity:
            return redirect('vpn_portal_login', slug=slug)
        request.portal_identity = identity
        return view(request, vpn_profile, *args, **kwargs)
    return wrapper


def portal_action(view):
    """
    Change made in the portal. Opening its address with GET only returns to the page.
    """
    @wraps(view)
    @portal_login_required
    def wrapper(request, vpn_profile, *args, **kwargs):
        if request.method != 'POST':
            return redirect(vpn_profile.portal_path)
        return view(request, vpn_profile, *args, **kwargs)
    return wrapper


def _account_devices(request, vpn_profile):
    identity = request.portal_identity
    return VpnDevice.objects.filter(
        profile=vpn_profile, owner_type=identity.owner_type, owner=identity.owner
    ).select_related('profile', 'peer')


def _get_device(request, vpn_profile, device_uuid):
    return get_object_or_404(_account_devices(request, vpn_profile), uuid=device_uuid)


def _message_text(message):
    """Messages of the panel have a title before the text."""
    return str(message).rpartition('|')[2]


def _show_result(request, refusal, apply_errors, success_message=''):
    """The details of the apply errors are only written to the log: the user of the portal cannot fix them."""
    if refusal:
        messages.error(request, _message_text(refusal))
    elif apply_errors:
        messages.warning(request, _('The change was saved, but the server could not apply it yet. Contact the '
                                    'administrator if the problem continues.'))
    elif success_message:
        messages.success(request, success_message)


@portal_login_required
def view_portal_profile(request, vpn_profile):
    now = timezone.now()
    identity = request.portal_identity
    new_expiry = get_session_expiry(vpn_profile, identity.login_at, now, get_account_expiry(vpn_profile, identity))
    devices = list(_account_devices(request, vpn_profile).order_by('created'))
    # Signing in again to renew always renews, no matter how little time it adds
    signed_in_to_renew = request.GET.get('renew') == '1'
    renewal_margin = timedelta(0) if signed_in_to_renew else RENEWAL_MARGIN
    can_renew = False
    for device in devices:
        device.current_session = device.active_session
        device.suspended_by_admin = bool(device.peer and device.peer.suspended)
        keeps_peer = vpn_profile.suspend_mode == 'suspend'
        # The peer of an approved request is only created when its configuration is opened or on the first connection
        device.has_configuration = device.status == 'approved' and (
            bool(device.peer.private_key and (keeps_peer or device.current_session)) if device.peer else keeps_peer
        )
        device.can_replace = device.status == 'approved' and bool(
            device.peer and (keeps_peer or device.current_session)
        )
        device.has_traffic = device.status == 'approved' and bool(device.peer)
        if device.current_session and new_expiry:
            can_renew = can_renew or new_expiry - device.current_session.expires_at > renewal_margin

    active_count = sum(device.status in ('approved', 'blocked') for device in devices)
    has_pending = any(device.status == 'pending' for device in devices)
    over_limit = bool(vpn_profile.device_limit) and active_count >= vpn_profile.device_limit
    invite_settings = InviteSettings.objects.filter(name='default_settings').first()
    return render(request, 'vpn_portal/portal/profile.html', {
        'vpn_profile': vpn_profile,
        'identity': identity,
        'devices': devices,
        'has_traffic': any(device.has_traffic for device in devices),
        'access_window': get_access_window(vpn_profile, now),
        'new_expiry': new_expiry,
        'can_renew': can_renew,
        # The sessions are renewed without another click
        'renew_now': can_renew and signed_in_to_renew,
        'can_add_device': not has_pending and (not over_limit or vpn_profile.allow_device_requests),
        'new_device_needs_approval': over_limit or (vpn_profile.approve_first_device and not active_count),
        'has_pending': has_pending,
        'renew_url': reverse('vpn_portal_login', args=[vpn_profile.slug]) + '?renew=1',
        'servers': get_config_servers(vpn_profile.wireguard_instance),
        'cluster_enabled': ClusterSettings.cluster_enabled(),
        'downloads': invite_settings.download_links if invite_settings else [],
    })


@portal_action
def view_portal_renew(request, vpn_profile):
    if renew_sessions(vpn_profile, request.portal_identity):
        messages.success(request, _('Session renewed.'))
    return redirect(vpn_profile.portal_path)


@portal_action
def view_portal_add_device(request, vpn_profile):
    form = PortalDeviceForm(request.POST)
    if not form.is_valid():
        _show_result(request, form.errors['name'][0], [])
        return redirect(vpn_profile.portal_path)

    identity = request.portal_identity
    device, message = register_device(vpn_profile, identity, form.cleaned_data['name'])
    if not device:
        _show_result(request, message, [])
    elif device.status == 'pending':
        messages.info(request, _('Request sent. Return to this page once an administrator has approved the device.'))
    else:
        messages.success(request, _('Device added.'))
        # Outside the allowed times the device is added all the same, to connect later
        if get_session_expiry(vpn_profile, identity.login_at):
            _show_result(request, *start_session(device, identity))
    return redirect(vpn_profile.portal_path)


@portal_action
def view_portal_connect(request, vpn_profile, device_uuid):
    refusal, errors = start_session(_get_device(request, vpn_profile, device_uuid), request.portal_identity)
    _show_result(request, refusal, errors, _('Access granted. Turn on the VPN tunnel on your device.'))
    return redirect(vpn_profile.portal_path)


@portal_action
def view_portal_disconnect(request, vpn_profile, device_uuid):
    device = _get_device(request, vpn_profile, device_uuid)
    ended_count, errors = end_sessions(device.sessions.all(), 'disconnected')
    if ended_count:
        _show_result(request, '', errors, _('Access ended.'))
    return redirect(vpn_profile.portal_path)


@portal_action
def view_portal_replace_configuration(request, vpn_profile, device_uuid):
    device = _get_device(request, vpn_profile, device_uuid)
    if device.status == 'approved':
        refusal, errors = replace_configuration(device)
    else:
        refusal, errors = _('This device is not approved.'), []
    _show_result(request, refusal, errors, _('New configuration generated. The previous one no longer works.'))
    return redirect(vpn_profile.portal_path)


@portal_action
def view_portal_remove_device(request, vpn_profile, device_uuid):
    device = _get_device(request, vpn_profile, device_uuid)
    if device.can_be_removed_by_owner:
        _show_result(request, '', remove_device(device), _('Device removed.'))
    elif device.status == 'blocked':
        _show_result(request, _('This device was blocked by an administrator.'), [])
    else:
        _show_result(request, _('Only an administrator can remove this device.'), [])
    return redirect(vpn_profile.portal_path)


@require_GET
@portal_login_required
def view_portal_traffic(request, vpn_profile, device_uuid):
    """The peer is found through the device of the account, and never comes from the address."""
    device = _get_device(request, vpn_profile, device_uuid)
    if device.status != 'approved' or not device.peer:
        raise Http404
    return traffic_history_response(peer_rrd_path(device.peer), request.GET.get('period', '6h'))


@portal_action
def view_portal_configuration(request, vpn_profile, device_uuid):
    """The QR code and the file in the same answer, because the profile may show the configuration only once."""
    device = _get_device(request, vpn_profile, device_uuid)
    if device.status != 'approved':
        return JsonResponse({'error': _('This device is not approved.')}, status=403)
    if vpn_profile.suspend_mode == 'suspend':
        peer, message = create_device_peer(device)
        if not peer:
            return JsonResponse({'error': _message_text(message)}, status=409)
    elif not device.active_session:
        return JsonResponse({'error': _('Activate access to get a new configuration.')}, status=409)
    server_address = get_worker_server_address(vpn_profile.wireguard_instance, request.POST.get('worker'))
    configuration = take_configuration(device, server_address)
    if not configuration:
        return JsonResponse({'error': _('The configuration is no longer available. Generate a new one.')},
                            status=409)
    return JsonResponse({
        'file_name': f'{vpn_profile.slug[:TUNNEL_NAME_MAX_LENGTH]}.conf',
        'configuration': configuration,
        'qrcode': base64.b64encode(generate_qrcode_image(configuration)).decode(),
    })
