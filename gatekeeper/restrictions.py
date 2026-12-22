"""IP addresses restricted by the auth-gateway: published by each gateway, listed and released from the WireGuard WebAdmin."""
import ipaddress
import os
import uuid
from datetime import timedelta

from django.utils import timezone
from django.utils.dateparse import parse_datetime

from app_gateway.models import Application
from cluster.models import Worker
from gatekeeper.models import ReleasedGatewayClient
from gatekeeper.sessions import ip_sort_key, load_gateway_state, write_gateway_file

PRIMARY_RESTRICTIONS_FILE = os.path.join('state', 'restrictions.json')
RELEASED_CLIENTS_FILE = 'released_clients.json'
MAX_REPORTED_RESTRICTIONS = 5000
RESTRICTION_REASONS = ('honeypot', 'brute_force', 'proof_of_work')
# Time for a release to reach the gateways of the workers and for them to report the new list
RELEASE_WINDOW = timedelta(minutes=3)


def _is_datetime(value):
    try:
        parsed = parse_datetime(value)
    except (TypeError, ValueError):
        return False
    return parsed is not None and timezone.is_aware(parsed)


def _is_client(value):
    try:
        ipaddress.ip_network(value)
    except ValueError:
        return False
    return isinstance(value, str)


def clean_gateway_restrictions(restrictions):
    """Keep only the known fields of the restrictions published by a gateway."""
    cleaned = []
    for restriction in restrictions[:MAX_REPORTED_RESTRICTIONS]:
        if (
            not isinstance(restriction, dict)
            or restriction.get('reason') not in RESTRICTION_REASONS
            or not _is_client(restriction.get('client'))
            or not _is_datetime(restriction.get('started_at'))
            or not _is_datetime(restriction.get('expires_at'))
        ):
            continue
        entry = {field: restriction[field] for field in ('reason', 'client', 'started_at', 'expires_at')}
        entry['application'] = str(restriction.get('application', ''))[:64]
        entry['path'] = str(restriction.get('path', ''))[:200]
        for field in ('failures', 'multiplier'):
            if isinstance(restriction.get(field), (int, float)):
                entry[field] = restriction[field]
        cleaned.append(entry)
    return cleaned


def get_active_restrictions(export_dir=None):
    """Restrictions of the primary server and of every worker. Worker restrictions are the last ones it reported."""
    now = timezone.now()
    primary_restrictions = load_gateway_state(PRIMARY_RESTRICTIONS_FILE, 'restrictions', export_dir) or []
    servers = [(None, False, None, clean_gateway_restrictions(primary_restrictions))]
    for worker in Worker.objects.select_related('workerstatus').order_by('name'):
        worker_status = getattr(worker, 'workerstatus', None)
        if worker_status and worker_status.gateway_restrictions:
            stale = not worker.enabled or not worker_status.is_online
            servers.append((
                worker.display_name, stale, worker_status.gateway_restrictions_updated, worker_status.gateway_restrictions,
            ))

    application_names = {application.name: str(application) for application in Application.objects.all()}
    releasing_clients = set(
        ReleasedGatewayClient.objects.filter(updated__gt=now - RELEASE_WINDOW).values_list('application_name', 'client')
    )
    rows = []
    for server_name, stale, reported_at, restrictions in servers:
        for restriction in restrictions:
            expires = parse_datetime(restriction['expires_at'])
            if expires <= now:
                continue
            rows.append(dict(
                restriction,
                server_name=server_name,
                stale=stale,
                reported_at=reported_at,
                application_name=application_names.get(restriction['application'], restriction['application']),
                releasing=(restriction['application'], restriction['client']) in releasing_clients,
                started=parse_datetime(restriction['started_at']),
                expires=expires,
                client_order=ip_sort_key(restriction['client'].split('/')[0]),
            ))
    rows.sort(key=lambda row: row['started'], reverse=True)
    return rows


def build_released_clients_data():
    releases = ReleasedGatewayClient.objects.filter(expires_at__gt=timezone.now()).order_by('application_name', 'client')
    return {'clients': [
        {'id': str(release.uuid), 'application': release.application_name, 'client': release.client}
        for release in releases
    ]}


def release_client(application_name, client, export_dir=None):
    """Remove the restrictions of a client listed by get_active_restrictions on every server. Return False when not listed."""
    expirations = [
        row['expires'] for row in get_active_restrictions(export_dir)
        if row['application'] == application_name and row['client'] == client
    ]
    if not expirations:
        return False
    ReleasedGatewayClient.objects.filter(expires_at__lte=timezone.now()).delete()
    ReleasedGatewayClient.objects.update_or_create(
        application_name=application_name,
        client=client,
        defaults={'expires_at': max(expirations), 'uuid': uuid.uuid4()},
    )
    write_gateway_file(RELEASED_CLIENTS_FILE, build_released_clients_data(), export_dir)
    return True
