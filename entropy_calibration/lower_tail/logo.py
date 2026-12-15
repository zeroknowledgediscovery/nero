"""Generator-held-out evaluation using frozen all-letter classifier features."""
import collections
import json
from pathlib import Path
from run import read_csv, write_csv, save_json, sha, freeze

def run_logo(a, meta, blocks, names, cfg, out, groups):
    import numpy as np
    import lightgbm as lgb
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.metrics import roc_auc_score
    n=len(meta)
    y=np.array([r["label"] for r in meta])
    gen=np.array([r["generator"] for r in meta])
    available=sorted(set(gen[y==1]))
    targets=available if a.logo_generators=="all" else [v.strip() for v in a.logo_generators.split(",")]
    if len(set(targets))!=len(targets) or set(targets)-set(available):
        raise ValueError(f"Unknown/duplicate target; available generators: {available}")
    if not np.all(gen[y==0]=="human") or "human" in available:
        raise ValueError("unexpected human/generator labels")
    models=a.cv_models.split(",") if a.cv_models else ["all_letter_profiles","notebook012_all_letters"]
    if len(set(models))!=len(models) or set(models)-set(blocks):
        raise ValueError("unknown/duplicate feature set")
    matrices={m:np.asarray(blocks[m],dtype=np.float32) for m in models}
    seeds=[int(v) for v in a.cv_seeds.split(",")]
    if len(set(seeds))!=len(seeds):
        raise ValueError("duplicate seeds")
    bn=np.array([np.isfinite(r["binoculars"]) for r in meta])
    orig=np.array([r["provenance"]!="reacquired" for r in meta])
    long=np.array([r["window"]==80000 for r in meta])
    fixed=["minimum","q02","q05","fixed_q"]
    base={m:np.array([r[m] for r in meta],dtype=float) for m in fixed+["binoculars"]}
    ref={}
    if a.logo_reference:
        p=a.logo_reference
        old=json.loads((p/"protocol.json").read_text())
        now=json.loads((out/"protocol.json").read_text())
        # No reference predictions are used in model fitting.
        for k in ("run_protocol","score_sha256","split_sha256","archived_sha256",
                  "previous_sha256","seed","cv_folds","model_params","feature_policy","notebook_features"):
            if old[k]!=now[k]:
                raise ValueError("pooled CV reference differs: "+k)
        if not set(seeds)<=set(map(int,old["cv_seeds"].split(","))):
            raise ValueError("reference missing requested seeds")
        manifest=collections.defaultdict(list)
        for r in read_csv(p/"feature_manifest.csv"):
            manifest[r["model"]].append(r["feature"])
        for m in models:
            if names[m]!=manifest[m]:raise ValueError("reference feature mismatch: "+m)
        for r in read_csv(p/"cv_oof_predictions.csv"):
            key=(int(r["seed"]),r["document"])
            if key[0] not in seeds:continue
            if key in ref:raise ValueError("duplicate reference prediction")
            ref[key]=r
        if set(ref)!={(s,r["document"]) for s in seeds for r in meta}:
            raise ValueError("reference coverage mismatch")
    freeze(out/"logo_protocol.json",dict(generators=targets,models=models,seeds=seeds,folds=a.cv_folds,
        group_policy="same connected group/raw/crop components and outer folds as pooled CV",
        training_policy="exclude entire target generator and all test-fold groups; no target labels in fitting",
        evaluation_policy="held-out generator plus disjoint human fold; other AI never evaluated",
        reference_sha256=sha(a.logo_reference/"cv_oof_predictions.csv") if a.logo_reference else None,
        reference_protocol_sha256=sha(a.logo_reference/"protocol.json") if a.logo_reference else None,
        logo_script_sha256=sha(__file__)))
    metrics=[];audits=[];preds=[];summary=[]
    def measure(target,seed,fold,ix,score):
        for pop,mask in {"all_nero":np.ones(n,dtype=bool),"common_binoculars":bn,
                          "common_excluding_reacquired":bn&orig,"common_80k":bn&long}.items():
            ii=ix[mask[ix]]
            nh=int((y[ii]==0).sum());na=len(ii)-nh
            if not nh or not na:continue
            for m,v in score.items():
                if m=="binoculars" and pop=="all_nero":continue
                if not np.isfinite(v[ii]).all():raise ValueError("nonfinite scores "+m)
                metrics.append(dict(generator=target,seed=seed,fold=fold,population=pop,method=m,
                    n_human=nh,n_ai=na,auc=roc_auc_score(y[ii],v[ii])))
    for seed in seeds:
        cv=StratifiedGroupKFold(n_splits=a.cv_folds,shuffle=True,random_state=seed)
        folds=list(cv.split(np.zeros(n),y,groups))
        fold_id=np.full(n,-1,dtype=int)
        for f,(_,te) in enumerate(folds,1):
            if np.any(fold_id[te]!=-1):raise ValueError("duplicate test fold")
            fold_id[te]=f
        if np.any(fold_id<1):raise ValueError("incomplete fold coverage")
        references={}
        if ref:
            for i,r in enumerate(meta):
                v=ref[seed,r["document"]]
                if (int(v["fold"])!=fold_id[i] or int(v["cv_group"])!=groups[i] or
                    int(v["label"])!=y[i] or v["generator"]!=r["generator"] or
                    v["group_id"]!=r["group_id"] or int(v["window"])!=r["window"]):
                    raise ValueError("reference split/identity mismatch: "+r["document"])
            references={"pooled_cv_"+m:np.array([float(ref[seed,r["document"]][m]) for r in meta]) for m in models}
        for target in targets:
            eligible=(y==0)|((y==1)&(gen==target))
            scores={**base,**references,**{m:np.full(n,np.nan) for m in models}}
            visited=np.zeros(n,dtype=bool)
            for f,(outer_train,outer_test) in enumerate(folds,1):
                tr=outer_train[gen[outer_train]!=target]
                te=outer_test[eligible[outer_test]]
                if np.any(gen[tr]==target) or set(groups[tr])&set(groups[te]):
                    raise ValueError("held-out generator or group leakage")
                if len(set(y[tr]))!=2 or np.any(visited[te]):
                    raise ValueError("invalid train/test fold")
                visited[te]=True
                audits.append(dict(generator=target,seed=seed,fold=f,n_train=len(tr),
                    n_train_human=int((y[tr]==0).sum()),n_train_ai=int((y[tr]==1).sum()),
                    n_train_target=int((gen[tr]==target).sum()),n_test_human=int((y[te]==0).sum()),
                    n_test_ai=int((y[te]==1).sum()),n_train_groups=len(set(groups[tr])),
                    n_test_groups=len(set(groups[te])),shared_groups=0,
                    train_generators=json.dumps(dict(collections.Counter(gen[tr][y[tr]==1])),sort_keys=True)))
                for m,X in matrices.items():
                    clf=lgb.LGBMClassifier(**cfg)
                    clf.fit(X[tr],y[tr])
                    scores[m][te]=clf.predict_proba(X[te])[:,1]
                    auc=roc_auc_score(y[te],scores[m][te]) if len(set(y[te]))==2 else float("nan")
                    print("LOGO",target,seed,f,m,"test",len(te),"AUC",auc,flush=True)
                measure(target,seed,f,te,scores)
            if not np.array_equal(visited,eligible):raise ValueError("incomplete eligible OOF coverage")
            ix=np.flatnonzero(eligible)
            measure(target,seed,"pooled",ix,scores)
            for i in ix:
                r=meta[i]
                preds.append(dict(held_out_generator=target,seed=seed,fold=int(fold_id[i]),document=r["document"],
                    label=int(y[i]),generator=r["generator"],cohort=r["cohort"],group_id=r["group_id"],
                    cv_group=int(groups[i]),window=r["window"],provenance=r["provenance"],
                    **{m:float(v[i]) for m,v in scores.items()}))
            write_csv(out/"logo_fold_auc.csv",[r for r in metrics if r["fold"]!="pooled"])
            write_csv(out/"logo_pooled_auc.csv",[r for r in metrics if r["fold"]=="pooled"])
            write_csv(out/"logo_fold_audit.csv",audits)
            write_csv(out/"logo_oof_predictions.csv",preds)
    buckets=collections.defaultdict(lambda:{"fold":[],"pooled":[]})
    for r in metrics:
        b=buckets[r["generator"],r["population"],r["method"]]
        b["pooled" if r["fold"]=="pooled" else "fold"].append(r["auc"])
    for (g,p,m),b in sorted(buckets.items()):
        f=b["fold"];v=b["pooled"]
        summary.append(dict(generator=g,population=p,method=m,n_folds=len(f),n_repeats=len(v),
            fold_mean=float(np.mean(f)) if f else "",fold_sd=float(np.std(f,ddof=1)) if len(f)>1 else "",
            pooled_mean=float(np.mean(v)) if v else "",pooled_sd=float(np.std(v,ddof=1)) if len(v)>1 else ""))
    write_csv(out/"logo_summary.csv",summary)
    write_csv(out/"feature_manifest.csv",[dict(model=m,feature=v) for m in models for v in names[m]])
    save_json(out/"coverage.json",dict(n_score_rows=n,n_groups=len(set(groups)),n_human=int((y==0).sum()),
        generator_counts={g:int((gen==g).sum()) for g in available},n_common=int(bn.sum()),
        feature_counts={m:len(names[m]) for m in models}))
