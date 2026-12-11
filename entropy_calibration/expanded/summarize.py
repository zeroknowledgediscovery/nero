#!/usr/bin/env python3
"""Generate CSV-only Figure 1 inputs; no estimator calls."""
import argparse
import collections as C
import json
import math
from pathlib import Path
import random
import string
from common import HERE, read_csv, write_csv

RULES=("fixed_a","per_path_5","per_path_10")

def quantile(a,p):
    a=sorted(a)
    if not a:return None
    j=(len(a)-1)*p
    i=int(j)
    return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(j-i)

def stats(a):
    return dict(n=len(a),median=quantile(a,.5),q25=quantile(a,.25),q75=quantile(a,.75),
                p05=quantile(a,.05),p95=quantile(a,.95),low=min(a) if a else None,high=max(a) if a else None)

def synthetic(path,out,boot):
    protocol=json.loads((path/"protocol.json").read_text())
    rows=read_csv(path/"validation.csv")
    procs=protocol["processes"];lengths=protocol["symbols_per_block"];n=protocol["seeds_per_process"]
    index={(r["process"],int(r["seed"]),int(r["symbols_per_block"]),r["rule"]):r for r in rows}
    expected={(p,i,l,w) for p in procs for i in range(1,n+1) for l in lengths for w in RULES}
    if len(rows)!=len(index) or index.keys()!=expected:
        raise ValueError("Synthetic design is incomplete or duplicated")
    recovery=[];per_process=[];estimates=[];errors=[];hist=[]
    rng=random.Random(2026121303)
    # Fixed process mixture: resample the same independent paths across lengths and rules.
    keys=[(l,w) for l in lengths for w in RULES]
    bootvals={k:[] for k in keys}
    hit={(p,l,w):[int(index[p,i,l,w]["within_005"]) for i in range(1,n+1)]
         for p in procs for l,w in keys}
    for _ in range(boot):
        samples={p:rng.choices(range(n),k=n) for p in procs}
        for l,w in keys:
            bootvals[l,w].append(sum(hit[p,l,w][i] for p in procs for i in samples[p])/(n*len(procs)))
    for l,w in keys:
        total=n*len(procs);hits=sum(sum(hit[p,l,w]) for p in procs);vals=[]
        for p in procs:
            rs=[index[p,i,l,w] for i in range(1,n+1)]
            ys=[float(r["estimate"]) for r in rs if r["estimate"]!=""]
            truth=float(rs[0]["truth"])
            per_process.append(dict(process=p,symbols=l,rule=w,hits=sum(hit[p,l,w]),
                                    total=n,supported=len(ys),fraction=sum(hit[p,l,w])/n))
            estimates.append(dict(process=p,symbols=l,rule=w,truth=truth,**stats(ys)))
            for r in rs:
                if r["estimate"]!="":
                    e=100*(float(r["estimate"])-truth)/truth
                    vals.append(e)
                    errors.append(dict(process=p,seed=r["seed"],symbols=l,rule=w,relative_error=e))
        recovery.append(dict(symbols=l,rule=w,hits=hits,total=total,supported=len(vals),fraction=hits/total,
            ci_low=quantile(bootvals[l,w],.025),ci_high=quantile(bootvals[l,w],.975)))
    if not errors:raise ValueError("No supported entropy estimates")
    lo=2*math.floor(min(r["relative_error"] for r in errors)/2)
    hi=2*(math.floor(max(r["relative_error"] for r in errors)/2)+1)
    for l,w in keys:
        counts=C.Counter(2*math.floor(r["relative_error"]/2) for r in errors if r["symbols"]==l and r["rule"]==w)
        for b in range(lo,hi,2):
            hist.append(dict(symbols=l,rule=w,bin_left=b,bin_center=b+1,count=counts[b]))
    for name,rs in [("synthetic_estimates",estimates),("synthetic_errors",errors),("synthetic_histogram",hist),
                    ("synthetic_recovery",recovery),("synthetic_process_recovery",per_process)]:
        write_csv(out/(name+".csv"),rs)

def english(path,out):
    ranks=read_csv(path/"rank_summary.csv");letters=read_csv(path/"letter_results.csv");offset=read_csv(path/"q_offset_entropy.csv")
    protocol=json.loads((path/"run_metadata.json").read_text())
    docs={r["document"] for r in ranks};ids={(r["document"],r["letter"]) for r in letters}
    if len(ranks)!=len(docs) or len(letters)!=len(ids) or len(docs)!=protocol["documents"]:
        raise ValueError("Incomplete English sweep")
    if ids!={(d,c) for d in docs for c in string.ascii_lowercase}:raise ValueError("Missing letter results")
    cats=["All"]+list(dict.fromkeys(r["category"] for r in ranks))
    summaries=[];deltas=[];offsets=[]
    for cat in cats:
        subset=docs if cat=="All" else {r["document"] for r in ranks if r["category"]==cat}
        rs=[r for r in ranks if r["document"] in subset]
        complete=[r for r in rs if r["q_complete"]=="1"]
        anchors=sum(int(r["q_anchors"]) for r in rs)
        followed=sum(int(r["q_followed_by_u"]) for r in rs)
        summaries.append(dict(category=cat,n=len(rs),complete=len(complete),incomplete=len(rs)-len(complete),
            rank1=sum(r["q_rank"]=="1" for r in complete),rank2=sum(r["q_rank"]=="2" for r in complete),
            rank3=sum(r["q_rank"]=="3" for r in complete),rank4plus=sum(int(r["q_rank"])>=4 for r in complete),
            q_anchors=anchors,q_followed_by_u=followed,q_u_fraction=followed/anchors if anchors else None))
        for c in string.ascii_lowercase:
            a=[float(r["q_delta"]) for r in letters if r["document"] in subset and r["letter"]==c and r["q_delta"]!=""]
            deltas.append(dict(category=cat,letter=c,q_complete=len(complete),below_q=sum(v<0 for v in a),**stats(a)))
        for lag in range(1,9):
            rs2=[r for r in offset if r["document"] in subset and int(r["offset"])==lag]
            for method,col in (("q","q_entropy"),("random","median_equal_count_random_anchor_entropy")):
                a=[float(r[col]) for r in rs2 if r[col]!=""]
                offsets.append(dict(category=cat,offset=lag,method=method,**stats(a)))
    for name,rs in [("english_rank_support",summaries),("english_letter_delta",deltas),("english_offset_entropy",offsets)]:
        write_csv(out/(name+".csv"),rs)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--synthetic",type=Path,default=HERE/"runs"/"synthetic")
    ap.add_argument("--english",type=Path,default=HERE/"runs"/"english")
    ap.add_argument("--out",type=Path,default=HERE/"runs"/"figure1_data")
    ap.add_argument("--bootstrap",type=int,default=2000)
    ap.add_argument("--only",choices=["synthetic","english","both"],default="both")
    a=ap.parse_args()
    if a.bootstrap<1:ap.error("invalid bootstrap count")
    a.out.mkdir(parents=True,exist_ok=True)
    if a.only!="english":synthetic(a.synthetic,a.out,a.bootstrap)
    if a.only!="synthetic":english(a.english,a.out)
    print("Figure 1 CSVs:",a.out)
if __name__=="__main__":
    main()
