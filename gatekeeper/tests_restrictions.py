import json
import os
import tempfile
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from app_gateway.models import Application
from cluster.models import Worker, WorkerStatus
from cluster.sync import build_gateway_section
from gatekeeper.models import ReleasedGatewayClient
from gatekeeper.restrictions import (
    RELEASED_CLIENTS_FILE,
    build_released_clients_data,
    clean_gateway_restrictions,
    get_active_restrictions,
)
from user_manager.models import UserAcl

PRIMARY_CLIENT = '203.0.113.5'
WORKER_CLIENT = '2001:db8:1:2::/64'
RELEASE_URL = '/app_gateway/restriction/release/'


def gateway_restriction(client, reason='honeypot', expires_in_minutes=30, **details):
    return {
        'application': 'wiki',
        'client': client,
        'reason': reason,
        'started_at': timezone.now().isoformat(),
        'expires_at': (timezone.now() + timedelta(minutes=expires_in_minutes)).isoformat(),
        **details,
    }


class GatewayRestrictionsTestCase(TestCase):
    """Restrictions of the primary server in a temporary export directory and one worker reporting its own."""

    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.export_dir = temp_dir.name
        patcher = patch('gatekeeper.sessions.CADDY_EXPORT_DIR', self.export_dir)
        patcher.start()
        self.addCleanup(patcher.stop)

        Application.objects.create(display_name='Wiki', upstream='http://10.0.0.10')
        self.publish([gateway_restriction(PRIMARY_CLIENT, path='/wp-admin/<b>x</b>')])
        self.worker = Worker.objects.create(name='node-a')
        WorkerStatus.objects.create(
            worker=self.worker, gateway_restrictions_updated=timezone.now(),
            gateway_restrictions=clean_gateway_restrictions([gateway_restriction(WORKER_CLIENT, 'brute_force', failures=5)]),
        )

    def publish(self, restrictions):
        os.makedirs(os.path.join(self.export_dir, 'state'), exist_ok=True)
        with open(os.path.join(self.export_dir, 'state', 'restrictions.json'), 'w', encoding='utf-8') as restrictions_file:
            json.dump({'restrictions': restrictions}, restrictions_file)

    def restricted_clients(self):
        return {restriction['client'] for restriction in get_active_restrictions()}


class GatewayRestrictionDataTests(GatewayRestrictionsTestCase):
    def test_reported_restrictions_keep_only_valid_entries_and_known_fields(self):
        cleaned = clean_gateway_restrictions([
            gateway_restriction(PRIMARY_CLIENT, path='/' + 'a' * 500, extra='x'),
            gateway_restriction('not an address'),
            gateway_restriction(PRIMARY_CLIENT, reason='other'),
            dict(gateway_restriction(PRIMARY_CLIENT), expires_at='tomorrow'),
            dict(gateway_restriction(PRIMARY_CLIENT), started_at='2026-12-22T10:00:00'),
            'not a restriction',
        ])
        self.assertEqual(len(cleaned), 1)
        self.assertNotIn('extra', cleaned[0])
        self.assertEqual(len(cleaned[0]['path']), 200)

    def test_primary_and_worker_restrictions_are_listed(self):
        restrictions = {restriction['client']: restriction for restriction in get_active_restrictions()}
        self.assertEqual(set(restrictions), {PRIMARY_CLIENT, WORKER_CLIENT})
        self.assertIsNone(restrictions[PRIMARY_CLIENT]['server_name'])
        self.assertEqual(restrictions[WORKER_CLIENT]['server_name'], self.worker.display_name)
        self.assertEqual(restrictions[PRIMARY_CLIENT]['application_name'], 'Wiki')

    def test_expired_restrictions_are_not_listed(self):
        self.publish([gateway_restriction(PRIMARY_CLIENT, expires_in_minutes=-1)])
        self.assertEqual(self.restricted_clients(), {WORKER_CLIENT})

    def test_missing_or_broken_file_does_not_hide_the_workers(self):
        state_path = os.path.join(self.export_dir, 'state', 'restrictions.json')
        with open(state_path, 'w', encoding='utf-8') as restrictions_file:
            restrictions_file.write('{"restrictions": [')
        self.assertEqual(self.restricted_clients(), {WORKER_CLIENT})
        os.remove(state_path)
        self.assertEqual(self.restricted_clients(), {WORKER_CLIENT})

    def test_only_releases_not_expired_are_sent_to_the_workers(self):
        for client, minutes in ((PRIMARY_CLIENT, 30), (WORKER_CLIENT, -1)):
            ReleasedGatewayClient.objects.create(
                application_name='wiki', client=client, expires_at=timezone.now() + timedelta(minutes=minutes),
            )
        section = build_gateway_section(self.worker)
        clients = json.loads(section.files[RELEASED_CLIENTS_FILE])['clients']
        self.assertEqual([release['client'] for release in clients], [PRIMARY_CLIENT])


class ReleaseClientViewTests(GatewayRestrictionsTestCase):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user(username='admin', password='unused')
        UserAcl.objects.create(user=self.admin, user_level=50)
        self.client.force_login(self.admin)

    def release(self, client):
        return self.client.post(RELEASE_URL, {'application': 'wiki', 'client': client})

    def test_releasing_a_client_publishes_it(self):
        response = self.release(WORKER_CLIENT)
        self.assertRedirects(response, '/app_gateway/?tab=restrictions', fetch_redirect_response=False)
        with open(os.path.join(self.export_dir, RELEASED_CLIENTS_FILE), 'r', encoding='utf-8') as released_file:
            release, = json.load(released_file)['clients']
        self.assertEqual((release['application'], release['client']), ('wiki', WORKER_CLIENT))
        releasing = {restriction['client']: restriction['releasing'] for restriction in get_active_restrictions()}
        self.assertEqual(releasing, {PRIMARY_CLIENT: False, WORKER_CLIENT: True})

    def test_releasing_again_sends_a_new_id(self):
        self.release(PRIMARY_CLIENT)
        first_release, = build_released_clients_data()['clients']
        self.release(PRIMARY_CLIENT)
        second_release, = build_released_clients_data()['clients']
        self.assertNotEqual(first_release['id'], second_release['id'])

    def test_unlisted_client_is_not_released(self):
        self.release('198.51.100.1')
        self.client.post(RELEASE_URL, {'application': 'files', 'client': PRIMARY_CLIENT})
        self.assertFalse(ReleasedGatewayClient.objects.exists())

    def test_release_requires_post_and_level_50(self):
        self.assertEqual(self.client.get(RELEASE_URL, {'application': 'wiki', 'client': PRIMARY_CLIENT}).status_code, 405)
        UserAcl.objects.filter(user=self.admin).update(user_level=40)
        self.release(PRIMARY_CLIENT)
        self.assertFalse(ReleasedGatewayClient.objects.exists())

    def test_tab_lists_restrictions_from_level_20(self):
        UserAcl.objects.filter(user=self.admin).update(user_level=20)
        content = self.client.get('/app_gateway/?tab=restrictions').content.decode()
        self.assertIn(PRIMARY_CLIENT, content)
        self.assertIn(WORKER_CLIENT, content)
        self.assertIn('/wp-admin/&lt;b&gt;x&lt;/b&gt;', content)
        UserAcl.objects.filter(user=self.admin).update(user_level=10)
        self.assertNotIn(PRIMARY_CLIENT, self.client.get('/app_gateway/?tab=restrictions').content.decode())
