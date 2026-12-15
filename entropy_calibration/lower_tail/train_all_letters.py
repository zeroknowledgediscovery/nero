#!/usr/bin/env python3
"""Frozen Notebook 012 group-disjoint holdout; all-letter NERO classifier ablations.

Read existing shared/per-cutoff checkpoints, never invoke NERO. Train on all
strict complete NERO rows, not only rows with Binoculars. Archived detector
scores are evaluation-only, never input features. No tuning on the outer test.
"""
import argparse, collections, json, math, string
from pathlib import Path
from run import ROOT, digest, freeze, read_csv, save_json, sha, write_csv

LETTERS=string.ascii_lowercase
AGG=("minimum","q02","q05","all_median","fixed")
def finite(x):
    try:return math.isfinite(float(x))
    except (ValueError,TypeError):return False
def number(x):return float(x) if finite(x) else float("nan")

def connected_groups(meta):
    import numpy as np
    n=len(meta)
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]; i=parent[i]
        return i
    seen={}
    for i,r in enumerate(meta):
        keys=[("group",r["group_id"]),("hash",r["raw_sha256"])]
        keys.extend(("hash",h) for h in r["crop_hashes"] if h)
        for key in keys:
            if not key[1]:continue
            if key in seen:parent[root(i)]=root(seen[key])
            else:seen[key]=i
    return np.array([root(i) for i in range(n)])

def run_cv(a, meta, blocks, names, cfg, out):
    """Fixed-parameter repeated grouped CV; connected components include raw/crop duplicates."""
    import numpy as np
    import lightgbm as lgb
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.metrics import roc_auc_score
    n=len(meta); y=np.array([r["label"] for r in meta])
    groups=connected_groups(meta)
    models=a.cv_models.split(",") if a.cv_models else list(blocks)
    if not models or len(set(models))!=len(models) or set(models)-set(blocks):
        raise ValueError("unknown or duplicate CV model")
    matrices={m:np.asarray(blocks[m],dtype=np.float32) for m in models}
    methods=["minimum","q02","q05","fixed_q"]+models
    bn=np.array([finite(r["binoculars"]) for r in meta])
    orig=np.array([r["provenance"]!="reacquired" for r in meta])
    long=np.array([r["window"]==80000 for r in meta])
    populations={"all_nero":(np.ones(n,dtype=bool),methods),
        "common_binoculars":(bn,methods+["binoculars"]),
        "common_excluding_reacquired":(bn&orig,methods+["binoculars"]),
        "common_80k":(bn&long,methods+["binoculars"])}
    for c in sorted({r["cohort"] for r in meta if r["label"]==1}):
        mask=np.array([r["label"]==0 or r["cohort"]==c for r in meta])
        populations["all_human_vs_"+c]=(mask,methods)
        populations["common_human_vs_"+c]=(mask&bn,methods+["binoculars"])
    fold_metrics=[];pooled=[];pred_rows=[]
    seeds=[int(v) for v in a.cv_seeds.split(",")]
    if len(set(seeds))!=len(seeds):raise ValueError("duplicate CV seeds")
    def measure(dest,mask,scores,seed,fold):
        for pop,(eligible,ms) in populations.items():
            ix=np.flatnonzero(mask&eligible)
            h=int((y[ix]==0).sum());ai=len(ix)-h
            if not h or not ai:continue
            for m in ms:
                if not np.isfinite(scores[m][ix]).all():raise ValueError("nonfinite score "+m)
                dest.append(dict(seed=seed,fold=fold,population=pop,method=m,n=len(ix),
                    n_human=h,n_ai=ai,auc=roc_auc_score(y[ix],scores[m][ix])))
    for seed in seeds:
        cv=StratifiedGroupKFold(n_splits=a.cv_folds,shuffle=True,random_state=seed)
        scores={m:np.array([r[m] for r in meta],dtype=float) for m in ["minimum","q02","q05","fixed_q","binoculars"]}
        scores.update({m:np.full(n,np.nan) for m in models})
        folds=np.full(n,-1,dtype=int)
        for fold,(train,test) in enumerate(cv.split(np.zeros(n),y,groups),1):
            if set(groups[train])&set(groups[test]):raise ValueError("group leakage")
            if np.any(folds[test]!=-1) or len(set(y[train]))!=2 or len(set(y[test]))!=2:
                raise ValueError("invalid fold")
            folds[test]=fold
            for m,X in matrices.items():
                model=lgb.LGBMClassifier(**cfg)
                model.fit(X[train],y[train])
                scores[m][test]=model.predict_proba(X[test])[:,1]
                print("CV",seed,fold,m,roc_auc_score(y[test],scores[m][test]),flush=True)
            measure(fold_metrics,folds==fold,scores,seed,fold)
        if np.any(folds==-1):raise ValueError("incomplete OOF predictions")
        measure(pooled,np.ones(n,dtype=bool),scores,seed,"pooled")
        for i,r in enumerate(meta):
            pred_rows.append(dict(document=r["document"],label=r["label"],cohort=r["cohort"],
                generator=r["generator"],group_id=r["group_id"],cv_group=int(groups[i]),seed=seed,
                fold=int(folds[i]),provenance=r["provenance"],window=r["window"],
                **{m:float(v[i]) for m,v in scores.items()}))
        write_csv(out/"cv_fold_auc.csv",fold_metrics)
        write_csv(out/"cv_pooled_auc.csv",pooled)
        write_csv(out/"cv_oof_predictions.csv",pred_rows)
    summary=[]
    for pop,(_,ms) in populations.items():
        for m in ms:
            fv=[r["auc"] for r in fold_metrics if r["population"]==pop and r["method"]==m]
            pv=[r["auc"] for r in pooled if r["population"]==pop and r["method"]==m]
            if not fv or not pv:continue
            summary.append(dict(population=pop,method=m,n_folds=len(fv),n_repeats=len(pv),
                fold_mean=np.mean(fv),fold_sd=np.std(fv,ddof=1) if len(fv)>1 else float("nan"),
                pooled_mean=np.mean(pv),pooled_sd=np.std(pv,ddof=1) if len(pv)>1 else float("nan")))
    write_csv(out/"cv_summary.csv",summary)
    write_csv(out/"feature_manifest.csv",[dict(model=k,feature=v) for k in models for v in names[k]])
    save_json(out/"coverage.json",dict(n_score_rows=n,n_groups=len(set(groups)),n_human=int((y==0).sum()),
        n_ai=int((y==1).sum()),n_common=int(bn.sum()),feature_counts={k:len(names[k]) for k in models}))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run_dir",type=Path)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--seed",type=int,default=20261211)
    p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--notebook-features",action="store_true",help="Add exact Notebook 012 per-letter feature ablations")
    p.add_argument("--cv-folds",type=int,default=0,help="Run grouped CV instead of frozen holdout")
    p.add_argument("--cv-seeds",default="42,43,44")
    p.add_argument("--cv-models",default="",help="Comma-separated variant names; default all")
    p.add_argument("--logo-generators",default="",help="Hold out named generator(s), or all; requires --cv-folds")
    p.add_argument("--logo-reference",type=Path,help="Optional existing pooled CV directory for exact matched comparisons")
    a=p.parse_args()
    if a.logo_generators and not a.cv_folds:p.error("--logo-generators requires --cv-folds")
    if a.logo_reference and not a.logo_generators:p.error("--logo-reference requires --logo-generators")
    if a.cv_folds and a.cv_folds<2:p.error("--cv-folds must be >=2")
    if a.cv_models and not a.cv_folds:p.error("--cv-models requires --cv-folds")
    import numpy as np
    import sklearn
    import lightgbm as lgb
    from sklearn.metrics import roc_auc_score
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    protocol=json.loads((a.run_dir/"protocol.json").read_text())
    if sha(a.manifest)!=protocol["manifest_sha256"]:raise ValueError("manifest/protocol hash mismatch")
    if a.seed not in protocol["seeds"]:raise ValueError("seed absent from run")
    ref=ROOT/"notebooks/results012"
    split={r["row_id"]:r for r in read_csv(ref/"split_manifest.csv")}
    previous={r["row_id"]:r for r in read_csv(ref/"test_predictions.csv")}
    archived={r["row_id"]:r for r in read_csv(ref/"document_eligibility.csv") if r["all_document_eligible"].lower()=="true"}
    manifest={r["document"]:r for r in read_csv(a.manifest)}
    rows=[r for r in read_csv(a.run_dir/"scores.csv") if int(r["seed"])==a.seed]
    if len({r["document"] for r in rows})!=len(rows):raise ValueError("duplicate scored IDs")
    if any(r["document"] not in manifest or r["document"] not in split for r in rows):raise ValueError("unknown row IDs")
    rows=[r for r in rows if all(finite(r[k]) for k in AGG) and int(r["valid_letters"])==26]
    cfg=dict(n_estimators=400,learning_rate=.04,num_leaves=15,max_depth=5,min_child_samples=30,
        reg_lambda=5.,colsample_bytree=.85,subsample=.85,subsample_freq=1,random_state=42,
        n_jobs=a.jobs,verbosity=-1,deterministic=True,force_col_wise=True)
    freeze(out/"protocol.json",dict(run_protocol=protocol,score_sha256=sha(a.run_dir/"scores.csv"),
        split_sha256=sha(ref/"split_manifest.csv"),archived_sha256=sha(ref/"document_eligibility.csv"),
        previous_sha256=sha(ref/"test_predictions.csv"),script_sha256=sha(__file__),seed=a.seed,
        lightgbm=lgb.__version__,numpy=np.__version__,sklearn=sklearn.__version__,model_params=cfg,
        notebook_features=a.notebook_features,cv_folds=a.cv_folds,cv_seeds=a.cv_seeds,cv_models=a.cv_models,
        **({"logo_generators":a.logo_generators} if a.logo_generators else {}),
        feature_policy="strict 26-letter complete cases; no source, length, support, compression or comparator features"))
    meta=[];blocks=collections.defaultdict(list);names={}
    for i,r in enumerate(rows,1):
        doc=r["document"];m=manifest[doc];sp=split[doc];old=archived[doc]
        if r["raw_sha256"]!=m["sha256"]:raise ValueError("raw hash mismatch: "+doc)
        if r["group"]!=("AI" if sp["label"]=="1" else "human") or sp["label"]!=old["label"]:raise ValueError("label mismatch: "+doc)
        key=digest(json.dumps([m,a.seed,protocol["mode"],r["raw_sha256"]],sort_keys=True).encode())
        chk=a.run_dir/"checkpoints"/(key+".json")
        z=json.loads(chk.read_text())
        if z["key"]!=key or z["document"]!=doc or z["raw_sha256"]!=r["raw_sha256"] or z["seed"]!=a.seed:raise ValueError("checkpoint identity mismatch: "+doc)
        if set(z["profiles"])!=set(LETTERS) or any(len(z["profiles"][c])!=41 for c in LETTERS):raise ValueError("invalid profile shape: "+doc)
        raw=np.array([[number(v) for v in z["profiles"][c]] for c in LETTERS],dtype=float)
        if np.any(np.isfinite(raw)&(raw<0)):raise ValueError("negative profile")
        mat=np.where(raw>0,raw,np.nan)
        med=np.nanmedian(mat,axis=1)
        if not np.isfinite(med).all():raise ValueError("strict coverage mismatch: "+doc)
        if not np.allclose([np.min(med),np.quantile(med,.02),np.quantile(med,.05),np.median(med),med[LETTERS.index(r["anchor"] or "q")]], [float(r[k]) for k in AGG],rtol=1e-10,atol=1e-12):raise ValueError("aggregation mismatch: "+doc)
        vals=[float(r[k]) for k in AGG]
        ag=vals+[vals[1]-vals[0],vals[2]-vals[1],vals[4]-vals[0],vals[3]-vals[1]]
        agn=list(AGG)+["q02_minus_min","q05_minus_q02","fixed_minus_min","median_minus_q02"]
        rank=[float(r[k]==c) for k in ("rank1","rank2") for c in LETTERS]
        rn=[f"{k}_{c}" for k in ("rank1","rank2") for c in LETTERS]
        # Treat zero and absent estimates as missing, not literal zero entropy.
        # Explicit valid-rate fractions describe the estimator profile, not raw length.
        qidx=LETTERS.index("q");qprofile=mat[qidx].tolist()
        qnames=[f"q_m{j:02}" for j in range(41)]
        mn=[f"median_{c}" for c in LETTERS]
        pn=[f"profile_{c}_m{j:02}" for c in LETTERS for j in range(41)]
        shape=[];sn=[]
        for k,c in enumerate(LETTERS):
            v=mat[k];good=v[np.isfinite(v)];diff=np.diff(v);diff=diff[np.isfinite(diff)]
            vv=[len(good)/41,np.mean(good),np.std(good),np.quantile(good,.1),np.quantile(good,.9),
                np.max(good)-np.min(good),np.mean(np.abs(diff)) if len(diff) else np.nan,
                np.mean(diff>0) if len(diff) else np.nan]
            shape.extend(vv);sn.extend(f"{c}_{s}" for s in ("valid_fraction","mean","std","p10","p90","range","mean_abs_adjacent_change","positive_adjacent_fraction"))
        common=ag+rank
        variants={
            "aggregates":(ag,agn),
            "aggregates_ranks":(common,agn+rn),
            "fixed_q_profile":(qprofile,qnames),
            "all_letter_medians":(common+med.tolist(),agn+rn+mn),
            "all_letter_profiles":(common+med.tolist()+mat.ravel().tolist(),agn+rn+mn+pn),
            "all_letter_geometry":(common+med.tolist()+mat.ravel().tolist()+shape,agn+rn+mn+pn+sn)}
        if a.notebook_features:
            from notebook012_features import profile_features
            notebook=[profile_features(raw[k]) for k in range(26)]
            nn=[f"nb012_{c}_{k}" for c,features in zip(LETTERS,notebook) for k in features]
            nv=[v for features in notebook for v in features.values()]
            # q-only reconstruction provides a direct ablation against all letters.
            qf=notebook[qidx]
            variants["notebook012_q"]=(list(qf.values()),["nb012_q_"+k for k in qf])
            variants["notebook012_all_letters"]=(common+nv,agn+rn+nn)
        for name,(v,nm) in variants.items():
            blocks[name].append(v);names[name]=nm
        path=r["path"].replace("\\","/")
        provenance=("new_replacement" if "/replacements/" in path else "reacquired" if "/recovered/arxiv/" in path or "/recovered/public/" in path else "archive_path_unverified")
        prev=previous.get(doc,{})
        meta.append(dict(document=doc,cohort=sp["cohort"],generator=sp["generator"],label=int(sp["label"]),
            group_id=sp["group_id"],split=sp["split"],raw_sha256=r["raw_sha256"],provenance=provenance,window=int(r["window"]),
            minimum=-vals[0],q02=-vals[1],q05=-vals[2],fixed_q=-vals[4],
            historical_trained=number(prev.get("nero_tuned")),binoculars=-number(old["binoculars_score"]) if provenance!="new_replacement" else float("nan"),
            crop_hashes=z["crop_sha256"]))
        if i%500==0:print("Loaded",i,"/",len(rows),flush=True)
    if a.logo_generators:
        from logo import run_logo
        run_logo(a,meta,blocks,names,cfg,out,connected_groups(meta))
        return
    if a.cv_folds:
        run_cv(a,meta,blocks,names,cfg,out)
        return
    tr=np.array([r["split"]=="train" for r in meta]);te=np.array([r["split"]=="test" for r in meta])
    if not np.all(tr|te):raise ValueError("unknown split")
    train_groups={r["group_id"] for r in meta if r["split"]=="train"}
    train_hashes={r["raw_sha256"] for r in meta if r["split"]=="train"}
    train_crops={h for r in meta if r["split"]=="train" for h in r["crop_hashes"]}
    if train_groups & {r["group_id"] for r in meta if r["split"]=="test"}:raise ValueError("group leakage")
    # Keep the historical split; exclude exact raw/crop duplicates across partitions.
    excluded=[]
    for i,r in enumerate(meta):
        if te[i] and (r["raw_sha256"] in train_hashes or train_crops.intersection(r["crop_hashes"])):
            te[i]=False;excluded.append(dict(document=r["document"],reason="cross_split_raw_or_crop_hash"))
    write_csv(out/"cross_split_exclusions.csv",excluded,fields=["document","reason"])
    y=np.array([r["label"] for r in meta]);idx=np.flatnonzero(te)
    preds=[{k:v for k,v in meta[i].items() if k!="crop_hashes"} for i in idx]
    models=[]
    for name,features in blocks.items():
        X=np.asarray(features,dtype=np.float32)
        model=lgb.LGBMClassifier(**cfg)
        model.fit(X[tr],y[tr])
        prob=model.predict_proba(X[te])[:,1]
        for r,v in zip(preds,prob):r[name]=float(v)
        model.booster_.save_model(str(out/(name+".txt")))
        print(name,X.shape[1],roc_auc_score(y[te],prob),flush=True)
        models.append(name)
    write_csv(out/"feature_manifest.csv",[dict(model=k,feature=v) for k,vs in names.items() for v in vs])
    write_csv(out/"test_predictions.csv",preds)
    methods=["minimum","q02","q05","fixed_q","historical_trained",*models]
    common=[r for r in preds if finite(r["binoculars"]) and finite(r["historical_trained"])]
    full=[r for r in preds if finite(r["historical_trained"])]
    populations={"all_nero_test":(full,methods),
        "common_binoculars":(common,methods+["binoculars"]),
        "common_excluding_reacquired":([r for r in common if r["provenance"]!="reacquired"],methods+["binoculars"]),
        "common_80k":([r for r in common if r["window"]==80000],methods+["binoculars"])}
    for c in sorted({r["cohort"] for r in preds if r["label"]==1}):
        populations["all_human_vs_"+c]=([r for r in full if r["label"]==0 or r["cohort"]==c],methods)
        populations["common_human_vs_"+c]=([r for r in common if r["label"]==0 or r["cohort"]==c],methods+["binoculars"])
    metrics=[]
    for pop,(rr,ms) in populations.items():
        h=sum(r["label"]==0 for r in rr);ai=len(rr)-h
        if not h or not ai:continue
        for m in ms:
            if not all(finite(r[m]) for r in rr):raise ValueError("inconsistent comparison population")
            metrics.append(dict(population=pop,method=m,n=len(rr),n_human=h,n_ai=ai,
                auc=roc_auc_score([r["label"] for r in rr],[r[m] for r in rr])))
    write_csv(out/"auc.csv",metrics)
    save_json(out/"coverage.json",dict(n_score_rows=len(rows),n_train=int(tr.sum()),n_test=int(te.sum()),
        n_common=len(common),n_cross_split_excluded=len(excluded),
        feature_counts={k:len(v) for k,v in names.items()}))
    print("Train",int(tr.sum()),"test",int(te.sum()),"common",len(common),flush=True)
if __name__=="__main__":main()
