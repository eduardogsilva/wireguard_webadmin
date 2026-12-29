import base64
import hashlib
import json
import tempfile
import time
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import pyotp
from argon2 import PasswordHasher
from fastapi.testclient import TestClient

from auth_gateway import limiter
from auth_gateway.config_loader import load_runtime_config
from auth_gateway.main import app
from auth_gateway.models.routes import SecurityModel
from auth_gateway.services import challenge_service, scanner_block, totp_service
from auth_gateway.services.session_details import describe_browser, format_duration
from auth_gateway.settings import settings

PASSWORD = "fixture-password"
PASSWORD_HASH = PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1).hash(PASSWORD)
TOTP_SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
# Small enough to be solved at once, large enough to be doubled
MAX_NUMBER = 1000


def solve(challenge: dict) -> str:
    number = next(
        candidate for candidate in range(challenge["maxnumber"])
        if hashlib.sha256(f"{challenge['salt']}{candidate}".encode()).hexdigest() == challenge["challenge"]
    )
    return base64.b64encode(json.dumps({**challenge, "number": number}).encode()).decode()


class GatewayTestCase(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.config_dir = Path(temp_dir.name)
        self.write("auth_policies.json", {
            "auth_methods": {"password": {"type": "local_password"}, "totp": {"type": "totp", "totp_secret": TOTP_SECRET}},
            "users": {"alice": {"password_hash": PASSWORD_HASH}},
            "policies": {
                "password": {"policy_type": "protected", "methods": ["password"]},
                "password-totp": {"policy_type": "protected", "methods": ["password", "totp"]},
                "public": {"policy_type": "bypass"},
            },
        })
        self.write("applications.json", {"entries": [
            {"id": name, "name": name, "hosts": [f"{name}.example.test"], "upstream": "http://10.0.0.10"}
            for name in ("wiki", "files")
        ]})
        self.configure()

        limiter._rate_limiter.storage.reset()
        limiter._recent_failures.clear()
        limiter._limited_clients.clear()
        scanner_block._blocked_clients.clear()
        totp_service._used_codes.clear()
        for name, value in (("config_dir", self.config_dir), ("database_path", self.config_dir / "gateway.sqlite3"),
                            ("secure_cookies", False)):
            patcher = patch.object(settings, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, filename: str, content: dict) -> None:
        (self.config_dir / filename).write_text(json.dumps(content))

    def configure(self, policy="password", files=None, **security) -> None:
        security = {"challenge_max_number": 0, "attempts_per_minute": 100, **security}
        self.write("routes.json", {"entries": {
            "wiki": {"default_policy": policy, "security": security},
            "files": {"default_policy": policy, "security": files or security},
        }})

    def client(self, application="wiki", address="203.0.113.5") -> TestClient:
        client = TestClient(app, base_url=f"http://{application}.example.test", client=("10.0.0.1", 50000),
                            headers={"x-forwarded-for": address}, follow_redirects=False)
        client.__enter__()
        self.addCleanup(client.__exit__, None, None, None)
        return client

    def submit(self, client: TestClient, step="password", **data):
        client.cookies.set(settings.csrf_cookie_name, "fixture-token")
        if step == "password":
            data = {"username": "alice", "password": PASSWORD, **data}
        return client.post(f"/login/{step}", data={"csrf_token": "fixture-token", "next": "/", **data})

    def verify(self, client: TestClient, solution: str):
        return client.post("/challenge/verify", data={"altcha": solution})

    def check(self, client: TestClient, path="/", **headers) -> int:
        return client.get("/auth/check", headers={"x-forwarded-uri": path, **headers}).status_code


class PolicyGroupTests(GatewayTestCase):
    def set_groups(self, groups, members=()):
        policies = json.loads((self.config_dir / "auth_policies.json").read_text())
        policies["users"]["bob"] = {"password_hash": PASSWORD_HASH}
        policies["groups"] = {"staff": {"users": list(members)}}
        policies["policies"]["password"]["groups"] = groups
        self.write("auth_policies.json", policies)
        self.configure()

    def test_only_members_of_the_groups_are_accepted(self):
        for groups, members, login_status, access_status in (
            ([], [], 303, 200),
            (["staff"], ["alice"], 303, 200),
            (["staff"], ["bob"], 403, 302),
            (["staff"], [], 403, 302),
        ):
            with self.subTest(groups=groups, members=members):
                self.set_groups(groups, members)
                client = self.client()
                self.assertEqual(self.submit(client).status_code, login_status)
                self.assertEqual(self.check(client), access_status)

    def test_session_is_refused_after_the_group_loses_its_members(self):
        self.set_groups(["staff"], ["alice"])
        client = self.client()
        self.submit(client)
        self.assertEqual(self.check(client), 200)
        self.set_groups(["staff"])
        self.assertEqual(self.check(client), 403)


class LoginSecurityTests(GatewayTestCase):
    def session_duration(self, client: TestClient) -> timedelta:
        session = app.state.session_service.get_session(client.cookies[settings.cookie_name])
        return session.expires_at - session.created_at

    def test_application_without_security_uses_the_defaults(self):
        self.write("routes.json", {"entries": {"wiki": {"default_policy": "password"}}})
        security = load_runtime_config(self.config_dir).routes_by_app["wiki"].security
        self.assertEqual(security, SecurityModel())
        self.assertEqual(
            (security.session_duration_minutes, security.attempts_per_minute, security.failures_per_hour,
             security.challenge_max_number, security.challenge_progressive),
            (720, 5, 0, 1_000_000, False),
        )

    def test_session_lasts_as_long_as_the_policy_says_with_totp(self):
        self.configure(policy="password-totp", session_duration_minutes=10080)
        client = self.client()
        self.submit(client)
        self.assertEqual(self.check(client), 302)
        self.submit(client, "totp", token=pyotp.TOTP(TOTP_SECRET).now())
        self.assertEqual(self.check(client), 200)
        self.assertAlmostEqual(self.session_duration(client), timedelta(days=7), delta=timedelta(minutes=1))

    def test_session_is_refused_in_another_application(self):
        client = self.client()
        self.submit(client)
        other_client = self.client("files")
        other_client.cookies.set(settings.cookie_name, client.cookies[settings.cookie_name])
        self.assertEqual(self.check(other_client), 302)
        # Refusing the copy must not end the original session
        self.assertEqual(self.check(client), 200)

    def test_minute_limit_counts_every_attempt_of_the_application(self):
        self.configure(attempts_per_minute=2)
        client = self.client()
        for attempt in range(2):
            self.assertEqual(self.submit(client).status_code, 303)
        response = self.submit(client)
        self.assertEqual(response.status_code, 429)
        self.assertLessEqual(int(response.headers["retry-after"]), 60)
        self.assertEqual(self.submit(self.client("files")).status_code, 303)

    def test_hourly_limit_counts_only_failures(self):
        self.configure(failures_per_hour=2)
        client = self.client()
        for attempt in range(3):
            self.assertEqual(self.submit(client).status_code, 303)
        for attempt in range(2):
            self.assertEqual(self.submit(client, password="wrong").status_code, 303)
        response = self.submit(client)
        self.assertEqual(response.status_code, 429)
        self.assertGreater(int(response.headers["retry-after"]), 3000)
        self.assertEqual(self.submit(self.client("files")).status_code, 303)

    def test_challenge_solution_is_accepted_once(self):
        self.configure(challenge_max_number=MAX_NUMBER)
        client = self.client()
        solution = solve(client.get("/challenge/data").json())
        self.assertEqual(self.verify(client, solution).status_code, 303)
        self.assertEqual(client.get("/login/password").status_code, 200)
        self.assertEqual(self.verify(self.client(), solution).status_code, 400)

    def test_challenge_solution_expires(self):
        self.configure(challenge_max_number=MAX_NUMBER)
        client = self.client()
        solution = solve(client.get("/challenge/data").json())
        later = time.time() + challenge_service.SOLUTION_TTL_SECONDS + 2
        with patch.object(challenge_service.time, "time", return_value=later):
            self.assertFalse(challenge_service.verify_altcha_solution(solution, settings.challenge_secret, "wiki"))

    def test_challenge_only_works_in_its_application(self):
        self.configure(challenge_max_number=MAX_NUMBER)
        client = self.client()
        other_client = self.client("files")
        self.assertEqual(self.verify(other_client, solve(client.get("/challenge/data").json())).status_code, 400)

        self.verify(client, solve(client.get("/challenge/data").json()))
        cookie_name = challenge_service.CHALLENGE_COOKIE_NAME
        other_client.cookies.set(cookie_name, client.cookies[cookie_name])
        self.assertEqual(urlsplit(other_client.get("/login/password").headers["location"]).path, "/auth-gateway/challenge")

    def test_difficulty_doubles_with_failures_up_to_the_ceiling(self):
        self.configure(challenge_max_number=MAX_NUMBER, challenge_progressive=True)
        client = self.client()
        with patch.object(limiter, "CHALLENGE_MAX_NUMBER_CEILING", MAX_NUMBER * 3):
            for expected in (1000, 2000, 3000, 3000):
                challenge = client.get("/challenge/data").json()
                self.assertEqual(challenge["maxnumber"], expected)
                self.verify(client, solve(challenge))
                self.submit(client, password="wrong")
            self.assertEqual(self.client("files").get("/challenge/data").json()["maxnumber"], MAX_NUMBER)
            later = time.time() + limiter.FAILURE_MEMORY_SECONDS + 2
            with patch.object(limiter.time, "time", return_value=later):
                self.assertEqual(client.get("/challenge/data").json()["maxnumber"], MAX_NUMBER)

    def test_disabled_verification_goes_straight_to_the_form(self):
        client = self.client()
        self.assertEqual(client.get("/login/password").status_code, 200)
        location = urlsplit(self.submit(client, password="wrong").headers["location"])
        self.assertEqual(location.path, "/auth-gateway/login/password")
        self.assertEqual(parse_qs(location.query)["error"], ["invalid_password"])


class SessionUseTests(GatewayTestCase):
    def login(self, unused_minutes=0) -> tuple[TestClient, str]:
        """Client with a session that was last used the given minutes ago."""
        client = self.client()
        self.submit(client)
        session_id = client.cookies[settings.cookie_name]
        self.set_last_seen(session_id, unused_minutes)
        return client, session_id

    def set_last_seen(self, session_id: str, unused_minutes: int) -> None:
        storage = app.state.session_service.storage
        session = storage.get_session(session_id)
        session.metadata["last_seen"] = (datetime.now(UTC) - timedelta(minutes=unused_minutes)).isoformat()
        storage.save_session(session)

    def unused_seconds(self, session_id: str) -> float:
        session = app.state.session_service.storage.get_session(session_id)
        return (datetime.now(UTC) - datetime.fromisoformat(session.metadata["last_seen"])).total_seconds()

    def test_idle_session_ends(self):
        self.configure(idle_timeout_minutes=10)
        client, session_id = self.login(unused_minutes=9)
        self.assertEqual(self.check(client), 200)
        self.set_last_seen(session_id, 11)
        self.assertEqual(self.check(client), 302)
        self.assertIsNone(app.state.session_service.storage.get_session(session_id))

    def test_without_idle_timeout_an_unused_session_stays(self):
        client, session_id = self.login(unused_minutes=600)
        self.assertEqual(self.check(client), 200)

    def test_short_idle_timeout_records_the_last_use_more_often(self):
        client, session_id = self.login(unused_minutes=2)
        self.check(client)
        self.assertGreater(self.unused_seconds(session_id), 100)
        self.configure(idle_timeout_minutes=10)
        self.check(client)
        self.assertLess(self.unused_seconds(session_id), 5)

    def test_idle_session_leaves_the_snapshot_without_a_request(self):
        self.configure(idle_timeout_minutes=10)
        client, session_id = self.login(unused_minutes=11)
        app.state.session_snapshot.refresh()
        snapshot = json.loads((self.config_dir / "state" / "sessions.json").read_text())
        self.assertEqual(snapshot["sessions"], [])

    def test_only_a_persistent_session_cookie_has_max_age(self):
        def session_cookie(response) -> str:
            return next(value for value in response.headers.get_list("set-cookie") if value.startswith(settings.cookie_name))

        self.assertNotIn("Max-Age", session_cookie(self.submit(self.client())))
        self.configure(persistent_session=True, session_duration_minutes=2880)
        max_age = int(session_cookie(self.submit(self.client())).split("Max-Age=")[1].split(";")[0])
        self.assertAlmostEqual(max_age, 2880 * 60, delta=5)


class ScannerBlockTests(GatewayTestCase):
    def setUp(self):
        super().setUp()
        self.enable()

    def enable(self, **options) -> None:
        self.configure(**{"scanner_block_enabled": True, "bait_paths": ["/.env", "/info.php"], **options})

    def test_bait_path_blocks_the_whole_application(self):
        client = self.client()
        self.assertEqual(self.check(client), 302)
        self.assertEqual(self.check(client, "/info.php"), 403)
        self.assertEqual(self.check(client), 403)
        for path in ("/login", "/login/password", "/challenge", "/challenge/data"):
            self.assertEqual(client.get(path).status_code, 403, path)
        self.assertEqual(self.submit(client).status_code, 403)

    def test_bait_path_blocks_a_public_application(self):
        self.enable(policy="public")
        client = self.client()
        self.assertEqual(self.check(client), 200)
        self.assertEqual(self.check(client, "/.env"), 403)
        self.assertEqual(self.check(client), 403)

    def test_block_is_limited_to_the_application_and_the_client_and_ends(self):
        client = self.client()
        self.check(client, "/.env")
        self.assertEqual(self.check(self.client("files")), 302)
        self.assertEqual(self.check(self.client(address="203.0.113.6")), 302)
        with patch.object(scanner_block.time, "time", return_value=time.time() + 59 * 60):
            self.assertEqual(self.check(client), 403)
        with patch.object(scanner_block.time, "time", return_value=time.time() + 61 * 60):
            self.assertEqual(self.check(client), 302)

    def test_clients_with_a_session_are_not_blocked(self):
        client = self.client()
        self.submit(client)
        self.assertEqual(self.check(client, "/.env"), 200)
        self.assertEqual(self.check(self.client()), 302)

        self.check(self.client(), "/.env")
        self.assertEqual(self.check(self.client()), 403)
        self.assertEqual(self.check(client), 200)

    def test_exempt_networks_and_other_sites_do_not_block(self):
        self.enable(exempt_networks=["10.0.0.0/8"])
        exempt_client = self.client(address="10.8.0.2")
        self.assertEqual(self.check(exempt_client, "/.env"), 302)
        self.assertEqual(self.check(exempt_client), 302)

        client = self.client()
        self.assertEqual(self.check(client, "/.env", **{"sec-fetch-site": "cross-site"}), 302)
        self.assertEqual(self.check(client), 302)

    def test_only_the_exact_path_is_a_bait(self):
        for path in ("/info.php-manual", "/docs/info.php", "/info.php/extra"):
            self.assertEqual(self.check(self.client(), path), 302, path)
        for number, path in enumerate(("/INFO.PHP", "/info.php?id=1", "//info.php", "/%69nfo.php")):
            self.assertEqual(self.check(self.client(address=f"203.0.113.{20 + number}"), path), 403, path)

    def test_wildcard_includes_everything_below_the_path(self):
        self.enable(bait_paths=["/wp-admin/*", "/.env"])
        for path in ("/", "/wp-administrator", "/blog/wp-admin/install.php", "/.env/extra"):
            self.assertEqual(self.check(self.client(), path), 302, path)
        for number, path in enumerate(("/wp-admin", "/wp-admin/", "/WP-Admin/install.php?step=1", "/x/../wp-admin/a/b")):
            self.assertEqual(self.check(self.client(address=f"203.0.113.{30 + number}"), path), 403, path)

    def test_wildcard_after_a_name_includes_everything_that_starts_with_it(self):
        self.enable(bait_paths=["/.env*"])
        for path in ("/", "/api/.env", "/env", "/.en"):
            self.assertEqual(self.check(self.client(), path), 302, path)
        for number, path in enumerate(("/.env", "/.env.local", "/.ENV.staging?x=1", "/.env/extra", "/.environment")):
            self.assertEqual(self.check(self.client(address=f"203.0.113.{40 + number}"), path), 403, path)

    def test_wildcard_accepts_short_prefixes(self):
        self.enable(bait_paths=["/.*"])
        self.assertEqual(self.check(self.client(), "/login.html"), 302)
        self.assertEqual(self.check(self.client(address="203.0.113.50"), "/.htaccess"), 403)
        self.enable(bait_paths=["/*"])
        for number, path in enumerate(("/", "/anything")):
            self.assertEqual(self.check(self.client(address=f"203.0.113.{51 + number}"), path), 403, path)

    def test_reloading_the_configuration_keeps_the_block(self):
        client = self.client()
        self.check(client, "/.env")
        self.enable(session_duration_minutes=60)
        self.assertEqual(self.check(client), 403)
        self.enable(scanner_block_enabled=False)
        self.assertEqual(self.check(client), 302)


class RestrictionSnapshotTests(GatewayTestCase):
    """Restricted clients published for the WireGuard WebAdmin and the ones it releases."""

    def setUp(self):
        super().setUp()
        self.configure(
            failures_per_hour=3, scanner_block_enabled=True, bait_paths=["/info.php"],
            files={"challenge_max_number": MAX_NUMBER, "challenge_progressive": True, "attempts_per_minute": 100},
        )

    def fail(self, client: TestClient, times: int) -> None:
        for _ in range(times):
            self.submit(client, password="wrong")

    def fail_challenge(self, client: TestClient, times: int) -> None:
        for _ in range(times):
            self.verify(client, solve(client.get("/challenge/data").json()))
            self.submit(client, password="wrong")

    def published(self) -> list[dict]:
        app.state.restriction_snapshot.refresh()
        return json.loads((self.config_dir / "state" / "restrictions.json").read_text())["restrictions"]

    def release(self, release_id: str, client="203.0.113.5", application="wiki") -> None:
        self.write("released_clients.json", {"clients": [{"id": release_id, "application": application, "client": client}]})

    def test_honeypot_block_is_published_with_the_path(self):
        self.check(self.client(), "/info.php")
        restriction, = self.published()
        self.assertEqual(
            (restriction["application"], restriction["client"], restriction["reason"], restriction["path"]),
            ("wiki", "203.0.113.5", "honeypot", "/info.php"),
        )
        duration = datetime.fromisoformat(restriction["expires_at"]) - datetime.fromisoformat(restriction["started_at"])
        self.assertAlmostEqual(duration, timedelta(minutes=60), delta=timedelta(seconds=1))

    def test_client_is_published_when_it_reaches_the_hourly_limit(self):
        client = self.client()
        self.fail(client, 2)
        self.assertEqual(self.published(), [])
        self.fail(client, 1)
        restriction, = self.published()
        self.assertEqual((restriction["reason"], restriction["failures"]), ("brute_force", 3))

    def test_increased_challenge_is_published_after_the_second_failure(self):
        client = self.client("files")
        self.fail_challenge(client, 1)
        self.assertEqual(self.published(), [])
        self.fail_challenge(client, 1)
        restriction, = self.published()
        self.assertEqual(
            (restriction["reason"], restriction["multiplier"], restriction["failures"]), ("proof_of_work", 4, 2),
        )

    def test_only_the_strongest_restriction_of_a_client_is_published(self):
        client = self.client()
        self.fail(client, 3)
        self.check(client, "/info.php")
        self.assertEqual([restriction["reason"] for restriction in self.published()], ["honeypot"])

    def test_restrictions_disabled_in_the_policy_are_not_published(self):
        client = self.client()
        self.fail(client, 3)
        self.check(client, "/info.php")
        self.configure()
        self.assertEqual(self.published(), [])

    def test_release_removes_every_restriction_of_the_client(self):
        client = self.client()
        self.fail(client, 3)
        self.check(client, "/info.php")
        other_client = self.client(address="203.0.113.6")
        self.check(other_client, "/info.php")
        self.release("first")
        self.assertEqual([restriction["client"] for restriction in self.published()], ["203.0.113.6"])
        self.assertEqual(self.check(client), 302)
        self.assertNotEqual(self.submit(client, password="wrong").status_code, 429)
        self.assertEqual(self.check(other_client), 403)

    def test_release_is_applied_only_once(self):
        client = self.client()
        self.check(client, "/info.php")
        self.release("first")
        self.assertEqual(self.published(), [])
        self.check(client, "/info.php")
        self.assertEqual(len(self.published()), 1)
        self.assertEqual(self.check(client), 403)
        self.release("second")
        self.assertEqual(self.published(), [])


class SessionPageTests(GatewayTestCase):
    FIREFOX = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0"

    def session_page(self) -> str:
        client = self.client()
        client.headers["user-agent"] = self.FIREFOX
        self.submit(client)
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        return response.text

    def test_page_shows_the_session_details(self):
        self.configure(session_duration_minutes=2 * 1440 + 30)
        page = self.session_page()
        for text in ("<strong>wiki</strong>", "alice", "203.0.113.5", "Firefox on Windows", "2 d ", 'href="/"'):
            self.assertIn(text, page)

    def test_idle_timeout_is_only_shown_when_configured(self):
        self.assertNotIn("Idle timeout", self.session_page())
        self.configure(idle_timeout_minutes=90)
        self.assertIn("Ends after 1 h 30 min without use", self.session_page())

    def test_browsers_and_durations_are_described(self):
        chrome = "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
        for user_agent, description in (
            (self.FIREFOX, "Firefox on Windows"),
            (f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) {chrome}", "Chrome on Windows"),
            (f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) {chrome} Edg/140.0", "Edge on Windows"),
            (f"Mozilla/5.0 (Linux; Android 15) {chrome}", "Chrome on Android"),
            ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Version/18.0 Safari/604.1", "Safari on iPhone"),
            ("curl/8.7", "curl/8.7"),
            ("", ""),
        ):
            with self.subTest(user_agent=user_agent):
                self.assertEqual(describe_browser(user_agent), description)
        for minutes, description in (
            (-5, "less than 1 min"), (45, "45 min"), (440, "7 h 20 min"), (1440, "1 d"), (4700, "3 d 6 h"),
        ):
            with self.subTest(minutes=minutes):
                self.assertEqual(format_duration(minutes), description)


if __name__ == "__main__":
    unittest.main()
