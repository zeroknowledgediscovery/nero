#!/usr/bin/env python3
"""Full archived-corpus length-band reconstruction, validation and candidate fitting.

Offline only. Keep the existing webapp model and its semantics unchanged.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import math
import os
from pathlib import Path

import lightgbm as lgb
import numpy as np
import sklearn
from sklearn.model_selection import StratifiedGroupKFold

from engine import ROOT, SEED, WINDOW, LETTERS, FEATURE_COUNT, FEATURE_SHA, BINARY_SHA
from engine import aggregate, normalize_input, score_window, binary_check
from build_model import RUN_ROOT, EXPECTED, keyed, require_hash
from length_sweep import CROP_POLICY, BASELINE_POLICY, PROFILE_SCHEMA, LEGACY_PROFILE_SCRIPT_SHA, resolve_source
from train_10k import CONFIG, partial_vector
from train_all_letters import connected_groups
from run import read_csv, write_csv, digest, sha, freeze, save_json

LENGTHS = (100, 500, 1000, 2000, 4000, 5000, 6000, 8000, 10000,
           12000, 20000, 40000, 60000, 70000, 80000)
BANDS = ("0_5k", "5_10k", "10_60k", "gt_60k")
BOUNDS = dict(zip(BANDS, ((1, 5000), (5001, 10000), (10001, 60000), (60001, 80000))))
CROP = "nested prefixes of exact archived shared window, including actual archived length"
SCORE_SCHEMA = "length-band-partial-nb012-v1"
FIELDS = ("document", "label", "cohort", "generator", "length", "band", "window_sha256",
          "profile_key", "status", "valid_letters", "q02", "error")
METRICS = ("auc", "coverage", "coverage_human", "coverage_ai", "specificity",
           "sensitivity", "correct_human_per_attempt", "correct_ai_per_attempt")


def band(n):
    if not 0 < n <= WINDOW:
        raise ValueError("Length must be in 1..80000 normalized characters")
    return BANDS[0 if n <= 5000 else 1 if n <= 10000 else 2 if n <= 60000 else 3]


def lengths_for(n, grid):
    # Retain shorter original documents, rather than filtering to strict 80k.
    return sorted({k for k in grid if k <= n} | {n})


def key_for(doc, n, crop_hash):
    ident = dict(document=doc, length=n, window_sha256=crop_hash)
    return ident, digest(json.dumps(ident, sort_keys=True).encode()) + ".json"


def check_profiles(p):
    if (set(p) != set(LETTERS) or any(len(v) != 41 or any(x is not None and
            (not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0)
            for x in v) for v in p.values())):
        raise ValueError("Invalid 26 x 41 profile")
    return aggregate(p, "q")


def load_archive(run_dir, manifest):
    ref = ROOT / "notebooks/results012"
    for path, k in ((manifest, "manifest"), (run_dir/"scores.csv", "scores"),
                    (ref/"split_manifest.csv", "split"), (ref/"document_eligibility.csv", "eligibility")):
        require_hash(path, EXPECTED[k])
    protocol = json.loads((run_dir/"protocol.json").read_text())
    for k, v in dict(mode="shared", depth=200000, cutoffs=list(range(41)), seeds=[SEED],
                     binary_sha256=BINARY_SHA, manifest_sha256=EXPECTED["manifest"]).items():
        if protocol.get(k) != v:
            raise ValueError("Archive protocol mismatch: "+k)
    manifests = keyed(read_csv(manifest), "document")
    splits = keyed(read_csv(ref/"split_manifest.csv"), "row_id")
    eligible = keyed([r for r in read_csv(ref/"document_eligibility.csv")
                       if r["all_document_eligible"].lower()=="true"], "row_id")
    scores = keyed(read_csv(run_dir/"scores.csv"), "document")
    if set(scores) != set(manifests):
        raise ValueError("Frozen scored archive and recovered manifest differ; audit missing documents before fitting")
    rows = []
    for doc, m in manifests.items():
        s, sp, old = scores[doc], splits[doc], eligible[doc]
        if (int(s["seed"])!=SEED or s["raw_sha256"]!=m["sha256"]
                or sp["label"]!=old["label"] or sp["label"] not in ("0","1")
                or s["group"]!=("AI" if sp["label"]=="1" else "human")
                or (s["anchor"] or "q")!="q"):
            raise ValueError("Archive identity mismatch: "+doc)
        k = digest(json.dumps([m, SEED, "shared", s["raw_sha256"]], sort_keys=True).encode())
        path = run_dir/"checkpoints"/(k+".json")
        z = json.loads(path.read_text())
        n, nfull = int(m["window"]), int(z["normalized_length"])
        h, starts = z["crop_sha256"], z["starts"]
        if (z["key"]!=k or z["document"]!=doc or z["seed"]!=SEED
                or z["raw_sha256"]!=s["raw_sha256"] or len(h)!=41 or len(set(h))!=1
                or len(starts)!=41 or len(set(starts))!=1 or not 0<n<=min(WINDOW,nfull)
                or not 0<=int(starts[0])<=nfull-n):
            raise ValueError("Bad original checkpoint: "+doc)
        ag = check_profiles(z["profiles"])
        if ag["valid_letters"]!=int(s["valid_letters"]):
            raise ValueError("Archive valid letter mismatch: "+doc)
        if ag["q02"] is not None and not np.isclose(ag["q02"], float(s["q02"]), rtol=1e-10, atol=1e-12):
            raise ValueError("Archive Q02 mismatch: "+doc)
        rows.append(dict(document=doc,label=int(sp["label"]),cohort=sp["cohort"],
                         generator=sp["generator"],group_id=sp["group_id"],raw_sha256=m["sha256"],
                         source_path=m["path"],kind=m["kind"],normalized_length=nfull,
                         archive_length=n,archive_start=int(starts[0]),archive_window_sha256=h[0],
                         checkpoint=str(path),archive_valid_letters=ag["valid_letters"]))
    # These are the known frozen archive counts, not a complete-case filter.
    if len(rows)!=8167 or sum(r["archive_valid_letters"]==26 for r in rows)!=7978:
        raise ValueError("Expected all 8,167 recovered scored records, including 189 incomplete profiles")
    return sorted(rows,key=lambda r:r["document"])


def verify_reuse(path):
    meta = json.loads((path/"protocol.json").read_text())
    old = (meta.get("crop_policy")==CROP_POLICY and meta.get("baseline_policy")==BASELINE_POLICY
           and (meta.get("profile_schema")==PROFILE_SCHEMA or
                ("profile_schema" not in meta and meta.get("script_sha256")==LEGACY_PROFILE_SCRIPT_SHA)))
    new = meta.get("crop_policy")==CROP and meta.get("profile_schema")==PROFILE_SCHEMA
    if (meta.get("archive_sha256")!=EXPECTED or meta.get("binary_sha256")!=BINARY_SHA
            or not (old or new) or not (path/"profiles").is_dir()):
        raise ValueError("Incompatible cached profile directory: "+str(path))
    return path/"profiles"


def crop_source(row, maps):
    p = resolve_source(row["source_path"],maps)
    raw = p.read_bytes()
    if digest(raw)!=row["raw_sha256"]:
        raise ValueError("Raw source hash mismatch: "+str(p))
    txt = normalize_input(raw,row["kind"])
    n, start = row["archive_length"],row["archive_start"]
    crop = txt[start:start+n]
    if len(txt)!=row["normalized_length"] or len(crop)!=n or digest(crop)!=row["archive_window_sha256"]:
        raise ValueError("Normalized source/crop hash mismatch: "+str(p))
    return crop


def one_doc(row, grid, maps, binary, timeout, out, reuse):
    wanted=lengths_for(row["archive_length"],grid)
    base={k:row[k] for k in ("document","label","cohort","generator")}
    def record(n, **kw):
        return dict(base,length=n,band=band(n),window_sha256="",profile_key="",status="error",
                    valid_letters="",q02="",error="") | kw
    try:
        crop=crop_source(row,maps)
        archive=json.loads(Path(row["checkpoint"]).read_text())
    except Exception as e:
        return [record(n,error=f"source: {type(e).__name__}: {e}") for n in wanted]
    result=[]
    for n in wanted:
        window=crop[:n]
        identity,key=key_for(row["document"],n,digest(window))
        p=out/"profiles"/key
        try:
            cached=p if p.is_file() else next((d/key for d in reuse if (d/key).is_file()),None)
            if cached:
                z=json.loads(cached.read_text())
                if any(z.get(k)!=v for k,v in identity.items()):
                    raise ValueError("Cache identity mismatch: "+str(cached))
                profiles=z["profiles"]
            elif n==row["archive_length"]:
                profiles=archive["profiles"]
            else:
                profiles=score_window(window,binary,timeout=timeout)
            ag=check_profiles(profiles)
            if not p.exists():
                save_json(p,dict(identity,profiles=profiles))
            result.append(record(n,window_sha256=identity["window_sha256"],profile_key=key,
                                 status="ok",valid_letters=ag["valid_letters"],q02=ag["q02"]))
        except Exception as e:
            result.append(record(n,window_sha256=identity["window_sha256"],
                                 error=f"profile: {type(e).__name__}: {e}"))
    return result


def reconstruct(docs, grid, maps, binary, timeout, out, reuse, jobs):
    (out/"profiles").mkdir(exist_ok=True)
    result=[]
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures=[pool.submit(one_doc,r,grid,maps,binary,timeout,out,reuse) for r in docs]
        for i,f in enumerate(cf.as_completed(futures),1):
            result.extend(f.result())
            if i%50==0 or i==len(docs):
                print(f"Reconstructed/verified {i:,}/{len(docs):,} documents; {len(result):,} windows",flush=True)
    result.sort(key=lambda r:(r["document"],r["length"]))
    write_csv(out/"profile_index.csv",result,fields=FIELDS)
    errors=[r for r in result if r["status"]!="ok"]
    write_csv(out/"reconstruction_errors.csv",errors,fields=FIELDS)
    print(f"Windows: {len(result):,}; profile/source errors: {len(errors):,}",flush=True)


def verify_index(docs, grid, index):
    dmap={d["document"]:d for d in docs}
    want={(d["document"],n) for d in docs for n in lengths_for(d["archive_length"],grid)}
    have=set()
    for r in index:
        n=int(r["length"]); key=(r["document"],n)
        if key in have or key not in want: raise ValueError("Unexpected/duplicate attempted window")
        have.add(key); d=dmap[r["document"]]
        if int(r["label"])!=d["label"] or r["cohort"]!=d["cohort"] or r["generator"]!=d["generator"] or r["band"]!=band(n):
            raise ValueError("Window identity differs from frozen document")
        if r["status"]=="ok":
            _,k=key_for(r["document"],n,r["window_sha256"])
            if r["profile_key"]!=k or not 0<=int(r["valid_letters"])<=26:
                raise ValueError("Invalid profile index")
        elif r["status"]!="error": raise ValueError("Invalid status")
    if have!=want: raise ValueError("Incomplete attempt index; complete reconstruction first")


def group_folds(docs,index,seed):
    hashes=collections.defaultdict(list)
    for r in index:
        if r["window_sha256"]: hashes[r["document"]].append(r["window_sha256"])
    meta=[dict(group_id=d["group_id"],raw_sha256=d["raw_sha256"],
               crop_hashes=[d["archive_window_sha256"],*hashes[d["document"]]]) for d in docs]
    g=connected_groups(meta)
    y=np.array([d["label"] for d in docs]); fold=np.full(len(y),-1)
    cv=StratifiedGroupKFold(5,shuffle=True,random_state=seed)
    for f,(_,te) in enumerate(cv.split(np.zeros(len(y)),y,g)): fold[te]=f
    for f in range(5):
        a,b,c=fold==f,fold==(f+1)%5,(fold!=f)&(fold!=(f+1)%5)
        if any(set(g[x])&set(g[z]) for x,z in ((a,b),(a,c),(b,c))) or any(set(y[x])!={0,1} for x in (a,b,c)):
            raise ValueError("Invalid group-disjoint partitions")
    if np.any(fold<0): raise ValueError("Unassigned fold")
    return {d["document"]:(int(k),int(f)) for d,k,f in zip(docs,g,fold)}


def weights(ids):
    """One total unit of weight per represented document."""
    _,inv,n=np.unique(ids,return_inverse=True,return_counts=True)
    return 1./n[inv]


def fit_weights(ids):
    w=weights(ids)
    return w/w.mean()  # mean unit weight preserves regularization scale


def calibrate(scores,y,w,ids,target=.99,min_humans=100):
    h=y==0
    if len(set(ids[h]))<min_humans or not h.any() or not (~h).any():
        raise ValueError("Insufficient scorable calibration documents for the high-specificity threshold")
    s=scores[h]; w_h=w[h]
    ix=np.argsort(s,kind="stable"); s=s[ix]; w_h=w_h[ix]
    cut=float(s[min(np.searchsorted(np.cumsum(w_h),target*w_h.sum(),side="left"),len(s)-1)])
    spec=float(w[h&(scores<=cut)].sum()/w[h].sum())
    if spec+1e-12<target: raise ValueError("Calibration threshold fails target specificity")
    return dict(threshold=cut,target_specificity=target,cal_specificity=spec,
                cal_sensitivity=float(w[(~h)&(scores>cut)].sum()/w[~h].sum()),
                n_cal_human_docs=len(set(ids[h])),n_cal_ai_docs=len(set(ids[~h])))


def get_features(out,b,rows,min_valid,index_sha):
    loc=out/"features"/b; loc.mkdir(parents=True,exist_ok=True)
    mask=np.array([r["status"]=="ok" and int(r["valid_letters"])>=min_valid for r in rows])
    selected=np.flatnonzero(mask)
    if not len(selected): raise ValueError("No scorable windows in band "+b)
    expected=dict(index_sha=index_sha,feature_sha=FEATURE_SHA,min_valid=min_valid,n=len(selected))
    freeze(loc/"protocol.json",expected)
    dst=loc/"features.npy"
    if not dst.is_file():
        tmp=loc/"features.tmp.npy"
        X=np.lib.format.open_memmap(tmp,mode="w+",dtype=np.float32,shape=(len(selected),FEATURE_COUNT))
        for j,i in enumerate(selected):
            r=rows[i]; z=json.loads((out/"profiles"/r["profile_key"]).read_text())
            for k,v in dict(document=r["document"],length=int(r["length"]),window_sha256=r["window_sha256"]).items():
                if z[k]!=v: raise ValueError("Profile identity mismatch in fit")
            ag=check_profiles(z["profiles"])
            if ag["valid_letters"]!=int(r["valid_letters"]) or (ag["q02"] is not None and
                    not np.isclose(ag["q02"],float(r["q02"]),rtol=1e-10,atol=1e-12)):
                raise ValueError("Profile summary mismatch in fit")
            X[j]=partial_vector(z["profiles"])
            if (j+1)%1000==0: print(b,"encoded",j+1,"/",len(selected),flush=True)
        X.flush(); del X; os.replace(tmp,dst)
    X=np.load(dst,mmap_mode="r")
    if X.shape!=(len(selected),FEATURE_COUNT) or X.dtype!=np.float32:
        raise ValueError("Invalid feature cache")
    return X,selected


def fit_band(out,b,rows,assign,min_valid,index_sha,jobs,target,save_models):
    X,sel=get_features(out,b,rows,min_valid,index_sha)
    ids=np.array([r["document"] for r in rows]); y=np.array([int(r["label"]) for r in rows])
    gr=np.array([assign[d][0] for d in ids]); f=np.array([assign[d][1] for d in ids])
    w=weights(ids)  # Among all attempted windows in this band.
    oof=np.full(len(rows),np.nan); decisions=np.full(len(rows),np.nan)
    thresholds=np.full(len(rows),np.nan); foldlog=[]
    loc=out/"fold_cache"/b; loc.mkdir(parents=True,exist_ok=True)
    for k in range(5):
        tr=np.flatnonzero((f[sel]!=k)&(f[sel]!=(k+1)%5))
        ca=np.flatnonzero(f[sel]==(k+1)%5); te=np.flatnonzero(f[sel]==k)
        if any(set(y[sel[z]])!={0,1} for z in (tr,ca,te)):
            raise ValueError(f"Insufficient class support: {b} fold {k+1}")
        if any(set(gr[sel[x]])&set(gr[sel[z]]) for x,z in ((tr,ca),(tr,te),(ca,te))):
            raise ValueError("Group leakage in band")
        cache=loc/f"fold_{k+1}.json"
        if cache.is_file():
            z=json.loads(cache.read_text())
            if z["indices"]!=sel[te].tolist(): raise ValueError("Fold cache identity mismatch")
            log=z["log"]; pred=np.asarray(z["scores"],float)
        else:
            model=lgb.LGBMClassifier(**CONFIG,n_jobs=jobs)
            model.fit(X[tr],y[sel[tr]],sample_weight=fit_weights(ids[sel[tr]]))
            cal_scores=model.booster_.predict(X[ca],num_threads=jobs)
            log=calibrate(cal_scores,y[sel[ca]],w[sel[ca]],ids[sel[ca]],target)
            pred=model.booster_.predict(X[te],num_threads=jobs)
            log.update(band=b,fold=k+1,n_fit_windows=len(tr),n_cal_windows=len(ca),n_test_windows=len(te),
                       n_fit_docs=len(set(ids[sel[tr]])),n_test_docs=len(set(ids[sel[te]])))
            save_json(cache,dict(indices=sel[te].tolist(),scores=pred.tolist(),log=log))
        if len(pred)!=len(te) or not np.isfinite(pred).all(): raise ValueError("Invalid cached fold predictions")
        oof[sel[te]]=pred; decisions[sel[te]]=pred>log["threshold"]; thresholds[sel[te]]=log["threshold"]
        foldlog.append(log); print(b,"test fold",k+1,"threshold",round(log["threshold"],5),flush=True)
    if set(np.flatnonzero(np.isfinite(oof)))!=set(sel): raise ValueError("Missing held-out scores")
    # Final candidate: four folds for fitting, fold 1 for calibration; OOF is the
    # validation of the training procedure, not independent validation of this exact booster.
    if save_models:
        model_dir=out/"models"; model_dir.mkdir(exist_ok=True)
        path=model_dir/(b+".txt"); meta=model_dir/(b+".json")
        if not (path.is_file() and meta.is_file()):
            tr=np.flatnonzero(f[sel]!=0); ca=np.flatnonzero(f[sel]==0)
            model=lgb.LGBMClassifier(**CONFIG,n_jobs=jobs)
            model.fit(X[tr],y[sel[tr]],sample_weight=fit_weights(ids[sel[tr]]))
            log=calibrate(model.booster_.predict(X[ca],num_threads=jobs),y[sel[ca]],w[sel[ca]],ids[sel[ca]],target)
            tmp=path.with_suffix(".tmp"); model.booster_.save_model(str(tmp)); os.replace(tmp,path)
            save_json(meta,dict(band=b,length_min=BOUNDS[b][0],length_max=BOUNDS[b][1],
                           training_grid_observed=sorted({int(rows[i]["length"]) for i in sel[tr]}),
                           archive_index_sha256=index_sha,positive_label=1,
                           feature_count=FEATURE_COUNT,feature_sha256=FEATURE_SHA,
                           binary_sha256=BINARY_SHA,min_valid_letters=min_valid,profile_schema=SCORE_SCHEMA,
                           model_sha256=sha(path),calibration=log,decision_rule="score > threshold",
                           fit_folds=[2,3,4,5],calibration_fold=1,scope="offline candidate, not deployed"))
        elif json.loads(meta.read_text()).get("model_sha256")!=sha(path):
            raise ValueError("Candidate model hash mismatch")
    predrows=[]
    for i,r in enumerate(rows):
        predrows.append(dict(r,group=int(gr[i]),fold=int(f[i])+1,
            score=float(oof[i]) if np.isfinite(oof[i]) else None,
            decision=int(decisions[i]) if np.isfinite(decisions[i]) else None,
            threshold=float(thresholds[i]) if np.isfinite(thresholds[i]) else None))
    for log in foldlog:
        fm=report([r for r in predrows if r["fold"]==log["fold"]],0,0)
        log.update({f"test_{k}":fm[k] for k in ("auc","coverage","specificity","sensitivity","n_windows","n_scored")})
    return predrows,foldlog


def metric_setup(rows):
    y=np.array([int(r["label"]) for r in rows])
    ids=np.array([r["document"] for r in rows]); g=np.array([int(r["group"]) for r in rows])
    s=np.array([float(r["score"]) if r["score"] not in (None,"") else np.nan for r in rows])
    d=np.array([float(r["decision"]) if r["decision"] not in (None,"") else np.nan for r in rows])
    valid=np.isfinite(s); h=y==0; a=~h
    w=weights(ids)
    _,g_inv=np.unique(g,return_inverse=True)
    # Exact weighted Mann-Whitney AUC with half credit for tied scores.
    ii=np.flatnonzero(valid); order=ii[np.argsort(s[ii],kind="stable")]
    _,ties=np.unique(s[order],return_inverse=True)
    terms=((valid,np.ones(len(y),bool)),(valid&h,h),(valid&a,a),
           (h&(d==0),h&np.isfinite(d)),(a&(d==1),a&np.isfinite(d)),(h&(d==0),h),(a&(d==1),a))
    ng=int(g_inv.max())+1 if len(g_inv) else 0
    nums=np.column_stack([np.bincount(g_inv,weights=w*n,minlength=ng) for n,_ in terms])
    dens=np.column_stack([np.bincount(g_inv,weights=w*n,minlength=ng) for _,n in terms])
    def calc(group_counts):
        ww=w[order]*group_counts[g_inv[order]]
        p=np.bincount(ties,weights=ww*(y[order]==1))
        n=np.bincount(ties,weights=ww*(y[order]==0))
        auc=float(np.sum(p*(np.cumsum(n)-.5*n))/(p.sum()*n.sum())) if p.sum()>0 and n.sum()>0 else np.nan
        num=np.sum(group_counts[:,None]*nums,axis=0); den=np.sum(group_counts[:,None]*dens,axis=0)
        return np.r_[auc,np.divide(num,den,out=np.full(len(terms),np.nan),where=den>0)]
    return calc,ng


def report(rows,reps,seed):
    calc,ng=metric_setup(rows); point=calc(np.ones(ng))
    r=dict(n_windows=len(rows),n_documents=len({z["document"] for z in rows}),
           n_groups=ng,n_human_windows=sum(int(z["label"])==0 for z in rows),
           n_ai_windows=sum(int(z["label"])==1 for z in rows),
           n_scored=sum(z["score"] not in (None,"") for z in rows),
           n_errors=sum(z["status"]!="ok" for z in rows))
    r.update({k:float(v) for k,v in zip(METRICS,point)})
    rng=np.random.default_rng(seed)
    draws=np.array([calc(np.bincount(rng.integers(ng,size=ng),minlength=ng)) for _ in range(reps)]) if reps and ng>1 else None
    for j,k in enumerate(METRICS):
        v=draws[:,j] if draws is not None else np.array([])
        v=v[np.isfinite(v)]
        lo,hi=np.quantile(v,[.025,.975]) if len(v) else (None,None)
        r.update({k+"_lo":lo,k+"_hi":hi,k+"_bootstrap_valid":len(v),
                  k+"_ci_degenerate":bool(lo==hi) if len(v) else None})
    return r


def reports(out,pred,grid,reps,seed):
    groups=collections.defaultdict(list)
    for r in pred:
        b=r["band"]; n=int(r["length"])
        groups[("band",b,b)].append(r)
        groups[("length",b,str(n) if n in grid else "non_grid_full")].append(r)
        groups[("cohort",b,r["cohort"])].append(r)
        v=int(r["valid_letters"]) if r["status"]=="ok" else -1
        support="error" if v<0 else "0" if not v else "1-4" if v<5 else "5-9" if v<10 else "10-19" if v<20 else "20-25" if v<26 else "26"
        groups[("support",b,support)].append(r)
    for b in BANDS:
        rs=groups[("band",b,b)]
        for source in sorted({r["cohort"] for r in rs if int(r["label"])==1}):
            groups[("human_vs_generator",b,source)]=[r for r in rs if int(r["label"])==0 or r["cohort"]==source]
    by=collections.defaultdict(list)
    for (kind,b,name),rs in sorted(groups.items()):
        if rs:
            by[kind].append(dict(band=b,subset=name,**report(rs,reps if kind in ("band","length") else 0,seed)))
    for k,rs in by.items(): write_csv(out/(k+"_summary.csv"),rs)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir",type=Path,default=RUN_ROOT/"archive_variable_shared")
    p.add_argument("--manifest",type=Path,default=RUN_ROOT/"manifests_variable/archive.csv")
    p.add_argument("--binary",type=Path,default=ROOT/"bin/nero_new")
    p.add_argument("--out",type=Path,default=RUN_ROOT/"classifier_length_bands_v1")
    p.add_argument("--lengths",type=int,nargs="+",default=LENGTHS)
    p.add_argument("--stage",choices=("plan","profiles","fit","all"),default="all")
    p.add_argument("--jobs",type=int,default=12)
    p.add_argument("--train-jobs",type=int,default=8)
    p.add_argument("--timeout",type=int,default=120)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--bootstrap",type=int,default=2000)
    p.add_argument("--min-valid",type=int,default=1,help="Minimum positive letter medians, never score all-zero/absent profiles")
    p.add_argument("--target-specificity",type=float,default=.99)
    p.add_argument("--path-map",action="append",default=[],metavar="OLD=NEW")
    p.add_argument("--reuse-profiles",type=Path,action="append",default=[],metavar="PREVIOUS_RUN")
    p.add_argument("--no-default-reuse",action="store_true")
    p.add_argument("--allow-errors",action="store_true",help="Explicitly count source/native failures as abstentions during fit")
    p.add_argument("--no-models",action="store_true",help="Validate only; do not save four final private candidate boosters")
    a=p.parse_args()
    grid=sorted(set(a.lengths))
    if set(map(band,grid))!=set(BANDS): p.error("Provide at least one length in each band")
    if min(a.jobs,a.train_jobs,a.timeout)<1 or a.bootstrap<0 or not 1<=a.min_valid<=26 or not 0<a.target_specificity<1:
        p.error("Invalid jobs/timeout/bootstrap/min-valid/target")
    maps=[]
    for s in a.path_map:
        if "=" not in s: p.error("--path-map requires OLD=NEW")
        old,new=s.split("=",1); maps.append((Path(old),Path(new)))
    a.out.mkdir(parents=True,exist_ok=True)
    ignore=a.out/".gitignore"
    if not ignore.exists(): ignore.write_text("profiles/\nfeatures/\nfold_cache/\nmodels/\ndocuments.csv\nprofile_index.csv\nreconstruction_errors.csv\noof_predictions.csv\nfold_assignment.csv\nrun.log\n")
    docs=load_archive(a.run_dir,a.manifest)
    paths=[*a.reuse_profiles]
    if not a.no_default_reuse:
        paths.extend(x for x in (RUN_ROOT/"length_sweep_full_5k",RUN_ROOT/"length_sweep") if x.is_dir())
    paths=list(dict.fromkeys(x.resolve() for x in paths))
    reuse=tuple(verify_reuse(x) for x in paths)
    dependencies=[Path(__file__),Path(__file__).with_name("train_10k.py"),Path(__file__).with_name("engine.py"),
                  ROOT/"entropy_calibration/lower_tail/notebook012_features.py",
                  ROOT/"entropy_calibration/lower_tail/run.py"]
    freeze(a.out/"protocol.json",dict(archive_sha256=EXPECTED,binary_sha256=BINARY_SHA,profile_schema=PROFILE_SCHEMA,
        crop_policy=CROP,grid=grid,seed=a.seed,min_valid=a.min_valid,target_specificity=a.target_specificity,
        bootstrap=a.bootstrap,config=CONFIG,feature_sha=FEATURE_SHA,score_schema=SCORE_SCHEMA,
        sources={str(x.relative_to(ROOT)):sha(x) for x in dependencies},
        sklearn=sklearn.__version__,numpy=np.__version__,lightgbm=lgb.__version__))
    write_csv(a.out/"documents.csv",docs)
    save_json(a.out/"archive_scope.json",dict(original_eligible=8357,recovered_nonempty=len(docs),
        originally_strict=sum(d["archive_valid_letters"]==26 for d in docs),
        missing_sources=183,normalized_empty=7,selected_documents=len(docs)))
    plan=collections.Counter(band(n) for d in docs for n in lengths_for(d["archive_length"],grid))
    n=sum(plan.values())
    print("Corpus",len(docs),"documents; labels",dict(collections.Counter(d["label"] for d in docs)),
          "; windows",dict(plan),"; native-call upper bound before other cache reuse",26*(n-len(docs)),flush=True)
    if a.stage=="plan": return
    if a.stage in ("profiles","all"):
        reconstruct(docs,grid,maps,binary_check(a.binary),a.timeout,a.out,reuse,a.jobs)
    if a.stage=="profiles": return
    index=read_csv(a.out/"profile_index.csv"); verify_index(docs,grid,index)
    nerr=sum(r["status"]!="ok" for r in index)
    if nerr and not a.allow_errors:
        raise RuntimeError(f"{nerr} attempted windows have errors; resume --stage profiles, or explicitly use --allow-errors")
    assign=group_folds(docs,index,a.seed)
    write_csv(a.out/"fold_assignment.csv",[dict(document=d["document"],group=assign[d["document"]][0],
                  fold=assign[d["document"]][1]+1,label=d["label"],cohort=d["cohort"]) for d in docs])
    index_sha=sha(a.out/"profile_index.csv")
    freeze(a.out/"fit_protocol.json",dict(protocol_sha=sha(a.out/"protocol.json"),index_sha=index_sha,
           fold_sha=sha(a.out/"fold_assignment.csv"),design="five group-disjoint rotations: 3 fit, 1 calibration, 1 test",
           weighting="each document equal total within band (fit: scorable windows; evaluation: attempted windows)",
           error_policy="explicit abstentions" if nerr else "no errors"))
    allpred=[]; allfolds=[]; progress=[]
    for b in BANDS:
        rows=[r for r in index if r["band"]==b]
        pred,folds=fit_band(a.out,b,rows,assign,a.min_valid,index_sha,a.train_jobs,a.target_specificity,not a.no_models)
        allpred.extend(pred); allfolds.extend(folds)
        write_csv(a.out/"oof_predictions.csv",allpred)
        write_csv(a.out/"fold_thresholds.csv",allfolds)
        point=report(pred,0,a.seed)
        progress.append(dict(band=b,**point))
        write_csv(a.out/"band_progress.csv",progress)
        print(b,"held-out AUC",point["auc"],"coverage",point["coverage"],"specificity",point["specificity"],"sensitivity",point["sensitivity"],flush=True)
    reports(a.out,allpred,grid,a.bootstrap,a.seed+1000)
    print("Complete:",a.out/"band_summary.csv",flush=True)


if __name__=="__main__":
    main()
