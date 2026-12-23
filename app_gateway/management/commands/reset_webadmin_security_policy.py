import sys

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.forms.models import model_to_dict

from app_gateway.caddy_config_export import apply_caddy_config
from app_gateway.models import Application, RESERVED_APP_NAME, SecurityPolicy, get_security_policy
from app_gateway.setup_defaults import create_default_entries


class Command(BaseCommand):
    help = 'Interactively reset the security policy used by the WireGuard WebAdmin application to the default values'

    def handle(self, *args, **options):
        if not sys.stdin.isatty():
            raise CommandError(
                'This command must be run interactively. '
                'Use: docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy'
            )

        create_default_entries()

        application = Application.objects.filter(name=RESERVED_APP_NAME).first()
        if not application:
            raise CommandError(f'Application "{RESERVED_APP_NAME}" not found.')

        security_policy = get_security_policy(application)
        changes = self.get_changes(security_policy)
        if not changes:
            self.stdout.write('The security policy of WireGuard WebAdmin already has the default values.')
            self.suggest_restart()
            return

        if security_policy.application:
            self.stdout.write('\nWireGuard WebAdmin has its own security policy. Other applications are not affected.')
        else:
            self.warn_global_policy(application)

        self.stdout.write('\nThe following changes will be applied:')
        for field_name, (current_value, default_value) in changes.items():
            self.write_change(field_name, current_value, default_value)

        if self.ask('\nType "yes" to continue, or anything else to cancel: ').lower() != 'yes':
            self.stdout.write('Operation cancelled. No changes were made.')
            return

        for field_name, (current_value, default_value) in changes.items():
            setattr(security_policy, field_name, default_value)
        security_policy.save()
        self.stdout.write(self.style.SUCCESS('Changes applied.'))

        if settings.CADDY_ENABLED:
            self.stdout.write('Exporting Caddy configuration...')
            apply_caddy_config()
            self.stdout.write(self.style.SUCCESS('Caddy configuration exported.'))
        else:
            self.stdout.write('Skipping Caddy configuration export (CADDY_ENABLED is not set).')

        self.suggest_restart()

    def get_changes(self, security_policy):
        """Current and default values of the settings that are not at the default."""
        excluded_fields = ['id', 'application']
        if security_policy.application:
            # Only used from the global policy
            excluded_fields.append('exempt_networks')
        current_values = model_to_dict(security_policy, exclude=excluded_fields)
        default_values = model_to_dict(SecurityPolicy(), exclude=excluded_fields)
        return {
            field_name: (current_values[field_name], default_value)
            for field_name, default_value in default_values.items()
            if current_values[field_name] != default_value
        }

    def warn_global_policy(self, application):
        self.stdout.write(self.style.WARNING(
            '\nWARNING: WireGuard WebAdmin uses the global security policy. '
            'Resetting it also affects every application without its own policy.'
        ))
        affected_applications = Application.objects.filter(security_policy__isnull=True).exclude(pk=application.pk)
        if affected_applications:
            self.stdout.write('Other affected applications:')
            for affected_application in affected_applications.order_by('name'):
                self.stdout.write(f'  {affected_application}')
        else:
            self.stdout.write('No other application uses it at the moment.')

    def write_change(self, field_name, current_value, default_value):
        if '\n' not in f'{current_value}{default_value}':
            self.stdout.write(f'  {field_name}: {current_value} -> {default_value}')
            return
        self.stdout.write(f'  {field_name}: replaced by the default list. Copy the current one if you need it later:')
        for line in current_value.splitlines():
            self.stdout.write(f'    {line}')

    def suggest_restart(self):
        self.stdout.write(self.style.WARNING(
            '\nTo also clear the blocked IPs and the failed login attempts, restart the auth-gateway on the host:\n'
            '  docker restart wireguard-webadmin-auth-gateway\n'
            'Each cluster node keeps its own list. Restart the auth-gateway of the node if you access through it.'
        ))

    def ask(self, prompt):
        try:
            return input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            raise CommandError('\nOperation cancelled. No changes were made.')
