#!/usr/bin/env python3
"""Offline length-matched classifier evaluation using archived 10k profiles.

No native calls, production-model access, fitting on calibration/test groups,
or deployment changes. All attempted documents are retained in reports.
"""
import argparse
import collections
import hashlib
import json
import tarfile
from pathlib import Path

import lightgbm as lgb
import numpy as np
import sklearn
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold

from engine import ROOT, LETTERS, METHODS, FEATURE_COUNT, FEATURE_SHA, feature_sha, feature_vector, aggregate
from notebook012_features import profile_features
from calibration import calibrate_99sp
from run import read_csv, write_csv, save_json, digest, sha, freeze

LENGTH = 10000
ARCHIVE_SHA = "91412526749e4e4e00cd70028912bcb71662beb11756068241731975c1c2c99f"
BASE = ROOT / "results/classifier_length_sweep/full_5k"
CONFIG = dict(n_estimators=400, learning_rate=.04, num_leaves=15, max_depth=5,
              min_child_samples=30, reg_lambda=5., colsample_bytree=.85,
              subsample=.85, subsample_freq=1, random_state=42,
              verbosity=-1, deterministic=True, force_col_wise=True)


def load_rows(base):
    selection = read_csv(base / "selection.csv")
    scores = [r for r in read_csv(base / "scores.csv") if int(r["length"]) == LENGTH]
    by_doc = {r["document"]: r for r in scores}
    if len(by_doc) != len(scores) or len(selection) != len(scores):
        raise ValueError("Missing/duplicate 10k document rows")
    rows = []
    for sel in selection:
        r = by_doc.pop(sel["document"])
        for k in ("label", "cohort", "generator", "cv_group", "normalized_length", "archive_start"):
            if sel[k] != r[k]:
                raise ValueError("Selection/score identity mismatch: " + sel["document"])
        if int(sel["archive_length"]) != 80000 or int(sel["normalized_length"]) < 80000:
            raise ValueError("Unexpected selection outside original true-80k cohort")
        if r["status"] not in ("scored", "incomplete_profile"):
            raise ValueError("Original reconstruction failed: " + r["document"])
        identity = dict(document=r["document"], length=LENGTH, window_sha256=r["window_sha256"])
        key = digest(json.dumps(identity, sort_keys=True).encode()) + ".json"
        rows.append(dict(r, label=int(r["label"]), valid_letters=int(r["valid_letters"]),
                         profile_key=key, old_score=float(r["score"]) if r["score"] else np.nan))
    if by_doc:
        raise ValueError("Unmatched scored documents")
    return rows


def load_profiles(source, rows):
    expected = {r["profile_key"]: r for r in rows}
    found = {}
    if source.is_dir():
        files = source / "profiles" if (source / "profiles").is_dir() else source
        for k in expected:
            found[k] = json.loads((files / k).read_text())
    else:
        if sha(source) != ARCHIVE_SHA:
            raise ValueError("Published profile archive checksum mismatch")
        # Read only target JSON records; never extract a tar archive.
        with tarfile.open(source, mode="r|gz") as tar:
            for entry in tar:
                key = Path(entry.name).name
                if not entry.isfile() or key not in expected:
                    continue
                if key in found:
                    raise ValueError("Duplicate archive profile: " + key)
                found[key] = json.load(tar.extractfile(entry))
    if set(found) != set(expected):
        raise ValueError("Missing archived 10k reconstruction profiles")
    for k, r in expected.items():
        z = found[k]
        if (z["document"] != r["document"] or z["length"] != LENGTH
                or z["window_sha256"] != r["window_sha256"]):
            raise ValueError("Profile key/identity mismatch: " + k)
        yield r, z["profiles"]


def partial_vector(profiles):
    """Same ordered 5,599 features; undefined strict aggregates remain missing.
    Do not reinterpret Q02 on a reduced alphabet or turn absent rates into zero.
    """
    a = aggregate(profiles, "q")
    if a["valid_letters"] == 26:
        return feature_vector(profiles)[0]
    if set(profiles) != set(LETTERS):
        raise ValueError("Missing letter field")
    vals = [float(a[k]) if a[k] is not None else np.nan for k in METHODS]
    vector = vals + [vals[1]-vals[0], vals[2]-vals[1], vals[4]-vals[0], vals[3]-vals[1]]
    names = list(METHODS) + ["q02_minus_min", "q05_minus_q02", "fixed_minus_min", "median_minus_q02"]
    # Rankings are not comparable to the full alphabet on incomplete profiles.
    for rank in ("rank1", "rank2"):
        vector.extend([np.nan]*26)
        names.extend(f"{rank}_{c}" for c in LETTERS)
    for letter in LETTERS:
        raw = np.asarray(profiles[letter], dtype=float)
        derived = profile_features(raw)
        vector.extend(derived.values())
        names.extend(f"nb012_{letter}_{k}" for k in derived)
    if len(vector) != FEATURE_COUNT or feature_sha(names) != FEATURE_SHA:
        raise ValueError("Unexpected partial feature order")
    return np.asarray(vector, dtype=np.float32)


def encode(source, rows):
    matrix = np.empty((len(rows), FEATURE_COUNT), np.float32)
    for i, (r, p) in enumerate(load_profiles(source, rows)):
        if (set(p) != set(LETTERS) or any(len(v) != 41 or any(x is not None and
                (not isinstance(x, (int, float)) or not np.isfinite(x) or x < 0)
                for x in v) for v in p.values())):
            raise ValueError("Invalid reconstruction profile: " + r["document"])
        ag = aggregate(p, "q")
        if ag["valid_letters"] != r["valid_letters"]:
            raise ValueError("Profile coverage mismatch: " + r["document"])
        if (ag["valid_letters"] == 26) != (r["status"] == "scored"):
            raise ValueError("Profile/score status mismatch")
        if ag["valid_letters"] == 26 and not np.isclose(ag["q02"], float(r["q02"]), rtol=1e-10, atol=1e-12):
            raise ValueError("Profile Q02 mismatch")
        matrix[i] = partial_vector(p)
        if (i+1) % 200 == 0:
            print(f"Encoded {i+1}/{len(rows)}", flush=True)
    return matrix


def groups_for(rows):
    # Preserve original connected groups and also connect duplicate 10k excerpts,
    # even when the 80k windows were distinct.
    parent = list(range(len(rows)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, r in enumerate(rows):
        for k in (("archive_group", r["cv_group"]), ("crop", r["window_sha256"])):
            if k in seen:
                parent[root(i)] = root(seen[k])
            else:
                seen[k] = i
    return np.array([root(i) for i in range(len(rows))])


def splits(y, groups, seed):
    fold = np.full(len(y), -1)
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
    for i, (_, test) in enumerate(cv.split(np.zeros(len(y)), y, groups)):
        fold[test] = i
    if np.any(fold < 0):
        raise ValueError("Unassigned documents")
    for i in range(5):
        cal = fold == (i+1) % 5
        test = fold == i
        train = ~(cal | test)
        if any(set(groups[a]) & set(groups[b]) for a,b in ((train,cal),(train,test),(cal,test))):
            raise ValueError("Group leakage")
        yield i, train, cal, test


def auc(y, score, w=None):
    mask = np.isfinite(score)
    if w is not None:
        mask &= w > 0
    if len(set(y[mask])) != 2:
        return np.nan
    return roc_auc_score(y[mask], score[mask], sample_weight=None if w is None else w[mask])


def measure(y, score, decision, w):
    valid = np.isfinite(score)
    h, a = y==0, y==1
    def ratio(num, den):
        d = w[den].sum()
        return float(w[num].sum()/d) if d else np.nan
    tn, tp = h & (decision==0), a & (decision==1)
    return np.array([auc(y,score,w),ratio(valid,np.ones(len(y),bool)),
        ratio(valid&h,h),ratio(valid&a,a),ratio(tn,h & np.isfinite(decision)),
        ratio(tp,a & np.isfinite(decision)),ratio(tn,h),ratio(tp,a)])


NAMES = ("auc","coverage","coverage_human","coverage_ai","specificity","sensitivity",
         "correct_human_per_attempt","correct_ai_per_attempt")


def summarize(y, groups, scores, decisions, old, reps, seed):
    # Separate pooled ranking from test decisions calibrated inside each rotation.
    point = measure(y,scores,decisions,np.ones(len(y)))
    matched = np.isfinite(scores)&np.isfinite(old)
    sx = np.where(matched,scores,np.nan)
    ox = np.where(matched,old,np.nan)
    point = np.r_[point,auc(y,sx),auc(y,ox),auc(y,sx)-auc(y,ox)]
    names = NAMES + ("paired_auc","paired_old_auc","paired_delta")
    _, inv = np.unique(groups, return_inverse=True)
    ng = int(inv.max())+1
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(reps):
        w = np.bincount(rng.integers(ng,size=ng),minlength=ng)[inv]
        m = measure(y,scores,decisions,w)
        x,b = auc(y,sx,w),auc(y,ox,w)
        draws.append(np.r_[m,x,b,x-b])
    out = {k:float(v) for k,v in zip(names,point)}
    if draws:
        draws=np.array(draws)
        for i,k in enumerate(names):
            v=draws[:,i]
            finite=v[np.isfinite(v)]
            out[k+"_lo"],out[k+"_hi"] = (np.quantile(finite,[.025,.975]).tolist()
                                          if len(finite) else [None,None])
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profiles", type=Path, required=True, help="Verified release tar.gz or original run/profiles folder")
    p.add_argument("--base",type=Path,default=BASE)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--jobs",type=int,default=4)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--bootstrap",type=int,default=2000)
    p.add_argument("--min-valid",type=int,default=20,help="Predeclared minimum supported letters for partial model")
    a=p.parse_args()
    if not 1<=a.min_valid<=26 or a.jobs<1 or a.bootstrap<0:
        p.error("Invalid jobs, bootstrap or letter minimum")
    a.out.mkdir(parents=True,exist_ok=True)
    proto=json.loads((a.base/"protocol.json").read_text())
    if proto.get("profile_schema")!="nero-frozen-shared-26x41-v1" or LENGTH not in proto["lengths"]:
        raise ValueError("Incompatible length-sweep protocol")
    freeze(a.out/"protocol.json",dict(length=LENGTH,min_valid=a.min_valid,seed=a.seed,
        bootstrap=a.bootstrap,selection_sha=sha(a.base/"selection.csv"),scores_sha=sha(a.base/"scores.csv"),
        source_protocol_sha=sha(a.base/"protocol.json"),profile_archive_sha=sha(a.profiles) if a.profiles.is_file() else None,
        source_profile_policy="verify profile identities and aggregate against score table",
        estimator_feature_sha=FEATURE_SHA,script_sha=sha(Path(__file__)),config=CONFIG,
        sklearn=sklearn.__version__,lightgbm=lgb.__version__,numpy=np.__version__,
        design="5 group-disjoint rotations: 3 training folds, next fold calibration, 1 test fold; frozen hyperparameters"))
    rows=load_rows(a.base)
    X=encode(a.profiles,rows)
    y=np.array([r["label"] for r in rows])
    nvalid=np.array([r["valid_letters"] for r in rows])
    old=np.array([r["old_score"] for r in rows])
    group=groups_for(rows)
    print("Cohort:",len(rows),"groups:",len(set(group)), "valid letters:",collections.Counter(nvalid.tolist()),flush=True)
    methods={"strict_10k":nvalid==26,"partial_10k":nvalid>=a.min_valid}
    scores={"frozen_80k":old}
    decisions={"frozen_80k":np.where(np.isfinite(old),old>.30,np.nan)}
    predictions=[]; fold_rows=[]
    for method,eligible in methods.items():
        oof=np.full(len(rows),np.nan)
        decision=np.full(len(rows),np.nan)
        for fold,tr,ca,te in splits(y,group,a.seed):
            tr,ca,te=(v&eligible for v in (tr,ca,te))
            if any(set(y[v])!={0,1} for v in (tr,ca,te)):
                raise ValueError("Both classes required in all partitions")
            model=lgb.LGBMClassifier(**CONFIG,n_jobs=a.jobs)
            model.fit(X[tr],y[tr])
            cal_score=model.booster_.predict(X[ca],num_threads=a.jobs)
            test_score=model.booster_.predict(X[te],num_threads=a.jobs)
            # A fold with insufficient humans must abstain at this operating point.
            threshold=None
            if np.sum(y[ca]==0)>=100:
                threshold=calibrate_99sp(cal_score,y[ca])["threshold"]
                decision[te]=test_score>threshold
            oof[te]=test_score
            fold_rows.append(dict(method=method,fold=fold+1,n_train=int(tr.sum()),n_cal=int(ca.sum()),
                n_cal_human=int(np.sum(ca&(y==0))),n_test=int(te.sum()),threshold=threshold,
                auc=float(roc_auc_score(y[te],test_score))))
            print(method,"fold",fold+1,"auc",round(fold_rows[-1]["auc"],5),"threshold",threshold,flush=True)
        if not np.array_equal(np.isfinite(oof),eligible):
            raise ValueError("Missing or unexpected OOF predictions")
        scores[method],decisions[method]=oof,decision
    for i,r in enumerate(rows):
        for method in scores:
            predictions.append(dict(document=r["document"],label=int(y[i]),cohort=r["cohort"],
                group=int(group[i]),valid_letters=int(nvalid[i]),method=method,
                score=float(scores[method][i]) if np.isfinite(scores[method][i]) else None,
                decision=int(decisions[method][i]) if np.isfinite(decisions[method][i]) else None))
    write_csv(a.out/"predictions.csv",predictions)
    write_csv(a.out/"folds.csv",fold_rows)
    reports=[]
    for method in scores:
        summary=summarize(y,group,scores[method],decisions[method],old,a.bootstrap,a.seed+1000)
        reports.append(dict(method=method,n=len(rows),n_human=int(sum(y==0)),n_ai=int(sum(y==1)),
                            n_groups=len(set(group)),**summary))
        print(method,json.dumps(summary),flush=True)
    write_csv(a.out/"summary.csv",reports)

if __name__=="__main__":
    main()
