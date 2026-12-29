import hashlib
import logging
from dataclasses import dataclass
from urllib.parse import urlsplit

from authlib.integrations.starlette_client import OAuth, OAuthError

from auth_gateway.models.auth import OIDCMethodModel

logger = logging.getLogger("uvicorn.error")

# Google refuses prompt=login: asking for the account is the closest it has
GOOGLE_PROVIDER_HOST = "accounts.google.com"


class OIDCLoginError(Exception):
    """The login could not be completed with the provider. The cause is only written to the log."""

    def __init__(self, cancelled: bool = False):
        super().__init__("OIDC login failed")
        self.cancelled = cancelled


@dataclass
class OIDCIdentity:
    subject: str | None
    email: str | None
    claims: dict


class OIDCService:
    def __init__(self):
        self.oauth = OAuth()
        self._clients = {}

    def _client(self, method: OIDCMethodModel):
        # Identified by its settings, so changing them takes effect without a restart
        settings_text = "\0".join((method.provider, method.client_id, method.client_secret))
        client_key = hashlib.sha256(settings_text.encode()).hexdigest()[:16]
        if client_key in self._clients:
            return self._clients[client_key]
        metadata_url = f"{method.provider.rstrip('/')}/.well-known/openid-configuration"
        client = self.oauth.register(
            name=f"oidc_{client_key}",
            client_id=method.client_id,
            client_secret=method.client_secret,
            server_metadata_url=metadata_url,
            client_kwargs={"scope": "openid email profile", "code_challenge_method": "S256"},
        )
        self._clients[client_key] = client
        return client

    async def build_authorization_redirect(self, request, method_name: str, method: OIDCMethodModel, redirect_uri: str, state: str, nonce: str):
        # Otherwise the provider answers with its own session, and the user is logged in again right after a logout
        prompt = "select_account" if urlsplit(method.provider).hostname == GOOGLE_PROVIDER_HOST else "login"
        try:
            return await self._client(method).authorize_redirect(
                request, redirect_uri, state=state, nonce=nonce, prompt=prompt
            )
        except Exception as error:
            # Any answer of the provider can be wrong: unreachable, not JSON or without the expected fields
            logger.warning("OIDC provider of method '%s' is unavailable: %s: %s", method_name, type(error).__name__, error)
            raise OIDCLoginError() from error

    async def finish_callback(self, request, method_name: str, method: OIDCMethodModel) -> OIDCIdentity:
        """Exchange the code for tokens. The state, the nonce and the ID token are validated by the client."""
        client = self._client(method)
        try:
            token = await client.authorize_access_token(request)
            claims = dict(token.get("userinfo") or {})
            if not claims.get("sub"):
                raise ValueError("the provider did not return an ID token")
            if not claims.get("email") and client.server_metadata.get("userinfo_endpoint"):
                # The client refuses the answer when its subject is not the one of the ID token
                claims = {**await client.userinfo(token=token), **claims}
        except Exception as error:
            logger.warning("OIDC login failed with method '%s': %s: %s", method_name, type(error).__name__, error)
            cancelled = isinstance(error, OAuthError) and error.error == "access_denied"
            raise OIDCLoginError(cancelled=cancelled) from error

        email = claims.get("email")
        # An email the provider did not verify can be set by the user, so it must not pass the allowlists
        if str(claims.get("email_verified", True)).lower() == "false":
            email = None
        return OIDCIdentity(subject=claims["sub"], email=email, claims=claims)
