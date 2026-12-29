from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from app_gateway.models import AccessPolicy
from gatekeeper.models import AuthMethod, GatekeeperGroup
from user_manager.models import UserAcl
from vpn_portal.models import VpnProfile
from wireguard_peer.tests import create_instance


@override_settings(CADDY_ENABLED=False)
class DeletionInUseTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='gatekeeper-admin')
        UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        self.method = AuthMethod.objects.create(display_name='Local', auth_type='local_password')
        self.group = GatekeeperGroup.objects.create(display_name='Staff')
        self.policy = AccessPolicy.objects.create(display_name='Wiki policy', policy_type='protected')
        self.vpn_profile = VpnProfile.objects.create(
            name='Office VPN', slug='office', wireguard_instance=create_instance(0)
        )

    def test_methods_and_groups_in_use_are_not_deleted(self):
        for url, target, field in (
            ('/gatekeeper/auth_method/delete/', self.method, 'methods'),
            ('/gatekeeper/group/delete/', self.group, 'groups'),
        ):
            for user_of_target, name in ((self.policy, 'Wiki policy'), (self.vpn_profile, 'Office VPN')):
                with self.subTest(field=field, used_by=name):
                    getattr(user_of_target, field).add(target)
                    response = self.client.post(f'{url}?uuid={target.uuid}', follow=True)
                    self.assertTrue(type(target).objects.filter(pk=target.pk).exists())
                    self.assertIn(name, ' '.join(str(message) for message in response.context['messages']))
                    getattr(user_of_target, field).clear()
            with self.subTest(field=field, used_by=None):
                self.client.post(f'{url}?uuid={target.uuid}')
                self.assertFalse(type(target).objects.filter(pk=target.pk).exists())
