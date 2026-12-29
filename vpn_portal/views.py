from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from user_manager.models import UserAcl
from vpn_portal.forms import VpnProfileForm
from vpn_portal.functions import allowed_profiles, apply_profile_icon, end_sessions, remove_device
from vpn_portal.models import VpnDevice, VpnSession

SESSION_LIST_LIMIT = 500


def _tab_url(tab):
    return reverse('vpn_portal_list') + f'?tab={tab}'


def _access_denied(request):
    return render(request, 'access_denied.html', {'page_title': _('Access Denied')})


def _warn_apply_errors(request, errors):
    if errors:
        messages.warning(request, _('Configuration not fully applied') + '|' + '; '.join(errors))


def _get_table_filters(tab, profiles):
    """Filters shown above the table of a tab. The name of each one is the data attribute of the rows it compares."""
    if tab == 'profiles':
        return []
    table_filters = [{
        'name': 'filter', 'label': _('Profile'), 'options': [(profile.uuid, profile.name) for profile in profiles],
    }]
    if tab == 'devices':
        statuses = [(value, label) for value, label in VpnDevice.STATUS_CHOICES if value != 'pending']
        table_filters.append({'name': 'status', 'label': _('Status'), 'options': statuses})
    elif tab == 'sessions':
        statuses = [('active', _('Active')), ('ended', _('Ended'))]
        table_filters.append({'name': 'status', 'label': _('Status'), 'options': statuses})
    return table_filters


@login_required
def view_vpn_portal_list(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if user_acl.user_level < 20:
        return _access_denied(request)

    tab = request.GET.get('tab', 'profiles')
    if tab not in ('profiles', 'devices', 'requests', 'sessions'):
        tab = 'profiles'
    profiles = allowed_profiles(user_acl)
    devices = VpnDevice.objects.filter(profile__in=profiles).select_related('profile', 'peer', 'decided_by')

    context = {
        'page_title': _('VPN Portal'),
        'active_tab': tab,
        'user_acl': user_acl,
        'table_filters': _get_table_filters(tab, profiles),
        'column_picker': tab == 'sessions',
        'request_count': devices.filter(status='pending').count(),
    }
    if tab == 'profiles':
        context['profiles'] = profiles.select_related('wireguard_instance').prefetch_related('methods').annotate(
            device_count=Count('devices', distinct=True),
            active_session_count=Count('sessions', filter=Q(sessions__ended_at__isnull=True), distinct=True),
        )
    elif tab == 'devices':
        devices = list(devices.exclude(status='pending'))
        sessions = {
            session.device_id: session
            for session in VpnSession.objects.filter(profile__in=profiles, ended_at__isnull=True)
        }
        for device in devices:
            device.current_session = sessions.get(device.pk)
        context['devices'] = devices
    elif tab == 'requests':
        context['devices'] = devices.filter(status='pending').order_by('created')
    else:
        context['sessions'] = VpnSession.objects.filter(profile__in=profiles).select_related(
            'profile', 'device'
        )[:SESSION_LIST_LIMIT]
    return render(request, 'vpn_portal/vpn_portal_list.html', context)


@login_required
def view_manage_vpn_profile(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if user_acl.user_level < 50:
        return _access_denied(request)

    vpn_profile = None
    if request.GET.get('uuid'):
        vpn_profile = get_object_or_404(allowed_profiles(user_acl), uuid=request.GET.get('uuid'))

    form = VpnProfileForm(request.POST or None, instance=vpn_profile, cancel_url=_tab_url('profiles'))
    if form.is_valid():
        vpn_profile = form.save()
        apply_profile_icon(vpn_profile)
        messages.success(request, _('VPN profile saved|VPN profile saved successfully.'))
        if not vpn_profile.active or 'methods' in form.changed_data:
            ended_count, errors = end_sessions(vpn_profile.sessions.all(), 'access_removed')
            if ended_count:
                messages.info(request, _('Sessions ended: %(count)s') % {'count': ended_count})
            _warn_apply_errors(request, errors)
        return redirect(_tab_url('profiles'))

    page_title = _('Edit VPN Profile') if vpn_profile else _('Add VPN Profile')
    form_description = {
        'size': 'col-lg-6',
        'content': _('''
        <h5>How it works</h5>
        <p>Users open the profile page, sign in, add their device and get its WireGuard configuration. When the session
        expires, the device loses access until the user signs in again.</p>

        <h5>Sign in</h5>
        <p>Local Password accepts users in the allowed groups. OpenID Connect (OIDC) and Email Code accept the emails
        and domains allowed by the method. TOTP can be combined with any of them. Methods, users and groups are managed
        in the Gatekeeper. Changing the methods ends all active sessions.</p>
        <p>To use OpenID Connect (OIDC), register this redirect URI with the provider, replacing the host with the
        address of this panel:
        <code>%(redirect_uri)s</code></p>

        <h5>Session</h5>
        <p>A session ends when its duration runs out, the schedule closes access or the profile is no longer valid,
        whichever comes first. A suspended peer keeps its configuration for the next session. A deleted peer gets a new
        configuration for each session.</p>

        <h5>Network</h5>
        <p>Use the reserved network as the source of a firewall rule to cover all current and future devices of the
        profile. Changes to the network options only affect new peers. Existing peers keep their settings.</p>

        <h5>Devices</h5>
        <p>Devices over the limit are refused or, if requests are allowed, wait for an administrator to approve them.
        If the configuration is shown only once, its private key is then erased and it cannot be downloaded again.</p>
        ''') % {'redirect_uri': 'https://panel.example.com/portal/oidc/callback/'},
    }
    return render(request, 'generic_form.html', {
        'page_title': page_title, 'form': form, 'form_description': form_description,
    })


@login_required
def view_delete_vpn_profile(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if user_acl.user_level < 50:
        return _access_denied(request)

    vpn_profile = get_object_or_404(allowed_profiles(user_acl), uuid=request.GET.get('uuid'))
    cancel_url = _tab_url('profiles')
    if vpn_profile.devices.exists():
        messages.error(request, _('VPN profile not deleted|Remove its devices first.'))
        return redirect(cancel_url)

    if request.method == 'POST':
        vpn_profile.delete()
        messages.success(request, _('VPN profile deleted|VPN profile deleted successfully.'))
        return redirect(cancel_url)

    return render(request, 'generic_delete_confirmation.html', {
        'page_title': _('Delete VPN Profile'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to delete the profile "%(name)s" and its session history?') % {
            'name': vpn_profile.name
        },
    })


@login_required
@require_POST
def view_update_vpn_device(request):
    """Approve or deny a request, or block and unblock an approved device."""
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if user_acl.user_level < 30:
        return _access_denied(request)

    device = get_object_or_404(
        VpnDevice.objects.filter(profile__in=allowed_profiles(user_acl)), uuid=request.GET.get('uuid')
    )
    # Action: (statuses that accept it, new status, message)
    actions = {
        'approve': (
            ('pending', 'denied'), 'approved', _('Device approved|The user can now activate it in the VPN Portal.')
        ),
        'deny': (('pending',), 'denied', _('Device denied|The request was denied.')),
        'block': (('approved',), 'blocked', _('Device blocked|The device cannot start new sessions.')),
        'unblock': (('blocked',), 'approved', _('Device unblocked|The device can start new sessions.')),
    }
    action = request.POST.get('action')
    if action not in actions:
        return HttpResponseBadRequest()
    accepted_statuses, new_status, message = actions[action]
    next_url = _tab_url('requests' if device.status == 'pending' else 'devices')

    updated = VpnDevice.objects.filter(pk=device.pk, status__in=accepted_statuses).update(
        status=new_status, decided_by=request.user, decided_at=timezone.now()
    )
    if not updated:
        messages.warning(request, _('Device not changed|Another user has already updated this device.'))
        return redirect(next_url)
    if action == 'block':
        errors = end_sessions(device.sessions.all(), 'ended_by_admin')[1]
        _warn_apply_errors(request, errors)
    messages.success(request, message)
    return redirect(next_url)


@login_required
def view_delete_vpn_device(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if user_acl.user_level < 30:
        return _access_denied(request)

    device = get_object_or_404(
        VpnDevice.objects.filter(profile__in=allowed_profiles(user_acl)), uuid=request.GET.get('uuid')
    )
    cancel_url = _tab_url('devices')
    if request.method == 'POST':
        errors = remove_device(device)
        messages.success(request, _('Device removed|The device and its peer were removed.'))
        _warn_apply_errors(request, errors)
        return redirect(cancel_url)

    return render(request, 'generic_delete_confirmation.html', {
        'page_title': _('Remove Device'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to remove the device "%(device)s" and its peer?') % {'device': device},
    })


@login_required
@require_POST
def view_end_vpn_session(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if user_acl.user_level < 30:
        return _access_denied(request)

    sessions = VpnSession.objects.filter(profile__in=allowed_profiles(user_acl))
    session = get_object_or_404(sessions, uuid=request.GET.get('uuid'))
    ended_count, errors = end_sessions(VpnSession.objects.filter(pk=session.pk), 'ended_by_admin')
    if ended_count:
        messages.success(request, _('Session ended|%(owner)s can sign in again. Block the device to prevent it.') % {
            'owner': session.owner
        })
    else:
        messages.warning(request, _('Session not found|The session is no longer active.'))
    _warn_apply_errors(request, errors)
    return redirect(_tab_url('sessions'))
