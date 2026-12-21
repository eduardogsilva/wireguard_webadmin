from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _

from cluster.models import ClusterSettings
from routing_templates.models import RoutingTemplate
from scheduler.models import PeerScheduling
from user_manager.models import UserAcl
from wgwadmlibrary.tools import check_sort_order_conflict, deduplicate_sort_order, default_sort_peers, \
    user_allowed_instances, user_allowed_peers, user_has_access_to_instance, user_has_access_to_peer
from wireguard.models import Peer, PeerAllowedIP, WireGuardInstance
from wireguard_peer.forms import PeerAllowedIPForm, PeerEndpointForm, PeerNameForm, PeerKeepaliveForm, PeerKeysForm, \
    PeerSpeedProfileForm, PeerSuspensionForm, PeerScheduleProfileForm
from wireguard_tools.functions import SPEED_LIMIT_WARNING, func_reload_wireguard_interface, get_config_servers
from wireguard_tools.views import export_wireguard_configuration
from .functions import func_create_new_peer


def _auto_apply(request, instance):
    if not settings.AUTO_APPLY:
        return False
    export_wireguard_configuration(instance)
    hosting_worker = instance.hosting_worker
    if hosting_worker:
        messages.info(request, _('wg%(id)s runs on %(worker)s, which applies the change on its next synchronization.') % {
            'id': instance.instance_id, 'worker': hosting_worker
        })
        return True
    if not ClusterSettings.primary_serves_clients():
        messages.info(request, _(
            'WireGuard is disabled on the primary server. The cluster workers apply the change on their next '
            'synchronization.'
        ))
        return True
    success, message = func_reload_wireguard_interface(instance)
    if success and SPEED_LIMIT_WARNING in message:
        messages.warning(request, _('wg%(id)s reloaded automatically, but the speed limits were not fully applied: ') % {
            'id': instance.instance_id
        } + message.split(f'{SPEED_LIMIT_WARNING}: ', 1)[-1])
    elif success:
        messages.info(request, _('wg%(id)s reloaded automatically.') % {'id': instance.instance_id})
    else:
        messages.warning(request, _('Auto-apply failed for wg%(id)s: ') % {'id': instance.instance_id} + message)
    return True


@login_required
def view_wireguard_peer_list(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    wireguard_instances = user_allowed_instances(user_acl)
    if request.GET.get('peer_status', '') == 'disabled':
        page_title = _('Disabled WireGuard Peer List')
        show_only_disabled_peers = True
    else:
        page_title = _('WireGuard Peer List')
        show_only_disabled_peers = False

    refresh_interval = 120
    if settings.WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT > 0 and settings.WIREGUARD_STATUS_CACHE_ENABLED:
        load_from_cache = True
        cache_previous_count = settings.WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT
    else:
        load_from_cache = False
        cache_previous_count = 0

    if wireguard_instances:
        if request.GET.get('uuid'):
            current_instance = get_object_or_404(WireGuardInstance, uuid=request.GET.get('uuid'))
        else:
            if request.session.get('last_instance_uuid'):
                try:
                    current_instance = WireGuardInstance.objects.get(uuid=request.session.get('last_instance_uuid'))
                    if current_instance not in wireguard_instances:
                        current_instance = wireguard_instances.first()
                except:
                    current_instance = wireguard_instances.first()
            else:
                current_instance = wireguard_instances.first()
        if current_instance not in wireguard_instances:
            raise Http404
        default_sort_peers(current_instance)
        peer_list = user_allowed_peers(user_acl, current_instance).select_related(
            'peerstatus', 'routing_template', 'wireguard_instance'
        ).prefetch_related('peerallowedip_set')
        if show_only_disabled_peers:
            peer_list = peer_list.filter(Q(disabled_by_schedule=True) | Q(suspended=True))
        else:
            peer_list = peer_list.filter(disabled_by_schedule=False, suspended=False)
    else:
        current_instance = None
        peer_list = None
        request.session.pop('last_instance_uuid', None)

    add_peer_enabled = False
    if current_instance:
        request.session['last_instance_uuid'] = str(current_instance.uuid)
        refresh_interval = current_instance.peer_list_refresh_interval
        if user_has_access_to_instance(user_acl, current_instance) and not show_only_disabled_peers:
            add_peer_enabled = True

    if settings.WIREGUARD_STATUS_CACHE_ENABLED:
        refresh_interval = settings.WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL

    cluster_settings = ClusterSettings.objects.filter(name='cluster_settings', enabled=True).first()
    servers = get_config_servers(current_instance)

    context = {
        'page_title': page_title, 'wireguard_instances': wireguard_instances,
        'current_instance': current_instance, 'peer_list': peer_list, 'add_peer_enabled': add_peer_enabled,
        'user_acl': user_acl, 'refresh_interval': refresh_interval,
        'load_from_cache': load_from_cache, 'cache_previous_count': cache_previous_count,
        'cluster_settings': cluster_settings,
        'servers': servers,
        'show_only_disabled_peers': show_only_disabled_peers,
    }

    return render(request, 'wireguard/wireguard_peer_list.html', context)


@login_required
def view_wireguard_peer_sort(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
            return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
    # check if the current sort order is duplicated with another peer
    if check_sort_order_conflict(peer):
        deduplicate_sort_order(peer.wireguard_instance)
    redirect_url = f'/peer/list/?uuid={peer.wireguard_instance.uuid}#peer-{peer.public_key}'
    direction = request.GET.get('direction')
    sort_order_changed = False
    if direction == 'up':
        previous_peer = Peer.objects.filter(wireguard_instance=peer.wireguard_instance, sort_order__lt=peer.sort_order).order_by('-sort_order').first()                
        if previous_peer:
            peer.sort_order, previous_peer.sort_order = previous_peer.sort_order, peer.sort_order
            peer.save()
            previous_peer.save()
            sort_order_changed = True
        else:
            messages.warning(request, 'Cannot move peer up|Peer is already at the top.')
    elif direction == 'down':
        next_peer = Peer.objects.filter(wireguard_instance=peer.wireguard_instance, sort_order__gt=peer.sort_order).order_by('sort_order').first()
        if next_peer:
            peer.sort_order, next_peer.sort_order = next_peer.sort_order, peer.sort_order
            peer.save()
            next_peer.save()
            sort_order_changed = True
        else:
            messages.warning(request, 'Cannot move peer down|Peer is already at the bottom.')

    if sort_order_changed:
        # check if the new sort order is duplicated with another peer
        if check_sort_order_conflict(peer):
            deduplicate_sort_order(peer.wireguard_instance)

    return redirect(redirect_url)


def view_wireguard_peer_create(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    user_acl = get_object_or_404(UserAcl, user=request.user)

    if request.GET.get('instance'):
        current_instance = get_object_or_404(WireGuardInstance, uuid=request.GET.get('instance'))
        if not user_has_access_to_instance(user_acl, current_instance):
            raise Http404

        new_peer, message = func_create_new_peer(current_instance)
        if new_peer:
            messages.success(request, _('Peer created|Peer created successfully.'))
            if not _auto_apply(request, new_peer.wireguard_instance):
                new_peer.wireguard_instance.pending_changes = True
                new_peer.wireguard_instance.save()
            return redirect('/peer/manage/?peer=' + str(new_peer.uuid))
        else:
            messages.warning(request, message)
            return redirect('/peer/list/')
    else:
        messages.error(request, _('Peer not created|Missing instance parameter.'))
        return redirect('/peer/list/')


@login_required
def view_wireguard_peer_manage(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=20).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    user_acl = get_object_or_404(UserAcl, user=request.user)

    current_peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
    if not user_has_access_to_peer(user_acl, current_peer):
        raise Http404
    current_instance = current_peer.wireguard_instance
    if request.method == 'POST' and request.POST.get('action') == 'delete':
        if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
            return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
        if request.POST.get('confirmation') == 'delete':
            current_peer.delete()
            messages.success(request, _('Peer deleted|Peer deleted successfully.'))
            if not _auto_apply(request, current_instance):
                current_instance.pending_changes = True
                current_instance.save()
            return redirect('/peer/list/?uuid=' + str(current_instance.uuid))
        else:
            messages.warning(request, _('Error deleting peer|Invalid confirmation message. Type "delete" to confirm.'))
            return redirect('/peer/manage/?peer=' + str(current_peer.uuid))
    page_title = _('Peer Configuration: ') + str(current_peer)
    peer_ip_list = current_peer.peerallowedip_set.filter(config_file='server').order_by('priority')
    peer_client_ip_list = current_peer.peerallowedip_set.filter(config_file='client').order_by('priority')
    
    # Try to get peer scheduling, if it doesn't exist, it will be None
    try:
        peer_scheduling = current_peer.schedule
    except PeerScheduling.DoesNotExist:
        peer_scheduling = None

    context = {
        'page_title': page_title, 'current_instance': current_instance, 'current_peer': current_peer,
        'peer_ip_list': peer_ip_list, 'peer_client_ip_list': peer_client_ip_list,
        'peer_scheduling': peer_scheduling,
        'show_active_worker': ClusterSettings.cluster_enabled() and not ClusterSettings.is_distributed(),
        }
    return render(request, 'wireguard/wireguard_manage_peer.html', context)


@login_required
def view_wireguard_peer_edit_field(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    user_acl = get_object_or_404(UserAcl, user=request.user)
    
    current_peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
    if not user_has_access_to_peer(user_acl, current_peer):
        raise Http404
    
    group = request.GET.get('group')
    form_classes = {
        'name': PeerNameForm,
        'keepalive': PeerKeepaliveForm,
        'keys': PeerKeysForm,
        'endpoint': PeerEndpointForm,
        'speed': PeerSpeedProfileForm,
    }
    
    if group not in form_classes:
        raise Http404
        
    FormClass = form_classes[group]

    form = FormClass(request.POST or None, instance=current_peer)
    if form.is_valid():
        form.save()
        if group != 'name' and not _auto_apply(request, current_peer.wireguard_instance):
            current_peer.wireguard_instance.pending_changes = True
            current_peer.wireguard_instance.save()
        messages.success(request, _('Peer updated|Peer updated successfully.'))
        return redirect('/peer/manage/?peer=' + str(current_peer.uuid))

    page_title = _('Edit Peer')
    if group == 'name':
        page_title = _('Edit Peer Name')
    elif group == 'keepalive':
        page_title = _('Edit Keepalive')
    elif group == 'keys':
        page_title = _('Edit Keys')
    elif group == 'endpoint':
        page_title = _('Edit Endpoint')
    elif group == 'speed':
        page_title = _('Edit Speed Limit')

    context = {
        'page_title': page_title,
        'form': form,
    }
    if group == 'endpoint':
        context['form_description'] = {
            'size': 'col-lg-6',
            'content': _('''
            <h5>Endpoint</h5>
            <p>When an endpoint is set, this server connects to a remote WireGuard server instead of waiting for the peer to connect. Use it to reach the networks behind a router or another server. Example: <code>vpn.example.com:51820</code>.</p>

            <h5>Keys</h5>
            <p>The public key of this peer is the public key of the remote server. The remote server must have the public key of this instance configured. The pre-shared key is optional.</p>

            <h5>Addresses</h5>
            <p>The main address of this peer may be outside the network of the instance. Add the remote networks as allowed IPs of this peer.</p>
            ''')
        }
        if 'active_worker' in form.fields:
            context['form_description']['content'] += _('''
            <h5>Connected server</h5>
            <p>Only one cluster server connects to the endpoint. When empty, the primary server connects to it.</p>
            ''')
        context['form_description']['content'] += _('''
            <h5>Client configuration</h5>
            <p>Peers with an endpoint have no configuration to download, QR code or VPN invite.</p>
            ''')
    return render(request, 'generic_form.html', context)


def view_manage_ip_address(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})

    user_acl = get_object_or_404(UserAcl, user=request.user)
    config_file = request.GET.get('config', 'server')

    if request.GET.get('peer'):
        current_peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
        current_ip = None
        if not user_has_access_to_peer(user_acl, current_peer):
            raise Http404
        
    elif request.GET.get('ip'):
        current_ip = get_object_or_404(PeerAllowedIP, uuid=request.GET.get('ip'))
        current_peer = current_ip.peer
        config_file = current_ip.config_file
        if not user_has_access_to_peer(user_acl, current_peer):
            raise Http404

        if request.method == 'POST' and request.POST.get('action') == 'delete':
            if request.POST.get('confirmation') == 'delete':
                is_server_side = current_ip.config_file == 'server'
                current_ip.delete()
                messages.success(request, _('IP address deleted|IP address deleted successfully.'))
                if is_server_side and not _auto_apply(request, current_peer.wireguard_instance):
                    current_peer.wireguard_instance.pending_changes = True
                    current_peer.wireguard_instance.save()
                return redirect('/peer/manage/?peer=' + str(current_peer.uuid))
            else:
                messages.warning(request, _('Error deleting IP address|Invalid confirmation message. Type "delete" to confirm.'))
                return redirect('/peer/manage_ip_address/?ip=' + str(current_ip.uuid))
    if config_file not in ['client', 'server']:
        config_file = 'server'
    if config_file == 'client':
        page_title = _('Manage client route')
    else:
        page_title = _('Manage IP address or Network')

    if request.method == 'POST':
        form = PeerAllowedIPForm(request.POST or None, instance=current_ip, current_peer=current_peer, config_file=config_file)
        if form.is_valid():
            this_form = form.save(commit=False)
            if not current_ip:
                this_form.peer = current_peer
            this_form.config_file = config_file
            this_form.save()
            if config_file == 'server' and not _auto_apply(request, current_peer.wireguard_instance):
                current_peer.wireguard_instance.pending_changes = True
                current_peer.wireguard_instance.save()
            if current_ip:
                messages.success(request, _('IP address updated|IP address updated successfully.'))
            else:
                messages.success(request, _('IP address added|IP address added successfully.'))
            return redirect('/peer/manage/?peer=' + str(current_peer.uuid))
    else:
        form = PeerAllowedIPForm(instance=current_ip, current_peer=current_peer)

    
    return render(request, 'wireguard/wireguard_manage_ip.html', {
        'page_title': page_title, 'form': form, 'current_peer': current_peer, 'current_ip': current_ip
        })


@login_required
def view_apply_route_template(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    
    user_acl = get_object_or_404(UserAcl, user=request.user)
    current_peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
    
    if not user_has_access_to_peer(user_acl, current_peer):
        raise Http404

    wireguard_instance = current_peer.wireguard_instance
    available_templates = RoutingTemplate.objects.filter(wireguard_instance=wireguard_instance)
    current_template = current_peer.routing_template
    
    if request.method == 'POST':
        if request.POST.get('action') == 'unlink':
            current_peer.routing_template = None
            current_peer.save()
            current_peer.wireguard_instance.pending_changes = True
            current_peer.wireguard_instance.save()
            messages.success(request, _('Route template unlinked successfully.'))
            return redirect('/peer/manage/?peer=' + str(current_peer.uuid))
            
        template_uuid = request.POST.get('template_uuid')
        if template_uuid:
            selected_template = get_object_or_404(RoutingTemplate, uuid=template_uuid)
            
            # Validation
            if not selected_template.allow_peer_custom_routes:
                if current_peer.peerallowedip_set.filter(config_file='client', priority__gte=1).exists():
                    messages.error(request, _('Cannot apply template: This template does not allow custom routes, but the peer has custom client routes defined.'))
                    return redirect('/peer/apply_route_template/?peer=' + str(current_peer.uuid))

            current_peer.routing_template = selected_template
            current_peer.save()
            current_peer.wireguard_instance.pending_changes = True
            current_peer.wireguard_instance.save()
            messages.success(request, _('Route template applied successfully.'))
            return redirect('/peer/manage/?peer=' + str(current_peer.uuid))

    context = {
        'page_title': _('Apply Route Template'),
        'current_peer': current_peer,
        'available_templates': available_templates,
        'current_template': current_template,
    }
    return render(request, 'wireguard/apply_route_template.html', context)


@login_required
def view_wireguard_peer_suspend(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    
    user_acl = get_object_or_404(UserAcl, user=request.user)
    current_peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
    
    if not user_has_access_to_peer(user_acl, current_peer):
        raise Http404

    peer_scheduling, created = PeerScheduling.objects.get_or_create(peer=current_peer)
    form = PeerSuspensionForm(request.POST or None, instance=peer_scheduling, peer=current_peer)

    if request.method == 'POST':
        action = request.POST.get('action')
        manual_suspend_reason = request.POST.get('manual_suspend_reason', '')

        if action == 'schedule':
            if form.is_valid():
                form.save()
                messages.success(request, _('Peer suspension/unsuspension scheduled successfully.'))
            else:
                messages.error(request, _('Error scheduling peer suspension/unsuspension. Please correct the errors below.'))

        elif action == 'clear_schedule':
            peer_scheduling.next_manual_suspend_at = None
            peer_scheduling.next_manual_unsuspend_at = None
            peer_scheduling.manual_suspend_reason = None
            peer_scheduling.save()
            messages.success(request, _('Schedule cleared successfully.'))

        elif action == 'suspend_now':
            peer_scheduling.next_scheduled_enable_at = None
            peer_scheduling.next_scheduled_disable_at = None
            peer_scheduling.save()

            current_peer.suspended = True
            current_peer.suspend_reason = manual_suspend_reason
            current_peer.save()

            export_wireguard_configuration(current_peer.wireguard_instance)
            success, message = func_reload_wireguard_interface(current_peer.wireguard_instance)
            if success:
                messages.success(request, _('Peer suspended successfully.'))
            else:
                messages.error(request, _('Peer suspended, but failed to reload WireGuard interface: ') + message)

        elif action == 'unsuspend_now':
            current_peer.suspended = False
            current_peer.suspend_reason = ''
            current_peer.save()

            export_wireguard_configuration(current_peer.wireguard_instance)
            success, message = func_reload_wireguard_interface(current_peer.wireguard_instance)
            if success:
                messages.success(request, _('Peer reactivated successfully.'))
            else:
                messages.error(request, _('Peer reactivated, but failed to reload WireGuard interface: ') + message)

        else:
            messages.error(request, _('Invalid action.'))

        return redirect('/peer/manage/?peer=' + str(current_peer.uuid))

    context = {
        'page_title': _('Suspend / Reactivate Peer'),
        'current_peer': current_peer,
        'form': form,
    }
    return render(request, 'generic_form.html', context)


@login_required
def view_wireguard_peer_schedule_profile(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=30).exists():
        return render(request, 'access_denied.html', {'page_title': 'Access Denied'})
    
    user_acl = get_object_or_404(UserAcl, user=request.user)
    current_peer = get_object_or_404(Peer, uuid=request.GET.get('peer'))
    
    if not user_has_access_to_peer(user_acl, current_peer):
        raise Http404

    peer_scheduling, created = PeerScheduling.objects.get_or_create(peer=current_peer)
    form = PeerScheduleProfileForm(request.POST or None, instance=peer_scheduling, peer=current_peer)

    if form.is_valid():
        form.save()
        messages.success(request, _('Peer scheduling profile updated successfully.'))
        if not peer_scheduling.profile and current_peer.disabled_by_schedule:
            current_peer.disabled_by_schedule = False
            current_peer.save()
            export_wireguard_configuration(current_peer.wireguard_instance)
            success, message = func_reload_wireguard_interface(current_peer.wireguard_instance)

        peer_scheduling.next_scheduled_enable_at = None
        peer_scheduling.next_scheduled_disable_at = None
        peer_scheduling.save()
        return redirect('/peer/manage/?peer=' + str(current_peer.uuid))

    context = {
        'page_title': _('Manage Peer Schedule Profile'),
        'current_peer': current_peer,
        'form': form,
    }
    return render(request, 'generic_form.html', context)
