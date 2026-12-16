"""Shared-password authentication for the HTTPS Cloud Run research app."""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from dataclasses import dataclass

from fastapi.responses import HTMLResponse

COOKIE = "nero_session"
TTL = 8 * 60 * 60


@dataclass(frozen=True, repr=False)
class Auth:
    password: bytes
    signing_key: bytes
    secure: bool

    @classmethod
    def from_env(cls) -> Auth | None:
        password = os.environ.get("NERO_PASSWORD", "")
        secret = os.environ.get("NERO_SESSION_SECRET", "")
        required = os.environ.get("NERO_REQUIRE_AUTH", "0") == "1" or bool(os.environ.get("K_SERVICE"))
        if not required and not password and not secret:
            return None
        if not 1 <= len(password) <= 1024 or len(secret.encode()) < 32:
            raise RuntimeError("Set NERO_PASSWORD (nonempty, up to 1024 characters) and NERO_SESSION_SECRET (at least 32 bytes).")
        # Bind sessions to both secrets so changing either invalidates old cookies.
        key = hmac.digest(secret.encode(), b"nero-password-v1\x00" + password.encode(), "sha256")
        return cls(password.encode(), key, required or os.environ.get("NERO_SECURE_COOKIE") == "1")

    def check_password(self, candidate: str) -> bool:
        return hmac.compare_digest(hashlib.sha256(candidate.encode()).digest(),
                                   hashlib.sha256(self.password).digest())

    def issue(self, now: int | None = None) -> str:
        expiry = (int(time.time()) if now is None else now) + TTL
        payload = f"{expiry}.{secrets.token_urlsafe(24)}"
        signature = hmac.new(self.signing_key, payload.encode(), "sha256").hexdigest()
        return f"{payload}.{signature}"

    def valid(self, value: str | None, now: int | None = None) -> bool:
        if not value or len(value) > 160 or not value.isascii():
            return False
        try:
            exp, nonce, signature = value.split(".")
            expiry = int(exp)
            current = int(time.time()) if now is None else now
            if not current < expiry <= current + TTL or not nonce:
                return False
            expected = hmac.new(self.signing_key, f"{exp}.{nonce}".encode(), "sha256").hexdigest()
            return hmac.compare_digest(signature, expected)
        except ValueError:
            return False


def login_page(failed: bool = False) -> HTMLResponse:
    warning = '<p class="error" role="alert">Incorrect password. Try again.</p>' if failed else ""
    # Self-contained so that static assets remain behind authentication.
    return HTMLResponse("""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sign in · NERO</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f2;color:#172825;font:16px/1.5 system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;padding:22px}
main{background:white;border:1px solid #dfe6e1;border-radius:15px;padding:32px;max-width:420px;width:100%;box-shadow:0 10px 34px #1728250b}
.brand{color:#087b80;font-weight:800;letter-spacing:.09em;font-size:14px}
h1{font-size:29px;letter-spacing:-.04em;margin:8px 0}p{color:#60716b;margin:0 0 24px}
label{font-weight:650;font-size:14px}input{display:block;width:100%;padding:12px;border:1px solid #a8bbb3;border-radius:8px;font:inherit;margin:7px 0 16px}
button{display:block;width:100%;background:#076167;color:white;border:none;border-radius:8px;font:inherit;font-weight:650;padding:13px;cursor:pointer}
.error{background:#fff4ef;color:#943c29;border-radius:8px;padding:10px;margin:0 0 14px}
</style></head><body><main><span class="brand">NERO</span><h1>Sign in</h1>
<p>Enter the access password to analyze a PDF.</p>""" + warning + """
<form method="post" action="/login"><label for="password">Password</label>
<input type="password" id="password" name="password" required maxlength="1024" autocomplete="current-password" autofocus>
<button type="submit">Sign in</button></form></main></body></html>""",
                        status_code=401 if failed else 200)
