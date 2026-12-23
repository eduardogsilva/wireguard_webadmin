import tempfile
import unittest
from pathlib import Path

from auth_gateway.models.auth import OIDCMethodModel, TotpMethodModel
from auth_gateway.models.runtime import RuntimeConfig
from auth_gateway.services.identity_service import is_email_allowed
from auth_gateway.services.session_service import SessionService, session_is_valid
from auth_gateway.storage.sqlite import SQLiteStorage


def oidc_method(**fields) -> OIDCMethodModel:
    return OIDCMethodModel(type="oidc", provider="https://idp.example.test", client_id="id", client_secret="secret", **fields)


class AllowedEmailTests(unittest.TestCase):
    def test_only_the_exact_email_or_domain_is_allowed(self):
        method = oidc_method(allowed_emails=["Contractor@partner.test"], allowed_domains=["Example.test"])
        for email in ("contractor@partner.test", "CONTRACTOR@PARTNER.TEST", "alice@example.test", "Alice@EXAMPLE.test"):
            self.assertTrue(is_email_allowed(method, email), email)
        for email in (
            "other@partner.test", "alice@sub.example.test", "alice@notexample.test", "alice@example.test.evil.test",
            "alice@example.test@evil.test", "example.test@evil.test", "", None,
        ):
            self.assertFalse(is_email_allowed(method, email), email)

    def test_empty_lists_refuse_everyone_unless_any_account_is_allowed(self):
        self.assertFalse(is_email_allowed(oidc_method(), "alice@example.test"))
        self.assertFalse(is_email_allowed(oidc_method(), None))
        self.assertTrue(is_email_allowed(oidc_method(allow_any_account=True), "alice@example.test"))


class RemovedAccessTests(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.service = SessionService(SQLiteStorage(Path(temp_dir.name) / "sessions.sqlite3"), 720, 10)

    def oidc_session(self, email):
        return self.service.issue_session(
            email=email, add_factors=["oidc"], metadata={"factor_methods": {"oidc": ["company"]}},
        )

    def test_removing_the_email_the_domain_or_the_method_ends_the_session(self):
        by_email = self.oidc_session("contractor@partner.test")
        by_domain = self.oidc_session("alice@example.test")

        def valid_sessions(**auth_methods):
            runtime_config = RuntimeConfig(auth_methods=auth_methods)
            return [session_is_valid(session, runtime_config) for session in (by_email, by_domain)]

        emails, domains = ["contractor@partner.test"], ["example.test"]
        self.assertEqual(valid_sessions(company=oidc_method(allowed_emails=emails, allowed_domains=domains)), [True, True])
        self.assertEqual(valid_sessions(company=oidc_method(allowed_domains=domains)), [False, True])
        self.assertEqual(valid_sessions(company=oidc_method(allowed_emails=emails)), [True, False])
        self.assertEqual(valid_sessions(other=oidc_method(allowed_emails=emails, allowed_domains=domains)), [False, False])

    def test_sessions_of_other_methods_are_kept(self):
        totp_session = self.service.issue_session(add_factors=["totp"], metadata={"factor_methods": {"totp": ["totp"]}})
        runtime_config = RuntimeConfig(auth_methods={"totp": TotpMethodModel(type="totp", totp_secret="SECRET")})
        self.assertTrue(session_is_valid(totp_session, runtime_config))


if __name__ == "__main__":
    unittest.main()
