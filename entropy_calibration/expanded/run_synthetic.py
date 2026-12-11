#!/usr/bin/env python3
"""Expanded known-rate experiment; resume at completed path/length checkpoints."""
import argparse
import concurrent.futures as cf
import json
import math
import os
from pathlib import Path
import statistics as S
import subprocess
import sys
import tempfile
from common import HERE, ROOT, binary_check, freeze, write_csv, save_json, sha

sys.path.insert(0, str(HERE.parent / "synthetic"))
from run_known_rate_suite import PROCESSES, generate, rng_for
from run_sync_calibration import FAMILIES, nominees

LENGTHS = [50000, 100000, 200000, 500000, 1000000]
RULES = ("fixed_a", "per_path_5", "per_path_10")
MASTER = 2026121301
ENV = dict(os.environ, OMP_NUM_THREADS="1", OMP_THREAD_LIMIT="1")

def estimate(text, source, word, depth, binary, timeout, home, tag):
    count = sum(text.startswith(word,i) for i in range(len(text)-len(word)))
    if count < 60:
        return None, count, None
    dst = home / (tag + "-" + word + ".json")
    result = subprocess.run([binary,"-f",str(source),"-w",*map(str,map("ab".index,word)),
        "-x","0","-R","1","-d",str(depth),"-M","40","--shared-counts","-o",str(dst)],
        env=ENV,capture_output=True,timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"{tag}/{word}: {result.stderr.decode(errors='replace')}")
    values = json.loads(dst.read_text())["entropy_rate"]
    if len(values)!=41 or any(not math.isfinite(x) or x<0 for x in values):
        raise RuntimeError(f"Invalid NERO profile: {dst}")
    return S.median(values),count,values

def one(job):
    proc, seed, lengths, master, out, binary, timeout = job
    out = Path(out)
    nmax = max(lengths)
    checkpoints = {n: out/"checkpoints"/f"{proc}-{seed:03d}-{n}.json" for n in lengths}
    pending = [n for n,p in checkpoints.items() if not p.exists()]
    if not pending:
        return
    kind,p,truth = PROCESSES[proc]
    path = generate(3*nmax,kind,p,rng_for(master,proc,"block-validation",seed))
    for n in pending:
        blocks = [path[i*nmax:i*nmax+n] for i in range(3)]
        with tempfile.TemporaryDirectory(prefix="nero-",dir=out/"scratch") as tmp:
            home = Path(tmp)
            fs = [home/f"block{i}.txt" for i in range(3)]
            for f,x in zip(fs,blocks):
                f.write_text(x+"\n",encoding="ascii")
            ab = [x.encode().translate(bytes.maketrans(b"ab",b"\0\1")) for x in blocks[:2]]
            scores, selection_profiles = {}, {}
            for w in nominees(*ab,60):
                a,b = [estimate(blocks[i],fs[i],w,20000,binary,timeout,home,f"select{i}") for i in (0,1)]
                selection_profiles[w] = [a,b]
                if a[0] is not None and b[0] is not None:
                    scores[w] = max(a[0],b[0])
            rules = {"fixed_a":"a"}
            for rule,cap in (("per_path_5",5),("per_path_10",10)):
                eligible = [w for w in scores if len(w)<=cap]
                rules[rule] = min(eligible,key=lambda w:(scores[w],len(w),w)) if eligible else None
            evaluation = {w:estimate(blocks[2],fs[2],w,200000,binary,timeout,home,"eval")
                          for w in sorted(set(rules.values())-{None})}
            rows = []
            for rule,w in rules.items():
                y,count,profile = evaluation[w] if w else (None,0,None)
                error = abs(y-truth) if y is not None else None
                rows.append(dict(process=proc,seed=seed,symbols_per_block=n,rule=rule,
                    word=w,support=count,truth=truth,estimate=y,absolute_error=error,
                    within_005=int(error is not None and error<=.05)))
            save_json(checkpoints[n],dict(rows=rows,block_sha256=[sha(f) for f in fs],
                         selection_scores=scores,selection_profiles=selection_profiles,
                         evaluation=evaluation))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out",type=Path,default=HERE/"runs"/"synthetic")
    ap.add_argument("--binary",type=Path,default=ROOT/"bin"/"nero_new")
    ap.add_argument("--jobs",type=int,default=4)
    ap.add_argument("--seeds",type=int,default=100)
    ap.add_argument("--symbols",type=int,nargs="+",default=LENGTHS)
    ap.add_argument("--master-seed",type=int,default=MASTER)
    ap.add_argument("--timeout",type=int,default=900)
    a=ap.parse_args()
    lengths=sorted(set(a.symbols))
    if min(lengths)<100 or min(a.jobs,a.seeds,a.timeout)<1:
        ap.error("invalid settings")
    binary=binary_check(a.binary)
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    (out/"scratch").mkdir(exist_ok=True)
    freeze(out/"protocol.json",dict(symbols_per_block=lengths,seeds_per_process=a.seeds,
        master_seed=a.master_seed,processes=list(FAMILIES),support=60,select_depth=20000,
        eval_depth=200000,max_cutoff=40,tolerance=.05,binary_sha256=sha(binary),
        runner_sha256=sha(__file__),generator_sha256=sha(HERE.parent/"synthetic"/"run_known_rate_suite.py"),
        selector_sha256=sha(HERE.parent/"synthetic"/"run_sync_calibration.py"),
        nested_prefixes=True,unsupported_as_miss=True))
    jobs=[(p,s,lengths,a.master_seed,str(out),str(binary),a.timeout)
          for p in FAMILIES for s in range(1,a.seeds+1)]
    with cf.ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for i,f in enumerate(cf.as_completed([pool.submit(one,j) for j in jobs]),1):
            f.result()
            if i%5==0 or i==len(jobs):
                print(f"{i}/{len(jobs)} independent paths complete",flush=True)
    rows=[]
    for proc,seed,*_ in jobs:
        for n in lengths:
            obj=json.loads((out/"checkpoints"/f"{proc}-{seed:03d}-{n}.json").read_text())
            if {r["rule"] for r in obj["rows"]}!=set(RULES) or len(obj["rows"])!=3:
                raise RuntimeError("Incomplete checkpoint")
            if any((r["process"],r["seed"],r["symbols_per_block"])!=(proc,seed,n) for r in obj["rows"]):
                raise RuntimeError("Checkpoint identity mismatch")
            rows.extend(obj["rows"])
    assert len(rows)==len(jobs)*len(lengths)*3
    write_csv(out/"validation.csv",rows)
    print(f"{len(rows)} held-out rule evaluations: {out/'validation.csv'}")
if __name__=="__main__":
    main()
