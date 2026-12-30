import base64
import hashlib
import json
import logging
import secrets
from datetime import datetime, timedelta
from pathlib import Path

from django.http import JsonResponse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from accounts.models import UsedLoginChallenge

logger = logging.getLogger(__name__)

# Same as the normal difficulty of the App Gateway
MAX_NUMBER = 1_000_000
CHALLENGE_LIFETIME = timedelta(minutes=10)
# Created by the command disable_browser_verification. Docker empties this folder every time the container starts, so
# the verification always comes back after a restart.
DISABLED_FILE = Path('/dev/shm/wgwadm_browser_verification_disabled')


def _sign(challenge):
    return salted_hmac('accounts.challenge', challenge, algorithm='sha256').hexdigest()


def create_challenge(scope):
    """Proof of work in the format of Altcha. A solution is only accepted by the forms of its scope."""
    expires_at = int((timezone.now() + CHALLENGE_LIFETIME).timestamp())
    # The final separator keeps digits from moving between the salt and the number
    salt = f'{secrets.token_hex(12)}.{expires_at}.{scope}.'
    challenge = hashlib.sha256(f'{salt}{secrets.randbelow(MAX_NUMBER)}'.encode()).hexdigest()
    return {
        'algorithm': 'SHA-256',
        'challenge': challenge,
        'maxnumber': MAX_NUMBER,
        'salt': salt,
        'signature': _sign(challenge),
    }


def challenge_is_disabled():
    return DISABLED_FILE.exists()


def _check_solution(altcha, scope):
    """Use the solution. Returns the reason to refuse it, which the login page shows in its diagnostics."""
    if not altcha:
        return 'missing'
    try:
        solution = json.loads(base64.b64decode(altcha, validate=True))
        challenge, salt, number = str(solution['challenge']), str(solution['salt']), int(solution['number'])
        nonce, expires_at, challenge_scope, separator = salt.split('.')
        expires_at = int(expires_at)
        signature = str(solution['signature'])
    except (KeyError, OverflowError, RecursionError, TypeError, ValueError):
        return 'invalid'
    if not constant_time_compare(signature, _sign(challenge)):
        return 'invalid'
    if hashlib.sha256(f'{salt}{number}'.encode()).hexdigest() != challenge:
        return 'invalid'
    if challenge_scope != scope or separator:
        return 'invalid'
    if expires_at < timezone.now().timestamp():
        return 'expired'

    UsedLoginChallenge.objects.filter(expires_at__lt=timezone.now()).delete()
    expires_at = datetime.fromtimestamp(expires_at, tz=timezone.get_current_timezone())
    if not UsedLoginChallenge.objects.get_or_create(challenge=challenge, defaults={'expires_at': expires_at})[1]:
        return 'used'
    return ''


def challenge_is_solved(request, scope):
    """Check the solution sent by a login form. It has to be called once, because the solution cannot be used again."""
    if challenge_is_disabled():
        return True
    refusal = _check_solution(request.POST.get('altcha', ''), scope)
    if refusal:
        logger.warning(
            'Browser verification refused in %s: %s. If you are locked out, run in this container: '
            'python manage.py disable_browser_verification', request.path, refusal,
        )
    # Read by template_parts/login_challenge.html
    request.login_challenge_refusal = refusal
    return not refusal


@require_GET
@never_cache
def view_login_challenge(request, scope):
    return JsonResponse(create_challenge(scope))
