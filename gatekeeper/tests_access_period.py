from datetime import datetime

from django.test import TestCase
from django.utils import timezone

from gatekeeper.forms import AuthMethodAllowedEmailForm, GatekeeperUserForm
from gatekeeper.models import AuthMethod, GatekeeperUser

TOTP_SECRET = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'


class AccessPeriodFormTests(TestCase):
    def test_end_date_must_be_after_the_start_date(self):
        auth_method = AuthMethod.objects.create(display_name='Email Code', auth_type='email_code')
        for valid_from, valid_to, is_valid in (
            ('', '', True),
            ('2027-01-01T10:00', '', True),
            ('', '2027-01-01T10:00', True),
            ('2027-01-01T10:00', '2027-01-01T10:01', True),
            ('2027-01-01T10:00', '2027-01-01T10:00', False),
            ('2027-01-02T10:00', '2027-01-01T10:00', False),
        ):
            with self.subTest(valid_from=valid_from, valid_to=valid_to):
                form = AuthMethodAllowedEmailForm({
                    'auth_method': auth_method.pk, 'email': 'alice@example.test', 'enabled': 'on',
                    'valid_from': valid_from, 'valid_to': valid_to,
                })
                self.assertEqual(form.is_valid(), is_valid)
                self.assertEqual('valid_to' in form.errors, not is_valid)

    def test_user_with_totp_is_disabled_without_the_pin(self):
        user = GatekeeperUser.objects.create(username='alice', password='fixture-hash', totp_secret=TOTP_SECRET)
        data = {'username': 'alice', 'totp_secret': TOTP_SECRET, 'valid_to': '2027-01-01T10:00'}
        form = GatekeeperUserForm(data, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        user.refresh_from_db()
        self.assertFalse(user.enabled)
        self.assertEqual(user.valid_to, timezone.make_aware(datetime(2027, 1, 1, 10)))
        self.assertEqual((user.password, user.totp_secret), ('fixture-hash', TOTP_SECRET))

        form = GatekeeperUserForm({**data, 'totp_secret': TOTP_SECRET[::-1]}, instance=user)
        self.assertIn('totp_pin', form.errors)
