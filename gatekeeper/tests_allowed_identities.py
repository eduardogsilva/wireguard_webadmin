from django.test import TestCase

from gatekeeper.forms import AuthMethodAllowedDomainForm, AuthMethodAllowedEmailForm
from gatekeeper.models import AuthMethod, AuthMethodAllowedDomain, AuthMethodAllowedEmail


class AllowedIdentityFormTests(TestCase):
    def setUp(self):
        self.auth_method = AuthMethod.objects.create(display_name='Company', auth_type='oidc')

    def domain_form(self, domain):
        return AuthMethodAllowedDomainForm({'auth_method': self.auth_method.pk, 'domain': domain})

    def test_domain_is_saved_without_the_wildcard_and_in_lowercase(self):
        for domain in ('*@Example.com', '@example.org', ' Example.NET '):
            form = self.domain_form(domain)
            self.assertTrue(form.is_valid(), form.errors)
            form.save()
        self.assertEqual(
            set(AuthMethodAllowedDomain.objects.values_list('domain', flat=True)),
            {'example.com', 'example.org', 'example.net'},
        )

    def test_repeated_and_invalid_domains_are_refused(self):
        self.domain_form('example.com').save()
        for domain in ('*@EXAMPLE.com', '*.example.com', 'alice@example.com', '*', 'https://example.com'):
            self.assertFalse(self.domain_form(domain).is_valid(), domain)

    def test_email_is_saved_in_lowercase(self):
        form = AuthMethodAllowedEmailForm({'auth_method': self.auth_method.pk, 'email': 'Alice@Example.com'})
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.assertEqual(AuthMethodAllowedEmail.objects.get().email, 'alice@example.com')
