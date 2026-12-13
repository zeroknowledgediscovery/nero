#!/usr/bin/env python3
"""Test native NERO random-start mode on frozen original/word-shuffled books."""
import argparse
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
from common import ROOT,binary_check,digest,freeze,sha,read_csv,write_csv,atomic

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=HERE/"runs"/"five_books")
    p.add_argument("--out",type=Path,default=HERE/"runs"/"native_adaptive")
    p.add_argument("--binary",type=Path,default=ROOT/"bin"/"nero_new")
    p.add_argument("--books",type=int,nargs="+",default=[479,3702,3999,2193,4431])
    p.add_argument("--reruns",type=int,default=30)
    p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--timeout",type=int,default=14400)
    a=p.parse_args()
    if min(a.reruns,a.jobs,a.timeout)<1 or len(set(a.books))!=len(a.books):
        p.error("Invalid settings")
    binary=binary_check(a.binary)
    source=a.source.resolve()
    meta=json.loads((source/"estimator.json").read_text())
    if meta["binary_sha256"]!=sha(binary):
        raise ValueError("Previous binary differs")
    old={(int(r["pg"]),r["condition"],int(r["replicate"])):r
         for r in read_csv(source/"scores.csv")}
    rows=[r for r in read_csv(source/"perturbation_checks.csv")
          if int(r["pg"]) in a.books and r["condition"] in ("original","word_shuffle")]
    if len(rows)!=6*len(a.books) or len({r["input_sha256"] for r in rows})!=len(rows):
        raise ValueError("Expected one original and five distinct word permutations per book")
    # No fixed -w and no --shared-counts: the latter explicitly requires a fixed -w.
    flags=["-d","200000","-M","40","-x","0","-R",str(a.reruns)]
    a.out.mkdir(parents=True,exist_ok=True)
    profiles=a.out/"profiles";profiles.mkdir(exist_ok=True)
    logs=a.out/"logs";logs.mkdir(exist_ok=True)
    freeze(a.out/"protocol.json",dict(runner_sha256=sha(__file__),
        binary_sha256=sha(binary),source=str(source),
        checks_sha256=sha(source/"perturbation_checks.csv"),
        scores_sha256=sha(source/"scores.csv"),books=a.books,flags=flags,
        threads=1,mode="native random-start; selection/aggregation semantics unverified"))
    env=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    help_run=subprocess.run([str(binary),"--help"],env=env,capture_output=True,timeout=60)
    atomic(a.out/"binary_help.txt",help_run.stdout+b"\n"+help_run.stderr)
    jobs=[]
    for r in rows:
        pg=int(r["pg"]);c=r["condition"];rep=int(r["replicate"])
        key=f"pg{pg}_{c}_{rep}"
        path=source/"inputs"/(key+".txt")
        payload=path.read_bytes()
        if not payload.endswith(b"\n") or digest(payload[:-1])!=r["input_sha256"]:
            raise ValueError(f"Input mismatch: {path}")
        jobs.append((pg,c,rep,key,path))
    def score(job):
        pg,c,rep,key,path=job
        previous=old[pg,c,rep]
        dst=profiles/(key+".json")
        if not dst.exists():
            tmp=dst.with_suffix(".tmp.json")
            proc=subprocess.run([str(binary),"-f",str(path),*flags,"-o",str(tmp)],
                                env=env,capture_output=True,timeout=a.timeout)
            atomic(logs/(key+".stdout"),proc.stdout)
            atomic(logs/(key+".stderr"),proc.stderr)
            if proc.returncode:
                raise RuntimeError(f"{key}: exit {proc.returncode}; inspect {logs}")
            obj=json.loads(tmp.read_text())
            vals=obj.get("entropy_rate")
            if not isinstance(vals,list) or len(vals)!=41 or any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in vals):
                raise ValueError(f"Expected 41 cutoff estimates: {tmp}; inspect native JSON")
            os.replace(tmp,dst)
        obj=json.loads(dst.read_text())
        vals=obj.get("entropy_rate")
        if not isinstance(vals,list) or len(vals)!=41 or any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in vals):
            raise ValueError(f"Invalid native profile: {dst}")
        positive=[v for v in vals if v>0]
        return dict(pg=pg,title=previous["title"],condition=c,replicate=rep,
                    symbols=int(previous["symbols"]),nero=st.median(positive) if positive else None,
                    positive_cutoffs=len(positive),fixed_q=float(previous["nero"]),
                    gzip=float(previous["gzip"]),xz=float(previous["xz"]),
                    native_extra_json=json.dumps({k:v for k,v in obj.items() if k!="entropy_rate"},sort_keys=True),
                    **{f"h{i:02d}":v for i,v in enumerate(vals)})
    results=[]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        futures=[pool.submit(score,j) for j in jobs]
        # Print finished jobs as they finish, preserving deterministic row ordering below.
        from concurrent.futures import as_completed
        for f in as_completed(futures):
            r=f.result();results.append(r)
            print(f"{len(results)}/{len(jobs)} PG{r['pg']} {r['condition']} {r['replicate']} native={r['nero']} fixed_q={r['fixed_q']}",flush=True)
    results.sort(key=lambda r:(r["pg"],r["condition"],r["replicate"]))
    write_csv(a.out/"scores.csv",results)
    base={r["pg"]:r for r in results if r["condition"]=="original"}
    pairs=[]
    for r in results:
        if r["condition"]!="word_shuffle":continue
        b=base[r["pg"]]
        row=dict(pg=r["pg"],title=r["title"],replicate=r["replicate"])
        for m in ("nero","fixed_q","gzip","xz"):
            x,y=b[m],r[m]
            row[m+"_original"]=x;row[m+"_shuffled"]=y
            row[m+"_delta"]=y-x if x is not None and y is not None else None
        pairs.append(row)
    write_csv(a.out/"paired.csv",pairs)
    summary=[]
    for pg in a.books:
        for m in ("nero","fixed_q","gzip","xz"):
            rr=[r for r in pairs if r["pg"]==pg]
            ds=[r[m+"_delta"] for r in rr if r[m+"_delta"] is not None]
            vs=[r[m+"_shuffled"] for r in rr if r[m+"_shuffled"] is not None]
            summary.append(dict(pg=pg,method=m,original=base[pg][m],
                median_shuffled=st.median(vs) if vs else None,paired=len(ds),
                median_delta=st.median(ds) if ds else None,
                min_delta=min(ds) if ds else None,max_delta=max(ds) if ds else None,
                positive=sum(x>1e-10 for x in ds),negative=sum(x<-1e-10 for x in ds)))
    write_csv(a.out/"summary.csv",summary)
    pooled=[]
    for m in ("nero","fixed_q","gzip","xz"):
        rr=[r for r in summary if r["method"]==m]
        orig=[r["original"] for r in rr if r["original"] is not None]
        shuf=[r["median_shuffled"] for r in rr if r["median_shuffled"] is not None]
        ds=[r["median_delta"] for r in rr if r["median_delta"] is not None]
        result=dict(method=m,books=len(rr),paired_books=len(ds),
                    median_original=st.median(orig) if orig else None,
                    median_shuffled=st.median(shuf) if shuf else None,
                    median_paired_delta=st.median(ds) if ds else None,
                    positive_books=sum(x>1e-10 for x in ds),negative_books=sum(x<-1e-10 for x in ds))
        pooled.append(result);print(result)
    write_csv(a.out/"pooled.csv",pooled)
    print(f"Results: {a.out/'pooled.csv'}")
    print("Native random-start output is not verified as the historical optimizer; inspect JSON and logs.")

if __name__=="__main__":
    main()
