"""Admin-reviewed key requests; raw credentials never enter persistent storage."""
from __future__ import annotations

import base64
import hashlib
import hmac
import re
import secrets
import time

from key_store import KEY_PREFIX, KeyConflict, timestamp

AGREEMENT = "2026-12-17-v1"
AGREEMENT_TEXT = (
    "Use NERO only on documents you have permission to submit. "
    "Do not share your API key. NERO processes submitted documents for analysis "
    "and does not retain them afterward. We store your email address, agreement "
    "acknowledgment, and API key usage, not submitted documents or their contents."
)
CLAIM_TTL = 24 * 60 * 60
REPLACE_DELAY = 60
EMAIL = re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}\Z")
CLAIM = re.compile(r"([a-f0-9]{16})\.([A-Za-z0-9_-]{43})\Z")


class RequestError(ValueError):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


def normalize_email(value):
    if not isinstance(value, str) or not 3 <= len(value.strip()) <= 254:
        raise RequestError(400, "Enter a valid email address.")
    value = value.strip()
    if not EMAIL.fullmatch(value):
        raise RequestError(400, "Enter a valid email address.")
    local, domain = value.rsplit("@", 1)
    if (len(local) > 64 or local.startswith(".") or local.endswith(".") or ".." in local
        or any(not 1 <= len(p) <= 63 or p.startswith("-") or p.endswith("-") for p in domain.split("."))):
        raise RequestError(400, "Enter a valid email address.")
    return local + "@" + domain.lower()


def digest(raw):
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


class KeyRequests:
    """CAS on one object atomically activates a key and consumes the claim."""
    def __init__(self, keys, pepper, now=time.time):
        self.keys, self.pepper, self.now = keys, pepper, now

    def submit(self, payload):
        if payload.get("website"):
            return  # Low-friction bot trap. Never send email from this endpoint.
        if payload.get("agreed") is not True or payload.get("agreement_version") != AGREEMENT:
            raise RequestError(400, "Read and accept the current agreement.")
        email = normalize_email(payload.get("email"))
        key_id = hmac.new(self.pepper, b"nero-request-v1\0" + email.lower().encode("ascii"),
                          "sha256").hexdigest()[:16]
        if self.keys._read(key_id) is None:
            when = timestamp()
            item = dict(id=key_id, name=email, enabled=False, requested_at=when, created_at=when,
                        agreement_version=AGREEMENT, agreed_at=when, request_state="pending")
            try:
                self.keys.objects.write(f"{KEY_PREFIX}{key_id}.json", item, 0)
            except KeyConflict:
                pass  # Duplicate concurrent requests look the same to the requester.

    @staticmethod
    def public(item):
        return {k: item.get(k) for k in ("id", "name", "request_state", "requested_at",
                                         "agreement_version", "agreed_at", "expires_at")}

    def list(self):
        out = []
        for name in self.keys.objects.names(KEY_PREFIX):
            record = self.keys._read(name.removeprefix(KEY_PREFIX).removesuffix(".json"))
            if record and record[0].get("request_state") in {"pending", "issued"}:
                out.append(self.public(record[0]))
        return sorted(out, key=lambda r: (r["requested_at"], r["id"]))

    def _raw(self, claim):
        body = base64.urlsafe_b64encode(
            hmac.digest(self.pepper, b"nero-claim-key-v1\0" + claim.encode("ascii"), "sha256")
        ).decode("ascii").rstrip("=")
        return f"nero_k1_{claim[:16]}.{body}"

    def issue(self, key_id):
        record = self.keys._read(key_id)
        if not record or record[0].get("request_state") not in {"pending", "issued"}:
            raise RequestError(404, "No unclaimed request found.")
        item, generation = record
        now = int(self.now())
        if item.get("issued_at", 0) > now - REPLACE_DELAY:
            raise RequestError(429, "Wait one minute before replacing the link.")
        claim = f"{key_id}.{secrets.token_urlsafe(32)}"
        updated = dict(item, request_state="issued", enabled=False, issued_at=now,
                       expires_at=now + CLAIM_TTL, claim_digest=digest(claim),
                       digest=digest(self._raw(claim)))
        updated.pop("mail_status", None)  # Old approved requests can be replaced without migration.
        self.keys.objects.write(f"{KEY_PREFIX}{key_id}.json", updated, generation)
        return self.public(updated), claim

    def claim(self, token):
        match = CLAIM.fullmatch(token) if isinstance(token, str) else None
        for _ in range(3):
            record = self.keys._read(match[1]) if match else None
            if not record:
                break
            item, generation = record
            if not (item.get("request_state") == "issued" and item["expires_at"] > int(self.now())
                    and hmac.compare_digest(item["claim_digest"], digest(token))):
                break
            raw = self._raw(token)
            if not hmac.compare_digest(item["digest"], digest(raw)):
                break
            updated = dict(item, request_state="claimed", enabled=True,
                           revision=secrets.token_hex(8), claimed_at=timestamp())
            updated.pop("claim_digest")
            try:
                self.keys.objects.write(f"{KEY_PREFIX}{match[1]}.json", updated, generation)
                return raw
            except KeyConflict:
                continue  # Re-check after a concurrent claim or link replacement.
        raise RequestError(410, "This link has expired, has been replaced, or was already used.")
