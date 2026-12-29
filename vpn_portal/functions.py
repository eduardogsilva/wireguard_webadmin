import ipaddress
import logging
import subprocess
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.utils.translation import gettext as _

from user_manager.models import UserAcl
from vpn_portal.access import (
    get_access_window, get_account_expiry, get_credential_fingerprint, get_session_expiry, session_has_access,
)
from vpn_portal.limits import delete_old_attempts
from vpn_portal.models import PortalLogin, VpnDevice, VpnProfile, VpnSession
from wireguard.models import Peer
from wireguard_peer.functions import func_create_new_peer, generate_peer_keys
from wireguard_tools.functions import func_reload_wireguard_interface, process_lock
from wireguard_tools.views import (
    apply_firewall, export_wireguard_configuration, generate_peer_config,
)

logger = logging.getLogger(__name__)

PEER_NAME_MAX_LENGTH = 100
HISTORY_DAYS = 90
# After these ends the same login cannot start another session
ENDS_THE_LOGIN = ('ended_by_admin', 'access_removed')


def allowed_profiles(user_acl: UserAcl):
    """Profiles of the peer groups of the user, or all of them for users who are not limited to peer groups."""
    profiles = VpnProfile.objects.all()
    peer_groups = user_acl.peer_groups.all()
    if not peer_groups:
        return profiles
    return profiles.filter(
        Q(peer_group__in=peer_groups) | Q(wireguard_instance__peergroup__in=peer_groups)
    ).distinct()


def apply_instances(instances):
    """Apply the peers of the instances even without the automatic apply: a session starts and ends on time."""
    errors = []
    for wireguard_instance in instances:
        export_wireguard_configuration(wireguard_instance)
        success, message = func_reload_wireguard_interface(wireguard_instance)
        if not success:
            logger.error('VPN Portal: wg%s was not updated: %s', wireguard_instance.instance_id, message)
            errors.append(f'wg{wireguard_instance.instance_id}: {message}')
    return errors


def create_device_peer(device: VpnDevice):
    """
    Create the peer of an approved device, disabled until a session starts. The firewall rules of the peer are in
    place before it can be enabled. Returns the peer, or None and an error message.
    """
    profile = device.profile
    wireguard_instance = profile.wireguard_instance
    # The name is written to the WireGuard configuration: a line break would add options to it
    peer_name = ''.join(character for character in str(device) if character.isprintable())
    overrides = {
        'name': peer_name[:PEER_NAME_MAX_LENGTH],
        'disabled_by_session': True,
        'icon': profile.icon,
    }
    if profile.routing_template:
        overrides['default_routing_template'] = profile.routing_template
    if profile.speed_profile:
        overrides['speed_profile'] = profile.speed_profile

    with process_lock('vpn_portal_peer'):
        device.refresh_from_db()
        if device.peer:
            return device.peer, ''
        if device.status != 'approved':
            return None, _('This device is not approved.')
        if profile.address_pool:
            free_ip_address = wireguard_instance.first_available_ip_address(
                pool=ipaddress.IPv4Network(profile.address_pool)
            )
            if not free_ip_address:
                return None, _("No IP addresses are available in this profile's reserved network.")
            overrides['allowed_ip'] = free_ip_address
        peer, message = func_create_new_peer(wireguard_instance, overrides)
        if not peer:
            return None, message
        device.peer = peer
        device.save()
        if profile.peer_group:
            profile.peer_group.peer.add(peer)

    firewall_errors = apply_firewall()
    if firewall_errors:
        # Without its rules the peer could reach more than its routing template allows
        VpnDevice.objects.filter(pk=device.pk).update(peer=None)
        peer.delete()
        return None, _('The firewall rules for this device could not be applied.')
    return peer, ''


def start_session(device: VpnDevice, identity):
    """
    Start the session of a device, or renew it, with the current login. The other active sessions of the account in the
    profile receive the same end, because a login is valid for all of them. Returns why it was
    refused, or an empty message, and the errors found when applying it.
    """
    profile = device.profile
    with process_lock('vpn_portal_session'):
        device = VpnDevice.objects.filter(pk=device.pk).select_related('peer').first()
        if not device or device.status != 'approved':
            return _('This device is not approved.'), []
        expires_at = get_session_expiry(
            profile, identity.login_at, account_expiry=get_account_expiry(profile, identity)
        )
        if not expires_at:
            return _('Access is currently unavailable, or you need to sign in again.'), []
        # Any device of the account counts, otherwise adding it again would be a way around
        if VpnSession.objects.filter(
            profile=profile, owner=identity.owner, end_reason__in=ENDS_THE_LOGIN, ended_at__gte=identity.login_at
        ).exists():
            return _('Your access was ended. Sign in again to reactivate it.'), []
        if device.peer and device.peer.suspended:
            return _('This device was suspended by an administrator.'), []

        if not device.active_session:
            if device.peer and profile.suspend_mode == 'delete':
                # Left by a session whose end could not be applied: its keys must not return
                replace_peer_keys(device.peer)
            peer, message = create_device_peer(device)
            if not peer:
                return message, []
            with transaction.atomic():
                VpnSession.objects.create(
                    profile=profile, device=device, owner=device.owner, device_name=device.name, expires_at=expires_at
                )
                Peer.objects.filter(pk=peer.pk).update(disabled_by_session=False, icon=profile.icon)
        extend_sessions(profile, identity, expires_at)
    return '', apply_instances([profile.wireguard_instance])


def extend_sessions(profile, identity, expires_at):
    """
    Link the active sessions of the account in the profile to the current login and extend them. A session never
    becomes shorter. Returns the number of extended sessions.
    """
    sessions = VpnSession.objects.filter(
        profile=profile, ended_at__isnull=True,
        device__owner_type=identity.owner_type, device__owner=identity.owner,
    )
    sessions.update(
        login_method=identity.method, client_ip=identity.client_ip or None,
        credential=get_credential_fingerprint(profile, identity.owner_type, identity.owner),
    )
    return sessions.filter(expires_at__lt=expires_at).update(expires_at=expires_at)


def renew_sessions(profile, identity):
    """Extend every active session of the account with the current login. Returns the number of renewed sessions."""
    with process_lock('vpn_portal_session'):
        expires_at = get_session_expiry(
            profile, identity.login_at, account_expiry=get_account_expiry(profile, identity)
        )
        return extend_sessions(profile, identity, expires_at) if expires_at else 0


def apply_profile_icon(profile):
    Peer.objects.filter(vpn_device__profile=profile).exclude(icon=profile.icon).update(icon=profile.icon)


def replace_peer_keys(peer):
    """New keys for the same peer, which makes the configuration in use by the device invalid."""
    Peer.objects.filter(pk=peer.pk).update(**generate_peer_keys())


def replace_configuration(device: VpnDevice):
    """Replace the keys of a device, keeping its address, approval and session. Returns the same as start_session."""
    with process_lock('vpn_portal_session'):
        peer = Peer.objects.filter(vpn_device=device).first()
        if not peer:
            return _('This device does not have a configuration yet.'), []
        replace_peer_keys(peer)
        apply_profile_icon(device.profile)
    return '', apply_instances([peer.wireguard_instance]) if peer.enabled else []


def take_configuration(device: VpnDevice, server_address=None):
    """
    Configuration of the device with its private key, or None when it is no longer available. When the profile shows it
    only once, the private key is erased here.
    """
    with process_lock('vpn_portal_session'):
        peer = Peer.objects.filter(vpn_device=device).first()
        if not peer or not peer.private_key:
            return None
        configuration = generate_peer_config(peer.uuid, server_address=server_address)
        if device.profile.show_config_once:
            Peer.objects.filter(pk=peer.pk).update(private_key='')
    return configuration


def register_device(profile, identity, name):
    """
    Add a device to the account, approved or as a request, according to the profile. Returns the device, or None and
    an error message.
    """
    with process_lock('vpn_portal_device'):
        devices = VpnDevice.objects.filter(profile=profile, owner_type=identity.owner_type, owner=identity.owner)
        statuses = list(devices.values_list('status', flat=True))
        if 'pending' in statuses:
            return None, _('You already have a device waiting for approval.')
        device_count = statuses.count('approved') + statuses.count('blocked')
        over_limit = bool(profile.device_limit) and device_count >= profile.device_limit
        if over_limit and not profile.allow_device_requests:
            return None, _('You have reached the device limit.')
        needs_approval = (
            over_limit
            or (profile.approve_first_device and not device_count)
            # Otherwise a new device would be a way around the block
            or 'blocked' in statuses
        )
        device = VpnDevice.objects.create(
            profile=profile, owner_type=identity.owner_type, owner=identity.owner, name=name,
            status='pending' if needs_approval else 'approved',
        )
    if device.status == 'approved' and profile.suspend_mode == 'suspend':
        peer, message = create_device_peer(device)
        if not peer:
            device.delete()
            return None, message
    return device, ''


def close_sessions(sessions, end_reason):
    """End the active sessions of a queryset, without applying it. Returns their number and the affected instances."""
    now = timezone.now()
    instances = {}
    ended_count = 0
    # The queryset is only read inside the lock, so a session renewed meanwhile is not ended
    with process_lock('vpn_portal_session'):
        active_sessions = sessions.filter(ended_at__isnull=True).select_related('profile__wireguard_instance')
        for session in active_sessions:
            VpnSession.objects.filter(pk=session.pk).update(ended_at=now, end_reason=end_reason)
            VpnDevice.objects.filter(pk=session.device_id).update(last_used_at=now)
            ended_count += 1
            if Peer.objects.filter(vpn_device=session.device_id).update(disabled_by_session=True):
                instances[session.profile.wireguard_instance_id] = session.profile.wireguard_instance
    return ended_count, instances


def delete_finished_peers():
    """
    Delete the peers without a session of the profiles that do not keep them. It runs after the interfaces are updated:
    a peer that could not be removed from them is kept, so the next attempt still knows about it.
    """
    with process_lock('vpn_portal_session'):
        devices = VpnDevice.objects.filter(
            profile__suspend_mode='delete', peer__disabled_by_session=True
        ).select_related('peer')
        peers = [device.peer for device in devices]
        for peer in peers:
            # The device is kept: deleting a peer that is still linked would delete it too
            VpnDevice.objects.filter(peer=peer).update(peer=None)
            peer.delete()
    return apply_firewall() if peers else []


def end_sessions(sessions, end_reason):
    """
    End the active sessions of a queryset and disable or delete their peers, according to the profile. Returns the
    number of ended sessions and a list of errors.
    """
    ended_count, instances = close_sessions(sessions, end_reason)
    errors = apply_instances(instances.values()) or delete_finished_peers()
    return ended_count, errors


def find_outdated_instances():
    """
    Instances whose running interface still has a peer of the portal without a session, because the end of the session
    could not be applied at the time.
    """
    disabled_keys = {}
    for peer in Peer.objects.filter(vpn_device__isnull=False, disabled_by_session=True).select_related(
        'wireguard_instance'
    ):
        disabled_keys.setdefault(peer.wireguard_instance, set()).add(peer.public_key)
    outdated_instances = {}
    for wireguard_instance, public_keys in disabled_keys.items():
        running = subprocess.run(
            ['wg', 'show', f'wg{wireguard_instance.instance_id}', 'peers'], capture_output=True, text=True
        )
        if public_keys & set(running.stdout.split()):
            outdated_instances[wireguard_instance.pk] = wireguard_instance
    return outdated_instances


def remove_unused_devices():
    """Remove the devices without a session for longer than their profile allows. Returns their number and instances."""
    now = timezone.now()
    instances = {}
    removed_count = 0
    for profile in VpnProfile.objects.filter(remove_unused_after__isnull=False):
        # Blocked devices stay, otherwise the block would end with them
        unused_devices = profile.devices.filter(status='approved').annotate(
            last_change=Coalesce('last_used_at', 'decided_at', 'created')
        ).filter(last_change__lt=now - timedelta(days=profile.remove_unused_after))
        for device in unused_devices:
            with process_lock('vpn_portal_session'):
                if device.active_session:
                    continue
                if device.peer:
                    instances[profile.wireguard_instance_id] = profile.wireguard_instance
                    device.peer.delete()
                else:
                    device.delete()
            removed_count += 1
    return removed_count, instances


def process_sessions():
    """
    Periodic task: end the sessions that expired or lost the access, remove unused devices and apply again what could
    not be applied before. Each instance is reloaded once.
    """
    now = timezone.now()
    active_sessions = VpnSession.objects.filter(ended_at__isnull=True)
    expired_count, instances = close_sessions(active_sessions.filter(expires_at__lte=now), 'expired')

    closed_sessions = []
    refused_sessions = []
    for session in active_sessions.select_related('profile__schedule_profile', 'device'):
        if not session_has_access(session):
            refused_sessions.append(session.pk)
        elif not get_access_window(session.profile, now).is_open:
            closed_sessions.append(session.pk)
    for session_ids, end_reason in ((closed_sessions, 'expired'), (refused_sessions, 'access_removed')):
        if session_ids:
            ended_count, ended_instances = close_sessions(active_sessions.filter(pk__in=session_ids), end_reason)
            instances.update(ended_instances)
            expired_count += ended_count if end_reason == 'expired' else 0

    removed_count, removed_instances = remove_unused_devices()
    instances.update(removed_instances)
    instances.update(find_outdated_instances())

    errors = apply_instances(instances.values())
    if not errors:
        errors = delete_finished_peers()
    if removed_instances:
        errors += apply_firewall()
    VpnSession.objects.filter(ended_at__lt=now - timedelta(days=HISTORY_DAYS)).delete()
    PortalLogin.objects.filter(expires_at__lte=now).delete()
    delete_old_attempts()
    return {
        'expired_sessions': expired_count,
        'refused_sessions': len(refused_sessions),
        'removed_devices': removed_count,
        'errors': errors,
    }


def remove_device(device: VpnDevice):
    """Remove a device and its peer. Returns a list of errors."""
    peer = device.peer
    if not peer:
        device.delete()
        return []
    wireguard_instance = peer.wireguard_instance
    peer.delete()
    return apply_instances([wireguard_instance]) + apply_firewall()
