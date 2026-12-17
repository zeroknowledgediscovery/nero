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

from auth import Auth, COOKIE, TTL, login_page
from examples import load_examples, public_metadata, analyze_example
from engine import (HERE, ROOT, MAX_PDF_BYTES, DEFAULT_MODEL, FEATURE_COUNT,
                    FullProfileModel, InputError, analyze_pdf, binary_check)

LOG = logging.getLogger("nero.webapp")
BINARY = Path(os.getenv("NERO_BINARY", str(ROOT / "bin" / "nero_new")))
MODEL = Path(os.getenv("NERO_MODEL", str(DEFAULT_MODEL)))
TIMEOUT = int(os.getenv("NERO_LETTER_TIMEOUT", "120"))
SLOT = threading.BoundedSemaphore(1)
APP_VERSION = "1.3.0"
AUTH = Auth.from_env()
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
            raise RuntimeError("A hash-verified 99%-specificity model is required.")
    yield


app = FastAPI(title="NERO PDF analysis", version=APP_VERSION, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


@app.middleware("http")
async def protect_webapp(request: Request, call_next):
    path, method = request.url.path, request.method
    public = (path, method) in {("/login", "GET"), ("/login", "POST"), ("/api/health", "GET")}
    if AUTH is not None and not public and not AUTH.valid(request.cookies.get(COOKIE)):
        if path.startswith("/api/") or method not in {"GET", "HEAD"}:
            response = JSONResponse({"detail": "Sign in to NERO."}, status_code=401)
        else:
            response = RedirectResponse("/login", status_code=303)
    elif path == "/login" and method == "POST" and request.headers.get("sec-fetch-site") == "cross-site":
        response = JSONResponse({"detail": "Cross-site login not allowed."}, status_code=403)
    else:
        response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if AUTH is not None and AUTH.secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.get("/login", include_in_schema=False)
def login(request: Request):
    if AUTH is None or AUTH.valid(request.cookies.get(COOKIE)):
        return RedirectResponse("/", status_code=303)
    return login_page()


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
        password = parse_qs(body.decode("utf-8"), max_num_fields=4).get("password", [""])[0]
    except (ValueError, UnicodeError):
        password = ""
    if not AUTH.check_password(password):
        await asyncio.sleep(0.6)
        return login_page(failed=True)
    response = RedirectResponse("/", status_code=303)
    response.set_cookie(COOKIE, AUTH.issue(), max_age=TTL, secure=AUTH.secure,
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
            "decision_ready": decision_ok, "feature_count": FEATURE_COUNT,
            "auth_required": AUTH is not None, "max_pdf_bytes": UPLOAD_LIMIT}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(HERE / "static" / "index.html",
                        headers={"Cache-Control": "no-store"})


@app.get("/api/health", include_in_schema=False)
def health():
    # Public probe: reveal no model, calibration, or document information.
    return {"status": "ok"}


@app.get("/api/status")
def status():
    return readiness()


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
