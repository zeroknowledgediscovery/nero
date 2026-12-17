#!/usr/bin/env python3
"""Offline, paired length sensitivity of the frozen NERO deployment classifier."""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import random
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

from engine import (ROOT, DEFAULT_MODEL, SEED, WINDOW, FullProfileModel,
                    binary_check, normalize_input, score_window, result_from_profiles)
from build_model import RUN_ROOT, EXPECTED, COUNTS, keyed, require_hash
from calibration import calibration_split
from train_all_letters import connected_groups
from run import LETTERS, digest, read_csv, sha, freeze, save_json, write_csv

LENGTHS = (1000, 2000, 4000, 8000, 12000, 20000, 30000, 40000, 60000, 80000)
EXPANDED_LENGTHS = (5000, 8000, 10000, 12000, 16000, 20000, 25000, 30000,
                    40000, 50000, 60000, 70000, 80000)
CROP_POLICY = "nested prefixes of exactly the original archived 80k window"
BASELINE_POLICY = "reuse verified frozen 80k reconstruction checkpoint"
PROFILE_SCHEMA = "nero-frozen-shared-26x41-v1"
# The completed 200-document run predates explicit profile schema tagging.
LEGACY_PROFILE_SCRIPT_SHA = "f9e9061475804b1d5779f1fb565015843efbfe5c4362b27133fb523f7387a460"
SCOPE = "seed-42 grouped CV fold 1 training partition; calibration excluded"


def heldout_rows(run_dir, manifest, model, cv_reference):
    """Reconstruct the identical deployment split, without building features or fitting."""
    ref = ROOT / "notebooks/results012"
    for path, key in ((manifest, "manifest"), (run_dir / "scores.csv", "scores"),
                      (ref / "split_manifest.csv", "split"),
                      (ref / "document_eligibility.csv", "eligibility")):
        require_hash(path, EXPECTED[key])
    if (model.calibration is None or model.metadata.get("archive_sha256") != EXPECTED
            or model.metadata.get("training_scope") != SCOPE):
        raise ValueError("Use the original calibrated deployment model and its JSON sidecar.")
    protocol = json.loads((run_dir / "protocol.json").read_text())
    for key, value in dict(mode="shared", depth=200000, cutoffs=list(range(41)),
                           seeds=[SEED], binary_sha256=model.metadata["binary_sha256"],
                           manifest_sha256=EXPECTED["manifest"]).items():
        if protocol.get(key) != value:
            raise ValueError("Archive protocol mismatch: " + key)
    manifests = keyed(read_csv(manifest), "document")
    splits = keyed(read_csv(ref / "split_manifest.csv"), "row_id")
    eligible = keyed([r for r in read_csv(ref / "document_eligibility.csv")
                      if r["all_document_eligible"].lower() == "true"], "row_id")
    scores = read_csv(run_dir / "scores.csv")
    keyed(scores, "document")
    records, group_meta = [], []
    for r in scores:
        if int(r["seed"]) != SEED or int(r["valid_letters"]) != 26:
            continue
        doc = r["document"]
        m, sp, old = manifests[doc], splits[doc], eligible[doc]
        if (r["raw_sha256"] != m["sha256"] or sp["label"] != old["label"]
                or r["group"] != ("AI" if sp["label"] == "1" else "human")
                or (r["anchor"] or "q") != "q"):
            raise ValueError("Archive identity mismatch: " + doc)
        key = digest(json.dumps([m, SEED, "shared", r["raw_sha256"]],
                                sort_keys=True).encode())
        path = run_dir / "checkpoints" / (key + ".json")
        z = json.loads(path.read_text())
        hashes, starts = z["crop_sha256"], z["starts"]
        if (z["key"] != key or z["document"] != doc or z["seed"] != SEED
                or z["raw_sha256"] != r["raw_sha256"] or len(hashes) != 41
                or len(set(hashes)) != 1 or len(starts) != 41 or len(set(starts)) != 1):
            raise ValueError("Bad shared checkpoint: " + doc)
        records.append(dict(document=doc, label=int(sp["label"]), cohort=sp["cohort"],
                            generator=sp["generator"], source_path=m["path"], kind=m["kind"],
                            raw_sha256=r["raw_sha256"], normalized_length=int(z["normalized_length"]),
                            archive_length=int(m["window"]), archive_start=int(starts[0]),
                            archive_window_sha256=hashes[0], checkpoint=str(path)))
        group_meta.append(dict(group_id=sp["group_id"], raw_sha256=r["raw_sha256"],
                               crop_hashes=hashes))
    y = np.asarray([r["label"] for r in records])
    if collections.Counter(y.tolist()) != COUNTS:
        raise ValueError("Frozen strict archive class counts differ")
    groups = connected_groups(group_meta)
    train, cal = calibration_split(y, groups)
    cal_counts = collections.Counter(y[cal].tolist())
    train_counts = {str(k): int((y[train] == k).sum()) for k in COUNTS}
    if (len(train) != model.metadata["n_train"]
            or len(cal) != model.metadata["n_calibration"]
            or train_counts != model.metadata["class_counts"]
            or cal_counts != {0: model.calibration["n_human"], 1: model.calibration["n_ai"]}):
        raise ValueError("Reconstructed split differs from deployment metadata")
    # Independently audit membership against the archived repeated grouped CV
    # predictions if present; the paper's original sklearn version is required
    # when this independent membership reference is absent.
    if cv_reference.is_file():
        cv = keyed([r for r in read_csv(cv_reference) if int(r["seed"]) == 42], "document")
        if set(cv) != {r["document"] for r in records}:
            raise ValueError("CV audit IDs differ from strict archive")
        fold1 = {r["document"] for r in cv.values() if int(r["fold"]) == 1}
        if fold1 != {records[i]["document"] for i in cal}:
            raise ValueError("Reconstructed calibration membership differs from archived CV")
        if any(int(cv[r["document"]]["label"]) != r["label"]
               or int(cv[r["document"]]["cv_group"]) != int(g)
               for r, g in zip(records, groups)):
            raise ValueError("CV audit labels/groups differ")
    else:
        import sklearn
        if sklearn.__version__ != "1.9.0":
            raise ValueError("Use the original scikit-learn==1.9.0 environment or supply --cv-reference.")
        print("CV membership audit unavailable; using the frozen inputs and original sklearn version.", flush=True)
    return [dict(records[i], cv_group=int(groups[i])) for i in cal]


def select_rows(rows, n, seed, cohorts):
    """Draw once per label, or retain all candidates when n is None.

    Never select using scores or short-window coverage.
    """
    candidates = [r for r in rows if r["archive_length"] == WINDOW
                  and r["normalized_length"] >= WINDOW
                  and (not cohorts or r["cohort"] in cohorts)]
    rng = random.Random(seed)
    chosen = []
    for label in (0, 1):
        pool = sorted([r for r in candidates if r["label"] == label], key=lambda r: r["document"])
        if not pool:
            raise ValueError(f"No eligible label-{label} held-out documents.")
        if n is None:
            chosen.extend(pool)
        else:
            if len(pool) < n:
                raise ValueError(f"Only {len(pool)} eligible label-{label} held-out documents; requested {n}.")
            chosen.extend(rng.sample(pool, n))
    return sorted(chosen, key=lambda r: r["document"])


def resolve_source(path, maps):
    for old, new in maps:
        try:
            return new / Path(path).relative_to(old)
        except ValueError:
            pass
    return Path(path)


def verify_source(row, maps):
    """Verify full source and exact archived 80k crop before any reconstruction."""
    path = resolve_source(row["source_path"], maps)
    raw = path.read_bytes()
    if digest(raw) != row["raw_sha256"]:
        raise ValueError(f"Raw source hash mismatch: {path}")
    txt = normalize_input(raw, row["kind"])
    start = row["archive_start"]
    crop = txt[start:start + WINDOW]
    if (len(txt) != row["normalized_length"] or len(crop) != WINDOW
            or digest(crop) != row["archive_window_sha256"]):
        raise ValueError(f"Normalized length or archived crop hash mismatch: {path}")
    return crop


def verify_reuse_directory(path, model, binary_sha):
    """Authorize reuse only of a compatible reconstruction protocol, not old predictions."""
    path = path.resolve()
    protocol = path/"protocol.json"
    meta = json.loads(protocol.read_text())
    if (meta.get("archive_sha256") != EXPECTED
            or meta.get("model_sha256") != model.metadata["model_sha256"]
            or meta.get("binary_sha256") != binary_sha
            or meta.get("crop_policy") != CROP_POLICY
            or meta.get("baseline_policy") != BASELINE_POLICY
            or not (meta.get("profile_schema") == PROFILE_SCHEMA
                    or ("profile_schema" not in meta
                        and meta.get("script_sha256") == LEGACY_PROFILE_SCRIPT_SHA))):
        raise ValueError(f"Incompatible cached-profile protocol: {path}")
    if not (path/"profiles").is_dir():
        raise ValueError(f"Missing cached profile directory: {path}/profiles")
    return path/"profiles", sha(protocol)


def compute_profiles(row, crop, lengths, binary, timeout, out, reuse_dirs=()):
    """One worker per document; checkpoint each successful length independently."""
    result = []
    archive = json.loads(Path(row["checkpoint"]).read_text())
    for n in lengths:
        window = crop[:n]
        identity = dict(document=row["document"], length=n, window_sha256=digest(window))
        key = digest(json.dumps(identity, sort_keys=True).encode())
        p = out / "profiles" / (key + ".json")
        source = p if p.exists() else next(
            (d/p.name for d in reuse_dirs if (d/p.name).is_file()), None)
        if source is not None:
            z = json.loads(source.read_text())
            if any(z.get(k) != v for k, v in identity.items()):
                raise ValueError(f"Checkpoint identity mismatch: {source}")
            profiles = z["profiles"]
        elif n == WINDOW:
            profiles = archive["profiles"]  # Exact archived crop verified by verify_source.
        else:
            try:
                profiles = score_window(window, binary, timeout=timeout)
            except Exception as exc:
                # Do not cache errors: normal resume retries only failed lengths.
                result.append((identity, None, f"{type(exc).__name__}: {exc}"))
                continue
        if set(profiles) != set(LETTERS) or any(len(v) != 41 for v in profiles.values()):
            raise ValueError(f"Invalid profile shape: {source or p}")
        if not p.exists():
            save_json(p, dict(identity, profiles=profiles))
        result.append((identity, profiles, ""))
    return result


def score_results(row, results, model):
    """Score serially in the main thread with the original strict inference path."""
    base = {k: row[k] for k in ("document", "label", "cohort", "generator", "cv_group",
                               "normalized_length", "archive_start")}
    scores = []
    for identity, profiles, error in results:
        if profiles is None:
            scores.append(dict(base, length=identity["length"],
                               window_sha256=identity["window_sha256"], status="error",
                               valid_letters=None, q02=None, score=None, decision=None, error=error))
            continue
        r = result_from_profiles(profiles, model, {"window_length": identity["length"]})
        scores.append(dict(base, length=identity["length"],
                           window_sha256=identity["window_sha256"], status=r["classifier_status"],
                           valid_letters=r["valid_letters"], q02=r["q02"],
                           score=r["classifier_score"], decision=r["decision"], error=""))
    return scores


def paired_auc(rows, baseline, reps, seed):
    """Pair by document, bootstrap connected groups jointly at both lengths."""
    paired = [r for r in rows if r["score"] is not None and baseline[r["document"]]["score"] is not None]
    y = np.asarray([r["label"] for r in paired])
    result = dict(n_paired_human=int((y == 0).sum()), n_paired_ai=int((y == 1).sum()),
                  auc_paired=None, auc_80k_paired=None, auc_delta=None,
                  auc_paired_ci_low=None, auc_paired_ci_high=None,
                  auc_delta_ci_low=None, auc_delta_ci_high=None, bootstrap_valid=0)
    if set(y) != {0, 1}:
        return result
    a = np.asarray([r["score"] for r in paired])
    b = np.asarray([baseline[r["document"]]["score"] for r in paired])
    auc_a, auc_b = roc_auc_score(y, a), roc_auc_score(y, b)
    result.update(auc_paired=float(auc_a), auc_80k_paired=float(auc_b), auc_delta=float(auc_a-auc_b))
    groups, inverse = np.unique([r["cv_group"] for r in paired], return_inverse=True)
    if reps < 1 or len(groups) < 2:
        return result
    rng = np.random.default_rng(seed)
    values, changes = [], []
    for _ in range(reps):
        w = np.bincount(rng.integers(len(groups), size=len(groups)), minlength=len(groups))[inverse]
        if not w[y == 0].sum() or not w[y == 1].sum():
            continue
        x1 = roc_auc_score(y, a, sample_weight=w)
        x2 = roc_auc_score(y, b, sample_weight=w)
        values.append(x1)
        changes.append(x1-x2)
    if values:
        lo, hi = np.quantile(values, [.025, .975])
        dlo, dhi = np.quantile(changes, [.025, .975])
        result.update(auc_paired_ci_low=float(lo), auc_paired_ci_high=float(hi),
                      auc_delta_ci_low=float(dlo), auc_delta_ci_high=float(dhi),
                      bootstrap_valid=len(values))
    return result


def metrics(rows):
    h = [r for r in rows if r["label"] == 0]
    a = [r for r in rows if r["label"] == 1]
    hs = [r for r in h if r["score"] is not None]
    ai = [r for r in a if r["score"] is not None]
    tn = sum(r["decision"] == "Human" for r in hs)
    tp = sum(r["decision"] == "AI-generated" for r in ai)
    def ratio(n, d):
        return n / d if d else None
    return dict(n_human=len(h), n_ai=len(a), scored_human=len(hs), scored_ai=len(ai),
                coverage_human=ratio(len(hs), len(h)), coverage_ai=ratio(len(ai), len(a)),
                coverage=ratio(len(hs)+len(ai), len(h)+len(a)),
                errors_human=sum(r["status"] == "error" for r in h),
                errors_ai=sum(r["status"] == "error" for r in a),
                incomplete_human=sum(r["status"] == "incomplete_profile" for r in h),
                incomplete_ai=sum(r["status"] == "incomplete_profile" for r in a),
                n_scored_groups=len({r["cv_group"] for r in hs+ai}),
                mean_valid_letters=(float(np.mean([r["valid_letters"] for r in rows
                                                  if r["valid_letters"] is not None]))
                                    if any(r["valid_letters"] is not None for r in rows) else None),
                auc=float(roc_auc_score([r["label"] for r in hs+ai], [r["score"] for r in hs+ai]))
                    if hs and ai else None,
                specificity_scored=ratio(tn, len(hs)), sensitivity_scored=ratio(tp, len(ai)),
                correct_human_over_attempted=ratio(tn, len(h)), correct_ai_over_attempted=ratio(tp, len(a)))


RATE_NAMES = ("coverage", "coverage_human", "coverage_ai", "specificity_scored",
              "sensitivity_scored", "correct_human_over_attempted",
              "correct_ai_over_attempted")


def rate_intervals(rows, reps, seed):
    """Pointwise percentile group-bootstrap intervals for the deployed rates.

    Resample connected groups from ALL attempted documents; class-specific
    and scored-only denominators are recalculated in each draw. Missing
    denominators stay undefined, not zero. At observed 0/1 boundaries the
    empirical percentile interval can be degenerate; flag that explicitly.
    """
    result = {f"{name}_{suffix}": None for name in RATE_NAMES
              for suffix in ("ci_low", "ci_high", "bootstrap_valid", "ci_degenerate")}
    if reps < 1 or not rows:
        return result
    groups, inverse = np.unique([r["cv_group"] for r in rows], return_inverse=True)
    g = len(groups)
    if g < 2:
        return result
    h = np.asarray([r["label"] == 0 for r in rows])
    a = ~h
    scored = np.asarray([r["score"] is not None for r in rows])
    tn = h & scored & np.asarray([r["decision"] == "Human" for r in rows])
    tp = a & scored & np.asarray([r["decision"] == "AI-generated" for r in rows])
    terms = ((scored, h|a), (h&scored,h), (a&scored,a), (tn,h&scored),
             (tp,a&scored), (tn,h), (tp,a))
    nums = np.column_stack([np.bincount(inverse, weights=n, minlength=g) for n, _ in terms])
    dens = np.column_stack([np.bincount(inverse, weights=d, minlength=g) for _, d in terms])
    rng = np.random.default_rng(seed)
    draws = np.empty((reps, len(RATE_NAMES)))
    for i in range(reps):
        w = np.bincount(rng.integers(g, size=g), minlength=g)
        n, d = w @ nums, w @ dens
        draws[i] = np.divide(n, d, out=np.full(len(terms), np.nan), where=d > 0)
    for j, name in enumerate(RATE_NAMES):
        v = draws[np.isfinite(draws[:,j]), j]
        result[f"{name}_bootstrap_valid"] = len(v)
        if len(v):
            lo, hi = np.quantile(v, [.025,.975])
            result[f"{name}_ci_low"], result[f"{name}_ci_high"] = float(lo), float(hi)
            result[f"{name}_ci_degenerate"] = bool(lo == hi)
    return result


def report(scores, lengths, threshold, reps, seed, out):
    baseline = {r["document"]: r for r in scores if r["length"] == WINDOW}
    if len(baseline) != len({r["document"] for r in scores}):
        raise ValueError("Each document must have an 80k baseline")
    if any(r["score"] is None for r in baseline.values()):
        raise ValueError("Unexpected incomplete 80k archive baseline; inspect scores.csv")
    summary, subgroups = [], []
    for n in lengths:
        rows = [r for r in scores if r["length"] == n]
        if len(rows) != len(baseline) or len({r["document"] for r in rows}) != len(rows):
            raise ValueError("Missing or duplicate document-length outcomes")
        summary.append(dict(length=n, threshold=threshold, **metrics(rows),
                            **paired_auc(rows, baseline, reps, seed+n),
                            **rate_intervals(rows, reps, seed+n)))
        for cohort in sorted({r["cohort"] for r in rows}):
            subgroups.append(dict(length=n, cohort=cohort, threshold=threshold,
                                  **metrics([r for r in rows if r["cohort"] == cohort])))
    write_csv(out/"summary.csv", summary)
    write_csv(out/"cohort_summary.csv", subgroups)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir", type=Path, default=RUN_ROOT/"archive_variable_shared")
    p.add_argument("--manifest", type=Path, default=RUN_ROOT/"manifests_variable/archive.csv")
    p.add_argument("--cv-reference", type=Path,
                   default=RUN_ROOT/"archive_variable_shared_cv_nb012/cv_oof_predictions.csv")
    p.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    p.add_argument("--binary", type=Path, default=ROOT/"bin/nero_new")
    p.add_argument("--out", type=Path, help="Default: length_sweep or length_sweep_full_5k under the run root")
    sampling = p.add_mutually_exclusive_group()
    sampling.add_argument("--n-per-class", type=int, default=100)
    sampling.add_argument("--all-eligible", action="store_true",
                          help="Use every true-80k eligible held-out document, without balancing")
    p.add_argument("--lengths", type=int, nargs="+",
                   help="Explicit length grid; requires 80000 as final length")
    p.add_argument("--reuse-profiles", type=Path, action="append", default=[],
                   metavar="PREVIOUS_RUN",
                   help="Reuse compatible verified profile checkpoints from a prior run; repeatable")
    p.add_argument("--cohorts", nargs="+", help="Optional exact split-manifest cohort names")
    p.add_argument("--seed", type=int, default=42, help="Subcohort sampling seed")
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--timeout", type=int, default=120, help="Timeout per native call, seconds")
    p.add_argument("--bootstrap", type=int, default=1000, help="Paired group-bootstrap replicates; 0 disables")
    p.add_argument("--path-map", action="append", default=[], metavar="OLD=NEW",
                   help="Rebase source paths without editing the frozen manifest; repeatable")
    p.add_argument("--prepare-only", action="store_true", help="Validate and freeze sample without native calls")
    a = p.parse_args()
    if a.lengths is None:
        a.lengths = list(EXPANDED_LENGTHS if a.all_eligible else LENGTHS)
    if (min(a.jobs, a.timeout, a.n_per_class) < 1 or a.bootstrap < 0
            or a.lengths != sorted(set(a.lengths)) or a.lengths[-1] != WINDOW
            or a.lengths[0] < 1):
        p.error("Use unique increasing positive lengths ending at 80000 and valid job/sample counts")
    maps = []
    for m in a.path_map:
        if "=" not in m or not all(m.split("=", 1)):
            p.error("--path-map must be OLD=NEW")
        maps.append(tuple(Path(x).expanduser() for x in m.split("=", 1)))
    out = (a.out or RUN_ROOT/("length_sweep_full_5k" if a.all_eligible else "length_sweep")).resolve()
    out.mkdir(parents=True, exist_ok=True)
    model = FullProfileModel(a.model)
    binary = binary_check(a.binary)
    print("Reconstructing frozen model's held-out fold (no fitting)...", flush=True)
    candidates = heldout_rows(a.run_dir, a.manifest, model, a.cv_reference)
    selected = select_rows(candidates, None if a.all_eligible else a.n_per_class, a.seed, a.cohorts)
    print(f"Selected {len(selected)} documents from {len({r['cv_group'] for r in selected})} groups; "
          f"class counts: {dict(collections.Counter(r['label'] for r in selected))}", flush=True)
    print(f"Lengths: {a.lengths}; at most {len(selected)*(len(a.lengths)-1)*26:,} "
          "new native calls before cache reuse", flush=True)
    print("Selected cohort counts:", dict(collections.Counter(r["cohort"] for r in selected)), flush=True)
    reuse = [verify_reuse_directory(path, model, sha(binary)) for path in a.reuse_profiles]
    reuse_dirs = [item[0] for item in reuse]
    if out/"profiles" in reuse_dirs:
        p.error("Reuse directory must be a different run from --out")
    print("Verifying raw sources and 80k windows before running...", flush=True)
    crops = []
    for row in selected:
        crops.append(verify_source(row, maps))
    freeze(out/"protocol.json", dict(
        archive_sha256=EXPECTED, model_sha256=model.metadata["model_sha256"],
        model_metadata_sha256=sha(a.model.with_suffix(".json")),
        binary_sha256=sha(binary), script_sha256=sha(__file__),
        selection_sha256=digest(json.dumps(selected, sort_keys=True).encode()),
        lengths=a.lengths, n_per_class=None if a.all_eligible else a.n_per_class,
        all_eligible=a.all_eligible, sampling_seed=a.seed,
        cohorts=a.cohorts, bootstrap=a.bootstrap,
        cutoff=model.calibration["threshold"], scope=SCOPE,
        profile_schema=PROFILE_SCHEMA, reused_protocol_sha256=[item[1] for item in reuse],
        crop_policy=CROP_POLICY, baseline_policy=BASELINE_POLICY))
    write_csv(out/"selection.csv", selected)
    if a.prepare_only:
        print(f"Prepared {len(selected)} documents at {out}; no native calls made.")
        return
    scores = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        futures = {pool.submit(compute_profiles, row, crop, a.lengths, binary, a.timeout, out, reuse_dirs): row
                   for row, crop in zip(selected, crops)}
        for i, f in enumerate(concurrent.futures.as_completed(futures), 1):
            row = futures.pop(f)
            values = score_results(row, f.result(), model)
            scores.extend(values)
            print(f"{i}/{len(selected)} {row['document']}: "
                  f"{sum(r['score'] is not None for r in values)}/{len(a.lengths)} scored", flush=True)
    scores.sort(key=lambda r: (r["length"], r["document"]))
    write_csv(out/"scores.csv", scores)
    print(f"Computing pointwise summaries and {a.bootstrap:,} group-bootstrap draws per length...", flush=True)
    report(scores, a.lengths, model.calibration["threshold"], a.bootstrap, a.seed, out)
    print(f"Summary: {out/'summary.csv'}", flush=True)
    errors = sum(r["status"] == "error" for r in scores)
    if errors:
        raise SystemExit(f"{errors} native call failures recorded in scores.csv; rerun same command to retry.")
    print("Finished. Incomplete profiles are counted as abstentions, not mislabeled human.", flush=True)


if __name__ == "__main__":
    main()
