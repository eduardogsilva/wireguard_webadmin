import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings

from api_v2.models import ApiKey
from cluster.models import ClusterSettings, Worker
from firewall.tools import generate_route_policy_rules
from routing_templates.models import RoutingTemplate
from user_manager.models import UserAcl
from wireguard.models import Peer, PeerAllowedIP, WireGuardInstance
from wireguard_peer.forms import PeerAllowedIPForm


def create_instance(instance_id):
    return WireGuardInstance.objects.create(
        instance_id=instance_id, private_key=f'private-{instance_id}', public_key=f'public-{instance_id}',
        hostname='primary.example.test', listen_port=51820 + instance_id, address=f'10.188.{instance_id}.1',
    )


def create_peer(instance, name, address):
    peer = Peer.objects.create(
        name=name, public_key=f'public-{name}', pre_shared_key=f'psk-{name}', wireguard_instance=instance,
    )
    PeerAllowedIP.objects.create(peer=peer, config_file='server', priority=0, allowed_ip=address, netmask=32)
    return peer


class NetworkSetupMixin:
    """wg0 already routes 192.168.74.0/24 to one of its peers."""

    def setUp(self):
        super().setUp()
        self.wg0 = create_instance(0)
        self.wg1 = create_instance(1)
        self.peer_wg0 = create_peer(self.wg0, 'peer-wg0', '10.188.0.2')
        self.peer_wg0_other = create_peer(self.wg0, 'peer-wg0-other', '10.188.0.3')
        self.peer_wg1 = create_peer(self.wg1, 'peer-wg1', '10.188.1.2')
        self.network_wg0 = PeerAllowedIP.objects.create(
            peer=self.peer_wg0, config_file='server', priority=1, allowed_ip='192.168.74.0', netmask=24,
        )


class NetworkInOtherInstanceTests(NetworkSetupMixin, TestCase):
    """The same network cannot be routed to peers of two instances: the second interface would fail to start."""

    def form(self, peer, allowed_ip, netmask, config_file='server', instance=None):
        return PeerAllowedIPForm(
            data={'allowed_ip': allowed_ip, 'netmask': netmask, 'priority': 1},
            instance=instance, current_peer=peer, config_file=config_file,
        )

    def test_form_refuses_network_of_other_instance(self):
        form = self.form(self.peer_wg1, '192.168.74.0', 24)
        self.assertFalse(form.is_valid())
        self.assertIn('peer-wg0', str(form.errors))
        self.assertIn('wg0', str(form.errors))

    def test_form_refuses_same_network_written_with_host_address(self):
        self.assertFalse(self.form(self.peer_wg1, '192.168.74.9', 24).is_valid())

    def test_form_accepts_different_prefix(self):
        self.assertTrue(self.form(self.peer_wg1, '192.168.74.128', 25).is_valid())

    def test_form_accepts_same_instance_and_editing_itself(self):
        self.assertTrue(self.form(self.peer_wg0_other, '192.168.74.0', 24).is_valid())
        self.assertTrue(self.form(self.peer_wg0, '192.168.74.0', 24, instance=self.network_wg0).is_valid())

    def test_form_does_not_check_client_routes(self):
        self.assertTrue(self.form(self.peer_wg1, '192.168.74.0', 24, config_file='client').is_valid())


class NetworkInOtherInstanceApiTests(NetworkSetupMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.api_key = ApiKey.objects.create(name='tests')

    def call(self, method, payload):
        payload = dict(payload, instance='wg1', skip_reload=True)
        return getattr(self.client, method)(
            '/api/v2/manage_peer/', data=json.dumps(payload), content_type='application/json',
            HTTP_TOKEN=str(self.api_key.token),
        )

    def test_api_create_refuses_network_of_other_instance(self):
        peer_count = Peer.objects.count()
        response = self.call('post', {'name': 'api-peer', 'announced_networks': ['192.168.74.0/24']})
        self.assertEqual(response.status_code, 400)
        self.assertIn('wg0', response.json()['error_message'])
        self.assertEqual(Peer.objects.count(), peer_count)

    def test_api_update_refuses_network_of_other_instance(self):
        response = self.call('put', {
            'peer_public_key': self.peer_wg1.public_key, 'announced_networks': ['192.168.75.0/24', '192.168.74.0/24'],
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(PeerAllowedIP.objects.filter(peer=self.peer_wg1, priority__gte=1).exists())

    def test_api_update_accepts_free_network(self):
        response = self.call('put', {'peer_public_key': self.peer_wg1.public_key, 'announced_networks': ['192.168.75.0/24']})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertTrue(PeerAllowedIP.objects.filter(peer=self.peer_wg1, allowed_ip='192.168.75.0', netmask=24).exists())


@override_settings(AUTO_APPLY=False)
class PeerDeletionTests(NetworkSetupMixin, TestCase):
    def setUp(self):
        super().setUp()
        user = User.objects.create_user(username='peer-admin')
        UserAcl.objects.create(user=user, user_level=50)
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(user)

    def check_deletion(self, url, record):
        response = self.client.get(url + '&action=delete&confirmation=delete')
        self.assertContains(response, 'id="commandDialog"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertNotContains(response, r'\"delete\"')
        data = {'action': 'delete', 'confirmation': 'delete'}
        self.assertEqual(self.client.post(url, data).status_code, 403)
        data['csrfmiddlewaretoken'] = self.client.cookies['csrftoken'].value
        self.client.post(url, {**data, 'confirmation': 'wrong'})
        records = type(record).objects.filter(uuid=record.uuid)
        self.assertTrue(records.exists())
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertFalse(records.exists())

    def test_delete_peer(self):
        self.check_deletion(f'/peer/manage/?peer={self.peer_wg0.uuid}', self.peer_wg0)

    def test_delete_ip(self):
        self.check_deletion(f'/peer/manage_ip_address/?ip={self.network_wg0.uuid}', self.network_wg0)


class PeerListTests(NetworkSetupMixin, TestCase):
    def setUp(self):
        super().setUp()
        user = User.objects.create_user(username='peer-viewer')
        UserAcl.objects.create(user=user, user_level=20)
        self.client.force_login(user)
        self.url = f'/peer/list/?uuid={self.wg0.uuid}'

    def test_list_limits_peers_to_current_interface(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'data-interface="wg0"')
        self.assertContains(response, f'data-uuid="{self.peer_wg0.uuid}"')
        self.assertContains(response, '10.188.0.2/32')
        self.assertContains(response, '192.168.74.0/24')
        self.assertNotContains(response, str(self.peer_wg1.uuid))
        self.assertNotContains(response, '/peer/sort/')

    def test_config_server_picker_requires_multiple_servers(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'class="dropdown-menu peer-servers"')
        self.assertContains(response, 'data-config="download" data-worker=""')
        self.assertContains(response, 'data-config="qrcode" data-worker=""')

        settings, _ = ClusterSettings.objects.update_or_create(name='cluster_settings', defaults={'enabled': True})
        response = self.client.get(self.url)
        self.assertNotContains(response, 'class="dropdown-menu peer-servers"')
        self.assertContains(response, 'id="downloadConfigButton"')
        self.assertContains(response, 'id="qrcodeButton"')

        worker = Worker.objects.create(name='node-a', hostname='node-a.example.test')
        response = self.client.get(self.url)
        self.assertContains(response, 'class="dropdown-menu peer-servers"', count=2)
        self.assertContains(response, f'data-worker="{worker.uuid}"', count=2)

        settings.primary_enable_wireguard = False
        settings.save()
        response = self.client.get(self.url)
        self.assertNotContains(response, 'class="dropdown-menu peer-servers"')
        self.assertContains(response, f'data-worker="{worker.uuid}"', count=2)

    def test_suspended_peer_has_no_live_chart(self):
        self.peer_wg0.suspended = True
        self.peer_wg0.save()
        self.assertNotContains(self.client.get(self.url), str(self.peer_wg0.uuid))
        response = self.client.get(self.url + '&peer_status=disabled')
        self.assertContains(response, str(self.peer_wg0.uuid))
        self.assertNotContains(response, 'class="peer-chart"')
        self.assertNotContains(response, f'id="chart-{self.peer_wg0.public_key}"')
        self.assertContains(response, 'class="traffic-history"')
        self.assertNotContains(response, '/api/wireguard_status/')


class PeerFirewallTests(TestCase):
    """The route policy of a peer reaches the firewall together with the peer, and before the interface accepts it."""

    def setUp(self):
        user = User.objects.create_user(username='peer-admin')
        UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        self.instance = create_instance(0)
        self.template = RoutingTemplate.objects.create(
            wireguard_instance=self.instance, name='Office', route_type='custom', custom_routes='192.168.50.0/24',
            enforce_route_policy=True, default_template=True, allow_peer_custom_routes=True,
        )
        self.steps = []
        self.rules = ''
        for target, value in (
            ('wireguard_tools.views.apply_firewall', self.apply_firewall),
            ('api_v2.views_api.apply_firewall', self.apply_firewall),
            ('wireguard_peer.views.export_wireguard_configuration', lambda instance: None),
            ('api_v2.views_api.export_wireguard_configuration', lambda instance: None),
            ('wireguard_peer.views.func_reload_wireguard_interface', self.reload_interface),
            ('api_v2.views_api.func_reload_wireguard_interface', self.reload_interface),
            # wg generates the keys and is not available everywhere
            ('wireguard_peer.functions.subprocess.check_output', lambda command, shell: b'new-key\n'),
        ):
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def apply_firewall(self):
        self.steps.append('firewall')
        self.rules = generate_route_policy_rules()
        return []

    def reload_interface(self, instance):
        self.steps.append('interface')
        return True, ''

    def check_new_peer(self):
        peer = Peer.objects.get(public_key='new-key')
        source = peer.main_addresses[0]
        self.assertEqual(self.steps, ['firewall', 'interface'])
        self.assertIn(f'-s {source} -d 192.168.50.0/24 -j RETURN', self.rules)
        self.assertIn(f'-s {source} -j REJECT', self.rules)
        self.steps.clear()
        return peer

    def test_new_peer_starts_with_the_policy_of_the_default_template(self):
        self.client.get(f'/peer/create/?instance={self.instance.uuid}')
        peer = self.check_new_peer()

        self.client.post(f'/peer/manage/?peer={peer.uuid}', {'action': 'delete', 'confirmation': 'delete'})
        self.assertEqual(self.steps, ['firewall', 'interface'])
        self.assertNotIn('REJECT', self.rules)

    def test_new_peer_of_the_api_starts_with_the_policy_of_the_default_template(self):
        api_key = ApiKey.objects.create(name='tests')
        response = self.client.post(
            '/api/v2/manage_peer/', data=json.dumps({'instance': 'wg0', 'name': 'api-peer'}),
            content_type='application/json', HTTP_TOKEN=str(api_key.token),
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.assertTrue(response.json()['reload']['success'])
        self.check_new_peer()

    def test_changing_the_routes_of_a_peer_updates_only_the_firewall(self):
        peer = create_peer(self.instance, 'laptop', '10.188.0.2')
        template_url = f'/peer/apply_route_template/?peer={peer.uuid}'
        self.client.post(template_url, {'template_uuid': self.template.uuid})
        self.assertIn('-s 10.188.0.2/32 -d 192.168.50.0/24 -j RETURN', self.rules)

        route = {'allowed_ip': '192.168.60.0', 'netmask': 24, 'priority': 1}
        self.client.post(f'/peer/manage_ip_address/?peer={peer.uuid}&config=client', route)
        self.assertIn('-s 10.188.0.2/32 -d 192.168.60.0/24 -j RETURN', self.rules)

        route_ip = peer.peerallowedip_set.get(config_file='client')
        self.client.post(f'/peer/manage_ip_address/?ip={route_ip.uuid}', {'action': 'delete', 'confirmation': 'delete'})
        self.assertNotIn('192.168.60.0', self.rules)

        self.client.post(template_url, {'action': 'unlink'})
        self.assertNotIn('REJECT', self.rules)
        self.assertEqual(self.steps, ['firewall'] * 4)
