from datetime import timedelta
from unittest.mock import patch

from django.test import Client, TestCase
from django.utils import timezone

from cluster.models import ClusterSettings, Worker
from vpn_invite.models import InviteSettings, PeerInvite
from wgwadmlibrary.tools import get_peer_invite_data
from wireguard_peer.tests import create_instance, create_peer
from wireguard_tools.functions import sign_invite_access


class PublicInviteTests(TestCase):
    def setUp(self):
        challenge_patch = patch('vpn_invite_public.views.challenge_is_solved', return_value=True)
        challenge_patch.start()
        self.addCleanup(challenge_patch.stop)
        self.settings = InviteSettings.objects.create(invite_url='https://vpn.example.test/invite/')
        self.peer = create_peer(create_instance(0), 'mobile', '10.188.0.2')
        self.peer.private_key = 'sample-key'
        self.peer.save()
        self.invite = PeerInvite.objects.create(
            peer=self.peer, invite_password='a&b+#', invite_expiration=timezone.now() + timedelta(minutes=30),
        )
        self.url = f'/invite/?token={self.invite.uuid}&'
        self.download = '/invite/download_config/'
        self.credentials = {
            'token': str(self.invite.uuid), 'password': self.invite.invite_password,
            'access': sign_invite_access(self.invite),
        }

    def test_invitation_links_open_password_form(self):
        data = get_peer_invite_data(self.invite, self.settings)
        for field in ('url', 'email_body', 'whatsapp_body'):
            self.assertIn('https://vpn.example.test' + self.url, data[field])
        self.assertContains(self.client.get(self.url), 'id="password"')
        self.assertNotContains(self.client.post(self.url, {'password': 'invalid'}), 'id="configForm"')
        response = self.client.post(self.url, self.credentials)
        self.assertContains(response, 'id="configForm"')
        self.assertNotContains(response, '&password=')
        self.assertNotContains(response, 'dropdown-menu peer-servers')
        self.assertIn('no-store', response['Cache-Control'])

    def test_config_and_qr_require_invite_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.download, self.credentials).status_code, 403)
        client.get(self.url)
        params = {**self.credentials, 'csrfmiddlewaretoken': client.cookies['csrftoken'].value}
        self.assertEqual(client.post(self.download, {**params, 'password': 'bad'}).status_code, 404)
        self.assertContains(client.post(self.download, params), 'Endpoint = primary.example.test:51820')
        self.assertEqual(client.post(self.download, {**params, 'format': 'qrcode'})['Content-Type'], 'image/png')
        self.assertContains(client.get(self.download, self.credentials), 'Endpoint = primary.example.test:51820')

    def test_worker_menu_and_endpoint(self):
        ClusterSettings.objects.update_or_create(name='cluster_settings', defaults={'enabled': True})
        worker = Worker.objects.create(name='node', hostname='node.example.test')
        response = self.client.post(self.url, self.credentials)
        self.assertContains(response, 'dropdown-menu peer-servers', count=2)
        params = {**self.credentials, 'worker': str(worker.uuid)}
        self.assertContains(self.client.post(self.download, params), 'Endpoint = node.example.test:51820')
        self.peer.private_key = ''
        self.peer.save()
        response = self.client.post(self.url, self.credentials)
        self.assertContains(response, 'id="viewQrButton" disabled')
        self.assertContains(response, 'dropdown-menu peer-servers', count=1)
