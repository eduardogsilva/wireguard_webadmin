import json
from unittest.mock import patch
from uuid import uuid4

from argon2 import PasswordHasher
from django.test import TestCase, override_settings
from django.urls import reverse

from api_v2.models import ApiKey
from gatekeeper.models import (
    AuthMethod, AuthMethodAllowedDomain, AuthMethodAllowedEmail, GatekeeperGroup, GatekeeperIPAddress,
    GatekeeperUser,
)

PASSWORD = 'Example-Pass-1'
TOTP_SECRET = 'JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP'
ENTRY_ENDPOINTS = ('user', 'email', 'domain', 'ip')


@override_settings(CADDY_ENABLED=True, AUTO_APPLY=True)
class GatekeeperApiTestCase(TestCase):
    def setUp(self):
        self.api_key = ApiKey.objects.create(name='gatekeeper', manage_gatekeeper=True)
        self.oidc = AuthMethod.objects.create(
            display_name='Google', auth_type='oidc', oidc_client_secret='client-secret-value'
        )
        self.email_code = AuthMethod.objects.create(display_name='Email', auth_type='email_code')
        self.ip_list = AuthMethod.objects.create(display_name='Offices', auth_type='ip_address')
        self.support = GatekeeperGroup.objects.create(display_name='Support')
        self.sales = GatekeeperGroup.objects.create(display_name='Sales')

        for name, target in (
            ('apply_config', 'api_v2.views_gatekeeper.apply_caddy_config'),
            ('export_pending', 'api_v2.views_gatekeeper.caddy_export_pending'),
        ):
            patcher = patch(target, return_value=True)
            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)

    def call(self, method, endpoint, data=None, status=200, token=None):
        url = reverse(f'api_v2_gatekeeper_{endpoint}')
        headers = {'token': str(token or self.api_key.token)}
        if method == 'GET':
            response = self.client.get(url, data, headers=headers)
        else:
            response = self.client.generic(
                method, url, json.dumps(data or {}), content_type='application/json', headers=headers
            )
        self.assertEqual(response.status_code, status, response.content)
        return response.json()

    def user_data(self, **changes):
        return {'username': 'maria', 'password': PASSWORD, 'groups': [str(self.support.uuid)], **changes}

    def create_user(self, **changes):
        self.call('POST', 'user', self.user_data(**changes), status=201)
        return GatekeeperUser.objects.get(username=changes.get('username', 'maria'))


class GatekeeperApiPermissionTests(GatekeeperApiTestCase):
    def test_api_key_needs_manage_gatekeeper(self):
        cluster_key = ApiKey.objects.create(name='cluster', manage_cluster=True)
        disabled_key = ApiKey.objects.create(name='disabled', manage_gatekeeper=True, enabled=False)
        requests = [('GET', 'options')]
        requests += [(method, name) for name in ENTRY_ENDPOINTS for method in ('GET', 'POST', 'PUT', 'DELETE')]
        for token in (cluster_key.token, disabled_key.token, uuid4(), 'not-a-uuid'):
            for method, endpoint in requests:
                with self.subTest(token=token, method=method, endpoint=endpoint):
                    self.call(method, endpoint, status=403, token=token)

    def test_permission_is_off_by_default(self):
        self.assertFalse(ApiKey.objects.create(name='new').manage_gatekeeper)

    def test_other_methods_are_not_allowed(self):
        self.call('POST', 'options', status=405)
        for endpoint in ENTRY_ENDPOINTS:
            self.call('PATCH', endpoint, status=405)

    def test_secrets_are_never_returned(self):
        created = self.call('POST', 'user', self.user_data(totp_secret=TOTP_SECRET), status=201)
        self.assertTrue(created['users'][0]['has_password'])
        self.assertTrue(created['users'][0]['has_totp'])
        user = GatekeeperUser.objects.get()
        email = {'email': 'maria@example.com', 'auth_methods': [str(self.oidc.uuid)]}
        responses = [
            created,
            self.call('PUT', 'user', {'username': 'maria', 'password': PASSWORD, 'totp_secret': TOTP_SECRET}),
            self.call('GET', 'user'),
            self.call('GET', 'options'),
            self.call('POST', 'email', email, status=201),
            self.call('GET', 'email'),
            self.call('DELETE', 'user', {'username': 'maria'}),
        ]
        for secret in (PASSWORD, user.password, TOTP_SECRET, 'client-secret-value'):
            self.assertNotIn(secret, json.dumps(responses))


class GatekeeperApiValidationTests(GatekeeperApiTestCase):
    def test_unknown_fields_and_filters_are_refused(self):
        entries = {
            'user': self.user_data(),
            'email': {'email': 'maria@example.com', 'auth_methods': [str(self.oidc.uuid)]},
            'domain': {'domain': 'example.com', 'auth_methods': [str(self.oidc.uuid)]},
            'ip': {'address': '203.0.113.1', 'auth_method': str(self.ip_list.uuid), 'action': 'allow'},
        }
        for endpoint, data in entries.items():
            with self.subTest(endpoint=endpoint):
                error = self.call('POST', endpoint, {**data, 'valid_until': '2030-01-01'}, status=400)
                self.assertIn('valid_until', error['error_message'])
                self.call('GET', endpoint, {'name': 'maria'}, status=400)
        for model in (GatekeeperUser, AuthMethodAllowedEmail, AuthMethodAllowedDomain, GatekeeperIPAddress):
            self.assertFalse(model.objects.exists())

    def test_invalid_users_are_refused(self):
        without_groups = self.user_data()
        del without_groups['groups']
        invalid_users = [
            without_groups,
            self.user_data(password='weak'),
            self.user_data(groups=[str(uuid4())]),
            self.user_data(groups=['support']),
            self.user_data(enabled='false'),
            self.user_data(valid_to='tomorrow'),
            self.user_data(valid_from='2030-02-01', valid_to='2030-01-01'),
            self.user_data(totp_secret='SHORT'),
            self.user_data(totp_secret='!' * 32),
        ]
        for data in invalid_users:
            with self.subTest(data=data):
                self.call('POST', 'user', data, status=400)
        self.assertFalse(GatekeeperUser.objects.exists())
        self.apply_config.assert_not_called()

    def test_auth_method_must_match_the_entry(self):
        ip_list, oidc = str(self.ip_list.uuid), str(self.oidc.uuid)
        self.call('POST', 'email', {'email': 'maria@example.com', 'auth_methods': [ip_list]}, status=400)
        self.call('POST', 'domain', {'domain': 'example.com', 'auth_methods': [ip_list]}, status=400)
        self.call('POST', 'ip', {'address': '203.0.113.1', 'auth_method': oidc, 'action': 'allow'}, status=400)


class GatekeeperApiUserTests(GatekeeperApiTestCase):
    def test_creates_user(self):
        user = self.create_user(valid_to='2030-01-31T18:00:00-03:00')
        self.assertTrue(PasswordHasher().verify(user.password, PASSWORD))
        self.assertTrue(user.enabled)
        self.assertEqual(user.valid_to.isoformat(), '2030-01-31T21:00:00+00:00')
        self.assertEqual(list(user.groups.all()), [self.support])

    def test_update_only_changes_the_informed_fields(self):
        user = self.create_user(email='maria@example.com', totp_secret=TOTP_SECRET, valid_to='2030-01-31')
        previous = GatekeeperUser.objects.values('password', 'totp_secret', 'email', 'valid_to').get()

        data = self.call('PUT', 'user', {'username': 'maria', 'enabled': False})
        self.assertEqual(data['users'][0]['access_status'], 'disabled')
        self.assertEqual(
            GatekeeperUser.objects.values('password', 'totp_secret', 'email', 'valid_to').get(), previous
        )
        self.assertEqual(list(user.groups.all()), [self.support])

        self.call('PUT', 'user', {
            'uuid': str(user.uuid), 'valid_to': None, 'totp_secret': '', 'groups': [str(self.sales.uuid)],
        })
        user.refresh_from_db()
        self.assertIsNone(user.valid_to)
        self.assertEqual(user.totp_secret, '')
        self.assertFalse(user.enabled)
        self.assertEqual(list(user.groups.all()), [self.sales])

    def test_username_cannot_be_changed(self):
        user = self.create_user()
        self.call('PUT', 'user', {'uuid': str(user.uuid), 'username': 'joana'}, status=400)
        user.refresh_from_db()
        self.assertEqual(user.username, 'maria')

    def test_empty_password_is_refused(self):
        user = self.create_user()
        self.call('PUT', 'user', {'username': 'maria', 'password': ''}, status=400)
        self.assertEqual(GatekeeperUser.objects.get().password, user.password)

    def test_filters(self):
        self.create_user()
        self.create_user(username='joana', groups=[str(self.sales.uuid)])
        for filters, usernames in (
            ({}, ['joana', 'maria']),
            ({'username': 'maria'}, ['maria']),
            ({'group': str(self.sales.uuid)}, ['joana']),
            ({'username': 'missing'}, []),
        ):
            with self.subTest(filters=filters):
                users = self.call('GET', 'user', filters)['users']
                self.assertEqual([user['username'] for user in users], usernames)

    def test_delete(self):
        self.create_user()
        self.create_user(username='joana')
        self.call('DELETE', 'user', status=400)
        self.call('DELETE', 'user', {'username': 'maria'})
        self.assertEqual(GatekeeperUser.objects.get().username, 'joana')
        self.call('DELETE', 'user', {'username': 'maria'}, status=404)


class GatekeeperApiIdentityTests(GatekeeperApiTestCase):
    # Endpoint, value sent, value saved, model
    cases = (
        ('email', 'Maria@Example.com', 'maria@example.com', AuthMethodAllowedEmail),
        ('domain', '@Example.com', 'example.com', AuthMethodAllowedDomain),
    )

    def setUp(self):
        super().setUp()
        self.both_methods = [str(self.oidc.uuid), str(self.email_code.uuid)]

    def test_one_request_changes_all_the_methods(self):
        for field, value, saved_value, model in self.cases:
            with self.subTest(field=field):
                selector = {field: value, 'auth_methods': self.both_methods}
                self.call('POST', field, selector, status=201)
                entries = model.objects.filter(**{field: saved_value})
                self.assertEqual({entry.auth_method for entry in entries}, {self.oidc, self.email_code})

                self.call('PUT', field, {**selector, 'enabled': False})
                self.assertEqual(entries.filter(enabled=False).count(), 2)

                oidc_entry = entries.get(auth_method=self.oidc)
                self.call('PUT', field, {'uuid': str(oidc_entry.uuid), 'enabled': True})
                self.assertEqual(entries.get(enabled=True), oidc_entry)

                self.call('DELETE', field, {field: value, 'auth_methods': [str(self.oidc.uuid)]})
                self.assertEqual(entries.get().auth_method, self.email_code)

    def test_nothing_is_saved_when_one_method_fails(self):
        for field, value, saved_value, model in self.cases:
            with self.subTest(field=field):
                existing = model.objects.create(auth_method=self.email_code, **{field: saved_value})
                selector = {field: value, 'auth_methods': self.both_methods}
                self.call('POST', field, selector, status=400)
                self.call('PUT', field, {**selector, 'enabled': False}, status=404)
                self.call('DELETE', field, selector, status=404)
                self.assertEqual(model.objects.get(enabled=True), existing)

    def test_existing_email_is_found_in_any_case(self):
        AuthMethodAllowedEmail.objects.create(auth_method=self.oidc, email='Maria@Example.com')
        data = {'email': 'maria@example.com', 'auth_methods': [str(self.oidc.uuid)]}
        self.call('POST', 'email', data, status=400)
        self.call('DELETE', 'email', data)
        self.assertFalse(AuthMethodAllowedEmail.objects.exists())

    def test_warns_when_the_list_is_ignored(self):
        AuthMethod.objects.filter(pk=self.oidc.pk).update(oidc_allow_any_account=True)
        data = {'email': 'maria@example.com', 'auth_methods': [str(self.oidc.uuid)]}
        self.assertIn('Google', self.call('POST', 'email', data, status=201)['warning'])
        data['auth_methods'] = [str(self.email_code.uuid)]
        self.assertNotIn('warning', self.call('POST', 'email', data, status=201))


class GatekeeperApiIpAddressTests(GatekeeperApiTestCase):
    def setUp(self):
        super().setUp()
        self.network = {'address': '203.0.113.0', 'prefix_length': 24, 'auth_method': str(self.ip_list.uuid)}

    def test_update_keeps_the_other_fields(self):
        self.call('POST', 'ip', {**self.network, 'action': 'deny', 'description': 'Office'}, status=201)
        self.call('PUT', 'ip', {**self.network, 'enabled': False})
        ip_address = GatekeeperIPAddress.objects.get()
        self.assertEqual(
            (ip_address.action, ip_address.description, ip_address.prefix_length, ip_address.enabled),
            ('deny', 'Office', 24, False),
        )

    def test_address_and_network_are_different_entries(self):
        self.call('POST', 'ip', {**self.network, 'action': 'allow'}, status=201)
        self.call('POST', 'ip', {**self.network, 'action': 'deny'}, status=400)
        address = {'address': '203.0.113.0', 'auth_method': str(self.ip_list.uuid)}
        self.call('DELETE', 'ip', address, status=404)
        self.call('POST', 'ip', {**address, 'action': 'deny'}, status=201)
        self.call('POST', 'ip', {**address, 'action': 'deny'}, status=400)
        self.call('DELETE', 'ip', self.network)
        self.assertIsNone(GatekeeperIPAddress.objects.get().prefix_length)

    def test_action_is_required(self):
        self.call('POST', 'ip', self.network, status=400)

    def test_ipv6_is_found_in_any_notation(self):
        address = {'address': '2001:DB8:0:0::1', 'auth_method': str(self.ip_list.uuid)}
        self.call('POST', 'ip', {**address, 'action': 'allow'}, status=201)
        self.assertEqual(len(self.call('GET', 'ip', {'address': '2001:db8::1'})['ip_addresses']), 1)
        self.call('DELETE', 'ip', {**address, 'address': '2001:db8::1'})
        self.assertFalse(GatekeeperIPAddress.objects.exists())


class GatekeeperApiApplyTests(GatekeeperApiTestCase):
    def test_every_change_is_applied_automatically(self):
        for method, data, status in (
            ('POST', self.user_data(), 201),
            ('PUT', {'username': 'maria', 'enabled': False}, 200),
            ('DELETE', {'username': 'maria'}, 200),
        ):
            with self.subTest(method=method):
                self.apply_config.reset_mock()
                gateway = self.call(method, 'user', data, status=status)['gateway']
                self.assertEqual(gateway, {'applied': True, 'pending': False})
                self.apply_config.assert_called_once_with()

    @override_settings(AUTO_APPLY=False)
    def test_waits_for_apply_when_it_is_not_automatic(self):
        gateway = self.call('POST', 'user', self.user_data(), status=201)['gateway']
        self.assertEqual(gateway, {'applied': False, 'pending': True})
        self.apply_config.assert_not_called()

        gateway = self.call('PUT', 'user', {'username': 'maria', 'apply': True})['gateway']
        self.assertEqual(gateway, {'applied': True, 'pending': False})
        self.apply_config.assert_called_once_with()

    @override_settings(CADDY_ENABLED=False)
    def test_nothing_to_apply_without_the_app_gateway(self):
        gateway = self.call('POST', 'user', self.user_data(apply=True), status=201)['gateway']
        self.assertEqual(gateway, {'applied': False, 'pending': False})
        self.apply_config.assert_not_called()

    def test_apply_failure_tells_that_the_user_was_saved(self):
        self.apply_config.side_effect = OSError('disk full')
        data = self.call('POST', 'user', self.user_data(), status=500)
        self.assertEqual(data['status'], 'error')
        self.assertIn('disk full', data['error_message'])
        self.assertEqual(data['gateway'], {'applied': False, 'pending': True})
        self.assertEqual(data['users'][0]['uuid'], str(GatekeeperUser.objects.get().uuid))
