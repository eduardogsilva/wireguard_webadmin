from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.utils import timezone

from api.models import WireguardStatusCache
from api.views import func_concatenate_cluster_wireguard_status_cache
from cluster.models import ClusterSettings, Worker, WorkerStatus
from wireguard.models import Peer, PeerStatus, WireGuardInstance

CRON_KEY = 'fixture-key'
CRON_URL = '/api/cron/update_peer_latest_handshake/'


@override_settings(WIREGUARD_STATUS_CACHE_ENABLED=True)
class UpdatePeerLatestHandshakeTests(TestCase):
    """The peer is connected to a cluster worker, and the primary server only knows an older handshake."""

    def setUp(self):
        patcher = patch('api.views.get_api_key', return_value=CRON_KEY)
        patcher.start()
        self.addCleanup(patcher.stop)
        ClusterSettings.objects.update_or_create(name='cluster_settings', defaults={'enabled': True})
        self.worker_status = WorkerStatus.objects.create(worker=Worker.objects.create(name='node-a'))
        instance = WireGuardInstance.objects.create(
            instance_id=0, private_key='private-0', public_key='public-0', hostname='primary.example.test',
            listen_port=51820, address='10.188.0.1',
        )
        self.peer = Peer.objects.create(
            name='laptop', public_key='public-laptop', pre_shared_key='psk-laptop', wireguard_instance=instance,
        )
        self.now = timezone.now().replace(microsecond=0)
        self.primary_handshake = self.now - timedelta(days=8)

    def refresh_cache(self, worker_handshake):
        def wireguard_status(timestamp):
            return {'wg0': {self.peer.public_key: {'latest-handshakes': str(timestamp), 'transfer': {'tx': 0, 'rx': 0}}}}

        WireguardStatusCache.objects.create(
            cache_type='master', processing_time_ms=0, data=wireguard_status(int(self.primary_handshake.timestamp())),
        )
        self.worker_status.wireguard_status = wireguard_status(int(worker_handshake.timestamp()) if worker_handshake else 0)
        self.worker_status.wireguard_status_updated = timezone.now()
        self.worker_status.save()
        func_concatenate_cluster_wireguard_status_cache()

    def run_cron(self):
        return self.client.get(CRON_URL, {'cron_key': CRON_KEY})

    def saved_handshake(self):
        return PeerStatus.objects.get(peer=self.peer).last_handshake

    def test_handshake_of_a_worker_is_saved(self):
        self.refresh_cache(self.now)
        self.assertEqual(self.run_cron().json(), {'status': 'success', 'updated_records': 1})
        self.assertEqual(self.saved_handshake(), self.now)

        self.assertEqual(self.run_cron().json()['updated_records'], 0)
        self.refresh_cache(self.now + timedelta(minutes=2))
        self.assertEqual(self.run_cron().json()['updated_records'], 1)
        self.assertEqual(self.saved_handshake(), self.now + timedelta(minutes=2))

    def test_older_handshake_does_not_replace_the_saved_one(self):
        PeerStatus.objects.create(peer=self.peer, last_handshake=self.now)
        # Without the worker, only the older handshake of the primary server is left
        self.refresh_cache(None)
        self.assertEqual(self.run_cron().json()['updated_records'], 0)
        self.assertEqual(self.saved_handshake(), self.now)

    def test_peer_that_never_connected_has_no_handshake_saved(self):
        self.primary_handshake = self.now.fromtimestamp(0, tz=self.now.tzinfo)
        self.refresh_cache(None)
        self.assertEqual(self.run_cron().json(), {'status': 'success', 'updated_records': 0})
        self.assertFalse(PeerStatus.objects.exists())

    def test_missing_cache_is_reported_as_an_error(self):
        response = self.run_cron()
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {'status': 'error', 'message': 'No cache entry found'})

    def test_wrong_key_is_refused(self):
        self.refresh_cache(self.now)
        self.assertEqual(self.client.get(CRON_URL, {'cron_key': 'other'}).status_code, 403)
        self.assertFalse(PeerStatus.objects.exists())
