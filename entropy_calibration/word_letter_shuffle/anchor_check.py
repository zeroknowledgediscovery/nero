#!/usr/bin/env python3
"""Re-score the identical original/word-shuffled books with q, e and space."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import statistics as st
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"expanded"))
from common import ROOT, binary_check, digest, freeze, sha, read_csv, write_csv

ANCHORS={"q":("q",16),"e":("e",4),"space":(" ",26)}
FLAGS=["-d","200000","-M","40","-x","0","-R","1","--shared-counts"]
COLS=[f"h{i:02d}" for i in range(41)]

def read_profile(path):
    vals=json.loads(path.read_text())["entropy_rate"]
    if len(vals)!=41 or any(not math.isfinite(x) or x<0 for x in vals):
        raise ValueError(f"Invalid profile: {path}")
    return vals

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=HERE/"runs"/"five_books")
    p.add_argument("--out",type=Path,default=HERE/"runs"/"anchor_check")
    p.add_argument("--binary",type=Path,default=ROOT/"bin"/"nero_new")
    p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--timeout",type=int,default=1800)
    p.add_argument("--space-index",type=int,default=26,
                   help="Expected raw-text encoding for space; verify against binary if uncertain")
    a=p.parse_args()
    if min(a.jobs,a.timeout)<1 or a.space_index in range(26) or a.space_index<0:
        p.error("Invalid settings")
    anchors=dict(ANCHORS,space=(" ",a.space_index))
    binary=binary_check(a.binary)
    source=a.source.resolve()
    meta=json.loads((source/"estimator.json").read_text())
    if meta["binary_sha256"]!=sha(binary) or meta["flags"]!=["-w","16",*FLAGS]:
        raise ValueError("Previous NERO binary or flags differ")
    checks=[r for r in read_csv(source/"perturbation_checks.csv")
            if r["condition"] in ("original","word_shuffle")]
    old={(int(r["pg"]),r["condition"],int(r["replicate"])):r
         for r in read_csv(source/"scores.csv")}
    manifest={int(r["pg"]):r for r in read_csv(source/"manifest.csv")}
    if len(checks)!=len(manifest)*6 or len(manifest)!=5:
        raise ValueError("Expected five books with one original and five word permutations each")
    if len({r["input_sha256"] for r in checks})!=len(checks):
        raise ValueError("Duplicate input hashes")
    jobs=[]
    for r in checks:
        pg=int(r["pg"]); condition=r["condition"]; rep=int(r["replicate"])
        key=f"pg{pg}_{condition}_{rep}"
        path=source/"inputs"/(key+".txt")
        payload=path.read_bytes()
        if not payload.endswith(b"\n"):
            raise ValueError(f"Missing terminal newline: {path}")
        raw=payload[:-1]
        if digest(raw)!=r["input_sha256"] or len(raw)!=int(r["symbols"]):
            raise ValueError(f"Input changed: {path}")
        if set(raw)-set(b" abcdefghijklmnopqrstuvwxyz"):
            raise ValueError(f"Invalid alphabet: {path}")
        if condition=="original" and digest(raw)!=manifest[pg]["normalized_sha256"]:
            raise ValueError(f"Original changed: {path}")
        for label,(symbol,index) in anchors.items():
            count=raw.count(symbol.encode())
            if count==0:
                raise ValueError(f"Anchor absent: {key}/{label}")
            jobs.append((pg,condition,rep,key,path,label,index,count))
    a.out.mkdir(parents=True,exist_ok=True)
    profiles=a.out/"profiles";profiles.mkdir(exist_ok=True)
    freeze(a.out/"protocol.json",dict(runner_sha256=sha(__file__),binary_sha256=sha(binary),
        source=str(source),checks_sha256=sha(source/"perturbation_checks.csv"),
        previous_scores_sha256=sha(source/"scores.csv"),anchors={k:list(v) for k,v in anchors.items()},flags=FLAGS,threads=1))
    env=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    def score(job):
        pg,condition,rep,key,path,label,index,count=job
        previous=old[pg,condition,rep]
        if label=="q":
            # Reuse the original frozen output, and verify its stored score.
            vals=read_profile(source/"profiles"/(key+".json"))
            if any(float(previous[c])!=v for c,v in zip(COLS,vals)):
                raise ValueError(f"Previous q profile mismatch: {key}")
        else:
            dst=profiles/(key+"_"+label+".json")
            if not dst.exists():
                tmp=dst.with_suffix(".tmp.json")
                proc=subprocess.run([str(binary),"-f",str(path),"-w",str(index),*FLAGS,"-o",str(tmp)],
                      env=env,capture_output=True,timeout=a.timeout)
                if proc.returncode:
                    raise RuntimeError(f"{key}/{label}: {proc.stderr.decode(errors='replace')}")
                read_profile(tmp)
                os.replace(tmp,dst)
            vals=read_profile(dst)
        positive=[x for x in vals if x>0]
        estimate=st.median(positive) if positive else None
        if label=="q" and estimate!=float(previous["nero"]):
            raise ValueError(f"Previous q median mismatch: {key}")
        return dict(pg=pg,title=manifest[pg]["title"],condition=condition,replicate=rep,
            anchor=label,anchor_index=index,anchor_count=count,symbols=int(previous["symbols"]),
            nero=estimate,positive_cutoffs=len(positive),gzip=float(previous["gzip"]),
            xz=float(previous["xz"]),**dict(zip(COLS,vals)))
    rows=[]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for r in pool.map(score,jobs):
            rows.append(r)
            print(f"{len(rows)}/{len(jobs)} PG{r['pg']} {r['condition']} {r['replicate']} "
                  f"{r['anchor']} support={r['anchor_count']} NERO={r['nero']}",flush=True)
    write_csv(a.out/"scores.csv",rows)
    bases={(r["pg"],r["anchor"]):r for r in rows if r["condition"]=="original"}
    pairs=[]
    for r in rows:
        if r["condition"]!="word_shuffle":continue
        base=bases[r["pg"],r["anchor"]]
        delta=r["nero"]-base["nero"] if r["nero"] is not None and base["nero"] is not None else None
        changes=[abs(r[c]-base[c]) for c in COLS]
        pairs.append(dict(pg=r["pg"],title=r["title"],anchor=r["anchor"],replicate=r["replicate"],
            anchor_count=r["anchor_count"],original=base["nero"],shuffled=r["nero"],delta=delta,
            max_profile_delta=max(changes),mean_abs_profile_delta=st.mean(changes),
            changed_cutoffs=sum(x>1e-10 for x in changes),
            gzip_delta=r["gzip"]-base["gzip"],xz_delta=r["xz"]-base["xz"]))
    write_csv(a.out/"paired.csv",pairs)
    summary=[]
    for pg in sorted(manifest):
        for label in anchors:
            rr=[r for r in pairs if r["pg"]==pg and r["anchor"]==label]
            ds=[r["delta"] for r in rr if r["delta"] is not None]
            vals=[r["shuffled"] for r in rr if r["shuffled"] is not None]
            summary.append(dict(pg=pg,anchor=label,anchor_count=rr[0]["anchor_count"],
                original=rr[0]["original"],median_shuffled=st.median(vals) if vals else None,
                paired=len(ds),median_delta=st.median(ds) if ds else None,
                min_delta=min(ds) if ds else None,max_delta=max(ds) if ds else None,
                positive=sum(x>1e-10 for x in ds),negative=sum(x<-1e-10 for x in ds),
                unchanged=sum(abs(x)<=1e-10 for x in ds),
                median_changed_cutoffs=st.median(r["changed_cutoffs"] for r in rr)))
    write_csv(a.out/"summary.csv",summary)
    pooled=[]
    for label in anchors:
        rr=[r for r in summary if r["anchor"]==label]
        ds=[r["median_delta"] for r in rr if r["median_delta"] is not None]
        orig=[r["original"] for r in rr if r["original"] is not None]
        shuf=[r["median_shuffled"] for r in rr if r["median_shuffled"] is not None]
        result=dict(anchor=label,books=len(rr),paired_books=len(ds),
            median_original=st.median(orig) if orig else None,
            median_shuffled=st.median(shuf) if shuf else None,
            median_paired_delta=st.median(ds) if ds else None,
            positive_books=sum(x>1e-10 for x in ds),negative_books=sum(x<-1e-10 for x in ds),
            unchanged_books=sum(abs(x)<=1e-10 for x in ds))
        pooled.append(result);print(result)
    write_csv(a.out/"pooled.csv",pooled)
    print(f"Results: {a.out/'pooled.csv'}")
    if not any(r["anchor"]=="space" and r["nero"] is not None for r in rows):
        print("WARNING: space anchor yielded no positive estimates. Verify the raw-text space index.")

if __name__=="__main__":
    main()
