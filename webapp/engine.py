"""NERO manuscript inference: shared 80k crop, strict Q02, full NB012 profile."""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOWER_TAIL = ROOT / "entropy_calibration" / "lower_tail"
sys.path.insert(0, str(LOWER_TAIL))
# Share the actual manuscript routines rather than implement alternative estimates.
from run import LETTERS, METHODS, aggregate, call, normalize_input, binary_check
from common import BINARY_SHA
from notebook012_features import profile_features
from calibration import validate_calibration, predict_class, validate_score_tails, score_predictive_value, decision_operating_point

WINDOW = 80_000
SEED = 20261211
N_CUTOFFS = 41
MODEL_NAME = "notebook012_all_letters"
FEATURE_COUNT = 5599
# Ordered column names from the archived 2026-12-15 grouped CV feature manifest.
FEATURE_SHA = "d49eecdc7a5aacf96e600a7d82c658243adb635290445ea62767271c6f6b8af2"
MAX_PDF_BYTES = 40 * 1024 * 1024
MAX_PAGES = 1000
MAX_EXTRACTED_CHARS = 10_000_000
DEFAULT_MODEL = HERE / "models" / "full_profile_99sp.txt"


class InputError(ValueError):
    """A user-correctable input error."""


class IncompleteProfile(ValueError):
    """The strict 26-letter condition was not satisfied."""


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def feature_sha(names: list[str]) -> str:
    return sha256(("\n".join(names) + "\n").encode())


def feature_vector(profiles: dict) -> tuple[np.ndarray, list[str], dict]:
    """Exactly the notebook012_all_letters feature order used by train_all_letters.py."""
    if set(profiles) != set(LETTERS):
        raise ValueError("expected all 26 letter profiles")
    for letter in LETTERS:
        values = profiles[letter]
        if len(values) != N_CUTOFFS or any(
            v is not None and (not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0)
            for v in values
        ):
            raise ValueError(f"invalid 41-cutoff profile for {letter}")
    agg = aggregate(profiles, "q")
    if agg["valid_letters"] != len(LETTERS):
        raise IncompleteProfile("Not all 26 letters have a positive finite estimate.")
    # These five summaries, four differences and 52 indicators precede the
    # 26 x 213 Notebook-012 derived features. Zero values remain observed zeros.
    vals = [float(agg[k]) for k in METHODS]
    common = vals + [vals[1] - vals[0], vals[2] - vals[1],
                     vals[4] - vals[0], vals[3] - vals[1]]
    names = list(METHODS) + ["q02_minus_min", "q05_minus_q02",
                             "fixed_minus_min", "median_minus_q02"]
    for rank in ("rank1", "rank2"):
        common.extend(float(agg[rank] == c) for c in LETTERS)
        names.extend(f"{rank}_{c}" for c in LETTERS)
    for letter in LETTERS:
        derived = profile_features(np.asarray(profiles[letter], dtype=float))
        common.extend(derived.values())
        names.extend(f"nb012_{letter}_{k}" for k in derived)
    if len(common) != FEATURE_COUNT or feature_sha(names) != FEATURE_SHA:
        raise RuntimeError("Full-profile feature schema differs from the archived paper model.")
    return np.asarray(common, dtype=np.float32), names, agg


def extract_pdf(pdf: bytes) -> tuple[str, int]:
    """Historical arXiv recovery convention: PyMuPDF page.get_text(), newline join."""
    if not pdf or len(pdf) > MAX_PDF_BYTES:
        raise InputError("Upload a PDF no larger than 40 MiB.")
    if b"%PDF-" not in pdf[:1024]:
        raise InputError("The uploaded file is not a PDF.")
    import fitz
    try:
        with fitz.open(stream=pdf, filetype="pdf") as doc:
            if doc.needs_pass:
                raise InputError("Password-protected PDFs are not supported.")
            pages = len(doc)
            if pages == 0 or pages > MAX_PAGES:
                raise InputError(f"PDF must have 1–{MAX_PAGES} pages.")
            chunks = []
            size = 0
            for page in doc:
                chunk = page.get_text()
                size += len(chunk)
                if size > MAX_EXTRACTED_CHARS:
                    raise InputError("Extracted text exceeds the server's size limit.")
                chunks.append(chunk)
    except InputError:
        raise
    except (RuntimeError, ValueError, OSError) as exc:
        raise InputError("Unable to extract text from this PDF.") from exc
    return "\n".join(chunks), pages


def choose_window(normalized: bytes, crop_key: str | None = None) -> tuple[bytes, int, str]:
    """Same shared-window random stream as lower_tail/run.py (seed 20261211).

    An uploaded PDF has no archive document ID: use the normalized-text hash
    as its stable crop key, or the original crop_key for exact archive replay.
    """
    if not normalized:
        raise InputError("No English letters were extracted. Scanned PDFs require OCR first.")
    if not set(normalized) <= set(b" abcdefghijklmnopqrstuvwxyz"):
        raise ValueError("expected manuscript-normalized ASCII text")
    if not any(c != 32 for c in normalized):
        raise InputError("No English letters were extracted.")
    key = crop_key or sha256(normalized)
    n = min(WINDOW, len(normalized))
    rng = random.Random(f"nero-lower-tail-v1:{SEED}:{key}")
    start = int(rng.random() * (len(normalized) - n + 1))
    return normalized[start:start + n], start, key


def score_window(window: bytes, binary: Path, timeout: int = 120) -> dict:
    """Call the frozen paper executable once per supported letter, cuts 0..40."""
    binary = binary_check(binary)
    profiles = {a: [None] * N_CUTOFFS for a in LETTERS}
    with tempfile.TemporaryDirectory(prefix="nero-web-") as td:
        inp = Path(td) / "input.txt"
        dst = Path(td) / "output.json"
        inp.write_bytes(window)
        for a in LETTERS:
            # Exactly the paper's support test: final symbol has no successor.
            if window[:-1].count(a.encode()):
                profiles[a] = call(binary, inp, dst, a, 40, timeout)
    return profiles


class FullProfileModel:
    """Load a locally trusted, hash-checked LightGBM deployment artifact."""
    def __init__(self, path: Path):
        import lightgbm as lgb
        self.path = Path(path)
        self.metadata = json.loads(self.path.with_suffix(".json").read_text())
        meta = self.metadata
        if (meta.get("model_name") != MODEL_NAME or meta.get("feature_count") != FEATURE_COUNT
                or meta.get("feature_sha256") != FEATURE_SHA
                or meta.get("binary_sha256") != BINARY_SHA
                or meta.get("positive_label") != 1
                or meta.get("model_sha256") != sha256(self.path.read_bytes())):
            raise ValueError("Model artifact or metadata does not match the NERO paper protocol.")
        self.calibration = (validate_calibration(meta["calibration"])
                            if "calibration" in meta else None)
        self.score_tails = (validate_score_tails(meta["score_predictive_values"], self.calibration)
                            if "score_predictive_values" in meta else None)
        self.booster = lgb.Booster(model_file=str(self.path))
        if self.booster.num_feature() != FEATURE_COUNT:
            raise ValueError("Model does not have the expected 5,599 features.")

    def predict(self, vector: np.ndarray) -> float:
        if vector.shape != (FEATURE_COUNT,):
            raise ValueError("Incorrect feature vector length.")
        score = float(self.booster.predict(vector.reshape(1, -1), num_threads=1)[0])
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError("Classifier returned an invalid score.")
        return score


def analyze_pdf(pdf: bytes, binary: Path, model: FullProfileModel | None = None,
                *, crop_key: str | None = None, timeout: int = 120) -> dict:
    text, pages = extract_pdf(pdf)
    # Archive English normalization removes all non-a-z/whitespace, lowercases,
    # strips punctuation/digits and collapses whitespace. Do not fold accents.
    normalized = normalize_input(text.encode("utf-8"), "arxiv_text")
    window, start, key = choose_window(normalized, crop_key)
    profiles = score_window(window, binary, timeout)
    return result_from_profiles(profiles, model, {
        "normalized_length": len(normalized), "window_length": len(window),
        "window_start": start, "crop_key": key, "crop_seed": SEED,
        "pages": pages, "pdf_sha256": sha256(pdf),
        "normalized_sha256": sha256(normalized), "window_sha256": sha256(window),
    })


def result_from_profiles(profiles: dict, model: FullProfileModel | None,
                         provenance: dict) -> dict:
    """Identical Q02, feature extraction and current-model scoring for every source."""
    agg = aggregate(profiles, "q")
    result = {
        "q02": agg["q02"], "classifier_score": None,
        "classifier_status": "incomplete_profile",
        "decision": None, "decision_status": "incomplete_profile",
        "decision_threshold": None, "calibration": None, "operating_point": None, "predictive_value": None,
        "feature_count": FEATURE_COUNT,
        **provenance,
        "binary_sha256": BINARY_SHA, "valid_letters": agg["valid_letters"],
        "letter_medians": agg["letter_medians"], "rank1": agg["rank1"],
        "rank2": agg["rank2"], "profiles": profiles,
        "warnings": [],
    }
    if result["window_length"] < WINDOW:
        result["warnings"].append(
            f"Short passage: {result['window_length']:,} normalized characters. "
            "The manuscript also scored shorter texts, but estimates are length-sensitive."
        )
    if agg["valid_letters"] < len(LETTERS):
        missing = [c for c in LETTERS if c not in agg["letter_medians"]]
        result["warnings"].append(
            "Strict Q02 and the classifier require positive finite estimates for all 26 "
            f"letters. Missing or unsupported: {', '.join(missing)}."
        )
        return result
    features, _, _ = feature_vector(profiles)
    if model is None:
        result["classifier_status"] = "model_unavailable"
        result["decision_status"] = "model_unavailable"
        result["warnings"].append("The classifier has not been built. See webapp/README.md.")
    else:
        result["classifier_score"] = model.predict(features)
        result["classifier_status"] = "scored"
        if model.calibration is None:
            result["decision_status"] = "calibration_unavailable"
            result["warnings"].append("Classifier has no 99% specificity calibration; rebuild the deployment model.")
        else:
            result["calibration"] = model.calibration
            tails = getattr(model, "score_tails", None)
            point = decision_operating_point(model.calibration, tails)
            result["operating_point"] = point
            result["decision_threshold"] = point["threshold"]
            result["decision"] = predict_class(result["classifier_score"], point)
            result["predictive_value"] = score_predictive_value(
                result["classifier_score"], result["decision"], tails)
            result["decision_status"] = "scored"
    return result
