"""Request, approve, and reveal without external email or real GCS."""
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from fastapi.testclient import TestClient

import app
from auth import Auth
from key_requests import AGREEMENT, CLAIM_TTL, KeyRequests, RequestError
from key_store import KeyStore
from test_keys import MemoryObjects

FORM = dict(email="Lab@example.org", agreed=True, agreement_version=AGREEMENT)


class KeyRequestTests(unittest.TestCase):
    def setUp(self):
        self.objects = MemoryObjects()
        self.keys = KeyStore(self.objects)
        self.time = 123400
        self.queue = KeyRequests(self.keys, b"fixture-keys", now=lambda: self.time)
        self.queue.submit(FORM)
        self.key_id = self.queue.list()[0]["id"]

    def test_no_raw_data_or_key_before_approval_and_claim(self):
        self.queue.submit(dict(FORM, email="lab@EXAMPLE.org"))
        self.assertEqual(len(self.queue.list()), 1)
        self.assertFalse(self.keys.list_keys())
        self.assertNotIn("digest", repr(self.objects.objects))
        self.assertIsNone(self.keys.set_enabled(self.key_id, True))
        issued, token = self.queue.issue(self.key_id)
        self.assertEqual(issued["name"], FORM["email"])
        self.assertEqual(issued["request_state"], "issued")
        self.assertNotIn("claim_digest", issued)
        self.assertNotIn(token, repr(self.objects.objects))
        self.assertIsNone(self.keys.authenticate(self.queue._raw(token)))
        self.assertIsNone(self.keys.set_enabled(self.key_id, True))
        key = self.queue.claim(token)
        self.assertNotIn(key, repr(self.objects.objects))
        self.assertEqual(self.keys.authenticate(key)[0], self.key_id)
        self.assertEqual(self.keys.list_keys()[0]["name"], FORM["email"])
        self.assertFalse(self.queue.list())
        with self.assertRaises(RequestError):
            self.queue.claim(token)
        with self.assertRaises(RequestError):
            self.queue.issue(self.key_id)

    def test_link_expiry_and_replacement(self):
        _, old_token = self.queue.issue(self.key_id)
        with self.assertRaises(RequestError) as cm:
            self.queue.issue(self.key_id)
        self.assertEqual(cm.exception.status, 429)
        self.time += 61
        _, live_token = self.queue.issue(self.key_id)
        with self.assertRaises(RequestError):
            self.queue.claim(old_token)
        self.time += CLAIM_TTL
        with self.assertRaises(RequestError):
            self.queue.claim(live_token)

    def test_only_one_concurrent_reveal(self):
        _, token = self.queue.issue(self.key_id)
        def claim(_):
            try:
                return self.queue.claim(token)
            except RequestError:
                return None
        with ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(x is not None for x in pool.map(claim, range(8))), 1)

    def test_invalid_or_unagreed_form(self):
        for fields in (dict(agreed=False), dict(email="a@bad..example.org"), dict(agreement_version="old")):
            with self.assertRaises(RequestError):
                self.queue.submit(dict(FORM, **fields))
        self.queue.submit(dict(FORM, email="trap@example.org", website="bot"))
        self.assertEqual(len(self.queue.list()), 1)


class RequestEndpoints(unittest.TestCase):
    def test_browser_entry_and_admin_gate(self):
        credentials = {"NERO_PASSWORD": "legacy",
                       "NERO_ADMIN_PASSWORD": "secure-only-for-test",
                       "NERO_SESSION_SECRET": "fixture signing material " * 2}
        with patch.dict(os.environ, credentials):
            auth = Auth.from_env()
        store = KeyStore(MemoryObjects())
        with patch.multiple(app, AUTH=auth, KEY_BUCKET="test", LEGACY_ACCESS=False, REQUIRE_MODEL=False), \
             patch.object(app, "key_store", return_value=store):
            with TestClient(app.app, base_url="https://nero.test", follow_redirects=False) as guest, \
                 TestClient(app.app, base_url="https://nero.test", follow_redirects=False) as admin:
                self.assertIn('href="/request-api-key"', guest.get("/login").text)
                form_page = guest.get("/request-api-key")
                self.assertIn("does not retain them afterward", form_page.text)
                self.assertIn("frame-ancestors 'none'", form_page.headers["content-security-policy"])
                self.assertEqual(guest.get("/key-access.js").status_code, 200)
                self.assertEqual(guest.get("/api/admin/requests").status_code, 403)
                self.assertEqual(guest.post("/api/key-requests", json=FORM,
                                           headers={"origin": "https://elsewhere.test"}).status_code, 403)
                self.assertEqual(guest.post("/api/key-requests", json=FORM).status_code, 202)
                self.assertFalse(store.list_keys())
                self.assertNotIn("claim_digest", repr(store.objects.objects))
                self.assertEqual(admin.post("/login", data={"admin": "1", "password":
                    credentials["NERO_ADMIN_PASSWORD"]}).status_code, 303)
                pending = admin.get("/api/admin/requests").json()["requests"][0]
                issue = "/api/admin/requests/" + pending["id"] + "/issue"
                self.assertEqual(guest.post(issue).status_code, 403)
                issued = admin.post(issue)
                self.assertEqual(issued.status_code, 200)
                self.assertEqual(issued.headers["cache-control"], "no-store")
                path = issued.json()["claim_path"]
                self.assertTrue(path.startswith("/claim-api-key#"))
                token = path.split("#")[1]
                self.assertNotIn(token, admin.get("/api/admin/requests").text)
                self.assertNotIn(token, repr(store.objects.objects))
                self.assertFalse(store.list_keys())
                self.assertEqual(guest.get("/claim-api-key").status_code, 200)
                self.assertEqual(guest.get("/claim-api-key").status_code, 200)
                key = guest.post("/api/key-claims", json={"token": token}).json()["api_key"]
                self.assertEqual(guest.post("/api/key-claims", json={"token": token}).status_code, 410)
                self.assertEqual(guest.post("/login", data={"password": key}).status_code, 303)
                listing = admin.get("/api/admin/keys")
                self.assertIn(FORM["email"], listing.text)
                self.assertNotIn(key, listing.text)
                self.assertNotIn(token, listing.text)
