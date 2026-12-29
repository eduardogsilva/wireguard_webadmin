import json
import unittest
from datetime import UTC, datetime, timedelta

from auth_gateway.models.auth import EmailCodeMethodModel, IPRuleModel
from auth_gateway.services.identity_service import is_email_allowed
from auth_gateway.services.policy_engine import evaluate_ip_rules
from test_login_security import GatewayTestCase

PAST = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
FUTURE = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
# Fields of an entry and whether it can be used now
PERIODS = (
    ({}, True),
    ({"valid_from": PAST, "valid_to": FUTURE}, True),
    ({"enabled": False}, False),
    ({"valid_from": FUTURE}, False),
    ({"valid_to": PAST}, False),
    ({"enabled": False, "valid_from": PAST, "valid_to": FUTURE}, False),
)


class UserPeriodTests(GatewayTestCase):
    def set_period(self, period):
        policies = json.loads((self.config_dir / "auth_policies.json").read_text())
        user = policies["users"]["alice"]
        policies["users"]["alice"] = {"password_hash": user["password_hash"], **period}
        self.write("auth_policies.json", policies)

    def test_user_logs_in_and_keeps_the_session_only_while_available(self):
        for period, is_available in PERIODS:
            with self.subTest(period=period):
                self.set_period({})
                logged_in = self.client()
                self.submit(logged_in)
                self.assertEqual(self.check(logged_in), 200)

                self.set_period(period)
                self.assertEqual(self.check(logged_in), 200 if is_available else 302)
                new_client = self.client()
                self.assertEqual(self.submit(new_client).status_code, 303 if is_available else 403)
                self.assertEqual(self.check(new_client), 200 if is_available else 302)


class IdentityPeriodTests(unittest.TestCase):
    def is_allowed(self, emails=(), domains=()):
        method = EmailCodeMethodModel(type="email_code", allowed_emails=list(emails), allowed_domains=list(domains))
        return is_email_allowed(method, "alice@example.test")

    def test_emails_and_domains_are_only_allowed_while_available(self):
        for period, is_available in PERIODS:
            with self.subTest(period=period):
                self.assertEqual(self.is_allowed(emails=[{"value": "alice@example.test", **period}]), is_available)
                self.assertEqual(self.is_allowed(domains=[{"value": "example.test", **period}]), is_available)

    def test_email_takes_precedence_over_its_domain(self):
        disabled_email = {"value": "Alice@example.test", "enabled": False}
        disabled_domain = {"value": "example.test", "enabled": False}
        self.assertFalse(self.is_allowed([disabled_email], ["example.test"]))
        self.assertTrue(self.is_allowed(["alice@example.test"], [disabled_domain]))
        self.assertTrue(self.is_allowed([{**disabled_email, "value": "bob@example.test"}], ["example.test"]))


class IPRulePeriodTests(unittest.TestCase):
    def test_most_specific_available_rule_decides(self):
        network = {"address": "10.0.0.0", "prefix_length": 24}
        client = {"address": "10.0.0.5"}
        for rules, is_allowed in (
            ([{**network, "action": "allow"}, {**client, "action": "deny"}], False),
            ([{**client, "action": "deny"}, {**network, "action": "allow"}], False),
            ([{**network, "action": "deny"}, {**client, "action": "allow"}], True),
            ([{**client, "action": "allow"}, {**client, "prefix_length": 32, "action": "deny"}], False),
            ([{**network, "action": "allow"}, {**client, "action": "deny", "valid_to": PAST}], True),
            ([{**network, "action": "allow", "enabled": False}], False),
            ([{"address": "fd00::", "prefix_length": 64, "action": "allow"}], False),
        ):
            with self.subTest(rules=rules):
                self.assertEqual(evaluate_ip_rules("10.0.0.5", [IPRuleModel(**rule) for rule in rules]), is_allowed)


if __name__ == "__main__":
    unittest.main()
