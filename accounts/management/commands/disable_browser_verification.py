from django.core.management.base import BaseCommand

from accounts.challenge import DISABLED_FILE

ISSUES_URL = 'https://github.com/eduardogsilva/wireguard_webadmin/issues'

ABOUT = f"""\
You should not normally need to disable it:

How it works
  Before a password is sent, the browser solves a small calculation, usually in about a second. People barely
  notice it, but bots that try thousands of passwords have to solve a new one for every attempt.

Privacy
  Everything runs in the browser and on this server. Nothing is sent to other services, there is no tracking, and
  the person never has to identify images or type letters.

Having problems?
  Open the verification details below the button of the login page, click "Copy details" and report the problem:
  {ISSUES_URL}
"""


class Command(BaseCommand):
    help = (
        'Temporarily disable the browser verification (proof of work) of the panel, VPN Portal and VPN invite '
        'logins. It is enabled again when the container restarts.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--enable', action='store_true', help='Enable it again without restarting the container.')

    def handle(self, *args, **options):
        if options['enable']:
            DISABLED_FILE.unlink(missing_ok=True)
            self.stdout.write(self.style.SUCCESS('Browser verification is enabled.'))
            return

        DISABLED_FILE.touch()
        self.stdout.write(self.style.WARNING('Browser verification is disabled until the container restarts.'))
        self.stdout.write('Passwords are still required. Reload the login page before you sign in.\n\n')
        self.stdout.write(ABOUT)
        self.stdout.write('\nTo enable it now: python manage.py disable_browser_verification --enable')
