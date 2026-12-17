"""Admin-reviewed key requests; raw credentials never enter persistent storage."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from key_store import KEY_PREFIX, KeyConflict, timestamp

AGREEMENT = "2026-12-17-v1"
AGREEMENT_TEXT = (
    "Use NERO only on documents you have permission to submit. "
    "Do not share your API key. NERO processes submitted documents for analysis "
    "and does not retain them afterward. We store your email address, agreement "
    "acknowledgment, and API key usage, not submitted documents or their contents."
)
CLAIM_TTL = 24 * 60 * 60
RESEND_DELAY = 60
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
                                         "agreement_version", "agreed_at", "expires_at", "mail_status")}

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

    def issue(self, key_id, send):
        record = self.keys._read(key_id)
        if not record or record[0].get("request_state") not in {"pending", "issued"}:
            raise RequestError(404, "No unclaimed request found.")
        item, generation = record
        now = int(self.now())
        if item.get("issued_at", 0) > now - RESEND_DELAY:
            raise RequestError(429, "Wait one minute before sending another link.")
        claim = f"{key_id}.{secrets.token_urlsafe(32)}"
        updated = dict(item, request_state="issued", enabled=False, issued_at=now,
                       expires_at=now + CLAIM_TTL, claim_digest=digest(claim),
                       digest=digest(self._raw(claim)), mail_status="sending")
        name = f"{KEY_PREFIX}{key_id}.json"
        self.keys.objects.write(name, updated, generation)
        try:
            send(item["name"], claim)
            status = "accepted"
        except MailError:
            status = "not_confirmed"
        current = self.keys._read(key_id)
        if current and current[0].get("claim_digest") == updated["claim_digest"]:
            try:
                self.keys.objects.write(name, dict(current[0], mail_status=status), current[1])
            except KeyConflict:
                pass  # The recipient may already have consumed the link.
        if status != "accepted":
            raise RequestError(502, "Email delivery wasn’t confirmed. The request is saved. "
                               "Check the mail configuration, then resend after one minute.")
        return self.public(dict(updated, mail_status=status))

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
                continue  # Re-check after concurrent delivery, claim, or resend.
        raise RequestError(410, "This link has expired, has been replaced, or was already used.")


class MailError(RuntimeError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SendGridMailer:
    def __init__(self, key, sender, origin):
        parts = urlsplit(origin)
        if (parts.scheme != "https" or not parts.hostname or parts.username or parts.password
            or parts.path not in {"", "/"} or parts.query or parts.fragment
            or any(c.isspace() for c in origin)):
            raise ValueError("Set NERO_PUBLIC_ORIGIN to the full HTTPS origin (no path).")
        self.key, self.sender, self.origin = key, normalize_email(sender), origin.rstrip("/")

    @classmethod
    def from_env(cls):
        values = [os.getenv(k, "") for k in ("NERO_SENDGRID_API_KEY", "NERO_MAIL_FROM", "NERO_PUBLIC_ORIGIN")]
        return cls(*values) if all(values) else None

    def send(self, email, token):
        url = self.origin + "/claim-api-key#" + token
        body = dict(personalizations=[{"to": [{"email": email}]}],
                    **{"from": {"email": self.sender, "name": "NERO"}},
                    subject="Claim your NERO API key",
                    content=[{"type": "text/plain", "value":
                              f"Your NERO access request was approved. Open this one-time link "
                              f"within 24 hours, then click Reveal API key:\n\n{url}\n\n"
                              "If you didn’t request NERO access, ignore this email."}],
                    tracking_settings={"click_tracking": {"enable": False, "enable_text": False},
                                       "open_tracking": {"enable": False}})
        req = Request("https://api.sendgrid.com/v3/mail/send", data=json.dumps(body).encode(),
                      headers={"Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        try:
            with build_opener(NoRedirect()).open(req, timeout=10) as rsp:
                if rsp.status != 202:
                    raise MailError("Email was not accepted.")
        except Exception:
            raise MailError("Email was not accepted.") from None
