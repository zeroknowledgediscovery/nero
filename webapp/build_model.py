#!/usr/bin/env python3
"""Fit one deployment LightGBM model from the manuscript's frozen checkpoints.

No NERO calls, raw texts, new feature definitions or CV model selection.
The model is fit on four grouped folds and calibrated on the preselected
fifth held-out fold at 99% empirical human specificity.
"""
from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path

import numpy as np

from engine import (ROOT, LOWER_TAIL, BINARY_SHA, FEATURE_COUNT, FEATURE_SHA,
                    MODEL_NAME, DEFAULT_MODEL, SEED, feature_vector, sha256, FullProfileModel)
from run import METHODS, digest, read_csv, sha
from calibration import calibration_split, calibrate_99sp, build_score_tails, validate_score_tails

RUN_ROOT = LOWER_TAIL / "runs" / "replacement_v1"
EXPECTED = {
    "manifest": "4aa7b50470a039c7f7be22604816a7a297922dd6bdcf6305564bcfcfd5058348",
    "scores": "57888fa9c0626299aac1554f887232ba11f11af2310745319db4bb6c59993b43",
    "split": "c34350a2ca5e8a00efa919748b168318f6148a7410ead873dd19f7c473891410",
    "eligibility": "0e91cb8177422617e30ff326f6ca9ed56407eed19427e90da2c6c89a029128d8",
}
COUNTS = {0: 5193, 1: 2785}


def require_hash(path: Path, want: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Missing frozen archive input: {path}")
    if sha(path) != want:
        raise ValueError(f"Frozen paper input hash mismatch: {path}")


def keyed(rows, field):
    result = {}
    for row in rows:
        if row[field] in result:
            raise ValueError(f"Duplicate {field}: {row[field]}")
        result[row[field]] = row
    return result


def load_training_data(run_dir: Path, manifest: Path):
    """Validate the exact archived data and recreate all 5,599 features."""
    from train_all_letters import connected_groups

    ref = ROOT / "notebooks" / "results012"
    score_file = run_dir / "scores.csv"
    for path, key in [(manifest, "manifest"), (score_file, "scores"),
                      (ref / "split_manifest.csv", "split"),
                      (ref / "document_eligibility.csv", "eligibility")]:
        require_hash(path, EXPECTED[key])
    protocol = json.loads((run_dir / "protocol.json").read_text())
    for k, v in {
        "mode": "shared", "depth": 200000, "cutoffs": list(range(41)),
        "seeds": [SEED], "binary_sha256": BINARY_SHA,
        "manifest_sha256": EXPECTED["manifest"],
    }.items():
        if protocol.get(k) != v:
            raise ValueError(f"Archival protocol mismatch: {k}")
    splits = keyed(read_csv(ref / "split_manifest.csv"), "row_id")
    archived = keyed([r for r in read_csv(ref / "document_eligibility.csv")
                      if r["all_document_eligible"].lower() == "true"], "row_id")
    manifests = keyed(read_csv(manifest), "document")
    scores = read_csv(score_file)
    keyed(scores, "document")
    selection = [r for r in scores if int(r["seed"]) == SEED
                 and int(r["valid_letters"]) == 26]
    if len(selection) != sum(COUNTS.values()):
        raise ValueError(f"Expected 7,978 strict rows, got {len(selection)}")
    X = np.empty((len(selection), FEATURE_COUNT), dtype=np.float32)
    y = np.empty(len(selection), dtype=np.int8)
    meta = []
    for i, r in enumerate(selection):
        doc = r["document"]
        m = manifests[doc]
        sp, old = splits[doc], archived[doc]
        if (r["raw_sha256"] != m["sha256"] or sp["label"] != old["label"]
                or r["group"] != ("AI" if sp["label"] == "1" else "human")
                or (r["anchor"] or "q") != "q"):
            raise ValueError(f"Manifest identity or label mismatch: {doc}")
        key = digest(json.dumps([m, SEED, "shared", r["raw_sha256"]],
                                sort_keys=True).encode())
        z = json.loads((run_dir / "checkpoints" / (key + ".json")).read_text())
        if (z["key"] != key or z["document"] != doc or z["seed"] != SEED
                or z["raw_sha256"] != r["raw_sha256"]
                or len(z["crop_sha256"]) != 41 or len(set(z["crop_sha256"])) != 1):
            raise ValueError(f"Checkpoint identity or shared crop mismatch: {doc}")
        f, _, ag = feature_vector(z["profiles"])
        if (not np.allclose([ag[k] for k in METHODS], [float(r[k]) for k in METHODS],
                            rtol=1e-10, atol=1e-12)
                or any(ag[k] != r[k] for k in ("rank1", "rank2"))):
            raise ValueError(f"Stored summary/features mismatch: {doc}")
        X[i] = f
        y[i] = int(sp["label"])
        meta.append(dict(group_id=sp["group_id"], raw_sha256=r["raw_sha256"],
                         crop_hashes=z["crop_sha256"]))
        if (i + 1) % 500 == 0:
            print(f"Prepared {i+1:,}/{len(selection):,} profiles", flush=True)
    if {k: int((y == k).sum()) for k in COUNTS} != COUNTS:
        raise ValueError("Strict archive class counts differ from the manuscript")
    return X, y, connected_groups(meta)


def calibrate_existing(path, run_dir, manifest):
    """Enrich the existing model sidecar without training or modifying its cutoff."""
    frozen = FullProfileModel(path)
    if frozen.calibration is None:
        raise ValueError("Existing model has no deployment calibration.")
    if frozen.score_tails is not None:
        print("Score-specific calibration already present.")
        return
    if frozen.metadata.get("archive_sha256") != EXPECTED:
        raise ValueError("Frozen model does not identify the expected calibration archive.")
    from importlib.metadata import version
    if version("scikit-learn") != "1.9.0":
        raise ValueError("Install the pinned scikit-learn==1.9.0 to reproduce the calibration fold.")
    X, y, groups = load_training_data(run_dir, manifest)
    train, cal = calibration_split(y, groups)
    if (len(train) != frozen.metadata.get("n_train") or len(cal) != frozen.metadata.get("n_calibration")
            or {str(k): int((y[train] == k).sum()) for k in COUNTS} != frozen.metadata.get("class_counts")):
        raise ValueError("Calibration split does not match the frozen model metadata.")
    scores = frozen.booster.predict(X[cal], num_threads=1)
    observed = calibrate_99sp(scores, y[cal])
    original = frozen.calibration
    identity = ("n_human", "n_ai", "false_positives", "true_positives", "threshold")
    if any(original[k] != observed[k] for k in identity):
        raise ValueError("Held-out scores did not reproduce the frozen model's operating point.")
    tails = validate_score_tails(build_score_tails(scores, y[cal], groups[cal]), original)
    metadata = dict(frozen.metadata, score_predictive_values=tails)
    sidecar = path.with_suffix(".json")
    with tempfile.TemporaryDirectory(dir=sidecar.parent) as td:
        temp = Path(td) / "model.json"
        temp.write_text(json.dumps(metadata, indent=2) + "\n")
        os.replace(temp, sidecar)
    print(f"Added held-out score calibration to {sidecar}; model and cutoff unchanged.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir", type=Path, default=RUN_ROOT / "archive_variable_shared")
    p.add_argument("--manifest", type=Path, default=RUN_ROOT / "manifests_variable" / "archive.csv")
    p.add_argument("--output", type=Path, default=DEFAULT_MODEL)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--calibrate-existing", type=Path, metavar="MODEL.txt")
    a = p.parse_args()
    if a.calibrate_existing is not None:
        calibrate_existing(a.calibrate_existing, a.run_dir, a.manifest)
        return
    if a.jobs < 1 or a.output.suffix != ".txt":
        p.error("Use a positive job count and a .txt model output.")
    if a.output.exists() or a.output.with_suffix(".json").exists():
        p.error("Output already exists; choose a new path instead of overwriting a model.")
    import lightgbm as lgb
    X, y, groups = load_training_data(a.run_dir, a.manifest)
    train, cal = calibration_split(y, groups)
    cfg = dict(n_estimators=400, learning_rate=.04, num_leaves=15, max_depth=5,
               min_child_samples=30, reg_lambda=5., colsample_bytree=.85,
               subsample=.85, subsample_freq=1, random_state=42, n_jobs=a.jobs,
               verbosity=-1, deterministic=True, force_col_wise=True)
    print(f"Fitting deployment model on {len(train):,} rows, {X.shape[1]:,} features; "
          f"holding out {len(cal):,} rows for 99% specificity calibration",
          flush=True)
    model = lgb.LGBMClassifier(**cfg)
    model.fit(X[train], y[train])
    if list(model.classes_) != [0, 1]:
        raise RuntimeError("Unexpected classifier class order")
    held_out_scores = model.booster_.predict(X[cal], num_threads=1)
    calibration = calibrate_99sp(held_out_scores, y[cal])
    tails = validate_score_tails(build_score_tails(held_out_scores, y[cal], groups[cal]), calibration)
    print("99% specificity operating point:", json.dumps(calibration, indent=2), flush=True)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    meta_path = a.output.with_suffix(".json")
    with tempfile.TemporaryDirectory(dir=a.output.parent) as td:
        temp = Path(td) / "model.txt"
        model.booster_.save_model(str(temp))
        metadata = dict(
            model_name=MODEL_NAME, feature_count=FEATURE_COUNT,
            feature_sha256=FEATURE_SHA, binary_sha256=BINARY_SHA,
            model_sha256=sha256(temp.read_bytes()), positive_label=1,
            training_scope="seed-42 grouped CV fold 1 training partition; calibration excluded",
            n_train=len(train), n_calibration=len(cal),
            class_counts={k: int((y[train] == k).sum()) for k in COUNTS},
            archive_class_counts=COUNTS, seed=SEED,
            calibration=calibration, score_predictive_values=tails,
            lightgbm_version=lgb.__version__, numpy_version=np.__version__,
            params=cfg, archive_sha256=EXPECTED,
        )
        meta_temp = Path(td) / "model.json"
        meta_temp.write_text(json.dumps(metadata, indent=2) + "\n")
        os.replace(temp, a.output)
        os.replace(meta_temp, meta_path)
    print(f"Saved {a.output} and {meta_path}")


if __name__ == "__main__":
    main()
