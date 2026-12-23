import queue
import re
import socketserver
import sqlite3
import threading
import unittest
from datetime import UTC, datetime, timedelta
from email import message_from_string
from unittest.mock import patch

import pyotp
from fastapi.testclient import TestClient

from auth_gateway.main import app
from auth_gateway.services import email_code_service
from auth_gateway.services.email_code_service import normalize_email
from auth_gateway.settings import settings
from test_login_security import TOTP_SECRET, GatewayTestCase
from test_oidc_login import PREFIX, behind_caddy


class FakeSMTPHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.wfile.write(b"220 ready\r\n")
        lines = None
        for line in self.rfile:
            text = line.decode().rstrip("\r\n")
            if lines is not None:
                if text == ".":
                    self.server.messages.put(message_from_string("\n".join(lines)))
                    lines = None
                    self.wfile.write(b"250 queued\r\n")
                else:
                    lines.append(text)
            elif text.upper() == "DATA":
                lines = []
                self.wfile.write(b"354 go ahead\r\n")
            elif text.upper() == "QUIT":
                self.wfile.write(b"221 bye\r\n")
                return
            else:
                self.wfile.write(b"250 ok\r\n")


class EmailCodeLoginTests(GatewayTestCase):
    def setUp(self):
        super().setUp()
        self.server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), FakeSMTPHandler)
        self.server.daemon_threads = True
        self.server.messages = queue.Queue()
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.write_method()
        self.configure(policy="email")
        self.browser = self.new_browser()
        self.browser.__enter__()
        self.addCleanup(self.browser.__exit__, None, None, None)

    def write_method(self, **lists):
        self.write("auth_policies.json", {
            "auth_methods": {
                "code": {"type": "email_code", "allowed_domains": ["example.test"], **lists},
                "totp": {"type": "totp", "totp_secret": TOTP_SECRET},
            },
            "policies": {
                "email": {"policy_type": "protected", "methods": ["code"]},
                "email-totp": {"policy_type": "protected", "methods": ["code", "totp"]},
            },
            "email_settings": {
                "host": "127.0.0.1", "port": self.server.server_address[1], "encryption": "noauth",
                "from_address": "login@example.test",
            },
        })

    def new_browser(self) -> TestClient:
        # HTTPS and the path of the login portal, otherwise the client would not send the cookie of the code
        browser = TestClient(behind_caddy, base_url="https://wiki.example.test", client=("10.0.0.1", 50000), follow_redirects=False)
        browser.cookies.set(settings.csrf_cookie_name, "fixture-token")
        return browser

    def post(self, path: str, browser=None, **data):
        return (browser or self.browser).post(f"{PREFIX}{path}", data={"csrf_token": "fixture-token", "next": "/docs?x=1", **data})

    def ask(self, email="alice@example.test", browser=None):
        return self.post("/login/email", browser, email=email)

    def received_code(self, email="alice@example.test") -> str:
        message = self.server.messages.get(timeout=2)
        self.assertEqual(message["To"], email)
        return re.search(r"code is: (\d{6})$", message.get_payload(), re.MULTILINE)[1]

    def assert_no_message(self):
        with self.assertRaises(queue.Empty):
            self.server.messages.get(timeout=0.2)

    def enter(self, code: str, browser=None):
        return self.post("/login/email/code", browser, code=code)

    def access(self, browser=None):
        return (browser or self.browser).get("/auth/check", headers={"x-forwarded-uri": "/docs?x=1"})

    def assert_refused(self, response, error: str, browser=None):
        self.assertIn(f"error={error}", response.headers["location"])
        self.assertEqual(self.access(browser).status_code, 302)

    @staticmethod
    def wrong(code: str) -> str:
        return f"{(int(code) + 1) % 1_000_000:06d}"

    def test_right_code_gives_access_alone_and_followed_by_totp(self):
        self.ask(" Alice@Example.test ")
        code = self.received_code()
        # Spaces are accepted because some mail applications add them when copying
        response = self.enter(f" {code[:3]} {code[3:]} ")
        self.assertEqual(response.headers["location"], "/docs?x=1")
        access = self.access()
        self.assertEqual((access.status_code, access.headers["x-auth-email"], access.headers["x-auth-factors"]),
                         (200, "alice@example.test", "email_code"))

        self.browser.cookies.delete(settings.cookie_name)
        self.configure(policy="email-totp")
        self.ask()
        response = self.enter(self.received_code())
        self.assertIn("/login/totp?", response.headers["location"])
        self.assertEqual(self.access().status_code, 302)
        response = self.post("/login/totp", token=pyotp.TOTP(TOTP_SECRET).now())
        self.assertEqual(response.headers["location"], "/docs?x=1")
        self.assertEqual(self.access().headers["x-auth-factors"], "email_code,totp")

        # Removing the domain ends the session that is open
        self.write_method(allowed_domains=["other.test"])
        self.assertEqual(self.access().status_code, 302)

    def test_expired_used_and_blocked_codes_and_other_browsers_are_refused(self):
        self.ask()
        code = self.received_code()
        other_browser = self.new_browser()
        self.assert_refused(self.enter(code, other_browser), "expired_code", other_browser)
        self.ask(browser=other_browser)
        self.received_code()
        # The other browser has its own code, and asking for it does not change the first one
        self.assert_refused(self.enter(self.wrong(code), other_browser), "invalid_code", other_browser)
        request_id = self.browser.cookies["auth_gateway_email_code"]
        self.enter(code)
        self.assertEqual(self.access().status_code, 200)

        self.browser.cookies.delete(settings.cookie_name)
        self.browser.cookies.set("auth_gateway_email_code", request_id, domain="wiki.example.test", path=PREFIX)
        self.assert_refused(self.enter(code), "expired_code")

        self.ask()
        code = self.received_code()
        for attempt in range(4):
            self.assert_refused(self.enter(self.wrong(code)), "invalid_code")
        self.assert_refused(self.enter(self.wrong(code)), "expired_code")
        self.assert_refused(self.enter(code), "expired_code")

        self.ask()
        code = self.received_code()
        later = datetime.now(UTC) + timedelta(minutes=email_code_service.CODE_TTL_MINUTES, seconds=1)
        with patch.object(email_code_service, "datetime") as clock:
            clock.now.return_value = later
            response = self.enter(code)
        self.assert_refused(response, "expired_code")

    def test_the_answer_does_not_tell_which_addresses_are_allowed(self):
        answers = []
        for email in ("alice@example.test", "mallory@other.test", "alice@sub.example.test"):
            browser = self.new_browser()
            response = self.ask(email, browser)
            page = browser.get(response.headers["location"])
            wrong = self.enter("000000x", browser)
            answers.append((
                response.status_code, response.headers["location"], page.status_code, page.text.replace(email, "EMAIL"),
                wrong.status_code, wrong.headers["location"],
                re.sub(r"code=[^;]+", "code=ID", response.headers["set-cookie"]),
            ))
        self.assertEqual(answers[0], answers[1])
        self.assertEqual(answers[0], answers[2])
        self.received_code()
        self.assert_no_message()

        # Even the right code of an address that is not allowed gives no access
        browser = self.new_browser()
        self.ask("mallory@other.test", browser)
        storage = app.state.email_code_service.storage
        email_code = storage.get_email_code(browser.cookies["auth_gateway_email_code"], datetime.now(UTC), 5)
        response = self.enter(email_code.code, browser)
        self.assertNotIn(settings.cookie_name, response.cookies)
        self.assert_refused(response, "expired_code", browser)

    def test_an_address_receives_five_messages_per_hour_until_it_logs_in(self):
        codes = []
        for attempt in range(5):
            # A tag reaches the same mailbox, so it is not another address
            email = "alice+tag@example.test" if attempt == 2 else "alice@example.test"
            self.ask(email)
            codes.append(self.received_code(email))
        response = self.ask()
        self.assertIn("/login/email/code?", response.headers["location"])
        self.assert_no_message()
        self.ask("bob@example.test", self.new_browser())
        self.received_code("bob@example.test")

        self.enter(codes[-1])
        self.assertEqual(self.access().status_code, 200)
        self.ask()
        self.received_code()

    def test_asking_again_sends_the_same_code_without_new_attempts(self):
        with self.assertLogs("uvicorn.error", "INFO") as logs:
            self.ask()
            code = self.received_code()
            for attempt in range(3):
                self.enter(self.wrong(code))
            self.ask()
            self.assertEqual(self.received_code(), code)
            self.assert_refused(self.enter(self.wrong(code)), "invalid_code")
            self.enter(code)
            self.assertEqual(self.access().status_code, 200)
        self.assertNotIn(code, "\n".join(logs.output))
        with sqlite3.connect(settings.database_path) as connection:
            self.assertEqual(connection.execute("SELECT * FROM email_codes").fetchall(), [])

        self.ask()
        code = self.received_code()
        for attempt in range(5):
            self.enter(self.wrong(code))
        self.ask()
        self.assertEqual(self.enter(self.received_code()).headers["location"], "/docs?x=1")

    def test_only_a_single_valid_address_is_accepted(self):
        for email in (
            "alice", "alice@example", "a@other.test,b@example.test", "a@other.test b@example.test", "a@b@example.test",
            "alice@example.test\r\nBcc: mallory@other.test", '"a@other.test"@example.test', "ali\u0441e@example.test", f"{'a' * 65}@example.test",
        ):
            self.assertIsNone(normalize_email(email), email)
        self.assertIn("error=invalid_email", self.ask("a@other.test,b@example.test").headers["location"])
        self.assert_no_message()


if __name__ == "__main__":
    unittest.main()
