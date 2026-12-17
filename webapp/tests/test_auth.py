"""Password gate/session and Cloud Run fail-closed regression tests."""
import os
import unittest
from unittest.mock import patch

from auth import Auth, COOKIE, TTL

PASSWORD = "x"  # One-character test verifies that short passwords are accepted.
SECRET = "test-session-secret-only-" + "xyz" * 16


class AuthTokenTests(unittest.TestCase):
    def test_local_optional_and_cloud_required(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(Auth.from_env())
        for options in ({"K_SERVICE": "nero"}, {"NERO_REQUIRE_AUTH": "1"},
                        {"NERO_PASSWORD": PASSWORD}, {"NERO_SESSION_SECRET": SECRET},
                        {"K_SERVICE": "nero", "NERO_PASSWORD": "", "NERO_SESSION_SECRET": SECRET}):
            with patch.dict(os.environ, options, clear=True):
                with self.assertRaises(RuntimeError):
                    Auth.from_env()

    def test_token_integrity_expiration_and_rotation(self):
        env = {"K_SERVICE": "nero", "NERO_PASSWORD": PASSWORD,
               "NERO_SESSION_SECRET": SECRET}
        with patch.dict(os.environ, env, clear=True):
            auth = Auth.from_env()
        self.assertTrue(auth.secure)
        self.assertTrue(auth.check_password(PASSWORD))
        self.assertFalse(auth.check_password("other password"))
        token = auth.issue(now=1000)
        self.assertTrue(auth.valid(token, now=1000))
        self.assertFalse(auth.valid(token, now=1000 + TTL))
        self.assertFalse(auth.valid(token[:-1] + ("0" if token[-1] != "0" else "1"), now=1000))
        self.assertFalse(auth.valid("1001.abc.é", now=1000))
        with patch.dict(os.environ, {**env, "NERO_PASSWORD": PASSWORD + "rotated"}, clear=True):
            self.assertFalse(Auth.from_env().valid(token, now=1000))


# HTTP integration tests need optional development dependency httpx.
try:
    from fastapi.testclient import TestClient
except (ImportError, RuntimeError):
    TestClient = None


@unittest.skipIf(TestClient is None, "Install requirements-dev.txt for HTTP integration tests.")
class AuthEndpointTests(unittest.TestCase):
    def test_password_gate(self):
        import app
        with patch.dict(os.environ, {"NERO_REQUIRE_AUTH": "1", "NERO_PASSWORD": PASSWORD,
                                     "NERO_SESSION_SECRET": SECRET}, clear=True):
            auth = Auth.from_env()
        with patch.object(app, "AUTH", auth), patch.object(app, "REQUIRE_MODEL", False):
            with TestClient(app.app, base_url="https://nero.test", follow_redirects=False) as client:
                health = client.get("/api/health")
                self.assertEqual(health.json(), {"status": "ok"})
                self.assertEqual(client.get("/").status_code, 303)
                self.assertEqual(client.get("/docs").status_code, 303)
                self.assertEqual(client.get("/static/app.js").status_code, 303)
                self.assertEqual(client.get("/api/status").status_code, 401)
                self.assertEqual(client.post("/api/analyze").status_code, 401)
                self.assertEqual(client.get("/api/examples").status_code, 401)
                self.assertEqual(client.post("/api/examples/gutenberg/analyze").status_code, 401)
                self.assertEqual(client.get("/login").status_code, 200)
                self.assertIn('/favicon.svg?v=visor-blue', client.get("/login").text)
                favicon = client.get("/favicon.svg")
                self.assertEqual(favicon.status_code, 200)
                self.assertEqual(favicon.headers["content-type"], "image/svg+xml")
                self.assertIn("#0033A0", favicon.text)
                self.assertEqual(client.head("/favicon.svg").status_code, 200)
                bad = client.post("/login", data={"password": "wrong"})
                self.assertEqual(bad.status_code, 401)
                self.assertNotIn("set-cookie", bad.headers)
                cross = client.post("/login", data={"password": PASSWORD},
                                    headers={"sec-fetch-site": "cross-site"})
                self.assertEqual(cross.status_code, 403)
                good = client.post("/login", data={"password": PASSWORD})
                self.assertEqual(good.status_code, 303)
                cookie = good.headers["set-cookie"].lower()
                for field in ("httponly", "secure", "samesite=strict", "max-age=28800"):
                    self.assertIn(field, cookie)
                self.assertEqual(client.get("/").status_code, 200)
                self.assertIn('/favicon.svg?v=visor-blue', client.get("/").text)
                self.assertEqual(client.get("/static/app.js?v=1.3.0").headers["cache-control"], "no-store")
                self.assertEqual(client.get("/api/examples").status_code, 200)
                status = client.get("/api/status")
                self.assertEqual(status.status_code, 200)
                self.assertTrue(status.json()["auth_required"])
                self.assertEqual(client.post("/logout").status_code, 303)
                self.assertEqual(client.get("/api/status").status_code, 401)
                self.assertNotIn(COOKIE, client.cookies)

    def test_required_model_fails_closed(self):
        import app
        from types import SimpleNamespace
        with patch.object(app, "REQUIRE_MODEL", True), patch.object(app, "binary_check"), \
             patch.object(app, "get_model", return_value=SimpleNamespace(calibration=None)):
            with self.assertRaisesRegex(RuntimeError, "model with reference calibration"):
                with TestClient(app.app):
                    pass

if __name__ == "__main__":
    unittest.main()
