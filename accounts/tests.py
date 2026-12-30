import base64
import hashlib
import json
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from accounts.models import UsedLoginChallenge
from gatekeeper.models import AuthMethod, GatekeeperGroup, GatekeeperUser
from user_manager.models import UserAcl
from vpn_invite.models import InviteSettings, PeerInvite
from vpn_portal.models import PortalAttempt, PortalLogin
from vpn_portal.tests import PortalPageTestCase
from wireguard_peer.tests import create_instance, create_peer
from wireguard_tools.functions import sign_invite_access

PANEL_CHALLENGE = '/accounts/challenge/'
PORTAL_CHALLENGE = '/portal/login/challenge/'
INVITE_CHALLENGE = '/invite/challenge/'


def encode(solution):
    return base64.b64encode(json.dumps(solution).encode()).decode()


class ChallengeMixin:
    """Solves the challenges like the browser does, with a low difficulty."""

    def setUp(self):
        super().setUp()
        difficulty = patch('accounts.challenge.MAX_NUMBER', 100)
        difficulty.start()
        self.addCleanup(difficulty.stop)

    def solve(self, url):
        challenge = self.client.get(url).json()
        number = next(
            number for number in range(challenge['maxnumber'])
            if hashlib.sha256(f"{challenge['salt']}{number}".encode()).hexdigest() == challenge['challenge']
        )
        return {**challenge, 'number': number}


class PanelLoginChallengeTests(ChallengeMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_superuser('admin', password='right-password')
        UserAcl.objects.create(user=self.user, user_level=50)

    def assert_login(self, altcha, accepted):
        """The password is always right: only the challenge decides."""
        self.client.logout()
        response = self.client.post(
            '/accounts/login/', {'username': 'admin', 'password': 'right-password', 'altcha': altcha}
        )
        self.assertEqual(response.status_code, 302 if accepted else 400)
        self.assertEqual('_auth_user_id' in self.client.session, accepted)

    def test_solution_works_only_once(self):
        altcha = encode(self.solve(PANEL_CHALLENGE))
        self.assert_login(altcha, accepted=True)
        self.assert_login(altcha, accepted=False)

    def test_wrong_password_also_uses_the_solution(self):
        altcha = encode(self.solve(PANEL_CHALLENGE))
        response = self.client.post('/accounts/login/', {'username': 'admin', 'password': 'wrong', 'altcha': altcha})
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertEqual(response.status_code, 200)
        self.assert_login(altcha, accepted=False)

    def test_password_is_not_checked_without_a_solution(self):
        with patch('accounts.forms.authenticate') as authenticate:
            self.assert_login('', accepted=False)
        authenticate.assert_not_called()

    def test_solution_expires(self):
        altcha = encode(self.solve(PANEL_CHALLENGE))
        now = timezone.now()
        with patch('accounts.challenge.timezone.now', return_value=now + timedelta(minutes=11)):
            self.assert_login(altcha, accepted=False)
        with patch('accounts.challenge.timezone.now', return_value=now + timedelta(minutes=9)):
            self.assert_login(altcha, accepted=True)

    def test_solution_only_works_in_its_page(self):
        for url in (PORTAL_CHALLENGE, INVITE_CHALLENGE):
            with self.subTest(url=url):
                self.assert_login(encode(self.solve(url)), accepted=False)

    def test_forged_solutions_are_refused(self):
        solution = self.solve(PANEL_CHALLENGE)
        # Challenge made by the client, with a number that it already knows
        salt = 'nonce.99999999999.panel.'
        own_hash = hashlib.sha256(f'{salt}1'.encode()).hexdigest()
        own_challenge = {**solution, 'salt': salt, 'number': 1, 'challenge': own_hash}
        # The first digit of the number becomes part of the salt
        digits = str(solution['number'])
        moved_digit = {**solution, 'salt': solution['salt'] + digits[0], 'number': digits[1:]}
        for name, forged in (
            ('wrong number', {**solution, 'number': solution['number'] + 1}),
            ('wrong signature', {**solution, 'signature': 'a' * 64}),
            ('own challenge', own_challenge),
            ('moved digit', moved_digit),
        ):
            with self.subTest(name):
                self.assert_login(encode(forged), accepted=False)
        self.assert_login(encode(solution), accepted=True)

    def test_malformed_solutions_are_refused(self):
        solution = self.solve(PANEL_CHALLENGE)
        for altcha in (
            '%%%', 'A', '\u00e9', encode([]), encode(None), encode({}), encode({**solution, 'number': None}),
            encode({**solution, 'number': float('inf')}), encode({**solution, 'signature': '\u00e9'}),
            base64.b64encode(b'\xff').decode(), base64.b64encode(b'[' * 200000).decode(),
        ):
            with self.subTest(altcha=altcha[:40]):
                self.assert_login(altcha, accepted=False)

    def test_diagnostics_show_why_the_solution_was_refused(self):
        used = encode(self.solve(PANEL_CHALLENGE))
        self.assert_login(used, accepted=True)
        self.client.logout()
        solution = self.solve(PANEL_CHALLENGE)
        forged = encode({**solution, 'signature': 'a' * 64})
        later = timezone.now() + timedelta(minutes=11)
        for reason, altcha, now, text in (
            ('missing', '', None, 'The form was sent without the verification.'),
            ('invalid', forged, None, 'The server did not accept the verification.'),
            ('expired', encode(solution), later, 'The verification had expired.'),
            ('used', used, None, 'The verification had already been used.'),
        ):
            with (
                self.subTest(reason),
                patch('accounts.challenge.timezone.now', return_value=now or timezone.now()),
                self.assertLogs('accounts.challenge', 'WARNING') as logs,
            ):
                response = self.client.post('/accounts/login/', {'username': 'admin', 'altcha': altcha})
                self.assertContains(response, 'Last attempt', status_code=400)
                self.assertContains(response, text, status_code=400)
                self.assertIn(f'/accounts/login/: {reason}', logs.output[0])

    def test_diagnostics_have_no_last_attempt_without_a_refusal(self):
        self.assertNotContains(self.client.get('/accounts/login/'), 'Last attempt')
        altcha = encode(self.solve(PANEL_CHALLENGE))
        response = self.client.post('/accounts/login/', {'username': 'admin', 'password': 'wrong', 'altcha': altcha})
        self.assertContains(response, 'id="login-challenge"')
        self.assertNotContains(response, 'Last attempt')

    def test_used_challenges_are_deleted_after_they_expire(self):
        self.assert_login(encode(self.solve(PANEL_CHALLENGE)), accepted=True)
        UsedLoginChallenge.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assert_login(encode(self.solve(PANEL_CHALLENGE)), accepted=True)
        self.assertEqual(UsedLoginChallenge.objects.count(), 1)

    def test_challenge_is_never_cached(self):
        for url in (PANEL_CHALLENGE, PORTAL_CHALLENGE, INVITE_CHALLENGE):
            self.assertIn('no-store', self.client.get(url)['Cache-Control'])

    def test_django_admin_login_is_not_a_way_around(self):
        response = self.client.post('/admin/login/', {'username': 'admin', 'password': 'right-password'})
        self.assertRedirects(response, '/accounts/login/')
        self.assertNotIn('_auth_user_id', self.client.session)


class PortalLoginChallengeTests(ChallengeMixin, PortalPageTestCase):
    def setUp(self):
        super().setUp()
        self.url = f'{self.profile.portal_path}login/'

    def set_method(self, auth_type):
        self.profile.methods.set([AuthMethod.objects.create(display_name=auth_type, auth_type=auth_type)])

    def test_password_needs_a_solution(self):
        group = GatekeeperGroup.objects.create(display_name='Staff')
        group.users.add(GatekeeperUser.objects.create(username='alice', password='hash'))
        self.set_method('local_password')
        self.profile.groups.add(group)
        data = {'step': 'password', 'username': 'alice', 'password': 'right-password'}

        with patch('vpn_portal.views_login.verify_password', return_value=True) as verify_password:
            response = self.client.post(self.url, data)
            self.assertContains(response, 'The form was sent without the verification.', status_code=400)
            wrong_page = encode(self.solve(PANEL_CHALLENGE))
            self.assertEqual(self.client.post(self.url, {**data, 'altcha': wrong_page}).status_code, 400)
            verify_password.assert_not_called()
            # A browser that could not be verified does not use the attempts of the address
            self.assertFalse(PortalAttempt.objects.exists())

            altcha = encode(self.solve(PORTAL_CHALLENGE))
            response = self.client.post(self.url, {**data, 'altcha': altcha})
        self.assertRedirects(response, self.profile.portal_path, fetch_redirect_response=False)

    def test_sending_and_resending_the_email_code_need_a_solution(self):
        self.set_method('email_code')
        data = {'step': 'email', 'email': 'alice@example.test'}

        def request_code(request, profile, method, email):
            return PortalLogin.objects.create(
                profile=profile, token_hash='a' * 64, expires_at=timezone.now() + timedelta(minutes=5)
            )

        with (
            patch('vpn_portal.views_login.EmailSettings.objects.filter'),
            patch('vpn_portal.views_login.request_email_code', side_effect=request_code) as request_email_code,
        ):
            self.assertEqual(self.client.post(self.url, data).status_code, 400)
            with patch('vpn_portal.views_login._current_step', return_value='code'):
                self.assertEqual(self.client.post(self.url, data).status_code, 400)
            request_email_code.assert_not_called()

            altcha = encode(self.solve(PORTAL_CHALLENGE))
            self.assertEqual(self.client.post(self.url, {**data, 'altcha': altcha}).status_code, 302)
            request_email_code.assert_called_once()


class InviteChallengeTests(ChallengeMixin, TestCase):
    def setUp(self):
        super().setUp()
        InviteSettings.objects.create(invite_url='https://vpn.example.test/invite/')
        peer = create_peer(create_instance(0), 'mobile', '10.188.0.2')
        self.invite = PeerInvite.objects.create(
            peer=peer, invite_password='right-password', invite_expiration=timezone.now() + timedelta(minutes=30),
        )
        self.url = f'/invite/?token={self.invite.uuid}'

    def test_password_needs_a_solution(self):
        for altcha in ('', encode(self.solve(PANEL_CHALLENGE))):
            response = self.client.post(self.url, {'password': 'right-password', 'altcha': altcha})
            self.assertNotContains(response, 'id="configForm"')
            self.assertContains(response, 'Last attempt')
        altcha = encode(self.solve(INVITE_CHALLENGE))
        response = self.client.post(self.url, {'password': 'right-password', 'altcha': altcha})
        self.assertContains(response, 'id="configForm"')
        self.assertContains(response, sign_invite_access(self.invite))

    def test_download_does_not_accept_passwords_without_the_page(self):
        other_invite = PeerInvite(peer=self.invite.peer)
        data = {'token': str(self.invite.uuid), 'password': 'right-password'}
        for access in (None, '', 'a' * 64, sign_invite_access(other_invite)):
            with self.subTest(access=access):
                request = data if access is None else {**data, 'access': access}
                self.assertEqual(self.client.post('/invite/download_config/', request).status_code, 404)
                self.assertEqual(self.client.get('/invite/download_config/', request).status_code, 404)
        data['access'] = sign_invite_access(self.invite)
        self.assertEqual(self.client.post('/invite/download_config/', data).status_code, 200)
