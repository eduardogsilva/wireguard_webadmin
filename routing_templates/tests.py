from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from routing_templates.models import RoutingTemplate
from user_manager.models import UserAcl
from wireguard.models import WireGuardInstance
from wireguard_peer.tests import create_instance


class TemplateFirewallTests(TestCase):
    """The running firewall follows the templates: a peer must not keep the routes of an older version."""

    def setUp(self):
        user = User.objects.create_user(username='template-admin')
        UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        self.instance = create_instance(0)
        WireGuardInstance.objects.update(pending_changes=False)
        self.template = RoutingTemplate.objects.create(
            wireguard_instance=self.instance, name='Office', route_type='custom', custom_routes='192.168.50.0/24',
            enforce_route_policy=True,
        )
        self.url = f'/routing-templates/manage/?uuid={self.template.uuid}'
        patcher = patch('wireguard_tools.views.apply_firewall', return_value=[])
        self.apply_firewall = patcher.start()
        self.addCleanup(patcher.stop)

    def save(self, custom_routes):
        response = self.client.post(self.url, {
            'name': 'Office', 'route_type': 'custom', 'custom_routes': custom_routes, 'enforce_route_policy': 'on',
        })
        self.assertRedirects(response, '/routing-templates/list/', fetch_redirect_response=False)

    def is_pending(self):
        self.instance.refresh_from_db()
        return self.instance.pending_changes

    def test_editing_or_deleting_updates_the_firewall(self):
        self.save('192.168.50.0/24')
        self.apply_firewall.assert_not_called()

        self.save('192.168.60.0/24')
        self.apply_firewall.assert_called_once()

        self.client.get(self.url + '&action=delete&confirmation=delete')
        self.assertFalse(RoutingTemplate.objects.exists())
        self.assertEqual(self.apply_firewall.call_count, 2)
        self.assertFalse(self.is_pending())

    @override_settings(AUTO_APPLY=False)
    def test_without_auto_apply_the_instance_is_pending(self):
        self.save('192.168.60.0/24')
        self.assertTrue(self.is_pending())

        WireGuardInstance.objects.update(pending_changes=False)
        self.client.get(self.url + '&action=delete&confirmation=delete')
        self.assertTrue(self.is_pending())
        self.apply_firewall.assert_not_called()
