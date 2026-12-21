from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from user_manager.models import UserAcl
from wgrrd.functions import TrafficHistoryError, traffic_history
from wireguard.models import Peer, PeerGroup, WireGuardInstance


class TrafficHistoryTests(SimpleTestCase):
    @patch('wgrrd.functions._run_rrdtool')
    def test_history_keeps_gaps_zero_rates_and_partial_status(self, run):
        run.side_effect = ['5400', '''
            rx status tx
            1800: 0 1 12.5
            3600: -nan nan NaN
            5400: 3 0.25 0
            7200: 5 1 4
            9000: 5 1 4
        ''']
        history = traffic_history('peer.rrd', 0, 7200)
        self.assertEqual(history['step'], 1800)
        self.assertTrue(history['has_status'])
        self.assertEqual(history['samples'], [
            [1800, 12.5, 0, 1],
            [3600, None, None, None],
            [5400, 0, 3, 0.25],
            [7200, None, None, None],
        ])

    @patch('wgrrd.functions._run_rrdtool')
    def test_status_is_independent_of_traffic(self, run):
        run.side_effect = ['600', 'tx rx status\n300: nan 5 0\n600: 0 1 nan']
        history = traffic_history('peer.rrd', 0, 600)
        self.assertEqual(history['samples'], [[300, None, 5, 0], [600, 0, 1, None]])

    @patch('wgrrd.functions._run_rrdtool')
    def test_without_status_column(self, run):
        run.side_effect = ['300', 'tx rx\n300: 2 1']
        history = traffic_history('peer.rrd', 0, 300)
        self.assertFalse(history['has_status'])
        self.assertEqual(history['samples'], [[300, 2, 1, None]])


class TrafficHistoryViewTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='history-viewer')
        self.acl = UserAcl.objects.create(user=user, user_level=20)
        instance = WireGuardInstance.objects.create(
            instance_id=0, private_key='private', public_key='public', hostname='primary.example.test',
            listen_port=51820, address='10.188.0.1',
        )
        self.peer = Peer.objects.create(wireguard_instance=instance, public_key='peer-public')
        self.url = reverse('peer_history', args=[self.peer.uuid])
        self.instance_url = reverse('instance_history', args=[instance.uuid])
        self.client.force_login(user)

    @patch('wgrrd.views.os.path.isfile', return_value=True)
    @patch('wgrrd.functions._run_rrdtool')
    def test_instance_history(self, run, is_file):
        group = PeerGroup.objects.create(name='Primary')
        group.server_instance.add(self.peer.wireguard_instance)
        self.acl.peer_groups.add(group)
        run.side_effect = ['600', 'tx rx\n300: 5 2\n600: nan nan']
        with patch('wgrrd.views.time.time', return_value=600):
            response = self.client.get(self.instance_url)
        is_file.assert_called_once_with('/rrd_data/wginstances/wg0.rrd')
        self.assertEqual(response.json(), {
            'step': 300, 'has_status': False, 'samples': [[300, 5, 2, None], [600, None, None, None]],
        })

    def test_peer_access_does_not_grant_instance_history(self):
        group = PeerGroup.objects.create(name='Individual peers')
        group.peer.add(self.peer)
        self.acl.peer_groups.add(group)
        self.assertEqual(self.client.get(self.instance_url).status_code, 403)
        response = self.client.get(reverse('rrd_graph'), {'instance': self.peer.wireguard_instance.uuid})
        self.assertEqual(response.status_code, 403)

    def test_access_requires_login_and_peer_permission(self):
        self.acl.peer_groups.add(PeerGroup.objects.create(name='Other peers'))
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    @patch('wgrrd.views.os.path.isfile', return_value=False)
    def test_missing_file_and_unsupported_period(self, is_file):
        self.assertEqual(self.client.get(self.url).json()['samples'], [])
        self.assertEqual(self.client.get(self.url, {'period': '9999d'}).status_code, 400)
        self.assertEqual(self.client.post(self.url).status_code, 405)

    @patch('wgrrd.views.os.path.isfile', return_value=True)
    @patch('wgrrd.views.traffic_history')
    def test_period_and_read_failure(self, read, is_file):
        read.return_value = {'step': 300, 'samples': [[300, 0, 0, 0]], 'has_status': True}
        response = self.client.get(self.url, {'period': '3h'})
        self.assertEqual(response.json(), read.return_value)
        _, start, end = read.call_args.args
        self.assertEqual(end - start, 10800)
        self.assertIn('no-store', response['Cache-Control'])
        read.side_effect = TrafficHistoryError('RRD read failed')
        self.assertEqual(self.client.get(self.url).status_code, 503)
