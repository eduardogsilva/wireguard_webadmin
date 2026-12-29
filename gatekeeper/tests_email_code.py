from django.test import TestCase

from app_gateway.caddy_config_export import build_auth_policies_data
from app_gateway.forms import AccessPolicyForm
from gatekeeper.forms import AuthMethodForm
from gatekeeper.models import AuthMethod, AuthMethodAllowedDomain
from wireguard_tools.models import EmailSettings


class EmailCodeMethodTests(TestCase):
    def setUp(self):
        self.email_settings = EmailSettings.objects.create(
            name='email_settings', smtp_host='smtp.example.test', smtp_username='login', smtp_password='fixture-smtp-password',
            smtp_from_address='login@example.test',
        )

    def method_form(self, auth_method=None):
        return AuthMethodForm({'display_name': 'Code', 'auth_type': 'email_code'}, instance=auth_method)

    def test_method_needs_the_email_settings_to_be_created(self):
        self.email_settings.enabled = False
        self.email_settings.save()
        self.assertEqual(list(self.method_form().errors), ['auth_type'])

        self.email_settings.enabled = True
        self.email_settings.save()
        auth_method = self.method_form().save()
        self.assertTrue(auth_method.refuses_everyone)
        AuthMethodAllowedDomain.objects.create(auth_method=auth_method, domain='example.test')
        self.assertFalse(auth_method.refuses_everyone)

    def test_smtp_account_is_only_exported_for_an_email_code_method(self):
        AuthMethod.objects.create(display_name='Password', auth_type='local_password')
        self.assertNotIn('fixture-smtp-password', str(build_auth_policies_data()))

        auth_method = AuthMethod.objects.create(display_name='Code', auth_type='email_code')
        AuthMethodAllowedDomain.objects.create(auth_method=auth_method, domain='example.test')
        auth_policies = build_auth_policies_data()
        self.assertEqual(auth_policies['auth_methods']['code'], {
            'type': 'email_code', 'allowed_emails': [],
            'allowed_domains': [{'value': 'example.test', 'enabled': True, 'valid_from': None, 'valid_to': None}],
        })
        self.assertEqual(auth_policies['email_settings'], {
            'host': 'smtp.example.test', 'port': 587, 'encryption': 'tls', 'username': 'login',
            'password': 'fixture-smtp-password', 'from_address': 'login@example.test',
        })

    def test_policy_accepts_one_method_that_identifies_the_user(self):
        methods = {
            name: AuthMethod.objects.create(display_name=name, auth_type=auth_type)
            for name, auth_type in (
                ('code', 'email_code'), ('code2', 'email_code'), ('password', 'local_password'), ('oidc', 'oidc'), ('totp', 'totp'),
            )
        }
        for names, valid in (
            (['code'], True), (['code', 'totp'], True), (['code', 'code2'], False), (['code', 'password'], False),
            (['code', 'oidc'], False),
        ):
            form = AccessPolicyForm({
                'display_name': 'Policy', 'policy_type': 'protected', 'methods': [methods[name].pk for name in names],
            })
            form.is_valid()
            self.assertEqual('methods' not in form.errors, valid, names)
