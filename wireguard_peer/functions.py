import ipaddress
import subprocess
from typing import Any, Dict, Optional, Tuple

from django.utils.translation import gettext_lazy as _

from routing_templates.models import RoutingTemplate
from wireguard.models import Peer, PeerAllowedIP, WireGuardInstance


def find_network_in_other_instance(wireguard_instance, allowed_ip, netmask):
    """
    Server side network of a peer of another instance that is the same as the given one. Each instance routes its
    peer networks to its own interface, so the same network on two instances cannot be routed: the second interface
    fails to start.
    """
    try:
        network = ipaddress.ip_network(f'{allowed_ip}/{netmask}', strict=False)
    except ValueError:
        return None
    other_networks = PeerAllowedIP.objects.filter(config_file='server').exclude(
        peer__wireguard_instance=wireguard_instance
    ).select_related('peer__wireguard_instance')
    for other_network in other_networks:
        try:
            if ipaddress.ip_network(f'{other_network.allowed_ip}/{other_network.netmask}', strict=False) == network:
                return other_network
        except ValueError:
            continue
    return None

def generate_peer_keys():
    private_key = subprocess.check_output('wg genkey', shell=True).decode('utf-8').strip()
    public_key = subprocess.check_output(f'echo {private_key} | wg pubkey', shell=True).decode('utf-8').strip()
    pre_shared_key = subprocess.check_output('wg genpsk', shell=True).decode('utf-8').strip()
    return {'private_key': private_key, 'public_key': public_key, 'pre_shared_key': pre_shared_key}


def generate_peer_default(wireguard_instance):
    default_routing_template = RoutingTemplate.objects.filter(wireguard_instance=wireguard_instance, default_template=True).first()
    free_ip_address = wireguard_instance.next_available_ip_address

    return {
        'name': '',
        **generate_peer_keys(),
        'persistent_keepalive': 25,
        'wireguard_instance': wireguard_instance,
        'allowed_ip': free_ip_address,
        'default_routing_template': default_routing_template,
    }


def func_create_new_peer(
        wireguard_instance: WireGuardInstance,
        overrides: Optional[Dict[str, Any]] = None,
) -> Tuple[Optional[Peer], str]:
    """
    Creates a new Peer using generate_peer_default(), allowing optional overrides.

    Supported override keys:
      - name
      - public_key
      - pre_shared_key
      - persistent_keepalive
      - private_key
      - allowed_ip
      - default_routing_template
      - allowed_ip_netmask (defaults to 32)
      - endpoint
      - active_worker
      - disabled_by_session
      - icon
      - speed_profile (when absent, the default speed profile of the instance; None for no profile)
    """
    new_peer_data = generate_peer_default(wireguard_instance)

    overrides = overrides or {}

    # avoid accidental mismatch / footguns
    forbidden_keys = {'wireguard_instance'}
    for k in forbidden_keys:
        if k in overrides:
            raise ValueError(f'Override not allowed: {k}')

    if overrides.get('allowed_ip'):
        if overrides.get('endpoint'):
            # A remote WireGuard server may use a tunnel address outside the network of this instance
            try:
                ipaddress.IPv4Address(str(overrides['allowed_ip']).strip())
            except ValueError:
                return None, str(_('Error creating peer|The specified IP address is not available.'))
            if PeerAllowedIP.objects.filter(config_file='server', priority=0, allowed_ip=overrides['allowed_ip']).exists():
                return None, str(_('Error creating peer|The specified IP address is not available.'))
        elif not wireguard_instance.check_available_ip_address(overrides.get('allowed_ip')):
            return None, str(_('Error creating peer|The specified IP address is not available.'))

    # apply overrides last
    new_peer_data.update(overrides)

    allowed_ip_netmask = int(new_peer_data.get('allowed_ip_netmask', 32) or 32)

    if new_peer_data.get('allowed_ip'):
        new_peer = Peer.objects.create(
            name=new_peer_data.get('name', ''),
            icon=new_peer_data.get('icon', ''),
            public_key=new_peer_data['public_key'],
            pre_shared_key=new_peer_data['pre_shared_key'],
            persistent_keepalive=new_peer_data.get('persistent_keepalive', 25),
            private_key=new_peer_data.get('private_key'),
            wireguard_instance=wireguard_instance,
            routing_template=new_peer_data.get('default_routing_template'),
            endpoint=new_peer_data.get('endpoint') or '',
            disabled_by_session=bool(new_peer_data.get('disabled_by_session')),
            active_worker=new_peer_data.get('active_worker') if new_peer_data.get('endpoint') else None,
            speed_profile=(
                new_peer_data['speed_profile'] if 'speed_profile' in new_peer_data
                else wireguard_instance.default_speed_profile
            ),
        )

        PeerAllowedIP.objects.create(
            config_file='server',
            peer=new_peer,
            allowed_ip=new_peer_data['allowed_ip'],
            priority=0,
            netmask=allowed_ip_netmask,
        )

        message = str(_('Peer created|Peer created successfully.'))
        return new_peer, message

    message = str(_('Error creating peer|No available IP address found for peer creation.'))
    return None, message
