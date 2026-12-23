from io import StringIO
from unittest.mock import patch

from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings

from app_gateway.models import Application, DEFAULT_BAIT_PATHS, RESERVED_APP_NAME, SecurityPolicy, get_security_policy
from app_gateway.setup_defaults import create_default_entries

COMMAND_MODULE = 'app_gateway.management.commands.reset_webadmin_security_policy'
CUSTOM_VALUES = {'scanner_block_enabled': True, 'bait_paths': '/*\n/custom', 'exempt_networks': '10.9.0.0/16'}


@override_settings(CADDY_ENABLED=True)
class ResetWebadminSecurityPolicyTests(TestCase):
    def setUp(self):
        create_default_entries()
        self.webadmin = Application.objects.get(name=RESERVED_APP_NAME)
        self.wiki = Application.objects.create(display_name='Wiki', upstream='http://10.0.0.30:8080')
        SecurityPolicy.objects.filter(application=None).update(**CUSTOM_VALUES)

    def run_command(self, answer, interactive=True):
        output = StringIO()
        with (
            patch(f'{COMMAND_MODULE}.sys.stdin') as stdin,
            patch(f'{COMMAND_MODULE}.apply_caddy_config') as self.export,
            patch('builtins.input', side_effect=[answer]),
        ):
            stdin.isatty.return_value = interactive
            call_command('reset_webadmin_security_policy', stdout=output)
        return output.getvalue()

    def test_own_policy_is_reset_without_changing_the_global_one(self):
        own_policy = SecurityPolicy.objects.create(application=self.webadmin, failures_per_hour=1, **CUSTOM_VALUES)
        output = self.run_command('yes')

        own_policy.refresh_from_db()
        self.assertFalse(own_policy.scanner_block_enabled)
        self.assertEqual((own_policy.failures_per_hour, own_policy.bait_paths), (20, DEFAULT_BAIT_PATHS))
        self.assertEqual(own_policy.application, self.webadmin)
        self.assertTrue(get_security_policy().scanner_block_enabled)
        self.assertNotIn('uses the global security policy', output)
        # The current list is shown before it is replaced
        self.assertIn('/custom', output)
        self.assertIn('docker restart wireguard-webadmin-auth-gateway', output)
        self.export.assert_called_once_with()

    def test_global_policy_is_reset_after_a_warning_with_the_affected_applications(self):
        files = Application.objects.create(display_name='Files', upstream='http://10.0.0.31:8080')
        files_policy = SecurityPolicy.objects.create(application=files, **CUSTOM_VALUES)
        output = self.run_command('yes')

        global_policy = get_security_policy()
        self.assertFalse(global_policy.scanner_block_enabled)
        self.assertEqual(global_policy.bait_paths, DEFAULT_BAIT_PATHS)
        self.assertNotEqual(global_policy.exempt_networks, CUSTOM_VALUES['exempt_networks'])
        files_policy.refresh_from_db()
        self.assertTrue(files_policy.scanner_block_enabled)
        self.assertIn('uses the global security policy', output)
        self.assertIn(f'  {self.wiki}\n', output)
        self.assertNotIn(f'  {files}\n', output)
        self.export.assert_called_once_with()

    def test_nothing_changes_without_the_confirmation(self):
        for answer in ('', 'y', 'no', EOFError):
            with self.subTest(answer=answer):
                if answer is EOFError:
                    with self.assertRaises(CommandError):
                        self.run_command(answer)
                else:
                    self.assertIn('Operation cancelled', self.run_command(answer))
                self.assertEqual(get_security_policy().bait_paths, CUSTOM_VALUES['bait_paths'])
                self.export.assert_not_called()

    def test_command_requires_a_terminal(self):
        with self.assertRaises(CommandError):
            self.run_command('yes', interactive=False)
        self.assertTrue(get_security_policy().scanner_block_enabled)
