"""Named bearer keys and immutable usage events in a private GCS bucket."""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import uuid
from datetime import datetime, timezone

ID = re.compile(r"[0-9a-f]{16}\Z")
TOKEN = re.compile(r"nero_k1_([0-9a-f]{16})\.([A-Za-z0-9_-]{43})\Z")
KEY_PREFIX = "keys/"
USAGE_PREFIX = "usage/"


class KeyStorageError(RuntimeError):
    pass


class KeyConflict(KeyStorageError):
    pass


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class GCSObjects:
    def __init__(self, bucket_name):
        from google.cloud import storage
        self.bucket = storage.Client().bucket(bucket_name)

    def read(self, name):
        from google.api_core.exceptions import NotFound
        try:
            blob = self.bucket.get_blob(name, timeout=6)
            if blob is None:
                return None
            # Read the exact object generation whose metadata we observed.
            return json.loads(blob.download_as_bytes(if_generation_match=int(blob.generation), timeout=6)), int(blob.generation)
        except NotFound:
            return None
        except Exception:
            raise KeyStorageError("Could not read key storage.") from None

    def write(self, name, value, generation):
        from google.api_core.exceptions import PreconditionFailed
        try:
            self.bucket.blob(name).upload_from_string(
                json.dumps(value, separators=(",", ":")), content_type="application/json",
                if_generation_match=generation, timeout=6,
            )
        except PreconditionFailed:
            raise KeyConflict("Key storage changed; retry the request.") from None
        except Exception:
            raise KeyStorageError("Could not write key storage.") from None

    def names(self, prefix):
        try:
            return [b.name for b in self.bucket.list_blobs(prefix=prefix, timeout=6)]
        except Exception:
            raise KeyStorageError("Could not list key storage.") from None


class KeyStore:
    def __init__(self, objects):
        self.objects = objects

    def _read(self, key_id):
        return self.objects.read(f"{KEY_PREFIX}{key_id}.json") if ID.fullmatch(key_id) else None

    def create(self, name):
        if not isinstance(name, str):
            raise ValueError("Enter a name for this key.")
        name = " ".join(name.split())
        if not name or len(name) > 80 or not name.isprintable():
            raise ValueError("Enter a printable name of 1 to 80 characters.")
        key_id = secrets.token_hex(8)
        raw = f"nero_k1_{key_id}.{secrets.token_urlsafe(32)}"
        item = dict(id=key_id, name=name, enabled=True, created_at=timestamp(),
                    revision=secrets.token_hex(8), digest=hashlib.sha256(raw.encode()).hexdigest())
        self.objects.write(f"{KEY_PREFIX}{key_id}.json", item, 0)
        return self._public(item), raw

    def authenticate(self, raw):
        match = TOKEN.fullmatch(raw)
        if not match:
            return None
        record = self._read(match[1])
        digest = hashlib.sha256(raw.encode()).hexdigest()
        if record is not None:
            item, _ = record
            if item["enabled"] and hmac.compare_digest(digest, item["digest"]):
                return item["id"], item["revision"]
        return None

    def session_valid(self, key_id, revision):
        record = self._read(key_id)
        return bool(record and record[0]["enabled"] and record[0]["revision"] == revision)

    def set_enabled(self, key_id, enabled):
        if type(enabled) is not bool:
            raise ValueError("Enabled must be true or false.")
        for _ in range(4):
            record = self._read(key_id)
            if record is None:
                return None
            item, generation = record
            if item.get("request_state") in {"pending", "issued"}:
                return None  # Only successful redemption activates a requested key.
            if item["enabled"] == enabled:
                return self._public(item)
            update = dict(item, enabled=enabled, revision=secrets.token_hex(8), updated_at=timestamp())
            try:
                self.objects.write(f"{KEY_PREFIX}{key_id}.json", update, generation)
            except KeyConflict:
                continue
            return self._public(update)
        raise KeyConflict("Key status changed concurrently. Try again.")

    @staticmethod
    def _public(item):
        return {x: item[x] for x in ("id", "name", "enabled", "created_at")}

    def record_outcome(self, key_id, endpoint, channel, status):
        when = timestamp()
        outcome = "completed" if 200 <= status < 300 else "failed"
        # One immutable object is both the audit log and the counting unit.
        # No shared read-modify-write usage counter can lose concurrent increments.
        name = f"{USAGE_PREFIX}{key_id}/{when}/{channel}/{outcome}/{uuid.uuid4().hex}.json"
        self.objects.write(name, dict(timestamp=when, key_id=key_id, endpoint=endpoint,
                                      channel=channel, outcome=outcome, http_status=status), 0)

    def list_keys(self):
        by_id = {}
        for name in self.objects.names(KEY_PREFIX):
            key_id = name.removeprefix(KEY_PREFIX).removesuffix(".json")
            record = self._read(key_id)
            if record and record[0].get("request_state") not in {"pending", "issued"}:
                entry = self._public(record[0])
                entry.update(completed=0, failed=0, browser_completed=0, api_completed=0, last_used=None)
                by_id[key_id] = entry
        for name in self.objects.names(USAGE_PREFIX):
            parts = name.split("/")
            if len(parts) != 6:
                continue
            _, key_id, when, channel, outcome, _ = parts
            if key_id not in by_id or outcome not in {"completed", "failed"} or channel not in {"api", "browser"}:
                continue
            entry = by_id[key_id]
            entry[outcome] += 1
            if outcome == "completed":
                entry[f"{channel}_completed"] += 1
            entry["last_used"] = max(when, entry["last_used"] or when)
        return sorted(by_id.values(), key=lambda k: (k["name"].casefold(), k["id"]))
