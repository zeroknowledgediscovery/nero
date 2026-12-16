"""Local FastAPI server for PDF analysis. Run from webapp/ with uvicorn."""
from __future__ import annotations

import logging
import os
import subprocess
import threading
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from engine import (HERE, ROOT, MAX_PDF_BYTES, DEFAULT_MODEL, FEATURE_COUNT,
                    FullProfileModel, InputError, analyze_pdf, binary_check)

LOG = logging.getLogger("nero.webapp")
BINARY = Path(os.getenv("NERO_BINARY", str(ROOT / "bin" / "nero_new")))
MODEL = Path(os.getenv("NERO_MODEL", str(DEFAULT_MODEL)))
TIMEOUT = int(os.getenv("NERO_LETTER_TIMEOUT", "120"))
SLOT = threading.BoundedSemaphore(1)
APP_VERSION = "1.1.1"
app = FastAPI(title="NERO PDF analysis", version=APP_VERSION)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


@app.middleware("http")
async def no_stale_webapp_responses(request, call_next):
    # The HTML, assets and result schema must be updated together.
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith(("/static/", "/api/")):
        response.headers["Cache-Control"] = "no-store"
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
            "decision_ready": decision_ok, "feature_count": FEATURE_COUNT}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(HERE / "static" / "index.html",
                        headers={"Cache-Control": "no-store"})


@app.get("/api/status")
def status():
    return readiness()


@app.post("/api/analyze")
def analyze(file: UploadFile = File(...)):
    if not SLOT.acquire(blocking=False):
        file.file.close()
        raise HTTPException(429, "The estimator is busy. Wait and retry.")
    try:
        pdf = file.file.read(MAX_PDF_BYTES + 1)
        if len(pdf) > MAX_PDF_BYTES:
            raise HTTPException(413, "PDF exceeds the 40 MiB upload limit.")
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
