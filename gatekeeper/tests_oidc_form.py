from django.test import TestCase

from gatekeeper.forms import AuthMethodForm
from gatekeeper.models import AuthMethod


class OIDCMethodFormTests(TestCase):
    def form(self, auth_method=None, **fields):
        return AuthMethodForm({
            'display_name': 'Company', 'auth_type': 'oidc', 'oidc_provider': 'https://idp.example.test/',
            'oidc_client_id': 'client', 'oidc_client_secret': 'secret-1', **fields,
        }, instance=auth_method)

    def test_provider_client_id_and_secret_are_required(self):
        for field_name in ('oidc_provider', 'oidc_client_id', 'oidc_client_secret'):
            self.assertEqual(list(self.form(**{field_name: ''}).errors), [field_name])

    def test_blank_secret_keeps_the_current_one_and_is_never_shown(self):
        auth_method = self.form().save()
        form = self.form(auth_method, oidc_client_id='client-2', oidc_client_secret='')
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        auth_method = AuthMethod.objects.get()
        self.assertEqual((auth_method.oidc_client_id, auth_method.oidc_client_secret), ('client-2', 'secret-1'))
        self.assertNotIn('secret-1', str(AuthMethodForm(instance=auth_method)))
        self.assertNotIn('secret-1', str(self.form(auth_method)))

    def test_only_https_urls_of_a_single_organization_are_accepted(self):
        for provider in (
            'http://idp.example.test', 'idp.example.test', 'https://idp..example.test', 'https://idp.example.test/?a=1',
            'https://login.microsoftonline.com/common/v2.0', 'https://login.microsoftonline.com/Organizations/v2.0',
            'https://login.microsoftonline.com/consumers/v2.0',
        ):
            self.assertEqual(list(self.form(oidc_provider=provider).errors), ['oidc_provider'], provider)

        tenant_url = 'https://login.microsoftonline.com/11111111-2222-3333-4444-555555555555/v2.0'
        for provider in (tenant_url, f'{tenant_url}/.well-known/openid-configuration'):
            form = self.form(oidc_provider=provider)
            self.assertTrue(form.is_valid(), form.errors)
            self.assertEqual(form.cleaned_data['oidc_provider'], tenant_url)
