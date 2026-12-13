#!/usr/bin/env python3
"""Known-rate 27-symbol Markov sources, paired word-order permutation."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import lzma
import math
import os
from pathlib import Path
import random
import statistics as st
import string
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"expanded"))
from common import ROOT, binary_check, digest, freeze, sha, write_csv, atomic

LETTERS=string.ascii_lowercase
WEIGHTS=[2]*13+[1]*13
PI=[w/sum(WEIGHTS) for w in WEIGHTS]
STOP=.2
WITHIN=.65
MODELS={"reset":0., "cross_space":.9}
FLAGS=["-w","16","-d","200000","-M","40","-x","0","-R","1","--shared-counts"]

def H(p):
    return -sum(x*math.log2(x) for x in p if x>0)

def transition_entropy(r):
    return sum(p*H([(1-r)*q+(r if i==j else 0.) for j,q in enumerate(PI)])
               for i,p in enumerate(PI))

def truth(cross):
    return (H([STOP,1-STOP])+(1-STOP)*transition_entropy(WITHIN)
            +STOP*transition_entropy(cross))/(1+STOP)

def generate(nwords,cross,rng):
    def draw():
        return rng.choices(LETTERS,weights=WEIGHTS,k=1)[0]
    def step(previous,r):
        return previous if rng.random()<r else draw()
    words=[]
    last=draw()
    for i in range(nwords):
        if i:
            last=step(last,cross)
        word=[last]
        while rng.random()>=STOP:
            last=step(last,WITHIN)
            word.append(last)
        words.append("".join(word))
    return words

def cond_entropy(pairs):
    counts=Counter(pairs)
    rows=Counter()
    for (x,y),n in counts.items():
        rows[x]+=n
    total=sum(rows.values())
    return -sum(n/total*math.log2(n/rows[x]) for (x,y),n in counts.items()) if total else None

def diagnostics(words):
    starts=Counter(w[0] for w in words[1:])
    n=sum(starts.values())
    h_start=H([v/n for v in starts.values()])
    h_cross=cond_entropy((a[-1],b[0]) for a,b in zip(words,words[1:]))
    return dict(start_entropy=h_start,cross_conditional_entropy=h_cross,
                cross_mutual_information=h_start-h_cross,
                cross_copy_fraction=sum(a[-1]==b[0] for a,b in zip(words,words[1:]))/(len(words)-1))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--words",type=int,default=100000)
    p.add_argument("--seeds",type=int,default=10)
    p.add_argument("--master-seed",type=int,default=20261216)
    p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--timeout",type=int,default=1800)
    p.add_argument("--out",type=Path,default=HERE/"runs"/"pilot")
    p.add_argument("--binary",type=Path,default=ROOT/"bin"/"nero_new")
    p.add_argument("--prepare-only",action="store_true")
    a=p.parse_args()
    if a.words<100 or min(a.seeds,a.jobs,a.timeout)<1:
        p.error("Invalid settings")
    a.out.mkdir(parents=True,exist_ok=True)
    files=a.out/"inputs";files.mkdir(exist_ok=True)
    profiles=a.out/"profiles";profiles.mkdir(exist_ok=True)
    freeze(a.out/"design.json",dict(runner_sha256=sha(__file__),words=a.words,seeds=a.seeds,
        master_seed=a.master_seed,alphabet=LETTERS+" ",pi=PI,stop_probability=STOP,
        within_copy=WITHIN,cross_copy=MODELS,flags=FLAGS,
        shuffled_truth="asymptotic independent word source, not exact finite permutation entropy"))
    jobs=[]; checks=[]
    for model,cross in MODELS.items():
        for seed in range(a.seeds):
            rng=random.Random(f"{a.master_seed}/{model}/{seed}/generate")
            words=generate(a.words,cross,rng)
            shuffled=words.copy()
            random.Random(f"{a.master_seed}/{model}/{seed}/shuffle").shuffle(shuffled)
            if Counter(words)!=Counter(shuffled) or words==shuffled:
                raise RuntimeError("Invalid word permutation")
            for condition,ws in (("original",words),("word_shuffle",shuffled)):
                text=" ".join(ws)
                key=f"{model}_{seed:03d}_{condition}"
                raw=text.encode("ascii")
                atomic(files/(key+".txt"),raw+b"\n")
                row=dict(model=model,seed=seed,condition=condition,
                         symbols=len(raw),words=len(ws),q_count=text.count("q"),
                         input_sha256=digest(raw),
                         truth=truth(cross if condition=="original" else 0.),
                         **diagnostics(ws))
                if row["q_count"]<1:
                    raise RuntimeError("No q anchor; increase word count")
                checks.append(row);jobs.append((key,row))
    if len({r["input_sha256"] for r in checks})!=len(checks):
        raise RuntimeError("Duplicate inputs")
    write_csv(a.out/"input_checks.csv",checks)
    if a.prepare_only:
        print(f"Prepared {len(jobs)} unique inputs; no NERO scores.")
        return
    binary=binary_check(a.binary)
    freeze(a.out/"estimator.json",dict(binary_sha256=sha(binary),flags=FLAGS,
        threads=1,gzip_level=6,xz_preset=1))
    env=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    def score(job):
        key,row=job
        path=files/(key+".txt")
        raw=path.read_bytes()[:-1]
        dst=profiles/(key+".json")
        if not dst.exists():
            tmp=profiles/(key+".tmp.json")
            proc=subprocess.run([str(binary),"-f",str(path),*FLAGS,"-o",str(tmp)],
                 env=env,capture_output=True,timeout=a.timeout)
            if proc.returncode:
                raise RuntimeError(f"{key}: {proc.stderr.decode(errors='replace')}")
            vals=json.loads(tmp.read_text())["entropy_rate"]
            if len(vals)!=41 or any(not math.isfinite(x) or x<0 for x in vals):
                raise ValueError(f"Invalid profile: {key}")
            os.replace(tmp,dst)
        vals=json.loads(dst.read_text())["entropy_rate"]
        if len(vals)!=41 or any(not math.isfinite(x) or x<0 for x in vals):
            raise ValueError(f"Invalid cached profile: {key}")
        positive=[x for x in vals if x>0]
        return dict(row,nero=st.median(positive) if positive else None,
            gzip=8*len(gzip.compress(raw,compresslevel=6,mtime=0))/len(raw),
            xz=8*len(lzma.compress(raw,preset=1))/len(raw),
            positive_cutoffs=len(positive),**{f"h{i:02d}":v for i,v in enumerate(vals)})
    rows=[]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for row in pool.map(score,jobs):
            rows.append(row)
            print(f"{len(rows)}/{len(jobs)} {row['model']} {row['seed']} {row['condition']} "
                  f"truth={row['truth']:.6f} NERO={row['nero']} gzip={row['gzip']:.6f} "
                  f"XZ={row['xz']:.6f} boundary_MI={row['cross_mutual_information']:.6f}",flush=True)
    write_csv(a.out/"scores.csv",rows)
    lookup={(r["model"],r["seed"],r["condition"]):r for r in rows}
    pairs=[]
    for model,cross in MODELS.items():
        for seed in range(a.seeds):
            x=lookup[model,seed,"original"]
            y=lookup[model,seed,"word_shuffle"]
            row=dict(model=model,seed=seed,true_delta=truth(0.)-truth(cross))
            for method in ("nero","gzip","xz","cross_mutual_information"):
                v,w=x[method],y[method]
                row[method+"_original"]=v;row[method+"_shuffled"]=w
                row[method+"_delta"]=w-v if v is not None and w is not None else None
            pairs.append(row)
    write_csv(a.out/"paired.csv",pairs)
    summary=[]
    for model,cross in MODELS.items():
        rr=[r for r in pairs if r["model"]==model]
        for method in ("nero","gzip","xz"):
            orig=[r[method+"_original"] for r in rr if r[method+"_original"] is not None]
            shuf=[r[method+"_shuffled"] for r in rr if r[method+"_shuffled"] is not None]
            ds=[r[method+"_delta"] for r in rr if r[method+"_delta"] is not None]
            row=dict(model=model,method=method,paths=a.seeds,paired=len(ds),
                true_original=truth(cross),true_shuffled=truth(0.),true_delta=truth(0.)-truth(cross),
                median_original=st.median(orig) if orig else None,
                median_shuffled=st.median(shuf) if shuf else None,
                median_delta=st.median(ds) if ds else None,
                min_delta=min(ds) if ds else None,max_delta=max(ds) if ds else None,
                positive=sum(d>0 for d in ds))
            summary.append(row);print(row)
    write_csv(a.out/"summary.csv",summary)
    print(f"Results: {a.out/'summary.csv'}")

if __name__=="__main__":
    main()
