"""Four authentic, frozen manuscript examples; no raw source text or classifier scores embedded."""
from __future__ import annotations

import json
import math
from functools import lru_cache

from engine import (HERE, BINARY_SHA, SEED, WINDOW, sha256,
                    feature_vector, result_from_profiles)

BUNDLE = HERE / "example_profiles.json"
BUNDLE_SHA = "7278fdaaada317a02b5d14cb9f5d1edbc2c142c14dd715ec1273bc9d51d0561a"
IDS = ("gutenberg", "us_pd", "gpt5", "gemini")
ARCHIVE = "replacement_v1/archive_variable_shared"


@lru_cache(maxsize=1)
def load_examples() -> dict:
    raw = BUNDLE.read_bytes()
    if sha256(raw) != BUNDLE_SHA:
        raise ValueError("Frozen example profile bundle hash mismatch.")
    obj = json.loads(raw)
    if (obj["schema_version"] != 1 or obj["binary_sha256"] != BINARY_SHA
            or obj["seed"] != SEED or obj["archive"] != ARCHIVE
            or tuple(e["id"] for e in obj["examples"]) != IDS):
        raise ValueError("Examples differ from the frozen manuscript protocol.")
    out = {}
    for e in obj["examples"]:
        if (e["window_length"] != WINDOW or not 0 <= e["window_start"]
                <= e["normalized_length"] - WINDOW):
            raise ValueError(f"Invalid archive window: {e['id']}")
        _, _, agg = feature_vector(e["profiles"])
        if (not math.isclose(agg["q02"], e["expected_q02"], rel_tol=1e-12)
                or agg["rank1"] != e["expected_rank1"] or agg["rank2"] != e["expected_rank2"]):
            raise ValueError(f"Archived summary mismatch: {e['id']}")
        out[e["id"]] = e
    return out


def public_metadata(e: dict) -> dict:
    return {k: e[k] for k in ("id", "title", "subtitle", "cohort",
                             "known_authorship", "document", "window_length")}


def analyze_example(example_id: str, model) -> dict:
    e = load_examples()[example_id]
    result = result_from_profiles(e["profiles"], model, {
        "example": public_metadata(e),
        "source_type": "archived_example",
        "profile_origin": "frozen_manuscript_reconstruction",
        "archive": ARCHIVE, "checkpoint_key": e["checkpoint_key"],
        "raw_sha256": e["raw_sha256"], "normalized_length": e["normalized_length"],
        "window_length": e["window_length"], "window_start": e["window_start"],
        "window_sha256": e["window_sha256"], "crop_key": e["document"],
        "crop_seed": SEED, "pages": None, "pdf_sha256": None,
        "normalized_sha256": None,
    })
    result["warnings"].insert(0,
        "Illustrative cohort example: the reconstruction profiles are archived; "
        "the classifier and decision use the currently loaded model. "
        "This example is not independent validation.")
    return result
