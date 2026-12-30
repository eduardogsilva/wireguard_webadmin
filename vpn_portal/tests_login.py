import base64
import hashlib
import json
import warnings
from datetime import timedelta
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

import pyotp
import requests
from argon2 import PasswordHasher
from django.test import RequestFactory
from django.utils import timezone
from joserfc import jwt
from joserfc.jwk import KeySet, RSAKey

from gatekeeper.models import AuthMethod, GatekeeperGroup, GatekeeperUser
from vpn_portal import limits
from vpn_portal.login import MAX_CODE_ATTEMPTS, use_email_code
from vpn_portal.models import PortalAttempt, PortalLogin
from vpn_portal.tests import PortalPageTestCase
from wireguard_tools.models import EmailSettings

PASSWORD = 'Right-password-1'
# The cost of the hash is stored with it: a cheap one keeps the tests fast
PASSWORD_HASH = PasswordHasher(time_cost=1, memory_cost=8, parallelism=1).hash(PASSWORD)
ISSUER = 'https://id.example.test'
CLIENT_ID = 'portal'


class LoginTestCase(PortalPageTestCase):
    """The steps are sent like the browser does. The page of the profile tells whether the login is valid."""

    def setUp(self):
        super().setUp()
        EmailSettings.objects.create(smtp_host='smtp.example.test', smtp_from_address='vpn@example.test')
        self.start_patch(patch('vpn_portal.views_login.challenge_is_solved', return_value=True))
        self.sent_codes = []
        self.start_patch(patch(
            'vpn_portal.login.send_in_background',
            side_effect=lambda email, profile_name, code, host: self.sent_codes.append((email, code)),
        ))

    def create_password_profile(self):
        self.user = GatekeeperUser.objects.create(username='alice', password=PASSWORD_HASH)
        self.group = GatekeeperGroup.objects.create(display_name='Staff')
        self.group.users.add(self.user)
        self.set_methods(AuthMethod.objects.create(display_name='Local', auth_type='local_password'))
        self.profile.groups.add(self.group)

    def set_methods(self, *methods):
        self.profile.methods.set(methods)

    def submit(self, step, client=None, query='', ip='203.0.113.5', headers=None, **data):
        return (client or self.client).post(
            f'{self.profile.portal_path}login/{query}', {'step': step, **data},
            headers={'X-Forwarded-For': ip, **(headers or {})},
        )

    def submit_password(self, username='alice', password=PASSWORD, **options):
        return self.submit('password', username=username, password=password, **options)

    def token(self, client=None):
        cookie = (client or self.client).cookies.get(f'vpn_portal_{self.profile.slug}')
        return cookie.value if cookie else ''

    def is_signed_in(self, client=None):
        return (client or self.client).get(self.profile.portal_path).status_code == 200

    def assert_signed_in(self, response, owner):
        self.assertRedirects(response, self.profile.portal_path)
        self.assertContains(self.client.get(self.profile.portal_path), owner)

    def assert_refused(self, response, text, status_code=200, client=None):
        self.assertContains(response, text, status_code=status_code)
        self.assertFalse(self.is_signed_in(client))


class PasswordLoginTests(LoginTestCase):
    def setUp(self):
        super().setUp()
        self.create_password_profile()

    def test_right_password_opens_the_page(self):
        response = self.submit_password(headers={'X-Forwarded-Proto': 'https'})
        cookie = response.cookies[f'vpn_portal_{self.profile.slug}']
        self.assertEqual(
            (cookie['path'], cookie['httponly'], cookie['secure'], cookie['samesite']), ('/portal/', True, True, 'Lax')
        )
        self.assertFalse(PortalLogin.objects.filter(token_hash=cookie.value).exists())
        self.assert_signed_in(response, 'alice')

    def test_wrong_credentials_have_the_same_answer(self):
        GatekeeperUser.objects.create(username='no-password').groups.add(self.group)
        for username, password in (
            ('alice', 'wrong'), ('alice', ''), ('unknown', PASSWORD), ('no-password', PASSWORD), ('no-password', ''),
        ):
            with self.subTest(username=username, password=password):
                self.assert_refused(self.submit_password(username, password), 'Incorrect username or password.')

    def test_only_available_users_of_the_groups_are_accepted(self):
        now = timezone.now()
        for name, changes in (
            ('disabled', {'enabled': False}),
            ('expired', {'valid_to': now - timedelta(hours=1)}),
            ('not started', {'valid_from': now + timedelta(hours=1)}),
        ):
            with self.subTest(name):
                user = GatekeeperUser.objects.create(
                    username=name.replace(' ', '-'), password=PASSWORD_HASH, **changes
                )
                self.group.users.add(user)
                self.assert_refused(self.submit_password(user.username), 'not allowed', 403)
        GatekeeperUser.objects.create(username='outsider', password=PASSWORD_HASH)
        self.assert_refused(self.submit_password('outsider'), 'not allowed', 403)

    def test_methods_of_other_types_are_not_offered(self):
        self.assert_refused(self.submit('email', email='alice@example.test'), 'Try again.')
        self.assertEqual(self.sent_codes, [])


class TotpLoginTests(LoginTestCase):
    def setUp(self):
        super().setUp()
        self.create_password_profile()
        self.totp_method = AuthMethod.objects.create(
            display_name='TOTP', auth_type='totp', totp_secret=pyotp.random_base32()
        )
        self.profile.methods.add(self.totp_method)

    def code(self, secret=None, steps=0):
        totp = pyotp.TOTP(secret or self.totp_method.totp_secret)
        return totp.generate_otp(totp.timecode(timezone.now()) + steps)

    def test_password_and_code_are_required(self):
        self.assert_refused(self.submit('totp', code=self.code()), 'Try again.')
        self.assertRedirects(self.submit_password(), f'{self.profile.portal_path}login/')
        self.assertFalse(self.is_signed_in())
        self.assert_signed_in(self.submit('totp', code=self.code()), 'alice')

    def test_each_step_has_another_token(self):
        self.submit_password()
        first_token = self.token()
        self.submit('totp', code=self.code())
        self.assertNotEqual(self.token(), first_token)
        self.client.cookies[f'vpn_portal_{self.profile.slug}'] = first_token
        self.assertFalse(self.is_signed_in())

    def test_wrong_and_old_codes_are_refused(self):
        self.submit_password()
        for code in ('', 'abcdef', self.code(steps=-4), self.code(steps=4)):
            with self.subTest(code=code):
                self.assert_refused(self.submit('totp', code=code), 'Incorrect code.')

    def test_code_works_only_once(self):
        code = self.code()
        self.submit_password()
        self.assert_signed_in(self.submit('totp', code=code), 'alice')
        other_browser = self.client_class()
        self.submit_password(client=other_browser)
        self.assert_refused(
            self.submit('totp', client=other_browser, code=code), 'Incorrect code.', client=other_browser
        )

    def test_secret_of_the_user_replaces_the_one_of_the_method(self):
        self.user.totp_secret = pyotp.random_base32()
        self.user.save()
        self.submit_password()
        self.assert_refused(self.submit('totp', code=self.code()), 'Incorrect code.')
        self.assert_signed_in(self.submit('totp', code=self.code(self.user.totp_secret)), 'alice')

    def test_missing_and_short_secrets_accept_no_code(self):
        self.submit_password()
        short_secret = pyotp.random_base32()[:16]
        with warnings.catch_warnings():
            # The library also warns about it
            warnings.simplefilter('ignore')
            short_secret_code = self.code(short_secret)
        for secret, code in (('', '000000'), (short_secret, short_secret_code)):
            with self.subTest(secret=secret):
                AuthMethod.objects.filter(pk=self.totp_method.pk).update(totp_secret=secret)
                self.assert_refused(self.submit('totp', code=code), 'Incorrect code.')


class EmailCodeLoginTests(LoginTestCase):
    def request_code(self, email='alice@example.test', **options):
        return self.submit('email', email=email, **options)

    def wrong_code(self):
        return f'{(int(self.sent_codes[-1][1]) + 1) % 1_000_000:06d}'

    def test_code_of_the_message_opens_the_page(self):
        self.assertRedirects(self.request_code('Alice@Example.test'), f'{self.profile.portal_path}login/')
        self.assertFalse(self.is_signed_in())
        [(email, code)] = self.sent_codes
        self.assertEqual(email, 'alice@example.test')
        self.assert_signed_in(self.submit('code', code=f'{code[:3]} {code[3:]}'), 'alice@example.test')

    def test_refused_address_is_not_told(self):
        pages = []
        for email in ('alice@example.test', 'alice@other.test'):
            browser = self.client_class()
            response = self.request_code(email, client=browser)
            page = browser.get(response.url)
            pages.append((response.status_code, response.url, page.content.decode().count(email)))
        self.assertEqual(pages[0], pages[1])
        self.assertEqual([email for email, code in self.sent_codes], ['alice@example.test'])

    def test_refused_address_does_not_enter_with_the_right_code(self):
        self.request_code('alice@other.test')
        code = PortalLogin.objects.get().email_code
        self.assert_refused(self.submit('code', code=code), 'no longer valid')

    def test_code_stops_working_after_the_wrong_attempts(self):
        self.request_code()
        for attempt in range(4):
            self.assert_refused(self.submit('code', code=self.wrong_code()), 'Incorrect code.')
        # Asking again sends the same code, without more attempts
        self.request_code()
        self.assertEqual(self.sent_codes[0], self.sent_codes[1])
        self.assert_refused(self.submit('code', code=self.wrong_code()), 'no longer valid')
        self.assert_refused(self.submit('code', code=self.sent_codes[0][1]), 'Try again.')

    def test_simultaneous_attempts_do_not_pass_the_limit(self):
        self.request_code()
        portal_login = PortalLogin.objects.get()
        # Counted by the other requests after this one read the login
        PortalLogin.objects.update(code_attempts=MAX_CODE_ATTEMPTS)
        self.assertFalse(use_email_code(portal_login, portal_login.email_code))

    def test_code_belongs_to_the_browser_and_expires(self):
        self.request_code()
        code = self.sent_codes[0][1]
        other_browser = self.client_class()
        self.assert_refused(
            self.submit('code', client=other_browser, code=code), 'Try again.', client=other_browser
        )
        PortalLogin.objects.update(expires_at=timezone.now())
        self.assert_refused(self.submit('code', code=code), 'Try again.')

    def test_messages_to_an_address_are_limited(self):
        responses = {self.request_code(client=self.client_class()).status_code for number in range(6)}
        self.assertEqual((responses, len(self.sent_codes)), ({302}, 5))
        self.request_code('bob@example.test', client=self.client_class())
        self.assertEqual(self.sent_codes[-1][0], 'bob@example.test')

    def test_nothing_is_sent_while_the_email_is_disabled(self):
        EmailSettings.objects.update(enabled=False)
        self.assert_refused(self.request_code(), 'cannot send emails', 503)
        self.assertEqual(self.sent_codes, [])


class OidcLoginTests(LoginTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.key = RSAKey.generate_key(2048, {'kid': 'current'})
        cls.other_key = RSAKey.generate_key(2048, {'kid': 'current'})

    def setUp(self):
        super().setUp()
        method = AuthMethod.objects.create(
            display_name='Provider', auth_type='oidc', oidc_provider=ISSUER, oidc_client_id=CLIENT_ID,
            oidc_client_secret='secret',
        )
        method.allowed_domains.create(domain='example.test')
        self.set_methods(method)
        self.user_info = {}
        self.token_request = {}
        self.start_patch(patch('vpn_portal.oidc.requests.get', side_effect=self.provider_get))
        self.start_patch(patch('vpn_portal.oidc.requests.post', side_effect=self.provider_post))

    def provider_get(self, url, **options):
        return Mock(json=lambda: {
            f'{ISSUER}/.well-known/openid-configuration': {
                'issuer': ISSUER, 'authorization_endpoint': f'{ISSUER}/authorize', 'token_endpoint': f'{ISSUER}/token',
                'jwks_uri': f'{ISSUER}/keys', 'userinfo_endpoint': f'{ISSUER}/userinfo',
            },
            f'{ISSUER}/keys': KeySet([self.key]).as_dict(private=False),
            f'{ISSUER}/userinfo': self.user_info,
        }[url])

    def provider_post(self, url, data, **options):
        self.token_request = data
        return Mock(json=lambda: {'access_token': 'access', 'id_token': self.id_token})

    def start(self, **options):
        """Go to the provider, and return what it receives."""
        location = urlsplit(self.submit('oidc', **options).url)
        return {name: values[0] for name, values in parse_qs(location.query).items()}

    def finish(self, request, client=None, key=None, signed=True, **claims):
        """Return from the provider with a token that has these claims. None removes a claim."""
        claims = {
            'iss': ISSUER, 'aud': CLIENT_ID, 'sub': 'alice', 'nonce': request['nonce'],
            'exp': int(timezone.now().timestamp()) + 300, 'email': 'alice@example.test', **claims,
        }
        claims = {name: value for name, value in claims.items() if value is not None}
        if signed:
            self.id_token = jwt.encode({'alg': 'RS256', 'kid': 'current'}, claims, key or self.key)
        else:
            parts = [base64.urlsafe_b64encode(json.dumps(part).encode()).decode().rstrip('=')
                     for part in ({'alg': 'none'}, claims)]
            self.id_token = '.'.join([*parts, ''])
        return self.callback(request['state'], client)

    def callback(self, state, client=None, **parameters):
        return (client or self.client).get(
            '/portal/oidc/callback/', {'state': state, **(parameters or {'code': 'provider-code'})}
        )

    def test_account_of_the_provider_opens_the_page(self):
        request = self.start()
        self.assertEqual(
            (request['redirect_uri'], request['prompt'], request['code_challenge_method']),
            ('http://testserver/portal/oidc/callback/', 'login', 'S256'),
        )
        self.assertFalse(self.is_signed_in())
        self.assert_signed_in(self.finish(request), 'alice@example.test')
        challenge = hashlib.sha256(self.token_request['code_verifier'].encode()).digest()
        self.assertEqual(base64.urlsafe_b64encode(challenge).decode().rstrip('='), request['code_challenge'])

    def test_return_needs_the_state_and_the_browser_of_the_login(self):
        request = self.start()
        other_browser = self.client_class()
        for name, response in (
            ('unknown state', self.callback('unknown')),
            ('no state', self.callback('')),
            ('another browser', self.finish(request, client=other_browser)),
        ):
            with self.subTest(name):
                self.assertEqual(response.status_code, 400)
        self.assertEqual(self.token_request, {})
        self.assertFalse(self.is_signed_in(other_browser))
        self.assert_signed_in(self.finish(request), 'alice@example.test')
        self.assertEqual(self.finish(request).status_code, 400)

    def test_return_opened_twice_at_the_same_time_works_once(self):
        request = self.start()
        second_answers = []

        def provider_post(*args, **options):
            second_answers.append(self.callback(request['state']).status_code)
            return self.provider_post(*args, **options)

        with patch('vpn_portal.oidc.requests.post', side_effect=provider_post):
            self.assert_signed_in(self.finish(request), 'alice@example.test')
        self.assertEqual(second_answers, [400])

    def test_tokens_of_another_login_client_or_provider_are_refused(self):
        for name, options in (
            ('nonce', {'nonce': 'another'}),
            ('no nonce', {'nonce': None}),
            ('client', {'aud': 'another'}),
            ('authorized party', {'azp': 'another'}),
            ('provider', {'iss': 'https://other.example.test'}),
            ('expired', {'exp': int(timezone.now().timestamp()) - 300}),
            ('signature', {'key': self.other_key}),
            ('no signature', {'signed': False}),
        ):
            with self.subTest(name), self.assertLogs('vpn_portal.oidc', 'WARNING'):
                self.assert_refused(self.finish(self.start(), **options), 'could not be completed', 502)

    def test_only_verified_and_allowed_emails_are_accepted(self):
        self.user_info = {'sub': 'alice'}
        for claims in (
            {'email_verified': False}, {'email_verified': 'false'}, {'email': None}, {'email': 'alice@other.test'},
        ):
            with self.subTest(claims=claims):
                self.assert_refused(self.finish(self.start(), **claims), 'not allowed', 403)

    def test_email_can_come_from_the_user_information(self):
        self.user_info = {'sub': 'mallory', 'email': 'alice@example.test'}
        with self.assertLogs('vpn_portal.oidc', 'WARNING'):
            self.assert_refused(self.finish(self.start(), email=None), 'could not be completed', 502)
        self.user_info = {'sub': 'alice', 'email': 'alice@example.test'}
        self.assert_signed_in(self.finish(self.start(), email=None), 'alice@example.test')

    def test_canceled_login_and_unavailable_provider(self):
        response = self.callback(self.start()['state'], error='access_denied')
        self.assert_refused(response, 'Sign-in was canceled.', 400)
        with patch('vpn_portal.oidc.requests.get', side_effect=requests.ConnectionError), \
                self.assertLogs('vpn_portal.oidc', 'WARNING'):
            self.assert_refused(self.submit('oidc'), 'unavailable', 502)


class LoginLimitTests(LoginTestCase):
    def setUp(self):
        super().setUp()
        self.create_password_profile()

    def set_limits(self, **values):
        for name in ('ATTEMPTS_PER_MINUTE', 'FAILURES_PER_HOUR', 'ACCOUNT_FAILURES_PER_HOUR'):
            self.start_patch(patch.object(limits, name, values.get(name, 100)))

    def go_back(self, **period):
        PortalAttempt.objects.update(created=timezone.now() - timedelta(**period))

    def test_attempts_of_an_address_in_a_minute(self):
        self.set_limits(ATTEMPTS_PER_MINUTE=3)
        for number in range(3):
            self.assertEqual(self.submit_password(password='wrong').status_code, 200)
        self.assert_refused(self.submit_password(), 'Too many attempts.', 429)
        self.assertEqual(self.submit_password(password='wrong', ip='203.0.113.6').status_code, 200)
        self.go_back(minutes=2)
        self.assert_signed_in(self.submit_password(), 'alice')

    def test_failures_of_an_address_in_an_hour(self):
        self.set_limits(FAILURES_PER_HOUR=3)
        for number in range(3):
            self.submit_password(f'user-{number}', 'wrong')
        self.go_back(minutes=2)
        self.assert_refused(self.submit_password(), 'Too many attempts.', 429)
        self.go_back(hours=2)
        self.assert_signed_in(self.submit_password(), 'alice')

    def test_failures_of_an_account_from_many_addresses(self):
        self.set_limits(ACCOUNT_FAILURES_PER_HOUR=3)
        for number in range(3):
            self.submit_password(password='wrong', ip=f'203.0.113.{number}')
        self.assert_refused(self.submit_password(ip='203.0.113.50'), 'Too many attempts.', 429)
        self.assertContains(self.submit_password('bob', 'wrong', ip='203.0.113.50'), 'Incorrect username')

    def test_right_passwords_are_not_failures(self):
        self.set_limits(FAILURES_PER_HOUR=1, ACCOUNT_FAILURES_PER_HOUR=1)
        for number in range(3):
            self.assert_signed_in(self.submit_password(), 'alice')

    def test_address_comes_only_from_the_proxy(self):
        for peer, forwarded, expected in (
            ('172.18.0.2', '203.0.113.5', '203.0.113.5'),
            ('172.18.0.2', '198.51.100.1, 203.0.113.5', '203.0.113.5'),
            ('172.18.0.2', 'invalid', '172.18.0.2'),
            ('8.8.8.8', '203.0.113.5', '8.8.8.8'),
        ):
            with self.subTest(peer=peer, forwarded=forwarded):
                request = RequestFactory().get('/', REMOTE_ADDR=peer, headers={'X-Forwarded-For': forwarded})
                self.assertEqual(limits.get_client_ip(request), expected)

    def test_ipv6_network_counts_as_one_address(self):
        self.set_limits(ATTEMPTS_PER_MINUTE=1)
        self.submit_password(password='wrong', ip='2001:db8::1')
        self.assertEqual(self.submit_password(password='wrong', ip='2001:db8::2').status_code, 429)
        self.assertEqual(self.submit_password(password='wrong', ip='2001:db8:0:1::1').status_code, 200)


class RenewAndSignOutTests(LoginTestCase):
    def setUp(self):
        super().setUp()
        self.create_password_profile()
        self.submit_password()

    def test_renewing_asks_for_the_login_again(self):
        login_path = f'{self.profile.portal_path}login/'
        self.assertRedirects(self.client.get(login_path), self.profile.portal_path)
        self.assertContains(self.client.get(f'{login_path}?renew=1'), 'name="password"')
        first_token = self.token()
        response = self.submit_password(query='?renew=1')
        self.assertRedirects(response, f'{self.profile.portal_path}?renew=1')
        self.assertNotEqual(self.token(), first_token)
        self.assertEqual(PortalLogin.objects.count(), 1)

    def test_sign_out_ends_the_login_on_the_server(self):
        token = self.token()
        self.client.get(f'{self.profile.portal_path}logout/')
        self.assertTrue(self.is_signed_in())
        self.client.post(f'{self.profile.portal_path}logout/')
        self.client.cookies[f'vpn_portal_{self.profile.slug}'] = token
        self.assertFalse(self.is_signed_in())
