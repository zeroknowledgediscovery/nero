#!/usr/bin/env python3
"""Percentile group-bootstrap CIs for mean pooled OOF AUCs.
Use the same resampled connected groups for all methods and repetitions.
No retraining or NERO computation; inference conditional on OOF predictions.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("predictions",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replicates",type=int,default=2000)
    p.add_argument("--seed",type=int,default=20261215)
    a=p.parse_args()
    methods=["q02","all_letter_profiles","notebook012_all_letters","binoculars"]
    d=pd.read_csv(a.predictions)
    d=d[np.isfinite(d["binoculars"])].copy()
    if d.duplicated(["seed","document"]).any():
        raise ValueError("duplicate document-seed records")
    if set(d.seed)!={42,43,44}:
        raise ValueError("expected original 3 CV seeds")
    first=d[d.seed==42].set_index("document")
    if len(first)!=7604:
        raise ValueError("unexpected common cohort size")
    if not np.isfinite(d[methods].to_numpy()).all():
        raise ValueError("nonfinite comparator")
    group_index={g:i for i,g in enumerate(sorted(first.cv_group.unique()))}
    ordered=[]
    for seed in (42,43,44):
        r=d[d.seed==seed].set_index("document").reindex(first.index)
        if r[["label","cv_group"]].isna().any().any() or not r[["label","cv_group"]].equals(first[["label","cv_group"]]):
            raise ValueError("seed alignment or group mismatch")
        row=[]
        for m in methods:
            s=r.sort_values(m,kind="stable")
            scores=s[m].to_numpy()
            starts=np.r_[0,np.flatnonzero(scores[1:]!=scores[:-1])+1]
            row.append((s.cv_group.map(group_index).to_numpy(dtype=int),
                        s.label.to_numpy(dtype=int),starts))
        ordered.append(row)
    def auc(z,w):
        g,y,starts=z
        pos=np.add.reduceat(w[g]*y,starts)
        neg=np.add.reduceat(w[g]*(1-y),starts)
        if pos.sum()==0 or neg.sum()==0:
            return np.nan
        return np.sum(pos*(np.cumsum(neg)-neg*.5))/(pos.sum()*neg.sum())
    def eval_weights(w):
        return np.mean([[auc(z,w) for z in row] for row in ordered],axis=0)
    G=len(group_index)
    point=eval_weights(np.ones(G,dtype=int))
    expected=np.array([.819015022,.999251062,.999597470,.968023444])
    # Archived Binoculars reference differs from the local OOF recomputation
    # by 1.324e-6 (reported 2026-12-15). Retain strict NERO checks and allow
    # only a bounded discrepancy for this comparator; use recomputed points
    # for the CIs, never the archived references.
    tolerance=np.array([5e-8,5e-8,5e-8,2e-6])
    delta=np.abs(point-expected)
    if not np.all(np.isfinite(point) & (delta<=tolerance)):
        raise ValueError(f"reference AUC mismatch: {point}; absolute differences: {delta}")
    if delta[3]>5e-8:
        print(f"Binoculars reference difference {delta[3]:.9g}; using recomputed AUC {point[3]:.9f}")
    rng=np.random.default_rng(a.seed)
    boot=np.array([eval_weights(np.bincount(rng.integers(G,size=G),minlength=G))
                   for _ in range(a.replicates)])
    if not np.isfinite(boot).all():
        raise ValueError("degenerate bootstrap draw")
    low,high=np.quantile(boot,[.025,.975],axis=0)
    out=pd.DataFrame(dict(x=np.arange(len(methods)),auc=point,low=low,high=high))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    out.to_csv(a.out,index=False)
    print(out.to_string(index=False))
if __name__=="__main__":
    main()
