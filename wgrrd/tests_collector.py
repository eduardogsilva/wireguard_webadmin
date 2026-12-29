import base64
import importlib.util
import os
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from unittest import skipUnless
from unittest.mock import patch

import requests
from django.conf import settings
from django.test import TestCase

from cluster.tests import create_instance
from wireguard.models import Peer

# The images do not include the source of the other containers
COLLECTOR_PATH = Path(settings.BASE_DIR) / 'containers' / 'rrdtool' / 'wgrrd.py'
API_KEY = str(uuid.uuid4())
real_sleep = time.sleep


class CollectorStopped(BaseException):
    """Not an Exception, so the error handling of the collector does not catch it."""


@skipUnless(COLLECTOR_PATH.exists() and shutil.which('rrdtool'), 'the collector or rrdtool is not available')
class CollectorTests(TestCase):
    """Runs the real collector and rrdtool against the endpoints of the panel. Only the traffic data is made up."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location('traffic_collector', COLLECTOR_PATH)
        self.collector = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.collector)
        rrd_dir = tempfile.TemporaryDirectory()
        self.addCleanup(rrd_dir.cleanup)
        self.rrd_dir = Path(rrd_dir.name)
        self.peers_dir = self.rrd_dir / 'peers'
        self.peers_dir.mkdir()
        self.collector.DEBUG = False
        self.collector.RRD_PEERS_PATH = str(self.peers_dir)
        self.collector.RRD_WGINSTANCES_PATH = str(self.rrd_dir / 'wginstances')
        self.collector.get_api_key = lambda: API_KEY
        for patcher in (
            patch('api.views.get_api_key', return_value=API_KEY),
            patch('wgrrd.functions.RRD_PEERS_PATH', str(self.peers_dir)),
            patch.object(self.collector.requests, 'get', side_effect=self.request),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

        self.instance = create_instance(0)
        self.peer = self.create_peer('laptop')
        self.traffic = {}
        self.list_requests = 0
        self.list_available = True

    def request(self, url, params=None, timeout=None):
        response = requests.Response()
        response.status_code = 200
        path = url.removeprefix(self.collector.API_ADDRESS)
        if path.startswith('/api/wireguard_status/'):
            response.json = lambda: {**self.traffic, 'status': 'success', 'message': ''}
            return response
        self.list_requests += 1
        if not self.list_available:
            raise requests.ConnectionError('unavailable')
        panel_response = self.client.get(path, params)
        response.status_code = panel_response.status_code
        response.json = panel_response.json
        return response

    def run_collector(self, *between_cycles, before_first=lambda: None):
        """One cycle, and another one after each of the functions given."""
        steps = iter([before_first, *between_cycles])

        def sleep(seconds):
            step = next(steps, None)
            if step is None:
                raise CollectorStopped
            if seconds > 30:
                # After a cycle: rrdtool refuses two updates in the same second
                real_sleep(1.01 - time.time() % 1)
            step()

        with patch.object(self.collector.time, 'sleep', side_effect=sleep):
            with self.assertRaises(CollectorStopped):
                self.collector.main_loop()

    def create_peer(self, name, instance=None):
        return Peer.objects.create(
            wireguard_instance=instance or self.instance, name=name, public_key=f'{name}/+public=',
        )

    def set_traffic(self, *peers, interface='wg0'):
        self.traffic[interface] = {
            public_key: {'transfer': {'tx': tx, 'rx': tx * 2}, 'latest-handshakes': '0'} for public_key, tx in peers
        }

    def key_file(self, public_key):
        return self.peers_dir / f'{base64.urlsafe_b64encode(public_key.encode()).decode().replace("=", "")}.rrd'

    def uuid_file(self, peer):
        return self.peers_dir / f'{peer.uuid}.rrd'

    def create_history(self, path, tx=1000):
        start = int(time.time()) - 3600
        subprocess.run([
            'rrdtool', 'create', str(path), '--start', str(start), '--step', '300', 'DS:tx:DERIVE:600:0:U',
            'DS:rx:DERIVE:600:0:U', 'DS:status:GAUGE:600:0:1', 'RRA:AVERAGE:0.5:1:1440',
        ], check=True)
        for number in range(1, 11):
            subprocess.run(
                ['rrdtool', 'update', str(path), f'{start + number * 300}:{number * tx}:{number * tx}:1'], check=True
            )
        return path.read_bytes()

    def last_value(self, path):
        output = subprocess.run(['rrdtool', 'lastupdate', str(path)], check=True, capture_output=True, text=True)
        return int(output.stdout.split()[-3])

    def files(self):
        return {path.name for path in self.peers_dir.iterdir()}

    def test_files_are_renamed_before_the_first_update(self):
        suspended_peer = self.create_peer('suspended')
        histories = {
            peer: self.create_history(self.key_file(peer.public_key), tx)
            for peer, tx in ((self.peer, 1000), (suspended_peer, 2000))
        }
        deleted_history = self.create_history(self.key_file('deleted'))
        self.set_traffic((self.peer.public_key, 50000))

        def check_renamed():
            for peer, history in histories.items():
                self.assertEqual(self.uuid_file(peer).read_bytes(), history)
        self.run_collector(before_first=check_renamed)

        self.assertEqual(self.last_value(self.uuid_file(self.peer)), 50000)
        self.assertEqual(self.uuid_file(suspended_peer).read_bytes(), histories[suspended_peer])
        self.assertEqual(self.key_file('deleted').read_bytes(), deleted_history)
        self.assertEqual(self.files(), {
            self.uuid_file(self.peer).name, self.uuid_file(suspended_peer).name, self.key_file('deleted').name,
        })
        history = self.uuid_file(self.peer).read_bytes()
        self.traffic = {}
        self.run_collector()
        self.assertEqual(self.uuid_file(self.peer).read_bytes(), history)

    def test_existing_uuid_file_is_never_replaced(self):
        history = self.create_history(self.uuid_file(self.peer))
        old_history = self.create_history(self.key_file(self.peer.public_key), 5000)
        self.run_collector()
        self.assertEqual(self.uuid_file(self.peer).read_bytes(), history)
        self.assertEqual(self.key_file(self.peer.public_key).read_bytes(), old_history)

    def test_history_follows_the_peer_and_the_list_is_only_requested_when_needed(self):
        self.set_traffic((self.peer.public_key, 1000))
        requests_made = []

        def next_cycle(tx, public_key=None):
            requests_made.append(self.list_requests)
            if public_key:
                Peer.objects.filter(pk=self.peer.pk).update(public_key=public_key)
                self.peer.refresh_from_db()
            self.set_traffic((self.peer.public_key, tx))
        self.run_collector(
            lambda: next_cycle(2000), lambda: next_cycle(3000), lambda: next_cycle(10, 'replaced'),
            lambda: next_cycle(20),
        )
        self.assertEqual(self.files(), {self.uuid_file(self.peer).name})
        self.assertEqual(self.last_value(self.uuid_file(self.peer)), 20)
        # The start and the daily cleanup, and then only the new key
        self.assertEqual([*requests_made, self.list_requests], [2, 2, 2, 3, 3])

    def test_failed_rename_is_tried_again_without_hiding_the_history(self):
        history = self.create_history(self.key_file(self.peer.public_key))
        self.set_traffic((self.peer.public_key, 50000))
        rename = patch.object(self.collector.os, 'rename', side_effect=OSError('read-only'))
        rename.start()

        def check_untouched():
            rename.stop()
            self.assertEqual(self.files(), {self.key_file(self.peer.public_key).name})
            self.assertEqual(self.key_file(self.peer.public_key).read_bytes(), history)
        self.run_collector(check_untouched)
        self.assertEqual(self.files(), {self.uuid_file(self.peer).name})
        self.assertEqual(self.last_value(self.uuid_file(self.peer)), 50000)

    def test_nothing_happens_without_the_list(self):
        history = self.create_history(self.key_file(self.peer.public_key))
        self.set_traffic((self.peer.public_key, 50000))
        self.list_available = False
        self.run_collector(lambda: None)
        self.assertEqual(self.files(), {self.key_file(self.peer.public_key).name})
        self.assertEqual(self.key_file(self.peer.public_key).read_bytes(), history)
        self.assertEqual(self.list_requests, 3)
        self.assertEqual(list((self.rrd_dir / 'wginstances').iterdir()), [])

    def test_known_peers_go_on_when_the_list_fails_later(self):
        self.set_traffic((self.peer.public_key, 1000))

        def new_peer_without_list():
            self.list_available = False
            self.new_peer = self.create_peer('new')
            self.set_traffic((self.peer.public_key, 2000), (self.new_peer.public_key, 300))

        def check():
            self.assertEqual(self.files(), {self.uuid_file(self.peer).name})
            self.assertEqual(self.last_value(self.uuid_file(self.peer)), 2000)
            self.list_available = True
        self.run_collector(new_peer_without_list, check)
        self.assertEqual(self.last_value(self.uuid_file(self.new_peer)), 300)

    def test_keys_that_are_not_in_the_list_only_count_for_the_instance(self):
        # A cluster node that did not synchronize yet still has the old key
        self.set_traffic((self.peer.public_key, 1000), ('unknown', 500))
        self.run_collector()
        self.assertEqual(self.files(), {self.uuid_file(self.peer).name})
        self.assertEqual(self.last_value(self.uuid_file(self.peer)), 1000)
        instance_file = self.rrd_dir / 'wginstances' / 'wg0.rrd'
        output = subprocess.run(['rrdtool', 'lastupdate', str(instance_file)], capture_output=True, text=True)
        self.assertEqual(output.stdout.split()[-2:], ['1500', '3000'])

    def test_same_key_in_two_instances_has_two_histories(self):
        other_peer = self.create_peer('laptop', create_instance(1))
        history = self.create_history(self.key_file(self.peer.public_key))
        self.set_traffic((self.peer.public_key, 50000))
        self.set_traffic((self.peer.public_key, 70), interface='wg1')
        self.run_collector(before_first=lambda: self.assertEqual(self.uuid_file(self.peer).read_bytes(), history))
        self.assertEqual(self.last_value(self.uuid_file(self.peer)), 50000)
        self.assertEqual(self.last_value(self.uuid_file(other_peer)), 70)

    def test_deleted_peer_does_not_return_with_old_traffic_data(self):
        self.set_traffic((self.peer.public_key, 1000))

        def delete_peer():
            self.assertEqual(self.files(), {self.uuid_file(self.peer).name})
            with self.captureOnCommitCallbacks(execute=True):
                self.peer.delete()
            self.assertEqual(self.files(), set())
            self.list_available = False

        def check_without_list():
            self.assertEqual(self.files(), set())
            self.list_available = True
        self.run_collector(delete_peer, check_without_list)
        self.assertEqual(self.files(), set())

    def test_missing_file_of_an_existing_peer_is_created_again(self):
        self.set_traffic((self.peer.public_key, 1000))
        self.run_collector(lambda: self.uuid_file(self.peer).unlink())
        self.assertEqual(self.files(), {self.uuid_file(self.peer).name})

    def test_cleanup_only_deletes_old_files_of_deleted_peers(self):
        old = time.time() - self.collector.DELETED_PEER_MAX_AGE - 60
        recent = time.time() - self.collector.DELETED_PEER_MAX_AGE + 600
        old_file, recent_file = (self.peers_dir / f'{uuid.uuid4()}.rrd' for _number in range(2))
        kept_files = [
            (self.uuid_file(self.peer), old), (recent_file, recent), (self.key_file('deleted'), old),
            (self.peers_dir / f'{uuid.uuid4()}.txt', old),
        ]
        for path, modified in [(old_file, old), *kept_files]:
            path.write_bytes(b'history')
            os.utime(path, (modified, modified))
        self.run_collector()
        self.assertEqual(self.files(), {path.name for path, _modified in kept_files})

        # An empty list is more likely a problem with the database than the deletion of every peer
        Peer.objects.all().delete()
        self.run_collector()
        self.assertEqual(self.files(), {path.name for path, _modified in kept_files})
