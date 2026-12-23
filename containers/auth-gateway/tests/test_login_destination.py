import html
import re
import unittest
from urllib.parse import parse_qs, urlsplit

import pyotp

from auth_gateway.services.resolver import build_destination, normalize_path
from test_login_security import MAX_NUMBER, TOTP_SECRET, GatewayTestCase, solve
from test_oidc_login import PREFIX, OIDCGatewayTestCase

ADDRESS = "/docs/my%20page?x=1&y=a+b%20c&u=https://other.test/?z=1"


def form_destination(response) -> str:
    return html.unescape(re.search(r'name="next" value="([^"]*)"', response.text)[1])


class DestinationTests(unittest.TestCase):
    def test_destination_is_encoded_and_never_leaves_the_application(self):
        for address, destination in (
            (ADDRESS, ADDRESS),
            ("/a%3Fb?c=%C3%A9", "/a%3Fb?c=%C3%A9"),
            ("/100%2525", "/100%2525"),
            ("/x?a=1#fragment", "/x?a=1"),
            ("//evil.test/x?a=1", "/evil.test/x?a=1"),
            ("https://evil.test/x", "/https:/evil.test/x"),
            ("/\\evil.test", "/%5Cevil.test"),
            ("/x?a=\r\nSet-Cookie: b", "/x?a=%0D%0ASet-Cookie:%20b"),
            ("", "/"),
        ):
            with self.subTest(address=address):
                self.assertEqual(build_destination(address), destination)
                # Each login step reads the destination of the previous one: neither it nor its policy can change
                self.assertEqual(build_destination(destination), destination)
                self.assertEqual(normalize_path(destination), normalize_path(address))


class PasswordDestinationTests(GatewayTestCase):
    def follow(self, client, location: str):
        """Follow the redirects of the gateway, solving the proof of work, until a form is shown."""
        while True:
            url = urlsplit(location)
            response = client.get(f"{url.path.removeprefix(PREFIX)}?{url.query}")
            if response.status_code in (302, 303):
                location = response.headers["location"]
            elif url.path == f"{PREFIX}/challenge":
                solution = solve(client.get("/challenge/data").json())
                location = client.post(
                    "/challenge/verify", data={"altcha": solution, "next": form_destination(response)}
                ).headers["location"]
            else:
                return response

    def test_password_and_totp_return_to_the_full_address(self):
        self.configure(policy="password-totp", challenge_max_number=MAX_NUMBER)
        client = self.client()
        response = client.get("/auth/check", headers={"x-forwarded-uri": ADDRESS})
        form = self.follow(client, response.headers["location"])
        # A failed attempt goes through the challenge again and must keep the address
        response = self.submit(client, password="wrong", next=form_destination(form))
        self.assertEqual(parse_qs(urlsplit(response.headers["location"]).query).keys(), {"next"})
        form = self.follow(client, response.headers["location"])
        self.assertIn("Invalid username or password.", form.text)

        response = self.submit(client, next=form_destination(form))
        form = self.follow(client, response.headers["location"])
        response = self.submit(client, "totp", token=pyotp.TOTP(TOTP_SECRET).now(), next=form_destination(form))
        self.assertEqual(response.headers["location"], ADDRESS)


class OIDCDestinationTests(OIDCGatewayTestCase):
    def test_oidc_returns_to_the_full_address(self):
        response = self.browser.get("/auth/check", headers={"x-forwarded-uri": ADDRESS})
        start = self.browser.get(response.headers["location"]).headers["location"]
        next_path = parse_qs(urlsplit(start).query)["next"][0]
        self.assertEqual(self.destination(self.login(next_path)), ADDRESS)


if __name__ == "__main__":
    unittest.main()
