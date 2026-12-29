import subprocess

from django.conf import settings
from django.db.models import Q, Prefetch
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from cluster.models import ClusterSettings
from firewall.models import FirewallRule, FirewallSettings, RedirectRule
from wireguard.models import PeerAllowedIP, WireGuardInstance, Peer

PRIMARY_HOSTNAME = 'wireguard-webadmin'
CLUSTER_NODE_HOSTNAME = 'cluster-node'


def get_peer_addresses(peers, include_networks):
    addresses = []
    for peer in peers.all():
        peer_ips = peer.peerallowedip_set.filter(config_file='server').order_by('priority')
        if not include_networks:
            peer_ips = peer_ips.filter(priority=0)
        
        if peer_ips.exists():
            addresses.extend([f"{peer_ip.allowed_ip}/{peer_ip.netmask}" for peer_ip in peer_ips])
        else:
            addresses.append(f"Missing IP for selected peer: {peer}")
    
    return addresses


def reset_firewall_to_default():
    for wireguard_instance in WireGuardInstance.objects.all():
        wireguard_instance.pending_changes = True
        wireguard_instance.legacy_firewall = False
        wireguard_instance.post_up = ''
        wireguard_instance.post_down = ''
        wireguard_instance.save()
    firewall_settings, firewall_settings_created = FirewallSettings.objects.get_or_create(name='global')
    firewall_settings.pending_changes = True
    firewall_settings.last_firewall_reset = timezone.now()
    firewall_settings.allow_peer_to_peer = True
    firewall_settings.allow_instance_to_instance = True
    firewall_settings.wan_interface = 'eth0'
    firewall_settings.default_forward_policy = 'drop'
    firewall_settings.save()

    FirewallRule.objects.all().delete()
    RedirectRule.objects.all().delete()

    FirewallRule.objects.create(
        firewall_chain='postrouting', sort_order=0, out_interface=firewall_settings.wan_interface, rule_action='masquerade', 
        description=_('Masquerade traffic from VPN to WAN'),
    )

    # This rule will now be fixed in the firewall header
    #FirewallRule.objects.create(
    #    firewall_chain='forward', sort_order=0, rule_action='accept', description='Allow established/related traffic', 
    #    state_established=True, state_related=True
    #    )

    FirewallRule.objects.create(
        firewall_chain='forward', sort_order=1, rule_action='reject', description=_('Reject traffic to private networks exiting on WAN interface'),
        in_interface='wg+', out_interface=firewall_settings.wan_interface, destination_ip='10.0.0.0', destination_netmask=8
        )
    FirewallRule.objects.create(
        firewall_chain='forward', sort_order=2, rule_action='reject', description=_('Reject traffic to private networks exiting on WAN interface'),
        in_interface='wg+', out_interface=firewall_settings.wan_interface, destination_ip='172.16.0.0', destination_netmask=12
        )
    FirewallRule.objects.create(
        firewall_chain='forward', sort_order=3, rule_action='reject', description=_('Reject traffic to private networks exiting on WAN interface'),
        in_interface='wg+', out_interface=firewall_settings.wan_interface, destination_ip='192.168.0.0', destination_netmask=16
        )
    FirewallRule.objects.create(
        firewall_chain='forward', sort_order=10, rule_action='accept', description=_('Allow traffic from VPN to WAN'),
        in_interface='wg+', out_interface=firewall_settings.wan_interface
        )
    return


def export_user_firewall():
    iptables_rules = []
    rules = FirewallRule.objects.all().order_by('firewall_chain', 'sort_order')

    for rule in rules:
        source_addresses = get_peer_addresses(rule.source_peer, rule.source_peer_include_networks)
        destination_addresses = get_peer_addresses(rule.destination_peer, rule.destination_peer_include_networks)

        # Adiciona source_ip/destination_ip às listas, se definidos
        if rule.source_ip:
            source_addresses.append(f"{rule.source_ip}/{rule.source_netmask}")
        if rule.destination_ip:
            destination_addresses.append(f"{rule.destination_ip}/{rule.destination_netmask}")

        # Caso especial: se não houver endereços de source e destination, cria uma lista vazia para garantir a execução do loop
        if not source_addresses:
            source_addresses = [None]
        if not destination_addresses:
            destination_addresses = [None]

        protocols = ['tcp', 'udp'] if rule.protocol == 'both' else [rule.protocol] if rule.protocol else ['']
        
        for protocol in protocols:
            for source in source_addresses:
                if source and "Missing IP for selected peer:" in source:
                    description = f" - {rule.description}" if rule.description else ""
                    iptables_rules.append(f"# {rule.sort_order} - {rule.uuid}{description} - {source}\n")
                    continue  

                for destination in destination_addresses:
                    if destination and "Missing IP for selected peer:" in destination:
                        description = f" - {rule.description}" if rule.description else ""
                        iptables_rules.append(f"# {rule.sort_order} - {rule.uuid}{description} - {destination}\n")
                        continue

                    description = f" - {rule.description}" if rule.description else ""
                    comment = f"# {rule.sort_order} - {rule.uuid}{description}\n"
                    
                    if rule.firewall_chain == "forward":
                        rule_base = "iptables -t filter -A WGWADM_FORWARD "
                    elif rule.firewall_chain == "postrouting":
                        rule_base = "iptables -t nat -A WGWADM_POSTROUTING "
                    else:
                        rule_base = f"#iptables -A {rule.firewall_chain.upper()} "
                    rule_protocol = f"-p {protocol} " if protocol else ""
                    rule_destination_port = f"--dport {rule.destination_port} " if rule.destination_port else ""
                    rule_source = f"-s {source} " if source else ""
                    rule_destination = f"-d {destination} " if destination else ""
                    rule_action = f"-j {rule.rule_action.upper()}"
                    rule_in_interface = f"-i {rule.in_interface} " if rule.in_interface else ""
                    rule_out_interface = f"-o {rule.out_interface} " if rule.out_interface else ""

                    states = []
                    if rule.state_new:
                        states.append("NEW")
                    if rule.state_related:
                        states.append("RELATED")
                    if rule.state_established:
                        states.append("ESTABLISHED")
                    if rule.state_invalid:
                        states.append("INVALID")
                    if rule.state_untracked:
                        states.append("UNTRACKED")

                    not_state = "! " if rule.not_state and states else ""
                    rule_state = f"-m state {not_state}--state {','.join(states)} " if states else ""

                    not_source = "! " if rule.not_source and source else ""
                    not_destination = "! " if rule.not_destination and destination else ""
                    
                    iptables_rule = f"{comment}{rule_base}{rule_in_interface}{rule_out_interface}{not_source}{rule_source}{not_destination}{rule_destination}{rule_state}{rule_protocol}{rule_destination_port}{rule_action}\n"
                    iptables_rules.append(iptables_rule)

    return "".join(iptables_rules)


def generate_redirect_dns_rules():
    wireguard_instance_list = WireGuardInstance.objects.all()
    firewall_settings, firewall_settings_created = FirewallSettings.objects.get_or_create(name='global')
    dns_redirect_rules = ''
    for wireguard_instance in wireguard_instance_list:
        dns_redirect_rules += f"# DNS Redirect for instance wg{wireguard_instance.instance_id}\n"
        dns_redirect_rules += f"iptables -t nat -A WGWADM_PREROUTING  -i wg{wireguard_instance.instance_id} -d {wireguard_instance.address} -p udp --dport 53 -j DNAT --to $DNS_IP:53\n"
        dns_redirect_rules += f"iptables -t nat -A WGWADM_PREROUTING  -i wg{wireguard_instance.instance_id} -d {wireguard_instance.address} -p tcp --dport 53 -j DNAT --to $DNS_IP:53\n"
        dns_redirect_rules += f"iptables -t nat -A WGWADM_POSTROUTING -i wg{wireguard_instance.instance_id} -o {firewall_settings.wan_interface} -d $DNS_IP -j MASQUERADE\n"
        dns_redirect_rules += f"iptables -t filter -A WGWADM_FORWARD  -i wg{wireguard_instance.instance_id} -o {firewall_settings.wan_interface} -d $DNS_IP -j ACCEPT\n"
    return dns_redirect_rules


def generate_route_policy_rules():
    route_policy_rules = ''
    route_policy_rules += '# Route policy rules\n'

    peers = (
        Peer.objects
        .filter(
            Q(routing_template__enforce_route_policy=True) |
            Q(wireguard_instance__enforce_route_policy=True)
        )
        .select_related('wireguard_instance', 'routing_template')
        .prefetch_related(
            Prefetch(
                "peerallowedip_set",
                queryset=PeerAllowedIP.objects.only("peer_id", "allowed_ip", "netmask", "priority", "config_file"),
            )
        )
        .order_by('wireguard_instance__instance_id', 'sort_order', 'name', 'public_key')
    )
    peers = list(peers) # evaluate queryset once (prefetch included)
    if not peers:
        route_policy_rules += '# No peers with enforce_route_policy enabled\n\n'
        return route_policy_rules

    for peer in peers:
        route_policy_rules += f"# Route policy for peer: {peer} - {peer.uuid}\n"

        sources = (peer.main_addresses or []) + (peer.announced_networks or [])
        destinations = peer.client_routes or ['0.0.0.0/0']

        if not sources:
            route_policy_rules += f"# Missing IPs for selected peer: {peer} - {peer.uuid}\n\n"
            continue

        if '0.0.0.0/0' in destinations:
            route_policy_rules += f"# Destination includes default route, skipping route policy for peer: {peer} - {peer.uuid}\n\n"
            continue

        for source in sources:
            for destination in destinations:
                route_policy_rules += (
                    f"iptables -t filter -A WGWADM_ROUTE_POLICY -i wg+ -s {source} -d {destination} -j RETURN\n"
                )

            route_policy_rules += (
                f"iptables -t filter -A WGWADM_ROUTE_POLICY -i wg+ -s {source} -j REJECT\n"
            )

        route_policy_rules += "\n"

    return route_policy_rules


def apply_route_policy_rules() -> str:
    """
    Replace the route policy rules of the running firewall in a single step, without touching the other chains or
    leaving the peers without restrictions meanwhile. Returns an error message, or an empty string.
    """
    chain = 'WGWADM_ROUTE_POLICY'
    chain_check = subprocess.run(['iptables', '-t', 'filter', '-S', chain], capture_output=True, text=True)
    if chain_check.returncode != 0:
        # The firewall is not running: its script loads the rules together with the interfaces
        return ''
    command_prefix = 'iptables -t filter '
    rules = [
        line.removeprefix(command_prefix)
        for line in generate_route_policy_rules().splitlines() if line.startswith(command_prefix)
    ]
    restore_input = '\n'.join(['*filter', f':{chain} - [0:0]', *rules, 'COMMIT', ''])
    restore = subprocess.run(['iptables-restore', '--noflush'], input=restore_input, capture_output=True, text=True)
    return restore.stderr.strip() or 'iptables-restore failed' if restore.returncode != 0 else ''


def generate_firewall_header(cluster_node=False):
    header = '''#!/bin/bash
# Description: Firewall rules for WireGuard WebAdmin
# Do not edit this file directly. Use the web interface to manage firewall rules.
#
'''
    if not cluster_node:
        # Cluster nodes compare scripts by hash, so their copy must not change on every generation
        header += f"# This script was generated by WireGuard WebAdmin on {timezone.now().strftime('%Y-%m-%d %H:%M:%S %Z')}\n#\n"
        header += '''DNS_IP=$(getent hosts wireguard-webadmin-dns | awk '{ print $1 }')
if [ -z "$DNS_IP" ]; then
    DNS_IP="127.0.0.250"
fi
'''
    header += '''
iptables -t nat    -N WGWADM_POSTROUTING >> /dev/null 2>&1
iptables -t nat    -N WGWADM_PREROUTING  >> /dev/null 2>&1
iptables -t filter -N WGWADM_FORWARD     >> /dev/null 2>&1
iptables -t filter -N WGWADM_ROUTE_POLICY >> /dev/null 2>&1

iptables -t nat    -F WGWADM_POSTROUTING
iptables -t nat    -F WGWADM_PREROUTING
iptables -t filter -F WGWADM_FORWARD
iptables -t filter -F WGWADM_ROUTE_POLICY
iptables -t filter -F FORWARD
iptables -t filter -F INPUT

iptables -t nat    -D POSTROUTING -j WGWADM_POSTROUTING >> /dev/null 2>&1
iptables -t nat    -D PREROUTING  -j WGWADM_PREROUTING  >> /dev/null 2>&1
iptables -t filter -D FORWARD     -j WGWADM_FORWARD     >> /dev/null 2>&1

iptables -t nat    -I POSTROUTING -j WGWADM_POSTROUTING
iptables -t nat    -I PREROUTING  -j WGWADM_PREROUTING

iptables -t filter -A FORWARD -m state --state RELATED,ESTABLISHED -j ACCEPT
'''
    if not cluster_node:
        # DNS queries reach this chain with the address of the DNS container, which is not in the routes of the peers
        for protocol in ('udp', 'tcp'):
            header += f'iptables -t filter -A FORWARD -i wg+ -d $DNS_IP -p {protocol} --dport 53 -j ACCEPT\n'
    header += '''iptables -t filter -A FORWARD -i wg+ -j WGWADM_ROUTE_POLICY
iptables -t filter -A FORWARD        -j WGWADM_FORWARD
'''
    if not cluster_node and not settings.VPN_CLIENTS_CAN_ACCESS_DJANGO:
        header += 'iptables -t filter -A INPUT -i wg+ -p tcp --dport 8000 -j REJECT\n'

    return header


def generate_firewall_footer():
    firewall_settings, firewall_settings_created = FirewallSettings.objects.get_or_create(name='global')
    if firewall_settings.default_forward_policy == 'reject':
        firewall_settings.default_forward_policy = 'drop'
        firewall_settings.save()
    deny_policy = 'DROP'

    footer = '# The following rules come from Firewall settings\n'
    footer += '# Default FORWARD policy\n'
    footer += f'iptables -t filter -P FORWARD {firewall_settings.default_forward_policy.upper()}\n'

    footer += '# Same instance Peer to Peer traffic\n'
    for wireguard_instance in WireGuardInstance.objects.all().order_by('instance_id'):
        footer += f'iptables -t filter -A WGWADM_FORWARD -i wg{wireguard_instance.instance_id} -o wg{wireguard_instance.instance_id} -j '
        footer += 'ACCEPT\n' if firewall_settings.allow_peer_to_peer else deny_policy + "\n"
    footer += '# Instance to Instance traffic\n'
    footer += 'iptables -t filter -A WGWADM_FORWARD -i wg+ -o wg+ -j '
    footer += 'ACCEPT\n' if firewall_settings.allow_instance_to_instance else deny_policy + "\n"
    return footer


def generate_port_forward_firewall(server_hostname=PRIMARY_HOSTNAME, worker=None):
    firewall_settings, firewall_settings_created = FirewallSettings.objects.get_or_create(name='global')
    redirect_firewall = ''
    wan_interface = firewall_settings.wan_interface
    distributed = ClusterSettings.is_distributed()
    server_worker_id = worker.id if worker else None

    for redirect_rule in RedirectRule.objects.select_related('wireguard_instance').order_by('port'):
        # In the distributed cluster mode only the server that runs the instance forwards the port
        if distributed and redirect_rule.wireguard_instance and redirect_rule.wireguard_instance.worker_id != server_worker_id:
            continue
        description = f" - {redirect_rule.description} " if redirect_rule.description else ""
        rule_destination = redirect_rule.ip_address
        try:
            if redirect_rule.port_forward:
                destination_port = int(redirect_rule.port_forward)
            else:
                destination_port = redirect_rule.port
        except:
            destination_port = redirect_rule.port

        if redirect_rule.peer:
            peer_allowed_ip_address = PeerAllowedIP.objects.filter(peer=redirect_rule.peer, config_file='server', netmask=32, priority=0).first()
            if peer_allowed_ip_address:
                rule_destination = peer_allowed_ip_address.allowed_ip
        if rule_destination:
            rule_text =  f"# {redirect_rule.port}/{redirect_rule.protocol} - {redirect_rule.uuid} - Port Forward Rule set{description}\n"
            rule_text += f"iptables -t nat    -A WGWADM_PREROUTING  -p {redirect_rule.protocol} -d {server_hostname} -i {wan_interface} --dport {redirect_rule.port} -j DNAT --to-dest {rule_destination}:{destination_port}\n"
            
            if redirect_rule.masquerade_source:
                rule_text   += f"iptables -t nat    -A WGWADM_POSTROUTING -p {redirect_rule.protocol} -d {rule_destination} -o wg+ --dport {destination_port} -j MASQUERADE\n"
            
            if redirect_rule.add_forward_rule:
                rule_text   += f"iptables -t filter -A WGWADM_FORWARD     -p {redirect_rule.protocol} -d {rule_destination} -i {wan_interface} -o wg+  --dport {destination_port} -j ACCEPT\n"
            
            redirect_firewall += rule_text

        else:
            rule_text =  f"# {redirect_rule.port}/{redirect_rule.protocol} - {redirect_rule.uuid} - Port Forward Rule set{description} - Missing IP for selected peer: {redirect_rule.peer}\n"
            redirect_firewall += rule_text
            
    return redirect_firewall

def generate_firewall_script(cluster_node=False, worker=None):
    """
    Build wg-firewall.sh for the primary server or for a cluster node. On cluster nodes dnsmasq shares the
    network namespace of the node, so DNS is answered directly on the instance address without DNAT.
    The worker selects the port forwards of the instances it runs in the distributed cluster mode.
    """
    firewall_content = generate_firewall_header(cluster_node=cluster_node)
    if not cluster_node:
        firewall_content += generate_redirect_dns_rules()
    firewall_content += generate_port_forward_firewall(
        server_hostname=CLUSTER_NODE_HOSTNAME if cluster_node else PRIMARY_HOSTNAME, worker=worker
    )
    firewall_content += generate_route_policy_rules()
    firewall_content += export_user_firewall()
    firewall_content += generate_firewall_footer()
    return firewall_content
