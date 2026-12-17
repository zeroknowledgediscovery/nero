"""Shared-password authentication for the HTTPS Cloud Run research app."""
from __future__ import annotations

import hashlib
import hmac
import os
import re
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
    admin_password: bytes | None = None

    @classmethod
    def from_env(cls) -> Auth | None:
        password = os.environ.get("NERO_PASSWORD", "")
        secret = os.environ.get("NERO_SESSION_SECRET", "")
        admin = os.environ.get("NERO_ADMIN_PASSWORD", "")
        required = os.environ.get("NERO_REQUIRE_AUTH", "0") == "1" or bool(os.environ.get("K_SERVICE"))
        if not required and not password and not secret and not admin:
            return None
        if not 1 <= len(password) <= 1024 or len(secret.encode()) < 32:
            raise RuntimeError("Set NERO_PASSWORD (nonempty, up to 1024 characters) and NERO_SESSION_SECRET (at least 32 bytes).")
        # Bind sessions to both secrets so changing either invalidates old cookies.
        key = hmac.digest(secret.encode(), b"nero-password-v1\x00" + password.encode(), "sha256")
        if admin:
            if not 8 <= len(admin) <= 1024 or hmac.compare_digest(admin.encode(), password.encode()):
                raise RuntimeError("Use a separate NERO_ADMIN_PASSWORD of 8 to 1024 characters.")
            key = hmac.digest(key, b"nero-admin-v1\x00" + admin.encode(), "sha256")
        return cls(password.encode(), key, required or os.environ.get("NERO_SECURE_COOKIE") == "1",
                   admin.encode() if admin else None)

    def check_password(self, candidate: str) -> bool:
        return hmac.compare_digest(hashlib.sha256(candidate.encode()).digest(),
                                   hashlib.sha256(self.password).digest())

    def check_admin(self, candidate: str) -> bool:
        return self.admin_password is not None and hmac.compare_digest(
            hashlib.sha256(candidate.encode()).digest(), hashlib.sha256(self.admin_password).digest())

    def issue(self, now: int | None = None, *, principal: str = "legacy") -> str:
        expiry = (int(time.time()) if now is None else now) + TTL
        payload = f"{expiry}.{principal}~{secrets.token_urlsafe(24)}"
        signature = hmac.new(self.signing_key, payload.encode(), "sha256").hexdigest()
        return f"{payload}.{signature}"

    def valid(self, value: str | None, now: int | None = None) -> bool:
        return self.principal(value, now) is not None

    def principal(self, value: str | None, now: int | None = None) -> str | None:
        if not value or len(value) > 160 or not value.isascii():
            return None
        try:
            exp, nonce, signature = value.split(".")
            expiry = int(exp)
            current = int(time.time()) if now is None else now
            if not current < expiry <= current + TTL or not nonce:
                return None
            expected = hmac.new(self.signing_key, f"{exp}.{nonce}".encode(), "sha256").hexdigest()
            if not hmac.compare_digest(signature, expected):
                return None
            role, separator, random = nonce.partition("~")
            if not separator:
                return "legacy"  # previously issued cookies
            if not random:
                return None
            if role in {"admin", "legacy"} or re.fullmatch(r"key:[0-9a-f]{16}:[0-9a-f]{16}", role):
                return role
            return None
        except ValueError:
            return None


def login_page(failed: bool = False, *, keys: bool = False, admin: bool = False) -> HTMLResponse:
    warning = '<p class="error" role="alert">Incorrect password. Try again.</p>' if failed else ""
    if keys:
        label = "Admin password" if admin else "API key"
        warning = '<p class="error" role="alert">Invalid credentials. Try again.</p>' if failed else ""
        help_text = ('<p class="links"><a href="/login">Use an API key</a></p>' if admin else
                     '<p class="links"><a href="mailto:ishanu.chattopadhyay@gmail.com?subject=NERO%20API%20key%20request">Request an API key</a> · <a href="/login?admin=1">Admin sign-in</a></p>')
    else:
        label = "Password"
        help_text = ""
    # Self-contained so that static assets remain behind authentication.
    return HTMLResponse("""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sign in · NERO</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg?v=visor-blue">
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f5fb;color:#142341;font:16px/1.5 system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;padding:22px}
main{background:white;border:1px solid #d8e1f2;border-radius:15px;padding:32px;max-width:420px;width:100%;box-shadow:0 10px 34px #1423410b}
.brand{display:flex;align-items:center;gap:9px;color:#0033a0;font-weight:800;letter-spacing:.09em;font-size:14px}
.brand img{width:32px;height:32px}h1{font-size:29px;letter-spacing:-.04em;margin:8px 0}p{color:#465773;margin:0 0 24px}
label{font-weight:650;font-size:14px}input{display:block;width:100%;padding:12px;border:1px solid #9eb2d6;border-radius:8px;font:inherit;margin:7px 0 16px}
button{display:block;width:100%;background:#0033a0;color:white;border:none;border-radius:8px;font:inherit;font-weight:650;padding:13px;cursor:pointer}
.links{margin:16px 0 0;font-size:14px}.links a{color:#0033a0}.error{background:#fff4ef;color:#943c29;border-radius:8px;padding:10px;margin:0 0 14px}
</style></head><body><main><span class="brand"><img src="/favicon.svg?v=visor-blue" alt="" width="32" height="32">NERO</span><h1>Sign in</h1>
<p>Sign in to analyze a PDF.</p>""" + warning + """
<form method="post" action="/login"><label for="password">""" + label + """</label>
<input type="hidden" name="admin" value='""" + ("1" if admin else "0") + """'>
<input type="password" id="password" name="password" required maxlength="1024" autocomplete="current-password" autofocus>
<button type="submit">Sign in</button></form>""" + help_text + """</main></body></html>""",
                        status_code=401 if failed else 200)
