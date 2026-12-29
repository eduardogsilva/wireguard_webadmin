from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings

from app_gateway.caddy_config_export import build_routes_data
from app_gateway.forms import SecurityPolicyForm
from app_gateway.models import Application, SecurityPolicy, get_security_policy
from app_gateway.tests import caddy_app, process_config
from cluster.models import ClusterSettings, Worker
from user_manager.models import UserAcl

GLOBAL_URL = '/app_gateway/security_policy/manage/'

FORM_DATA = {
    'session_duration_value': 12, 'session_duration_unit': 'hours',
    'idle_timeout_value': 0, 'idle_timeout_unit': 'minutes',
    'attempts_per_minute': 5, 'failures_per_hour': 20,
    'challenge_difficulty': 'normal', 'challenge_progressive': 'on',
    'scanner_block_value': 1, 'scanner_block_unit': 'hours', 'bait_paths': '/.env', 'exempt_networks': '10.0.0.0/8',
}


class SecurityPolicyModelTests(TestCase):
    def setUp(self):
        self.application = Application.objects.create(display_name='Wiki', upstream='http://10.0.0.30:8080')

    def test_only_one_global_policy_and_one_per_application(self):
        get_security_policy()
        SecurityPolicy.objects.create(application=self.application)
        for application in (None, self.application):
            with self.subTest(application=application), self.assertRaises(IntegrityError), transaction.atomic():
                SecurityPolicy.objects.create(application=application)

    def test_application_without_its_own_policy_uses_the_global_one(self):
        SecurityPolicy.objects.all().delete()
        global_policy = get_security_policy(self.application)
        self.assertIsNone(global_policy.application)
        self.assertEqual(get_security_policy(), global_policy)

        application_policy = SecurityPolicy.objects.create(application=self.application)
        self.assertEqual(get_security_policy(self.application), application_policy)
        self.assertEqual(get_security_policy(), global_policy)


class SecurityPolicyExportTests(TestCase):
    def setUp(self):
        ClusterSettings.objects.update_or_create(name='cluster_settings', defaults={'enabled': True})
        self.worker = Worker.objects.create(name='node-a')
        self.wiki = Application.objects.create(display_name='Wiki', upstream='http://10.0.0.30:8080', all_workers=True)
        self.files = Application.objects.create(display_name='Files', upstream='http://10.0.0.31:8080', all_workers=True)
        global_policy = get_security_policy()
        global_policy.failures_per_hour = 7
        global_policy.exempt_networks = '10.0.0.0/8\n192.168.0.0/16'
        global_policy.save()
        self.wiki_policy = SecurityPolicy.objects.create(
            application=self.wiki, session_duration_minutes=10080, challenge_difficulty='disabled',
            bait_paths='/.env\n/info.php', exempt_networks='172.16.0.0/12',
        )

    def security(self, application, worker=None):
        return build_routes_data(worker)['entries'][application.name]['security']

    def test_each_server_receives_the_policy_in_effect(self):
        for worker in (None, self.worker):
            with self.subTest(worker=worker):
                wiki = self.security(self.wiki, worker)
                self.assertEqual(wiki['session_duration_minutes'], 10080)
                self.assertEqual(wiki['challenge_max_number'], 0)
                self.assertEqual(wiki['bait_paths'], ['/.env', '/info.php'])
                files = self.security(self.files, worker)
                self.assertEqual((files['session_duration_minutes'], files['failures_per_hour']), (720, 7))
                self.assertEqual(files['challenge_max_number'], 1_000_000)
                # The exempt networks always come from the global policy
                self.assertEqual(wiki['exempt_networks'], ['10.0.0.0/8', '192.168.0.0/16'])

    def test_deleting_the_policy_of_an_application_returns_it_to_the_global_one(self):
        self.wiki_policy.delete()
        self.assertEqual(self.security(self.wiki, self.worker), self.security(self.files, self.worker))


class HoneypotPathFormTests(TestCase):
    def submit(self, bait_paths):
        form_data = {**FORM_DATA, 'scanner_block_enabled': 'on', 'bait_paths': bait_paths}
        return SecurityPolicyForm(form_data, instance=get_security_policy())

    def test_paths_accept_a_wildcard_only_at_the_end(self):
        form = self.submit('/.env*\n/wp-admin/*\n/.*\n/*\n/wp-admin/*')
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['bait_paths'], '/.env*\n/wp-admin/*\n/.*\n/*')

        for bait_path in ('*', '.env', 'wp-admin/*', '/*/login', '/*.php', '/wp-admin/**', '/a b', '/a?b=1'):
            with self.subTest(bait_path=bait_path):
                self.assertIn('bait_paths', self.submit(bait_path).errors)


class BlockDurationFormTests(TestCase):
    def submit(self, value, unit, enabled=True):
        form_data = {**FORM_DATA, 'scanner_block_value': value, 'scanner_block_unit': unit}
        if enabled:
            form_data['scanner_block_enabled'] = 'on'
        return SecurityPolicyForm(form_data, instance=get_security_policy())

    def test_saved_minutes_are_shown_in_the_largest_exact_unit(self):
        for minutes, value, unit in (
            (1, 1, 'minutes'), (90, 90, 'minutes'), (60, 1, 'hours'), (1500, 25, 'hours'), (1440, 1, 'days'),
            (10080, 7, 'days'),
        ):
            with self.subTest(minutes=minutes):
                initial = SecurityPolicyForm(instance=SecurityPolicy(scanner_block_minutes=minutes)).initial
                self.assertEqual((initial['scanner_block_value'], initial['scanner_block_unit']), (value, unit))

    def test_duration_is_saved_in_minutes(self):
        for value, unit, minutes in ((45, 'minutes', 45), (2, 'hours', 120), (3, 'days', 4320)):
            with self.subTest(unit=unit):
                form = self.submit(value, unit)
                self.assertTrue(form.is_valid(), form.errors)
                form.save()
                self.assertEqual(get_security_policy().scanner_block_minutes, minutes)
        self.assertIn('scanner_block_value', self.submit(0, 'days').errors)

    def test_disabled_blocking_keeps_the_saved_duration(self):
        for value, unit in (('', ''), (5, 'days')):
            with self.subTest(value=value):
                form = self.submit(value, unit, enabled=False)
                self.assertTrue(form.is_valid(), form.errors)
                form.save()
                self.assertEqual(get_security_policy().scanner_block_minutes, 60)


class ScannerBlockCaddyfileTests(TestCase):
    def build(self, default_policy, security):
        routes = [{'path_prefix': '/public', 'policy': 'public'}, {'path_prefix': '/closed', 'policy': 'closed'}]
        entry = {'routes': routes, 'default_policy': default_policy}
        if security is not None:
            entry['security'] = security
        policies = {'public': {'policy_type': 'bypass'}, 'closed': {'policy_type': 'deny'}}
        return process_config.build_caddyfile(
            [caddy_app('wiki', ['wiki.example.test'])], {'policies': policies}, {'entries': {'wiki': entry}}, None
        )

    def test_gateway_is_only_consulted_with_the_blocking_enabled(self):
        for default_policy in ('public', 'closed'):
            with self.subTest(default_policy=default_policy):
                disabled = self.build(default_policy, {'scanner_block_enabled': False})
                self.assertEqual(disabled, self.build(default_policy, None))
                self.assertNotIn('forward_auth', disabled)

                enabled = self.build(default_policy, {'scanner_block_enabled': True})
                self.assertEqual(enabled.count('forward_auth'), 3)
                # Denied routes stay denied and never reach the application
                self.assertEqual(enabled.count('respond 403'), disabled.count('respond 403'))
                self.assertEqual(enabled.count('reverse_proxy http://10.0.0.10'), disabled.count('reverse_proxy http://10.0.0.10'))


@override_settings(CADDY_ENABLED=False)
class SecurityPolicyViewTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='gateway-admin')
        self.user_acl = UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        self.application = Application.objects.create(display_name='Wiki', upstream='http://10.0.0.30:8080')
        self.global_policy = get_security_policy()
        self.application_url = f'{GLOBAL_URL}?application_uuid={self.application.uuid}'
        self.delete_url = f'/app_gateway/security_policy/delete/?application_uuid={self.application.uuid}'

    def test_opening_the_application_form_does_not_create_a_policy(self):
        self.assertEqual(self.client.get(self.application_url).status_code, 200)
        self.assertEqual(SecurityPolicy.objects.count(), 1)

    def test_saving_creates_the_application_policy_once_and_keeps_the_global_one(self):
        for hours in (2, 3):
            response = self.client.post(self.application_url, {**FORM_DATA, 'session_duration_value': hours})
            self.assertEqual(response.status_code, 302)
        self.assertEqual(SecurityPolicy.objects.count(), 2)
        self.assertEqual(get_security_policy(self.application).session_duration_minutes, 180)
        self.global_policy.refresh_from_db()
        self.assertEqual(self.global_policy.session_duration_minutes, 720)

    def test_only_the_policy_of_an_application_can_be_deleted(self):
        self.assertEqual(self.client.post('/app_gateway/security_policy/delete/').status_code, 404)
        SecurityPolicy.objects.create(application=self.application)
        self.assertEqual(self.client.post(self.delete_url).status_code, 302)
        self.assertEqual(SecurityPolicy.objects.get(), self.global_policy)

    def test_lower_user_level_cannot_edit_or_delete(self):
        SecurityPolicy.objects.create(application=self.application)
        self.user_acl.user_level = 20
        self.user_acl.save()
        self.assertContains(self.client.post(GLOBAL_URL, {**FORM_DATA, 'attempts_per_minute': 50}), 'Access Denied')
        self.assertContains(self.client.post(self.delete_url), 'Access Denied')
        self.global_policy.refresh_from_db()
        self.assertEqual(self.global_policy.attempts_per_minute, 5)
        self.assertEqual(SecurityPolicy.objects.count(), 2)
