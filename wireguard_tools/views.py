import glob
import logging
import os
import re
import subprocess
from io import BytesIO

import qrcode
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Prefetch
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from app_gateway.caddy_config_export import auto_apply_caddy_config
from cluster.models import ClusterSettings, Worker
from firewall.models import RedirectRule, FirewallSettings
from firewall.tools import apply_route_policy_rules, generate_firewall_script
from gatekeeper.models import AuthMethod
from user_manager.models import UserAcl
from vpn_invite.models import PeerInvite
from wgwadmlibrary.tools import user_has_access_to_peer
from wireguard.models import Peer, PeerAllowedIP, WireGuardInstance
from wireguard_tools.forms import EmailSettingsForm
from wireguard_tools.functions import (
    CLUSTER_WIREGUARD_CONFIG_DIR, WIREGUARD_CONFIG_DIR, get_instance_config_dir, has_invite_access,
    peer_config_lines, process_lock, stop_primary_interfaces, sync_interface_routes,
)
from wireguard_tools.models import EmailSettings
from wireguard_tools.speed_limits import apply_speed_limits

logger = logging.getLogger(__name__)


def clean_command_field(command_field):
    cleaned_field = re.sub(r'[\r\n]+', '; ', command_field)
    cleaned_field = re.sub(r'[\x00-\x1F\x7F]+', '', cleaned_field)
    return cleaned_field


def generate_peer_config(peer_uuid, server_address=None):
    peer = get_object_or_404(Peer, uuid=peer_uuid)
    wg_instance = peer.wireguard_instance

    if not peer.main_addresses:
        return "No IP with priority zero found for this peer."

    client_address = ", ".join(peer.main_addresses)
    allowed_ips_line = ", ".join(peer.client_routes)

    dns_entries = [wg_instance.dns_primary, wg_instance.dns_secondary]
    dns_line = ", ".join(filter(None, dns_entries))
    if dns_line and wg_instance.dns_search_domains:
        dns_line += f", {wg_instance.dns_search_domains}"

    hosting_worker = wg_instance.hosting_worker
    if hosting_worker and hosting_worker.server_address:
        # Distributed cluster mode: the instance only runs on this worker
        endpoint = f"{hosting_worker.server_address}:{wg_instance.listen_port}"
    elif server_address:
        endpoint = server_address
    else:
        endpoint = f"{wg_instance.hostname}:{wg_instance.listen_port}"

    config_lines = [
        "[Interface]",
        f"PrivateKey = {peer.private_key}",
        f"Address = {client_address}",
        f"DNS = {dns_line}" if dns_line else "",
        f"MTU = {settings.WIREGUARD_MTU}" if settings.WIREGUARD_MTU else "",
        "\n[Peer]",
        f"PublicKey = {wg_instance.public_key}",
        f"Endpoint = {endpoint}",
        f"AllowedIPs = {allowed_ips_line}",
        f"PresharedKey = {peer.pre_shared_key}" if peer.pre_shared_key else "",
        f"PersistentKeepalive = {peer.persistent_keepalive}",
    ]
    return "\n".join(config_lines)


def get_worker_server_address(wireguard_instance, worker_uuid):
    """Endpoint of the instance on a worker chosen by the user, or None for the default endpoint."""
    # In the distributed cluster mode the endpoint is always the server that runs the instance
    if not worker_uuid or ClusterSettings.is_distributed():
        return None
    try:
        worker = Worker.objects.get(uuid=worker_uuid)
    except (Worker.DoesNotExist, ValueError, ValidationError):
        return None
    return f"{worker.server_address}:{wireguard_instance.listen_port}"


def generate_qrcode_image(content):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(content)
    qr.make(fit=True)
    image_file = BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(image_file)
    return image_file.getvalue()


def export_firewall_configuration():
    firewall_content = generate_firewall_script()
    firewall_path = "/etc/wireguard/wg-firewall.sh"
    with open(firewall_path, "w") as firewall_file:
        firewall_file.write(firewall_content)
    subprocess.run(['chmod', '+x', firewall_path], check=True)
    return


def apply_firewall():
    """Update the rules of each peer on the running firewall and on the script used when the interfaces start."""
    with process_lock('firewall'):
        export_firewall_configuration()
        error = apply_route_policy_rules()
    if error:
        logger.error('The running firewall was not updated: %s', error)
    return [error] if error else []


def update_firewall(request, wireguard_instance):
    """Apply the route policy after a peer or its routing template changes, or mark the instance as pending."""
    if not settings.AUTO_APPLY:
        WireGuardInstance.objects.filter(pk=wireguard_instance.pk).update(pending_changes=True)
        return
    errors = apply_firewall()
    if errors:
        messages.warning(request, _('Firewall not updated|') + '; '.join(errors))


def set_instance_to_include_firewall():
    firewall_settings, firewall_settings_created = FirewallSettings.objects.get_or_create(name='global')
    instance_to_execute_firewall = firewall_settings.instance_to_execute_firewall
    # The firewall script runs from the PostUp of an instance that runs on the primary server
    if instance_to_execute_firewall and not instance_to_execute_firewall.hosting_worker:
        return instance_to_execute_firewall, False

    primary_instances = [
        instance for instance in WireGuardInstance.objects.order_by('instance_id') if not instance.hosting_worker
    ]
    instance_to_execute_firewall = primary_instances[0] if primary_instances else None
    if firewall_settings.instance_to_execute_firewall != instance_to_execute_firewall:
        firewall_settings.instance_to_execute_firewall = instance_to_execute_firewall
        firewall_settings.save()
    return instance_to_execute_firewall, True


def _apply_speed_limits_with_warning(request, interface_name, config_path):
    """Apply the speed limits of a running interface. A failure is shown as a warning and never stops the interface."""
    speed_limit_errors = apply_speed_limits(interface_name, config_path)
    if speed_limit_errors:
        messages.warning(
            request, _('Speed limits not fully applied') + f" {interface_name}|{'; '.join(speed_limit_errors)}"
        )


def export_wireguard_configuration(instance_only: WireGuardInstance = None):
    # Another request must not read a configuration that is still being written, or write an older one over it
    with process_lock('wireguard_config'):
        write_wireguard_configuration(instance_only)


def write_wireguard_configuration(instance_only: WireGuardInstance = None):
    cleanup_orphaned = True
    instance_to_execute_firewall, force_export_all_instances = set_instance_to_include_firewall()

    if instance_only and not force_export_all_instances:
        instances = WireGuardInstance.objects.filter(uuid=instance_only.uuid)
        cleanup_orphaned = False
    else:
        instances = WireGuardInstance.objects.all()

    os.makedirs(WIREGUARD_CONFIG_DIR, exist_ok=True)
    os.makedirs(CLUSTER_WIREGUARD_CONFIG_DIR, exist_ok=True)
    config_dirs = {instance.uuid: get_instance_config_dir(instance) for instance in instances}

    firewall_inserted = False

    for config_dir in (WIREGUARD_CONFIG_DIR, CLUSTER_WIREGUARD_CONFIG_DIR):
        expected_conf_set = {
            f"wg{instance.instance_id}.conf" for instance in instances if config_dirs[instance.uuid] == config_dir
        }
        if cleanup_orphaned:
            orphaned_files = glob.glob(os.path.join(config_dir, "wg[0-9]*.conf"))
        else:
            # An exported instance may have moved between the primary server and a worker
            orphaned_files = [
                os.path.join(config_dir, f"wg{instance.instance_id}.conf")
                for instance in instances if config_dirs[instance.uuid] != config_dir
            ]
        for old_conf_file in orphaned_files:
            filename = os.path.basename(old_conf_file)
            if filename not in expected_conf_set and os.path.isfile(old_conf_file):
                logging.info("Removing abandoned WireGuard config: %s", old_conf_file)
                try:
                    os.remove(old_conf_file)
                except (FileNotFoundError, PermissionError):
                    continue

    for instance in instances:
        if instance.legacy_firewall:
            post_up_processed = clean_command_field(instance.post_up) if instance.post_up else ""
            post_down_processed = clean_command_field(instance.post_down) if instance.post_down else ""

            if post_up_processed:
                post_up_processed += '; '
            if post_down_processed:
                post_down_processed += '; '

            for redirect_rule in RedirectRule.objects.filter(wireguard_instance=instance):
                rule_text_up = ""
                rule_text_down = ""
                rule_destination = redirect_rule.ip_address
                if redirect_rule.peer:
                    peer_allowed_ip_address = PeerAllowedIP.objects.filter(config_file='server', peer=redirect_rule.peer, netmask=32, priority=0).first()
                    if peer_allowed_ip_address:
                        rule_destination = peer_allowed_ip_address.allowed_ip
                if rule_destination:
                    rule_text_up = f"iptables -t nat -A PREROUTING -p {redirect_rule.protocol} -d wireguard-webadmin --dport {redirect_rule.port} -j DNAT --to-dest {rule_destination}:{redirect_rule.port} ; "
                    rule_text_down = f"iptables -t nat -D PREROUTING -p {redirect_rule.protocol} -d wireguard-webadmin --dport {redirect_rule.port} -j DNAT --to-dest {rule_destination}:{redirect_rule.port} ; "
                    if redirect_rule.add_forward_rule:
                        rule_text_up += f"iptables -A FORWARD -d {rule_destination} -p {redirect_rule.protocol} --dport {redirect_rule.port} -j ACCEPT ; "
                        rule_text_down += f"iptables -D FORWARD -d {rule_destination} -p {redirect_rule.protocol} --dport {redirect_rule.port} -j ACCEPT ; "
                    if redirect_rule.masquerade_source:
                        rule_text_up += f"iptables -t nat -A POSTROUTING -d {rule_destination} -p {redirect_rule.protocol} --dport {redirect_rule.port} -j MASQUERADE ; "
                        rule_text_down += f"iptables -t nat -D POSTROUTING -d {rule_destination} -p {redirect_rule.protocol} --dport {redirect_rule.port} -j MASQUERADE ; "
                    post_up_processed += rule_text_up
                    post_down_processed += rule_text_down

            pass
        else:
            post_down_processed = ''

            if not firewall_inserted and instance == instance_to_execute_firewall:
                post_up_processed = '/etc/wireguard/wg-firewall.sh'
                firewall_inserted = True
            else:
                post_up_processed = ''

        config_lines = [
            "[Interface]",
            f"PrivateKey = {instance.private_key}",
            f"Address = {instance.address}/{instance.netmask}",
            f"ListenPort = {instance.listen_port}",
        ]

        if settings.WIREGUARD_MTU:
            config_lines.append(f"MTU = {settings.WIREGUARD_MTU}")

        if post_up_processed:
            config_lines.append(f"PostUp = {post_up_processed}")
        if post_down_processed:
            config_lines.append(f"PostDown = {post_down_processed}")

        config_lines.append("")

        peers = (
            Peer.objects
            .filter(wireguard_instance=instance, suspended=False, disabled_by_schedule=False, disabled_by_session=False)
            .select_related("speed_profile")
            .prefetch_related(
                Prefetch(
                    "peerallowedip_set",
                    queryset=PeerAllowedIP.objects.filter(config_file="server").order_by("priority"),
                )
            )
        )

        for peer in peers:
            # Only one server connects to the remote endpoint of a peer
            if peer.endpoint and peer.endpoint_worker != instance.hosting_worker:
                continue
            config_lines.extend(peer_config_lines(peer))

        config_content = "\n".join(config_lines)
        config_path = os.path.join(config_dirs[instance.uuid], f"wg{instance.instance_id}.conf")

        with open(config_path, "w") as config_file:
            config_file.write(config_content)
    return


@login_required
def view_export_wireguard_configs(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})

    export_wireguard_configuration()
    export_firewall_configuration()

    if request.GET.get('action') == 'update_and_restart' or request.GET.get('action') == 'update_and_reload':
        messages.success(request, _("Export successful!|WireGuard configuration files have been exported to /etc/wireguard/."))
    else:
        messages.success(request, _("Export successful!|WireGuard configuration files have been exported to /etc/wireguard/. Don't forget to restart the interfaces."))
    if request.GET.get('action') == 'update_and_restart':
        return redirect('/tools/restart_wireguard/?action=dismiss_warning')
    elif request.GET.get('action') == 'update_and_reload':
        return redirect('/tools/restart_wireguard/?action=dismiss_warning&mode=reload')
    return redirect('/status/')


def download_config_or_qrcode(request):
    # This view is used for private and public use. If the user is not authenticated properly, it will return a 404 instead of 403 to avoid leaking any further information.
    params = request.POST if request.method == 'POST' else request.GET
    if request.method == 'POST' or params.get('token'):
        if not params.get('token') or not params.get('password'):
            raise Http404
        # Otherwise passwords could be tried here, without the challenge of the invite page
        if not has_invite_access(params.get('token'), params.get('access', '')):
            raise Http404
        PeerInvite.objects.filter(invite_expiration__lt=timezone.now()).delete()
        try:
            peer_invite = get_object_or_404(PeerInvite, uuid=params.get('token'), invite_password=params.get('password'))
            peer = peer_invite.peer
        except:
            raise Http404
    else:
        if not request.user.is_authenticated:
            raise Http404

        if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=20).exists():
            return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
        peer = get_object_or_404(Peer, uuid=params.get('uuid'))
        user_acl = get_object_or_404(UserAcl, user=request.user)

        if not user_has_access_to_peer(user_acl, peer):
            raise Http404

    # A peer with an endpoint is a remote server that this server connects to: it has no client configuration
    if peer.endpoint:
        raise Http404

    format_type = params.get('format', 'conf')
    server_address = get_worker_server_address(peer.wireguard_instance, params.get('worker'))
    config_content = generate_peer_config(peer.uuid, server_address=server_address)

    if format_type == 'qrcode':
        response = HttpResponse(generate_qrcode_image(config_content), content_type="image/png")

    else:
        response = HttpResponse(config_content, content_type="text/plain")
        peer_filename = re.sub(r'[^a-zA-Z0-9]', '_', str(peer))
        response['Content-Disposition'] = f'attachment; filename="peer_{peer_filename}.conf"'

    return response


@login_required
def restart_wireguard_interfaces(request):
    user_acl = UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).first()
    if not user_acl:
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    mode = request.GET.get('mode', 'restart')
    config_dir = "/etc/wireguard"
    interface_count = 0
    error_count = 0

    # Interfaces without a configuration on this server, such as instances moved to a worker
    running_interfaces = subprocess.run(['wg', 'show', 'interfaces'], capture_output=True, text=True).stdout.split()
    for interface_name in running_interfaces:
        if re.fullmatch(r'wg[0-9]+', interface_name) and not os.path.isfile(os.path.join(config_dir, f'{interface_name}.conf')):
            stop_result = subprocess.run(['ip', 'link', 'delete', interface_name], capture_output=True, text=True)
            if stop_result.returncode != 0:
                messages.warning(request, _("Error stopping") + f" {interface_name}|{stop_result.stderr}")
                error_count += 1
            else:
                interface_count += 1

    if not ClusterSettings.primary_serves_clients():
        if not (user_acl.enable_reload if mode == 'reload' else user_acl.enable_restart):
            return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
        # WireGuard is disabled on the primary server in mirror mode: only the cluster workers run the instances
        for interface_name, error in stop_primary_interfaces():
            messages.warning(request, _("Error stopping") + f" {interface_name}|{error}")
        messages.info(request, _(
            "WireGuard disabled on the primary server|The interfaces of this server are stopped. Cluster workers "
            "keep serving the peers."
        ))
        if request.GET.get('action') == 'dismiss_warning':
            WireGuardInstance.objects.filter(pending_changes=True).update(pending_changes=False)
        return redirect("/status/")

    for filename in os.listdir(config_dir):
        if filename.endswith(".conf"):
            interface_name = filename[:-5]
            if mode == "reload":
                if not user_acl.enable_reload:
                    return render(request, 'access_denied.html', {'page_title': 'Access Denied'})

                config_path = os.path.join(config_dir, filename)
                with open(config_path, 'r') as f:
                    lines = f.readlines()
                filtered_lines = []
                for line in lines:
                    stripped_line = line.strip()
                    if stripped_line.startswith("Address") or stripped_line.startswith("PostUp") or stripped_line.startswith("PostDown"):
                        continue
                    filtered_lines.append(line)

                temp_config_path = f"/tmp/wgreload_{interface_name}.conf"
                with open(temp_config_path, 'w') as f:
                    f.writelines(filtered_lines)

                reload_command = f"wg syncconf {interface_name} {temp_config_path}"
                result = subprocess.run(reload_command, shell=True, capture_output=True, text=True)
                os.remove(temp_config_path)

                reload_error = result.stderr if result.returncode != 0 else '; '.join(sync_interface_routes(interface_name))
                if reload_error:
                    messages.warning(request, _('Error reloading') + f" {interface_name}|{reload_error}")
                    error_count += 1
                else:
                    interface_count += 1
                    _apply_speed_limits_with_warning(request, interface_name, config_path)

            else:
                if not user_acl.enable_restart:
                    return render(request, 'access_denied.html', {'page_title': 'Access Denied'})

                # New instances and instances moved back from a worker are not running yet
                if interface_name in running_interfaces:
                    stop_command = f"wg-quick down {interface_name}"
                    stop_result = subprocess.run(stop_command, shell=True, capture_output=True, text=True)
                    if stop_result.returncode != 0:
                        messages.warning(request, _("Error stopping") + f" {interface_name}|{stop_result.stderr}")
                        error_count += 1
                start_command = f"wg-quick up {interface_name}"
                start_result = subprocess.run(start_command, shell=True, capture_output=True, text=True)
                if start_result.returncode != 0:
                    messages.warning(request, _("Error starting") + f" {interface_name}|{start_result.stderr}")
                    error_count += 1
                else:
                    interface_count += 1
                    _apply_speed_limits_with_warning(request, interface_name, os.path.join(config_dir, filename))

    if interface_count > 0 and error_count == 0:
        if mode == 'reload':
            messages.warning(request, _("WARNING|Please note that the interface was reloaded, not restarted. Double-check if the the peers are working as expected. If you find any issues, please report them."))
            messages.success(request, _("WireGuard reloaded|The WireGuard service has been reloaded."))
        else:
            messages.success(request, _("WireGuard restarted|The WireGuard service has been restarted."))

    elif error_count > 0:
        messages.error(request, _("Errors encountered|Error processing one or more interfaces."))

    if interface_count == 0 and error_count == 0:
        messages.info(request, _("No interfaces found|No WireGuard interfaces were found to process."))
    if request.GET.get('action') == 'dismiss_warning':
        for wireguard_instancee in WireGuardInstance.objects.filter(pending_changes=True):
            wireguard_instancee.pending_changes = False
            wireguard_instancee.save()
    return redirect("/status/")


@login_required
def view_email_settings(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    email_settings, email_settings_created = EmailSettings.objects.get_or_create(name='email_settings')

    form = EmailSettingsForm(request.POST or None, instance=email_settings)
    if form.is_valid():
        form.save()
        messages.success(request, _('Email Settings|Settings saved successfully.'))
        # The App Gateway sends the login codes with these settings
        if AuthMethod.objects.filter(auth_type='email_code').exists():
            auto_apply_caddy_config(request)
        return redirect('email_settings')
    data = {
        'email_settings': email_settings,
        'page_title': _('Email Settings'),
        'form': form,
        'form_size': 'col-lg-12'
    }
    return render(request, 'generic_form.html', context=data)
