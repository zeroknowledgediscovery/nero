"""Local FastAPI server for PDF analysis. Run from webapp/ with uvicorn."""
from __future__ import annotations

import asyncio
import logging
import os
import subprocess
import threading
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from urllib.parse import urlsplit

from auth import Auth, COOKIE, TTL, login_page
from calibration import DECISION_THRESHOLD
from key_store import GCSObjects, KeyStore, KeyStorageError, KeyConflict
from examples import load_examples, public_metadata, analyze_example
from engine import (HERE, ROOT, MAX_PDF_BYTES, DEFAULT_MODEL, FEATURE_COUNT,
                    FullProfileModel, InputError, analyze_pdf, binary_check)

LOG = logging.getLogger("nero.webapp")
BINARY = Path(os.getenv("NERO_BINARY", str(ROOT / "bin" / "nero_new")))
MODEL = Path(os.getenv("NERO_MODEL", str(DEFAULT_MODEL)))
TIMEOUT = int(os.getenv("NERO_LETTER_TIMEOUT", "120"))
SLOT = threading.BoundedSemaphore(1)
APP_VERSION = "1.4.6"
AUTH = Auth.from_env()
KEY_BUCKET = os.getenv("NERO_KEY_BUCKET", "")
if KEY_BUCKET and (AUTH is None or AUTH.admin_password is None):
    raise RuntimeError("Named keys require a separate NERO_ADMIN_PASSWORD.")
LEGACY_ACCESS = not KEY_BUCKET or os.getenv("NERO_ALLOW_LEGACY") == "1"


@lru_cache(maxsize=1)
def key_store():
    if not KEY_BUCKET:
        return None
    try:
        return KeyStore(GCSObjects(KEY_BUCKET))
    except Exception:
        raise KeyStorageError("Named-key storage is unavailable.") from None

REQUIRE_MODEL = os.getenv("NERO_REQUIRE_CALIBRATED_MODEL", "0") == "1" or bool(os.getenv("K_SERVICE"))
UPLOAD_LIMIT = int(os.getenv("NERO_MAX_PDF_MIB", str(MAX_PDF_BYTES // (1024 * 1024)))) * 1024 * 1024
if not 0 < UPLOAD_LIMIT <= MAX_PDF_BYTES:
    raise RuntimeError("NERO_MAX_PDF_MIB must be between 1 and 40.")


@asynccontextmanager
async def lifespan(_app):
    # Never accept cloud traffic with an absent or uncalibrated classifier.
    if REQUIRE_MODEL:
        load_examples()
        binary_check(BINARY)
        if get_model().calibration is None:
            raise RuntimeError("A hash-verified model with reference calibration is required.")
    yield


app = FastAPI(title="NERO PDF analysis", version=APP_VERSION, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


async def resolve_principal(request):
    authorization = request.headers.get("authorization")
    if authorization is not None:
        if not request.url.path.startswith("/api/") or len(authorization) > 150:
            return None
        scheme, _, raw = authorization.partition(" ")
        if scheme.lower() != "bearer":
            return None
        store = key_store()
        match = await run_in_threadpool(store.authenticate, raw) if store else None
        if match:
            request.state.key_channel = "api"
            return "key:" + ":".join(match)
        return None
    if AUTH is None:
        return "local"
    principal = AUTH.principal(request.cookies.get(COOKIE))
    if principal == "admin":
        return principal if AUTH.admin_password else None
    if principal == "legacy":
        return principal if LEGACY_ACCESS else None
    if principal and principal.startswith("key:"):
        _, key_id, revision = principal.split(":")
        store = key_store()
        if store and await run_in_threadpool(store.session_valid, key_id, revision):
            request.state.key_channel = "browser"
            return principal
    return None


@app.middleware("http")
async def protect_webapp(request: Request, call_next):
    path, method = request.url.path, request.method
    public = (path, method) in {("/login", "GET"), ("/login", "POST"), ("/api/health", "GET"), ("/logout", "POST"),
                               ("/favicon.svg", "GET"), ("/favicon.svg", "HEAD")}
    try:
        principal = None if public else await resolve_principal(request)
        request.state.principal = principal
        if method in {"POST", "PUT", "PATCH", "DELETE"} and request.headers.get("sec-fetch-site") == "cross-site":
            response = JSONResponse({"detail": "Cross-site request not allowed."}, status_code=403)
        elif path.startswith("/api/admin/") and principal != "admin":
            response = JSONResponse({"detail": "Admin sign-in required."}, status_code=403)
        elif path.startswith("/api/admin/") and method != "GET" and (
            (origin := request.headers.get("origin")) is not None and
            urlsplit(origin).netloc.lower() != request.headers.get("host", "").lower()
        ):
            response = JSONResponse({"detail": "Cross-origin admin request not allowed."}, status_code=403)
        elif not public and principal is None:
            if path.startswith("/api/") or method not in {"GET", "HEAD"}:
                response = JSONResponse({"detail": "Sign in to NERO."}, status_code=401)
            else:
                response = RedirectResponse("/login", status_code=303)
        else:
            response = await call_next(request)
            is_pdf = path == "/api/analyze"
            is_example = path.startswith("/api/examples/") and path.endswith("/analyze")
            if principal and principal.startswith("key:") and method == "POST" and (is_pdf or is_example):
                store = key_store()
                await run_in_threadpool(
                    store.record_outcome, principal.split(":")[1], "pdf" if is_pdf else "example",
                    request.state.key_channel, response.status_code,
                )
    except KeyConflict:
        response = JSONResponse({"detail": "The key changed. Refresh and retry."}, status_code=409)
    except KeyStorageError:
        LOG.warning("Named-key storage operation failed")
        response = JSONResponse({"detail": "Key or usage storage unavailable. Try again."}, status_code=503)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if AUTH is not None and AUTH.secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.get("/login", include_in_schema=False)
async def login(request: Request, admin: bool = False):
    if AUTH is None or (not admin and await resolve_principal(request)):
        return RedirectResponse("/", status_code=303)
    return login_page(keys=bool(KEY_BUCKET), admin=admin and bool(KEY_BUCKET))


@app.post("/login", include_in_schema=False)
async def sign_in(request: Request):
    if AUTH is None:
        return RedirectResponse("/", status_code=303)
    # The form is intentionally small and URL-encoded; do not parse multipart uploads here.
    if request.headers.get("content-type", "").split(";")[0].lower() != "application/x-www-form-urlencoded":
        return JSONResponse({"detail": "Invalid login form."}, status_code=400)
    from urllib.parse import parse_qs
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > 8192:
            return JSONResponse({"detail": "Login form too large."}, status_code=413)
    try:
        fields = parse_qs(body.decode("utf-8"), max_num_fields=4)
        credential = fields.get("password", [""])[0]
        admin = fields.get("admin", ["0"])[0] == "1"
    except (ValueError, UnicodeError):
        credential, admin = "", False
    principal = None
    if 0 < len(credential) <= 1024:
        if admin:
            if AUTH.check_admin(credential):
                principal = "admin"
        else:
            store = key_store()
            match = await run_in_threadpool(store.authenticate, credential) if store else None
            if match:
                principal = "key:" + ":".join(match)
            elif LEGACY_ACCESS and AUTH.check_password(credential):
                principal = "legacy"
    if principal is None:
        await asyncio.sleep(0.6)
        return login_page(failed=True, keys=bool(KEY_BUCKET), admin=admin and bool(KEY_BUCKET))
    response = RedirectResponse("/", status_code=303)
    response.set_cookie(COOKIE, AUTH.issue(principal=principal), max_age=TTL, secure=AUTH.secure,
                        httponly=True, samesite="strict", path="/")
    return response


@app.post("/logout", include_in_schema=False)
def logout():
    response = RedirectResponse("/login" if AUTH is not None else "/", status_code=303)
    response.delete_cookie(COOKIE, path="/", secure=AUTH.secure if AUTH else False,
                           httponly=True, samesite="strict")
    return response


@lru_cache(maxsize=1)
def get_model() -> FullProfileModel:
    return FullProfileModel(MODEL)


def readiness():
    binary_ok, model_ok, decision_ok = False, False, False
    try:
        binary_check(BINARY)
        binary_ok = True
    except (OSError, RuntimeError):
        pass
    try:
        model = get_model()
        model_ok = True
        decision_ok = model.calibration is not None
    except Exception:
        # No fallback classifier or fabricated probabilities.
        pass
    return {"app_version": APP_VERSION, "binary_ready": binary_ok, "classifier_ready": model_ok,
            "decision_ready": decision_ok, "decision_threshold": DECISION_THRESHOLD if decision_ok else None,
            "feature_count": FEATURE_COUNT,
            "auth_required": AUTH is not None, "max_pdf_bytes": UPLOAD_LIMIT}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(HERE / "static" / "index.html",
                        headers={"Cache-Control": "no-store"})


@app.api_route("/favicon.svg", methods=["GET", "HEAD"], include_in_schema=False)
def favicon():
    return FileResponse(HERE / "static" / "nero-visor.svg", media_type="image/svg+xml")


@app.get("/api/health", include_in_schema=False)
def health():
    # Public probe: reveal no model, calibration, or document information.
    return {"status": "ok"}


@app.get("/api/status")
def status(request: Request):
    return dict(readiness(), key_admin=bool(KEY_BUCKET) and request.state.principal == "admin")


def admin_store():
    store = key_store()
    if store is None:
        raise HTTPException(404, "Named keys are not configured.")
    return store


async def admin_body(request: Request):
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        raise HTTPException(415, "Send a JSON request.")
    import json
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > 4096:
            raise HTTPException(413, "Request too large.")
    try:
        payload = json.loads(body)
    except (ValueError, UnicodeError) as exc:
        raise HTTPException(400, "Invalid JSON.") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Expected a JSON object.")
    return payload


@app.get("/api/admin/keys", include_in_schema=False)
def admin_list_keys():
    return {"keys": admin_store().list_keys()}


@app.post("/api/admin/keys", status_code=201, include_in_schema=False)
async def admin_create_key(request: Request):
    payload = await admin_body(request)
    try:
        record, token = await run_in_threadpool(admin_store().create, payload.get("name"))
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"key": record, "api_key": token}


@app.patch("/api/admin/keys/{key_id}", include_in_schema=False)
async def admin_set_key(key_id: str, request: Request):
    payload = await admin_body(request)
    try:
        record = await run_in_threadpool(admin_store().set_enabled, key_id, payload.get("enabled"))
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if record is None:
        raise HTTPException(404, "Unknown key.")
    return {"key": record}



@app.post("/api/analyze")
def analyze(file: UploadFile = File(...)):
    if not SLOT.acquire(blocking=False):
        file.file.close()
        raise HTTPException(429, "The estimator is busy. Wait and retry.")
    try:
        pdf = file.file.read(UPLOAD_LIMIT + 1)
        if len(pdf) > UPLOAD_LIMIT:
            raise HTTPException(413, f"PDF exceeds the {UPLOAD_LIMIT // (1024 * 1024)} MiB upload limit.")
        try:
            binary = binary_check(BINARY)
        except (OSError, RuntimeError):
            raise HTTPException(503, "Frozen NERO executable unavailable or hash mismatch.")
        try:
            model = get_model()
        except (ImportError, FileNotFoundError):
            model = None
        except Exception:
            LOG.exception("Model validation failed")
            raise HTTPException(503, "Classifier artifact failed validation. Check the server model and metadata.")
        return analyze_pdf(pdf, binary, model, timeout=TIMEOUT)
    except InputError as exc:
        raise HTTPException(422, str(exc)) from exc
    except subprocess.TimeoutExpired as exc:
        raise HTTPException(504, "NERO inference timed out.") from exc
    except HTTPException:
        raise
    except Exception as exc:
        LOG.exception("NERO analysis failed")
        raise HTTPException(500, "NERO analysis failed. Check server logs.") from exc
    finally:
        file.file.close()
        SLOT.release()


@app.get("/api/examples")
def examples():
    """List the four fixed research-cohort examples (no scores or raw text)."""
    try:
        return {"examples": [public_metadata(e) for e in load_examples().values()]}
    except (OSError, ValueError) as exc:
        LOG.exception("Example bundle validation failed")
        raise HTTPException(503, "Archived examples are unavailable.") from exc


@app.post("/api/examples/{example_id}/analyze")
def example_analysis(example_id: str):
    """Replay real archived profiles with the live deployment classifier."""
    if not SLOT.acquire(blocking=False):
        raise HTTPException(429, "The estimator is busy. Wait and retry.")
    try:
        if example_id not in load_examples():
            raise HTTPException(404, "Unknown example.")
        try:
            model = get_model()
        except (ImportError, FileNotFoundError):
            model = None
        return analyze_example(example_id, model)
    except HTTPException:
        raise
    except Exception as exc:
        LOG.exception("Example analysis failed")
        raise HTTPException(503, "Archived example or classifier failed validation.") from exc
    finally:
        SLOT.release()
