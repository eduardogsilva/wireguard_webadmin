from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, ProtectedError
from django.forms.models import model_to_dict
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.formats import date_format
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.timezone import localtime
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from app_gateway.caddy_config_export import (
    ACME_CERTIFICATE_TYPES, CADDY_EXPORT_DIR, apply_caddy_config, auto_apply_caddy_config, caddy_export_pending,
    load_exported_files, load_worker_export
)
from app_gateway.certificate_status import inspect_certificate
from app_gateway.forms import (
    ApplicationForm, ApplicationHostForm, AccessPolicyForm,
    ApplicationPolicyForm, ApplicationRouteForm, DnsChallengeCredentialForm, SecurityPolicyForm
)
from app_gateway.models import (
    Application, ApplicationHost, AccessPolicy, ApplicationPolicy, ApplicationRoute, DnsChallengeCredential,
    RESERVED_APP_NAME, SecurityPolicy, get_security_policy
)
from app_gateway.setup_defaults import create_default_entries
from cluster.models import ClusterSettings, Worker
from gatekeeper.restrictions import get_active_restrictions, release_client
from gatekeeper.sessions import get_active_sessions, revoke_session
from user_manager.models import UserAcl


def _get_table_filters(tab, context):
    """Filter shown above the table of a tab. Its name is the data attribute of the rows it compares."""
    if tab == 'hosts':
        label = _('Application')
        options = [(application.uuid, application) for application in context['applications']]
    elif tab == 'policies':
        label = _('Policy Type')
        options = AccessPolicy._meta.get_field('policy_type').choices
    elif tab == 'sessions':
        label = _('Host')
        hosts = sorted({session['host'] for session in context['gateway_sessions'] if session.get('host')})
        options = [(host, host) for host in hosts]
    elif tab == 'restrictions':
        label = _('Restriction')
        options = [
            ('honeypot', _('Honeypot')), ('brute_force', _('Brute force')), ('proof_of_work', _('Proof of work')),
        ]
    else:
        return []
    return [{'name': 'filter', 'label': label, 'options': options}]


@login_required
def view_app_gateway_list(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=20).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    create_default_entries()
    applications = Application.objects.all().order_by('name')
    hosts = ApplicationHost.objects.select_related('application', 'dns_credential').order_by('hostname')
    access_policies = AccessPolicy.objects.all().order_by('name')
    app_policies = ApplicationPolicy.objects.all().order_by('application__name')
    dns_credentials = DnsChallengeCredential.objects.all().order_by('name')

    tab = request.GET.get('tab', 'applications')

    context = {
        'page_title': 'App Gateway',
        'applications': applications,
        'hosts': hosts,
        'access_policies': access_policies,
        'app_policies': app_policies,
        'dns_credentials': dns_credentials,
        'active_tab': tab,
        'caddy_enabled': settings.CADDY_ENABLED,
        'pending_export': caddy_export_pending(),
        'gateway_sessions': get_active_sessions() if tab == 'sessions' else [],
        'gateway_restrictions': get_active_restrictions() if tab == 'restrictions' else [],
        'column_picker': tab in ('sessions', 'restrictions'),
    }
    context['table_filters'] = _get_table_filters(tab, context)
    return render(request, 'app_gateway/app_gateway_list.html', context)


@login_required
@require_POST
def view_revoke_gateway_session(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    session = revoke_session(request.POST.get('session', ''))
    if session:
        messages.success(request, _('Session ended|The session of %(user)s ends on its server within a minute.') % {
            'user': session.get('username') or session.get('email') or '-'
        })
    else:
        messages.warning(request, _('Session not found|The session is no longer active.'))
    return redirect(reverse('app_gateway_list') + '?tab=sessions')


@login_required
@require_POST
def view_release_gateway_client(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    client = request.POST.get('client', '')
    if release_client(request.POST.get('application', ''), client):
        messages.success(request, _('IP released|The restrictions of %(client)s in this application end on every server within a few minutes.') % {
            'client': client
        })
    else:
        messages.warning(request, _('IP not found|The IP is no longer restricted in this application.'))
    return redirect(reverse('app_gateway_list') + '?tab=restrictions')


@login_required
def view_application_details(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=20).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_uuid = request.GET.get('uuid')
    application = get_object_or_404(Application, uuid=application_uuid)

    hosts = application.hosts.select_related('dns_credential').order_by('hostname')
    routes = application.routes.all().order_by('order', 'path_prefix')

    is_reserved = application.name == RESERVED_APP_NAME

    context = {
        'application': application,
        'hosts': hosts,
        'routes': routes,
        'security_policy': SecurityPolicy.objects.filter(application=application).first(),
        'is_reserved': is_reserved,
        'caddy_enabled': settings.CADDY_ENABLED,
        'pending_export': caddy_export_pending(),
        'page_title': _('Application Details'),
    }
    return render(request, 'app_gateway/application_details.html', context)


def worker_runs_gateway(worker):
    # Workers running the App Gateway report the Caddy service; VPN-only workers do not serve applications
    worker_status = getattr(worker, 'workerstatus', None)
    return bool(worker_status and 'caddy' in (worker_status.services_status or {}))


def describe_certificate_status(certificate, certificate_type):
    """Badge information for a certificate inspected on the primary server or reported by a cluster worker."""
    expiration = ''
    if certificate.get('not_after'):
        not_after = certificate['not_after']
        if isinstance(not_after, str):
            not_after = parse_datetime(not_after)
        if not_after:
            expiration = _('expires %(date)s') % {'date': date_format(localtime(not_after), 'SHORT_DATETIME_FORMAT')}

    if certificate.get('status') == 'trusted':
        return 'success', _('Trusted'), f"{certificate.get('issuer', '')}, {expiration}"
    if certificate.get('status') == 'untrusted' and certificate_type == 'self_signed':
        return 'secondary', _('Self-signed'), expiration
    if certificate.get('status') == 'untrusted':
        detail = _('The trusted certificate could not be issued yet, %(expiration)s') % {'expiration': expiration}
        return 'warning', _('Using fallback'), detail
    if certificate.get('status') == 'unknown':
        return 'light', _('Unknown'), _('No recent report from this server.')
    if certificate.get('status') == 'pending_export':
        return 'info', _('Pending export'), _('Export the configuration to publish this host on this server.')
    return 'danger', _('Unavailable'), _('No certificate is being served for this hostname.')


@login_required
def view_application_certificate_status(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=20).exists():
        return JsonResponse({'error': _('Access Denied')}, status=403)

    application = get_object_or_404(Application, uuid=request.GET.get('uuid'))
    if not settings.CADDY_ENABLED:
        return JsonResponse({'caddy_enabled': False, 'hosts': {}})

    workers = []
    if application.name != RESERVED_APP_NAME and ClusterSettings.objects.filter(name='cluster_settings', enabled=True).exists():
        workers = [
            worker for worker in Worker.objects.filter(enabled=True).select_related('workerstatus').order_by('name')
            if application.is_served_by(worker) and worker_runs_gateway(worker)
        ]
    report_limit = timezone.now() - timedelta(minutes=10)

    # Servers only publish what was exported, so hosts missing from their exported files are pending
    primary_export = load_exported_files(CADDY_EXPORT_DIR) or {}
    primary_exported_hosts = primary_export.get('tls.json', {}).get('hosts', {})
    worker_exported_hosts = {}
    for worker in workers:
        worker_export = load_worker_export(worker) or {}
        worker_exported_hosts[worker.pk] = worker_export.get('tls.json', {}).get('hosts', {})

    hosts_status = {}
    for application_host in application.hosts.all():
        hostname = application_host.hostname.lower()
        servers = []
        # The primary server also manages ACME certificates of applications only served by workers
        primary_handles_host = application.is_served_by(None) or (
            application_host.certificate_type in ACME_CERTIFICATE_TYPES and application.served_by_workers
        )
        if primary_handles_host:
            if hostname in primary_exported_hosts:
                certificate = inspect_certificate(application_host.hostname)
            else:
                certificate = {'status': 'pending_export'}
            servers.append((_('Primary Server'), certificate))

        for worker in workers:
            worker_status = getattr(worker, 'workerstatus', None)
            if hostname not in worker_exported_hosts[worker.pk]:
                certificate = {'status': 'pending_export'}
            elif worker_status and worker_status.certificate_status_updated and worker_status.certificate_status_updated > report_limit:
                certificate = worker_status.certificate_status.get(hostname, {'status': 'unavailable'})
            else:
                certificate = {'status': 'unknown'}
            servers.append((worker.display_name, certificate))

        hosts_status[str(application_host.uuid)] = []
        for server_name, certificate in servers:
            css_class, label, detail = describe_certificate_status(certificate, application_host.certificate_type)
            hosts_status[str(application_host.uuid)].append({
                'server': server_name if workers else '', 'css_class': css_class, 'label': label, 'detail': detail,
            })

    return JsonResponse({'caddy_enabled': True, 'hosts': hosts_status})


@login_required
def view_manage_application(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_uuid = request.GET.get('uuid')

    if application_uuid:
        application = get_object_or_404(Application, uuid=application_uuid)
        if application.name == RESERVED_APP_NAME:
            messages.error(request, _('The WireGuard WebAdmin application cannot be modified.'))
            return redirect(reverse('view_application') + f'?uuid={application.uuid}')
        title = _('Edit Application')
    else:
        application = None
        title = _('Create Application')

    if application:
        cancel_url = reverse('view_application') + f'?uuid={application.uuid}'
    else:
        cancel_url = reverse('app_gateway_list') + '?tab=applications'

    form = ApplicationForm(request.POST or None, instance=application, cancel_url=cancel_url)
    if form.is_valid():
        application = form.save()
        messages.success(request, _('Application saved successfully.'))
        auto_apply_caddy_config(request)
        return redirect(reverse('view_application') + f'?uuid={application.uuid}')

    form_description = {
        'size': 'col-lg-6',
        'content': _('''
        <h5>Application</h5>
        <p>Define the main details of the application you want to expose through the gateway.</p>
        <ul>
            <li><strong>Name</strong>: A unique internal identifier for this application (e.g., "wiki", "crm"). Contains only letters, numbers, hyphens, or underscores.</li>
            <li><strong>Display Name</strong>: A friendly, human-readable name for display purposes.</li>
            <li><strong>Upstream</strong>: The destination URL where requests will be forwarded (e.g., <code>http://10.188.18.27:3000</code>). Must start with <code>http://</code> or <code>https://</code>.</li>
        </ul>
        ''')
    }

    context = {
        'form': form,
        'title': title,
        'page_title': title,
        'form_description': form_description,
    }
    return render(request, 'generic_form.html', context)


@login_required
def view_delete_application(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application = get_object_or_404(Application, uuid=request.GET.get('uuid'))

    cancel_url = reverse('app_gateway_list') + '?tab=applications'

    if application.name == RESERVED_APP_NAME:
        messages.error(request, _('The WireGuard WebAdmin application cannot be deleted.'))
        return redirect(reverse('view_application') + f'?uuid={application.uuid}')

    if request.method == 'POST':
        application.delete()
        messages.success(request, _('Application deleted successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'application': application,
        'title': _('Delete Application'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to delete the application "%(name)s"?') % {'name': application.display_name}
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
def view_manage_application_host(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_host_uuid = request.GET.get('uuid')
    application_uuid = request.GET.get('application_uuid')

    if application_host_uuid:
        application_host = get_object_or_404(ApplicationHost, uuid=application_host_uuid)
        application = application_host.application
        title = _('Edit Application Host')
    else:
        application_host = None
        application = get_object_or_404(Application, uuid=application_uuid)
        title = _('Add Application Host')

    cancel_url = reverse('view_application') + f'?uuid={application.uuid}#hosts'

    is_reserved = application.name == RESERVED_APP_NAME
    if is_reserved and not application_host:
        messages.error(request, _('The WireGuard WebAdmin application cannot be modified.'))
        return redirect(cancel_url)

    form = ApplicationHostForm(
        request.POST or None, instance=application_host, cancel_url=cancel_url, is_reserved=is_reserved,
        application=application,
    )
    if form.is_valid():
        host = form.save(commit=False)
        host.application = application
        host.save()
        messages.success(request, _('Application Host saved successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    form_description_content = _('''
    <h5>Certificate</h5>
    <p>Defines how the TLS certificate for this hostname is issued.</p>
    <ul>
        <li><strong>Trusted certificate (HTTP validation)</strong>: Issued through ACME (e.g. Let's Encrypt) and validated over HTTP. The hostname must point to this server and ports 80/443 must be reachable from the internet.</li>
        <li><strong>Trusted certificate (DNS validation)</strong>: Issued through ACME and validated with a DNS record created using the selected DNS credential. The server does not need to be reachable from the internet. When the credential uses a delegation domain, the hostname zone only needs a CNAME record pointing to it, shown when the credential is selected.</li>
        <li><strong>Self-signed certificate</strong>: Issued by the internal Caddy CA. Browsers will show a security warning.</li>
    </ul>
    <p>When the fallback option is enabled and a trusted certificate cannot be issued, a self-signed certificate is used until the next successful attempt. Without the fallback, the connection fails until the certificate is issued.</p>
    <p>Use <strong>Retry certificate</strong> in the host list to request a new attempt right away, for example after fixing the DNS or firewall.</p>
    <p><strong>Important:</strong> the certificate is requested as soon as the configuration is applied. With HTTP validation, the hostname must already point to this server: failed attempts count towards the Let's Encrypt limit (5 per hour per hostname). If the DNS is not ready yet, use DNS validation.</p>
    ''')
    if is_reserved:
        form_description_content += _('''
        <div class="alert alert-warning">
            This hostname is used to access WireGuard WebAdmin. If the certificate cannot be issued,
            your browser will show a security warning until the problem is fixed.
        </div>
        ''')

    initial_delegation_record = ''
    if application_host and application_host.dns_delegation_record:
        initial_delegation_record = ' '.join(application_host.dns_delegation_record)

    context = {
        'form': form,
        'title': title,
        'page_title': title,
        'form_description': {'size': 'col-lg-6', 'content': form_description_content},
        'delegation_domains': {
            str(credential.pk): credential.delegation_domain
            for credential in DnsChallengeCredential.objects.exclude(delegation_domain='')
        },
        'initial_delegation_record': initial_delegation_record,
    }
    return render(request, 'app_gateway/application_host_form.html', context)


@login_required
def view_delete_application_host(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_host = get_object_or_404(ApplicationHost, uuid=request.GET.get('uuid'))
    application = application_host.application

    cancel_url = reverse('view_application') + f'?uuid={application.uuid}#hosts'

    if application.name == RESERVED_APP_NAME:
        messages.error(request, _('The WireGuard WebAdmin application cannot be modified.'))
        return redirect(cancel_url)

    if request.method == 'POST':
        application_host.delete()
        messages.success(request, _('Application Host deleted successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'application_host': application_host,
        'title': _('Delete Application Host'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to delete the host "%(hostname)s"?') % {'hostname': application_host.hostname}
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
def view_select_policy_type(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    context = {
        'page_title': _('Select Access Policy Type'),
    }
    return render(request, 'app_gateway/access_policy_type_select.html', context)


@login_required
def view_manage_access_policy(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    access_policy_uuid = request.GET.get('uuid')
    policy_type = request.GET.get('policy_type')

    if access_policy_uuid:
        access_policy = get_object_or_404(AccessPolicy, uuid=access_policy_uuid)
        title = _('Edit Access Policy')
        policy_type = access_policy.policy_type
    else:
        access_policy = None
        title = _('Create Access Policy')

    cancel_url = reverse('app_gateway_list') + '?tab=policies'

    form = AccessPolicyForm(request.POST or None, instance=access_policy, cancel_url=cancel_url, policy_type=policy_type)
    if form.is_valid():
        form.save()
        messages.success(request, _('Access Policy saved successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    if policy_type == 'public':
        form_description = {
            'size': 'col-lg-6',
            'content': _('''
            <h5>Public Policy</h5>
            <p>A Public policy allows access to the application without requiring any authentication.</p>
            ''')
        }
    elif policy_type == 'deny':
        form_description = {
            'size': 'col-lg-6',
            'content': _('''
            <h5>Deny Policy</h5>
            <p>A Deny policy blocks all access to the matched routes.</p>
            ''')
        }
    else:
        form_description = {
            'size': 'col-lg-6',
            'content': _('''
            <h5>Protected Policy</h5>
            <p>A Protected policy requires users to authenticate before accessing the application.</p>
            <ul>
                <li><strong>Allowed Groups</strong>: Limits access to specific user groups. Note: Using groups requires selecting an Authentication Method of type "Local Password".</li>
                <li><strong>Authentication Methods</strong>: Specify which methods users can use to authenticate (e.g., Local Password, TOTP, OIDC).</li>
            </ul>
            ''')
        }

    context = {
        'form': form,
        'title': title,
        'page_title': title,
        'form_description': form_description,
    }
    return render(request, 'generic_form.html', context)


@login_required
def view_delete_access_policy(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    access_policy = get_object_or_404(AccessPolicy, uuid=request.GET.get('uuid'))

    cancel_url = reverse('app_gateway_list') + '?tab=policies'

    if request.method == 'POST':
        try:
            access_policy.delete()
            messages.success(request, _('Access Policy deleted successfully.'))
            auto_apply_caddy_config(request)
        except ProtectedError:
            messages.error(request, _('Cannot delete this Access Policy because it is currently in use by an Application Route or Application Default Policy.'))
        return redirect(cancel_url)

    context = {
        'access_policy': access_policy,
        'title': _('Delete Access Policy'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to delete the access policy "%(name)s"?') % {'name': access_policy.name}
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
def view_manage_application_policy(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_policy_uuid = request.GET.get('uuid')
    application_uuid = request.GET.get('application_uuid')

    if application_policy_uuid:
        application_policy = get_object_or_404(ApplicationPolicy, uuid=application_policy_uuid)
        application = application_policy.application
        title = _('Edit Application Default Policy')
    else:
        application_policy = None
        application = get_object_or_404(Application, uuid=application_uuid)
        title = _('Set Application Default Policy')

    cancel_url = reverse('view_application') + f'?uuid={application.uuid}'

    form = ApplicationPolicyForm(request.POST or None, instance=application_policy, cancel_url=cancel_url)
    if form.is_valid():
        policy_config = form.save(commit=False)
        policy_config.application = application
        policy_config.save()
        messages.success(request, _('Application Default Policy saved successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'form': form,
        'title': title,
        'page_title': title,
    }
    return render(request, 'generic_form.html', context)


@login_required
def view_delete_application_policy(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_policy = get_object_or_404(ApplicationPolicy, uuid=request.GET.get('uuid'))
    application = application_policy.application

    cancel_url = reverse('view_application') + f'?uuid={application.uuid}'

    if request.method == 'POST':
        application_policy.delete()
        messages.success(request, _('Application Default Policy deleted successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'application_policy': application_policy,
        'title': _('Delete Application Default Policy'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to remove the default policy for "%(name)s"?') % {
            'name': application_policy.application.display_name
        }
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
def view_manage_security_policy(request):
    """Edit the global settings or, with application_uuid, the ones of an application."""
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_uuid = request.GET.get('application_uuid')
    if application_uuid:
        application = get_object_or_404(Application, uuid=application_uuid)
        security_policy = SecurityPolicy.objects.filter(application=application).first()
        if not security_policy:
            global_values = model_to_dict(get_security_policy(), exclude=['id', 'application'])
            security_policy = SecurityPolicy(application=application, **global_values)
        title = _('Security Settings: %(name)s') % {'name': application}
        cancel_url = reverse('view_application') + f'?uuid={application.uuid}'
    else:
        security_policy = get_security_policy()
        title = _('Global Security Settings')
        cancel_url = reverse('app_gateway_list')

    form = SecurityPolicyForm(request.POST or None, instance=security_policy, cancel_url=cancel_url)
    if form.is_valid():
        form.save()
        messages.success(request, _('Security settings saved successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'form': form,
        'application': security_policy.application,
        'title': title,
        'page_title': title,
    }
    return render(request, 'app_gateway/security_policy_form.html', context)


@login_required
def view_delete_security_policy(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    security_policy = get_object_or_404(
        SecurityPolicy, application__isnull=False, application__uuid=request.GET.get('application_uuid')
    )
    application = security_policy.application
    cancel_url = reverse('view_application') + f'?uuid={application.uuid}'

    if request.method == 'POST':
        security_policy.delete()
        messages.success(request, _('The application now uses the global security settings.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'security_policy': security_policy,
        'title': _('Use Global Security Settings'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to remove the security settings of "%(name)s" and use the global ones?') % {
            'name': application
        }
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
def view_manage_application_route(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_route_uuid = request.GET.get('uuid')
    application_uuid = request.GET.get('application_uuid')

    if application_route_uuid:
        application_route = get_object_or_404(ApplicationRoute, uuid=application_route_uuid)
        application = application_route.application
        title = _('Edit Application Route')
    else:
        application_route = None
        application = get_object_or_404(Application, uuid=application_uuid)
        title = _('Add Application Route')

    cancel_url = reverse('view_application') + f'?uuid={application.uuid}#routes'

    form = ApplicationRouteForm(request.POST or None, instance=application_route, cancel_url=cancel_url)
    if form.is_valid():
        route = form.save(commit=False)
        route.application = application
        route.save()
        messages.success(request, _('Application Route saved successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    form_description = {
        'size': 'col-lg-6',
        'content': _('''
        <h5>Application Route</h5>
        <p>A Route defines a path prefix within this Application that requires a specific Access Policy.</p>
        <ul>
            <li><strong>Route Name</strong>: An internal identifier for this route (e.g., "public_api", "admin_area"). Used for reference and exports.</li>
            <li><strong>Path Prefix</strong>: The URL path that triggers this route (e.g., <code>/api/</code> or <code>/admin/</code>). Use <code>/</code> to match all remaining paths.</li>
            <li><strong>Policy</strong>: The Access Policy that will be enforced when a user accesses this path.</li>
            <li><strong>Order</strong>: Determines the priority of this route when evaluating the request. Lower numbers are evaluated first. If multiple routes match a path, the one with the lowest order wins.</li>
        </ul>
        ''')
    }

    context = {
        'form': form,
        'title': title,
        'page_title': title,
        'form_description': form_description,
    }
    return render(request, 'generic_form.html', context)


@login_required
def view_delete_application_route(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_route = get_object_or_404(ApplicationRoute, uuid=request.GET.get('uuid'))
    application = application_route.application

    cancel_url = reverse('view_application') + f'?uuid={application.uuid}#routes'

    if request.method == 'POST':
        application_route.delete()
        messages.success(request, _('Application Route deleted successfully.'))
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'application_route': application_route,
        'title': _('Delete Application Route'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to delete the route "%(name)s" (%(path)s)?') % {
            'name': application_route.name,
            'path': application_route.path_prefix
        }
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
@require_POST
def view_retry_application_host_certificate(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    application_host = get_object_or_404(ApplicationHost, uuid=request.GET.get('uuid'))
    redirect_url = reverse('view_application') + f'?uuid={application_host.application.uuid}#hosts'

    if not settings.CADDY_ENABLED:
        messages.error(request, _('This action is not available because Caddy is not enabled.'))
        return redirect(redirect_url)

    ApplicationHost.objects.filter(pk=application_host.pk).update(certificate_generation=F('certificate_generation') + 1)
    apply_caddy_config()

    if application_host.certificate_type == 'self_signed':
        message = _('A new self-signed certificate will be issued for %(hostname)s. The current configuration was exported.')
    else:
        message = _('A new certificate will be requested for %(hostname)s. The current configuration was exported.')
    messages.success(request, message % {'hostname': application_host.hostname})
    return redirect(redirect_url)


@login_required
def view_manage_dns_credential(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    dns_credential_uuid = request.GET.get('uuid')

    if dns_credential_uuid:
        dns_credential = get_object_or_404(DnsChallengeCredential, uuid=dns_credential_uuid)
        title = _('Edit DNS Credential')
    else:
        dns_credential = None
        title = _('Add DNS Credential')

    cancel_url = reverse('app_gateway_list') + '?tab=dns_credentials'

    form = DnsChallengeCredentialForm(request.POST or None, instance=dns_credential, cancel_url=cancel_url)
    if form.is_valid():
        dns_credential = form.save()
        messages.success(request, _('DNS Credential saved successfully.'))
        host_count = dns_credential.hosts.filter(certificate_type='dns_challenge').count()
        if 'delegation_domain' in form.changed_data and host_count:
            messages.warning(request, _(
                'Delegation domain changed|Update the challenge records of the %(count)s hosts using this '
                'credential. The required records are shown in the host list of each application.'
            ) % {'count': host_count})
        auto_apply_caddy_config(request)
        return redirect(cancel_url)

    context = {
        'form': form,
        'title': title,
        'page_title': title,
    }
    return render(request, 'app_gateway/dns_credential_form.html', context)


@login_required
def view_delete_dns_credential(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    dns_credential = get_object_or_404(DnsChallengeCredential, uuid=request.GET.get('uuid'))

    cancel_url = reverse('app_gateway_list') + '?tab=dns_credentials'

    if request.method == 'POST':
        try:
            dns_credential.delete()
            messages.success(request, _('DNS Credential deleted successfully.'))
            auto_apply_caddy_config(request)
        except ProtectedError:
            messages.error(request, _('Cannot delete this DNS Credential because it is currently in use by an Application Host.'))
        return redirect(cancel_url)

    context = {
        'dns_credential': dns_credential,
        'title': _('Delete DNS Credential'),
        'cancel_url': cancel_url,
        'text': _('Are you sure you want to delete the DNS credential "%(name)s"?') % {'name': dns_credential.display_name}
    }
    return render(request, 'generic_delete_confirmation.html', context)


@login_required
@require_POST
def view_export_caddy_config(request):
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return render(request, 'access_denied.html', {'page_title': _('Access Denied')})

    redirect_url = reverse('app_gateway_list') + '?tab=applications'
    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        redirect_url = next_url

    if not settings.CADDY_ENABLED:
        messages.error(request, _(
            'Configuration export is not available because Caddy is not enabled. '
            'To use App Gateway and Gatekeeper, start the application using docker-compose-caddy.yml.'
        ))
        return redirect(redirect_url)

    apply_caddy_config()
    messages.success(request, _('Configuration exported successfully.'))
    return redirect(redirect_url)
