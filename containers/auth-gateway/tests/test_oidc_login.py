import html
import json
import re
import threading
import time
import unittest
from base64 import b64decode
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from authlib.integrations.starlette_client import StarletteOAuth2App
from fastapi.testclient import TestClient
from joserfc import jwt
from joserfc.jwk import RSAKey

from auth_gateway.main import app
from auth_gateway.settings import settings
from test_login_security import GatewayTestCase

PREFIX = settings.external_path
CLIENT_ID = "gateway"
KEY = RSAKey.generate_key(2048, {"kid": "fixture", "use": "sig", "alg": "RS256"})


async def behind_caddy(scope, receive, send):
    """Remove the path of the login portal like Caddy does, so cookies limited to it work as in a browser."""
    if scope["type"] == "http" and scope["path"].startswith(PREFIX):
        path = scope["path"][len(PREFIX):] or "/"
        scope = {**scope, "path": path, "raw_path": path.encode()}
    await app(scope, receive, send)


class FakeProvider:
    """Discovery, keys, token and userinfo endpoints of an OIDC provider. The login page is not needed."""

    def __init__(self):
        self.client_secret = "secret-1"
        self.nonce = None
        self.claims = {"sub": "1", "email": "alice@example.test", "email_verified": True}
        self.userinfo = {}
        provider = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *arguments):
                pass

            def answer(self, content, status=200):
                body = json.dumps(content).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self.answer({
                    "/.well-known/openid-configuration": {
                        "issuer": provider.url,
                        "authorization_endpoint": f"{provider.url}/authorize",
                        "token_endpoint": f"{provider.url}/token",
                        "jwks_uri": f"{provider.url}/keys",
                        "userinfo_endpoint": f"{provider.url}/userinfo",
                        "id_token_signing_alg_values_supported": ["RS256"],
                    },
                    "/keys": {"keys": [KEY.as_dict(private=False)]},
                    "/userinfo": provider.userinfo,
                }[self.path])

            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                credentials = b64decode(self.headers.get("Authorization", "").removeprefix("Basic ")).decode()
                if credentials != f"{CLIENT_ID}:{provider.client_secret}":
                    self.answer({"error": "invalid_client"}, 401)
                    return
                now = int(time.time())
                claims = {"iss": provider.url, "aud": CLIENT_ID, "iat": now, "exp": now + 60, "nonce": provider.nonce, **provider.claims}
                id_token = jwt.encode({"alg": "RS256", "kid": "fixture"}, claims, KEY)
                self.answer({"access_token": "token", "token_type": "Bearer", "expires_in": 3600, "id_token": id_token})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class OIDCGatewayTestCase(GatewayTestCase):
    def setUp(self):
        super().setUp()
        self.provider = FakeProvider()
        self.addCleanup(self.provider.close)
        self.write_method()
        self.configure(policy="oidc")
        self.browser = self.new_browser()
        self.browser.__enter__()
        self.addCleanup(self.browser.__exit__, None, None, None)

    def write_method(self, **fields):
        method = {
            "type": "oidc", "provider": self.provider.url, "client_id": CLIENT_ID, "client_secret": "secret-1",
            "allowed_domains": ["example.test"], **fields,
        }
        self.write("auth_policies.json", {
            "auth_methods": {"company": method},
            "policies": {"oidc": {"policy_type": "protected", "methods": ["company"]}},
        })

    def new_browser(self) -> TestClient:
        # HTTPS, otherwise the client would not send the Secure cookie of the login in progress
        return TestClient(behind_caddy, base_url="https://wiki.example.test", client=("10.0.0.1", 50000), follow_redirects=False)

    def start(self, next_path="/", **headers):
        response = self.browser.get(f"{PREFIX}/login/oidc/start", params={"next": next_path}, headers=headers)
        if response.status_code == 302:
            self.provider.nonce = parse_qs(urlsplit(response.headers["location"]).query)["nonce"][0]
        return response

    def state(self, start_response) -> str:
        return parse_qs(urlsplit(start_response.headers["location"]).query)["state"][0]

    def finish(self, state: str, browser=None, **params):
        return (browser or self.browser).get(f"{PREFIX}/login/oidc/callback", params={"state": state, **(params or {"code": "code"})})

    def login(self, next_path="/"):
        return self.finish(self.state(self.start(next_path)))

    def access(self, browser=None):
        return (browser or self.browser).get("/auth/check", headers={"x-forwarded-uri": "/"})

    def destination(self, response) -> str:
        return html.unescape(re.search(r'http-equiv="refresh" content="0;url=([^"]*)"', response.text)[1])


class OIDCLoginTests(OIDCGatewayTestCase):
    def test_complete_login_gives_access(self):
        self.assertEqual(self.access().status_code, 302)
        response = self.start("/docs")
        self.assertTrue(response.headers["location"].startswith(f"{self.provider.url}/authorize?"))
        self.assertEqual(self.finish(self.state(response)).status_code, 200)
        access = self.access()
        self.assertEqual((access.status_code, access.headers["x-auth-email"], access.headers["x-auth-factors"]), (200, "alice@example.test", "oidc"))

    def test_provider_asks_for_the_account_after_a_logout(self):
        def requested_prompt():
            return parse_qs(urlsplit(self.start().headers["location"]).query).get("prompt")

        self.assertEqual(requested_prompt(), ["login"])

        self.write_method(provider="https://accounts.google.com")
        metadata = {"authorization_endpoint": "https://accounts.google.com/o/oauth2/v2/auth"}
        with patch.object(StarletteOAuth2App, "load_server_metadata", return_value=metadata):
            self.assertEqual(requested_prompt(), ["select_account"])

    def test_wrong_nonce_and_state_of_another_browser_or_repeated_are_refused(self):
        response = self.start()
        self.provider.nonce = "another-nonce"
        with self.assertLogs("uvicorn.error", "WARNING") as logs:
            self.assertEqual(self.finish(self.state(response)).status_code, 502)
        self.assertIn("nonce", logs.output[0])
        self.assertEqual(self.access().status_code, 302)

        other_browser = self.new_browser()
        self.assertEqual(self.finish(self.state(self.start()), browser=other_browser).status_code, 502)
        self.assertEqual(self.access(other_browser).status_code, 302)

        state = self.state(self.start())
        self.assertEqual(self.finish(state).status_code, 200)
        self.assertEqual(self.finish(state).status_code, 400)

    def test_unverified_or_not_allowed_email_is_refused(self):
        self.provider.userinfo = {"sub": "2", "email": "alice@example.test"}
        for claims, status_code, reason in (
            ({"sub": "1", "email": "alice@example.test", "email_verified": False}, 403, "no verified email"),
            ({"sub": "1", "email": "mallory@other.test", "email_verified": True}, 403, "mallory@other.test"),
            # Without an email in the ID token, the one of another account must not be used
            ({"sub": "1"}, 502, "sub does not match"),
        ):
            self.provider.claims = claims
            with self.assertLogs("uvicorn.error", "WARNING") as logs:
                self.assertEqual(self.login().status_code, status_code, claims)
            self.assertIn(reason, logs.output[0])
            self.assertEqual(self.access().status_code, 302, claims)

        self.provider.claims = {"sub": "2"}
        self.assertEqual(self.login().status_code, 200)
        self.assertEqual(self.access().status_code, 200)

    def test_cancelled_login_and_unavailable_provider_show_an_error_page(self):
        response = self.finish(self.state(self.start()), error="access_denied")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Sign-in cancelled", response.text)
        self.assertIn(f"{PREFIX}/login/oidc/start", response.text)

        self.write_method(provider="http://127.0.0.1:1")
        response = self.start()
        self.assertEqual(response.status_code, 502)
        self.assertIn("Sign-in failed", response.text)

    def test_changed_client_secret_is_used_without_a_restart(self):
        self.assertEqual(self.login().status_code, 200)
        self.provider.client_secret = "secret-2"
        self.assertEqual(self.login().status_code, 502)
        self.write_method(client_secret="secret-2")
        self.assertEqual(self.login().status_code, 200)

    def test_session_cookie_is_strict_and_the_page_only_continues_inside_the_application(self):
        login_cookie = self.start().headers["set-cookie"].lower()
        self.assertIn("samesite=lax", login_cookie)
        self.assertIn("httponly", login_cookie)

        for next_path, destination in (
            ("/docs/my page", "/docs/my%20page"), ("//evil.test/x", "/evil.test/x"),
            ("https://evil.test/", "/https:/evil.test"), ('/"><script>', "/%22%3E%3Cscript%3E"),
        ):
            response = self.login(next_path)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(self.destination(response), destination)
            session_cookie = next(
                cookie for cookie in response.headers.get_list("set-cookie") if cookie.startswith(f"{settings.cookie_name}=")
            )
            self.assertIn("samesite=strict", session_cookie.lower())

    def test_background_requests_do_not_start_a_login(self):
        self.configure(policy="oidc", attempts_per_minute=1)
        state = self.state(self.start())
        for attempt in range(3):
            response = self.start(**{"sec-fetch-mode": "no-cors"})
            self.assertEqual(response.status_code, 401)
            self.assertNotIn("set-cookie", response.headers)
        # The login in progress is not affected
        self.assertEqual(self.finish(state).status_code, 200)
        self.assertEqual(self.start(**{"sec-fetch-mode": "navigate"}).status_code, 429)


if __name__ == "__main__":
    unittest.main()
