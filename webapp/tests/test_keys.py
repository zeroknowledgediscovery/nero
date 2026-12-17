"""Named-key lifecycle and exact per-key counting (no GCS credentials needed)."""
import copy
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

import app
from auth import Auth
from key_store import KeyConflict, KeyStorageError, KeyStore


class MemoryObjects:
    def __init__(self):
        self.objects = {}
        self.lock = threading.Lock()
        self.fail_usage = False

    def read(self, name):
        with self.lock:
            return copy.deepcopy(self.objects.get(name))

    def write(self, name, value, generation):
        with self.lock:
            if self.fail_usage and name.startswith("usage/"):
                raise KeyStorageError("simulated storage timeout")
            previous = self.objects.get(name)
            version = previous[1] if previous else 0
            if version != generation:
                raise KeyConflict("stale generation")
            self.objects[name] = copy.deepcopy(value), version + 1

    def names(self, prefix):
        with self.lock:
            return [name for name in self.objects if name.startswith(prefix)]


class StoreTests(unittest.TestCase):
    def test_admin_password_minimum(self):
        env = {"NERO_PASSWORD": "legacy", "NERO_SESSION_SECRET": "test secret" * 5}
        with patch.dict(os.environ, {**env, "NERO_ADMIN_PASSWORD": "a" * 11}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "12 to 1024"):
                Auth.from_env()
        with patch.dict(os.environ, {**env, "NERO_ADMIN_PASSWORD": "a" * 12}, clear=True):
            self.assertTrue(Auth.from_env().check_admin("a" * 12))

    def test_concurrent_usage_events_are_all_counted(self):
        objs = MemoryObjects()
        store = KeyStore(objs)
        record, raw = store.create("  Lab   1  ")
        self.assertEqual(record["name"], "Lab 1")
        self.assertNotIn(raw, repr(objs.objects))
        self.assertEqual(store.authenticate(raw)[0], record["id"])
        key_id = record["id"]
        with ThreadPoolExecutor(8) as executor:
            list(executor.map(lambda i: store.record_outcome(key_id, "pdf", "api", 200 if i < 90 else 422), range(100)))
        item = store.list_keys()[0]
        self.assertEqual((item["completed"], item["failed"], item["api_completed"]), (90, 10, 90))
        self.assertNotIn("digest", item)

    def test_disable_then_enable_invalidates_existing_signed_session(self):
        store = KeyStore(MemoryObjects())
        record, raw = store.create("A")
        key_id, old_revision = store.authenticate(raw)
        store.set_enabled(key_id, False)
        self.assertIsNone(store.authenticate(raw))
        store.set_enabled(key_id, True)
        self.assertFalse(store.session_valid(key_id, old_revision))
        self.assertTrue(store.session_valid(*store.authenticate(raw)))
        self.assertNotEqual(old_revision, store.authenticate(raw)[1])
        self.assertEqual(record["id"], key_id)


class EndpointTests(unittest.TestCase):
    def test_admin_login_key_lifecycle_browser_and_bearer(self):
        env = {"NERO_PASSWORD": "legacy for tests only",
               "NERO_ADMIN_PASSWORD": "separate admin password for tests only",
               "NERO_SESSION_SECRET": "test secret" * 5}
        with patch.dict(os.environ, env, clear=True):
            auth = Auth.from_env()
        objects = MemoryObjects()
        store = KeyStore(objects)
        with patch.multiple(app, AUTH=auth, KEY_BUCKET="test-bucket", LEGACY_ACCESS=False,
                            REQUIRE_MODEL=False), patch.object(app, "key_store", return_value=store), \
             patch.object(app, "binary_check"), patch.object(app, "get_model", return_value=SimpleNamespace(calibration={})), \
             patch.object(app, "analyze_pdf", return_value={"result": "stubbed"}), \
             patch.object(app, "analyze_example", return_value={"result": "stubbed"}):
            def client():
                return TestClient(app.app, base_url="https://nero.test", follow_redirects=False)
            with client() as admin, client() as browser, client() as api:
                sign_in = browser.get("/login")
                self.assertIn("API key", sign_in.text)
                self.assertIn("mailto:ishanu.chattopadhyay@gmail.com", sign_in.text)
                self.assertEqual(browser.post("/login", data={"password": env["NERO_PASSWORD"]}).status_code, 401)
                self.assertEqual(api.get("/api/admin/keys").status_code, 403)
                self.assertEqual(admin.post("/login", data={"admin": "1", "password": env["NERO_ADMIN_PASSWORD"]}).status_code, 303)
                self.assertTrue(admin.get("/api/status").json()["key_admin"])
                self.assertEqual(admin.post("/api/admin/keys", json={"name": "blocked"},
                                            headers={"origin": "https://unrelated.test"}).status_code, 403)
                no_name = admin.post("/api/admin/keys", json={"name": " "})
                self.assertEqual(no_name.status_code, 400)
                created = admin.post("/api/admin/keys", json={"name": "<Lab>"})
                self.assertEqual(created.status_code, 201)
                self.assertEqual(created.headers["cache-control"], "no-store")
                payload = created.json()
                key, key_id = payload["api_key"], payload["key"]["id"]
                headers = {"Authorization": "Bearer " + key}
                self.assertEqual(api.get("/api/status", headers=headers).status_code, 200)
                self.assertEqual(api.post("/api/analyze", headers=headers,
                                          files={"file": ("test.pdf", b"stub", "application/pdf")}).status_code, 200)
                self.assertEqual(api.post("/api/analyze", headers=headers).status_code, 422)
                self.assertEqual(api.get("/api/admin/keys", headers=headers).status_code, 403)
                self.assertEqual(api.get("/", headers=headers).status_code, 303)
                self.assertEqual(browser.post("/login", data={"password": key}).status_code, 303)
                self.assertFalse(browser.get("/api/status").json()["key_admin"])
                self.assertEqual(browser.get("/api/admin/keys").status_code, 403)
                self.assertEqual(browser.post("/api/examples/gutenberg/analyze").status_code, 200)
                listing = admin.get("/api/admin/keys")
                self.assertNotIn(key, listing.text)
                self.assertNotIn("digest", listing.text)
                item = listing.json()["keys"][0]
                for field, value in {"completed": 2, "failed": 1, "browser_completed": 1, "api_completed": 1}.items():
                    self.assertEqual(item[field], value)
                path = f"/api/admin/keys/{key_id}"
                self.assertEqual(admin.patch(path, json={"enabled": False}).status_code, 200)
                self.assertEqual(browser.get("/api/status").status_code, 401)
                self.assertEqual(api.get("/api/status", headers=headers).status_code, 401)
                self.assertEqual(admin.patch(path, json={"enabled": True}).status_code, 200)
                self.assertEqual(browser.get("/api/status").status_code, 401)
                self.assertEqual(api.get("/api/status", headers=headers).status_code, 200)
                objects.fail_usage = True
                self.assertEqual(api.post("/api/analyze", headers=headers,
                                          files={"file": ("test.pdf", b"stub", "application/pdf")}).status_code, 503)
