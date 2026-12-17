"""Request, approve, and reveal without external email or real GCS."""
import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

import app
from auth import Auth
from key_requests import AGREEMENT, CLAIM_TTL, KeyRequests, MailError, RequestError, SendGridMailer
from key_store import KeyStore
from test_keys import MemoryObjects

FORM = dict(email="Lab@example.org", agreed=True, agreement_version=AGREEMENT)


class KeyRequestTests(unittest.TestCase):
    def setUp(self):
        self.objects = MemoryObjects()
        self.keys = KeyStore(self.objects)
        self.time = 123400
        self.queue = KeyRequests(self.keys, b"fixture-keys", now=lambda: self.time)
        self.sent = Mock()
        self.queue.submit(FORM)
        self.key_id = self.queue.list()[0]["id"]

    def test_no_raw_data_or_key_before_approval_and_claim(self):
        self.queue.submit(dict(FORM, email="lab@EXAMPLE.org"))
        self.assertEqual(len(self.queue.list()), 1)
        self.assertFalse(self.keys.list_keys())
        self.assertNotIn("digest", repr(self.objects.objects))
        self.assertIsNone(self.keys.set_enabled(self.key_id, True))
        issued = self.queue.issue(self.key_id, self.sent)
        recipient, token = self.sent.call_args.args
        self.assertEqual(recipient, FORM["email"])
        self.assertEqual(issued["mail_status"], "accepted")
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
            self.queue.issue(self.key_id, self.sent)

    def test_link_expiry_resend_and_provider_failure(self):
        fail = Mock(side_effect=MailError)
        with self.assertRaises(RequestError) as cm:
            self.queue.issue(self.key_id, fail)
        self.assertEqual(cm.exception.status, 502)
        self.assertEqual(self.queue.list()[0]["mail_status"], "not_confirmed")
        failed_token = fail.call_args.args[1]
        with self.assertRaises(RequestError) as cm:
            self.queue.issue(self.key_id, self.sent)
        self.assertEqual(cm.exception.status, 429)
        self.time += 61
        self.queue.issue(self.key_id, self.sent)
        with self.assertRaises(RequestError):
            self.queue.claim(failed_token)
        live_token = self.sent.call_args.args[1]
        self.time += CLAIM_TTL
        with self.assertRaises(RequestError):
            self.queue.claim(live_token)

    def test_only_one_concurrent_reveal(self):
        self.queue.issue(self.key_id, self.sent)
        token = self.sent.call_args.args[1]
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
        send = Mock()
        with patch.multiple(app, AUTH=auth, KEY_BUCKET="test", LEGACY_ACCESS=False, REQUIRE_MODEL=False,
                            MAILER=SimpleNamespace(send=send)), patch.object(app, "key_store", return_value=store):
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
                send.assert_not_called()
                self.assertEqual(admin.post("/login", data={"admin": "1", "password":
                    credentials["NERO_ADMIN_PASSWORD"]}).status_code, 303)
                pending = admin.get("/api/admin/requests").json()["requests"][0]
                issue = "/api/admin/requests/" + pending["id"] + "/issue"
                self.assertEqual(guest.post(issue).status_code, 403)
                self.assertEqual(admin.post(issue).status_code, 200)
                _, token = send.call_args.args
                self.assertEqual(guest.get("/claim-api-key").status_code, 200)
                self.assertEqual(guest.get("/claim-api-key").status_code, 200)
                key = guest.post("/api/key-claims", json={"token": token}).json()["api_key"]
                self.assertEqual(guest.post("/api/key-claims", json={"token": token}).status_code, 410)
                self.assertEqual(guest.post("/login", data={"password": key}).status_code, 303)
                listing = admin.get("/api/admin/keys")
                self.assertIn(FORM["email"], listing.text)
                self.assertNotIn(key, listing.text)
                self.assertNotIn(token, listing.text)

    def test_sendgrid_receives_claim_not_key_and_tracking_off(self):
        mail = SendGridMailer("test-secret", "nero@example.org", "https://nero.test")
        with patch("key_requests.build_opener") as build:
            opener = build.return_value
            opener.open.return_value.__enter__.return_value.status = 202
            mail.send("lab@example.org", "sample-claim")
            req = opener.open.call_args.args[0]
            payload = json.loads(req.data)
            self.assertIn("https://nero.test/claim-api-key#sample-claim", payload["content"][0]["value"])
            self.assertNotIn("nero_k1_", repr(payload))
            self.assertFalse(payload["tracking_settings"]["click_tracking"]["enable_text"])
            self.assertEqual(req.full_url, "https://api.sendgrid.com/v3/mail/send")
