import base64
import hashlib
import logging
from secrets import token_urlsafe
from urllib.parse import urlencode, urlsplit

import requests
from joserfc import jwt
from joserfc.jwk import KeySet

from gatekeeper.forms import OIDC_DISCOVERY_PATH

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 10
CLOCK_TOLERANCE = 60
# Google refuses prompt=login: asking for the account is the closest it has
GOOGLE_PROVIDER_HOST = 'accounts.google.com'
SIGNATURE_ALGORITHMS = ['RS256', 'RS384', 'RS512', 'PS256', 'PS384', 'PS512', 'ES256', 'ES384', 'ES512']


class OIDCError(Exception):
    """The login could not be completed with the provider. The cause is only written to the log."""


def _get_json(url, **options):
    response = requests.get(url, timeout=REQUEST_TIMEOUT, **options)
    response.raise_for_status()
    return response.json()


def _get_metadata(method):
    return _get_json(method.oidc_provider.rstrip('/') + OIDC_DISCOVERY_PATH)


def build_authorization_url(method, redirect_uri):
    """Address of the provider, and the values to check when the user returns."""
    state, nonce, verifier = token_urlsafe(32), token_urlsafe(32), token_urlsafe(48)
    try:
        authorization_endpoint = _get_metadata(method)['authorization_endpoint']
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        logger.warning("OIDC provider of the method '%s' is unavailable: %s", method.name, error)
        raise OIDCError from error
    is_google = urlsplit(method.oidc_provider).hostname == GOOGLE_PROVIDER_HOST
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    parameters = urlencode({
        'response_type': 'code',
        'client_id': method.oidc_client_id,
        'redirect_uri': redirect_uri,
        'scope': 'openid email profile',
        'state': state,
        'nonce': nonce,
        'code_challenge': challenge,
        'code_challenge_method': 'S256',
        # Otherwise the provider answers with its own session, and renewing the access would ask nothing to the user
        'prompt': 'select_account' if is_google else 'login',
    })
    separator = '&' if urlsplit(authorization_endpoint).query else '?'
    return f'{authorization_endpoint}{separator}{parameters}', state, nonce, verifier


def _request_tokens(method, metadata, redirect_uri, code, verifier):
    data = {'grant_type': 'authorization_code', 'code': code, 'redirect_uri': redirect_uri, 'code_verifier': verifier}
    credentials = (method.oidc_client_id, method.oidc_client_secret)
    if 'client_secret_basic' not in metadata.get('token_endpoint_auth_methods_supported', ['client_secret_basic']):
        data.update(client_id=credentials[0], client_secret=credentials[1])
        credentials = None
    response = requests.post(metadata['token_endpoint'], data=data, auth=credentials, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()


def _read_id_token(method, metadata, id_token, nonce):
    keys = KeySet.import_key_set(_get_json(metadata['jwks_uri']))
    claims = jwt.decode(id_token, keys, algorithms=SIGNATURE_ALGORITHMS).claims
    jwt.JWTClaimsRegistry(
        leeway=CLOCK_TOLERANCE,
        iss={'essential': True, 'value': metadata['issuer']},
        aud={'essential': True, 'value': method.oidc_client_id},
        exp={'essential': True},
        sub={'essential': True},
        nonce={'essential': True, 'value': nonce},
    ).validate(claims)
    if claims.get('azp', method.oidc_client_id) != method.oidc_client_id:
        raise ValueError('the ID token was issued to another client')
    return claims


def get_verified_email(method, redirect_uri, code, nonce, verifier):
    """Exchange the code for the email of the user. None when the provider did not verify it."""
    try:
        metadata = _get_metadata(method)
        tokens = _request_tokens(method, metadata, redirect_uri, code, verifier)
        claims = _read_id_token(method, metadata, tokens['id_token'], nonce)
        if not claims.get('email') and metadata.get('userinfo_endpoint'):
            user_info = _get_json(
                metadata['userinfo_endpoint'], headers={'Authorization': f"Bearer {tokens['access_token']}"}
            )
            if user_info.get('sub') != claims['sub']:
                raise ValueError('the user information belongs to another account')
            claims = {**user_info, **claims}
    except Exception as error:
        # Any answer of the provider can be wrong, in ways that each library reports with its own exceptions
        logger.warning("OIDC login failed with the method '%s': %s: %s", method.name, type(error).__name__, error)
        raise OIDCError from error
    # An email that was not verified can be chosen by the user, so it must not pass the allowed lists
    if str(claims.get('email_verified', True)).lower() == 'false':
        return None
    return str(claims.get('email') or '').strip().lower() or None
