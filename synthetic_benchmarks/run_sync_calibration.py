#!/usr/bin/env python3
"""Robust sync calibration on separate blocks of each synthetic path."""
import argparse
import collections
import concurrent.futures as cf
import csv
import json
import math
import os
from pathlib import Path
import statistics as stats
import subprocess

from run_known_rate_suite import PROCESSES, generate, rng_for

FAMILIES = ("iid_fair", "iid_biased", "markov_matched", "xor_adjacent", "xor_interleaved")


def profile_counts(x, n):
    # Encode a binary (n+1)-gram, including its following symbol in the low bit.
    bins = [0] * (1 << (n+1))
    v, mask = 0, len(bins)-1
    for i, bit in enumerate(x):
        v = ((v << 1) | bit) & mask
        if i >= n:
            bins[v] += 1
    return bins


def nominees(a, b, support):
    bands = { (1,2): [], (3,5): [], (6,8): [], (9,10): [] }
    for n in range(1,11):
        x,y = profile_counts(a,n),profile_counts(b,n)
        band = next(v for (lo,hi),v in bands.items() if lo <= n <= hi)
        for w in range(1 << n):
            m,l = x[w*2]+x[w*2+1], y[w*2]+y[w*2+1]
            if min(m,l)>=support:
                p,q=x[w*2+1]/m,y[w*2+1]/l
                word = format(w,f"0{n}b").translate(str.maketrans("01","ab"))
                band.append((word,min(m,l),max(p,q),min(p,q)))
    out=set()
    for band in bands.values():
        if not band: continue
        simple=lambda r:(len(r[0]),-r[1],r[0])
        lo,hi=min(r[2] for r in band),max(r[3] for r in band)
        out.add(min((r for r in band if r[2] <= lo+.01),key=simple)[0])
        out.add(min((r for r in band if r[3] >= hi-.01),key=simple)[0])
    out.add("a")
    return sorted(out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path,default=Path(__file__).resolve().parents[1]/"bin"/"nero_new")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--symbols",nargs="+",type=int,default=[50000,500000],help="symbols per block")
    p.add_argument("--seeds",type=int,default=12)
    p.add_argument("--master-seed",type=int,default=20261212)
    p.add_argument("--process",action="append",choices=PROCESSES)
    p.add_argument("--jobs",type=int,default=4)
    p.add_argument("--min-support",type=int,default=60)
    p.add_argument("--select-depth",type=int,default=20000)
    p.add_argument("--eval-depth",type=int,default=200000)
    p.add_argument("--max-cutoff",type=int,default=40)
    args=p.parse_args()
    if min(args.symbols)<100 or min(args.seeds,args.jobs,args.min_support,args.select_depth,args.eval_depth)<1 or args.max_cutoff<0:
        p.error("invalid lengths, seeds, jobs, support, depths or cutoff")
    binary=args.binary.resolve()
    if not os.access(binary,os.X_OK):p.error(f"not executable: {binary}")
    out=args.out.resolve();out.mkdir()
    processes=list(dict.fromkeys(args.process or FAMILIES))
    nmax=max(args.symbols)
    env={**os.environ,"OMP_NUM_THREADS":"1","OMP_THREAD_LIMIT":"1"}
    support=max(args.min_support,args.max_cutoff+1)
    tolerance=.05
    (out/"protocol.json").write_text(json.dumps({
      "symbols_per_block":args.symbols,"seeds_per_process":args.seeds,"master_seed":args.master_seed,
      "processes":processes,"support_per_block":support,"select_depth":args.select_depth,
      "eval_depth":args.eval_depth,"max_cutoff":args.max_cutoff,"absolute_error_target":tolerance,
      "pass_fraction":0.8,"includes_unsupported_as_misses":True,
      "selector":"minimize maximum of two selection medians; next-symbol extrema nominees",
    },indent=2)+"\n")

    def estimate(text, source, word, depth, tag, folder):
        count=sum(text.startswith(word,i) for i in range(len(text)-len(word)))
        if count<support:return None,count
        dst=folder/f"{tag}-{word}-{depth}.json"
        subprocess.run([str(binary),"-f",str(source),"-w",*map(str,map("ab".index,word)),
                        "-x","0","-R","1","-d",str(depth),"-M",str(args.max_cutoff),
                        "--shared-counts","-o",str(dst)],env=env,check=True,capture_output=True,timeout=180)
        values=json.loads(dst.read_text())["entropy_rate"]
        if len(values)!=args.max_cutoff+1 or not all(map(math.isfinite,values)):
            raise RuntimeError(f"invalid NERO profile: {dst}")
        return stats.median(values),count

    def one(job):
        proc,seed,n=job
        k,p,truth=PROCESSES[proc]
        path=generate(3*nmax,k,p,rng_for(args.master_seed,proc,"block-validation",seed))
        blocks=[path[i*nmax:i*nmax+n] for i in range(3)]
        home=out/f"{proc}-{seed:02d}-{n}";home.mkdir()
        files=[home/f"block{i}.txt" for i in range(3)]
        for f,x in zip(files,blocks):f.write_text(x+"\n")
        ab=[x.encode().translate(bytes.maketrans(b"ab",b"\0\1")) for x in blocks[:2]]
        words=nominees(*ab,support)
        scores={}
        for w in words:
            a,b=[estimate(blocks[i],files[i],w,args.select_depth,f"select{i}",home)[0] for i in (0,1)]
            if a is not None and b is not None:scores[w]=max(a,b)
        # The true rate and evaluation block are not used in selection.
        rules={"fixed_a":"a"}
        for rule,cap in (("per_path_5",5),("per_path_10",10)):
            eligible=[w for w in scores if len(w)<=cap]
            rules[rule]=min(eligible,key=lambda w:(scores[w],len(w),w)) if eligible else None
        (home/"selection.json").write_text(json.dumps({"scores":scores,"rules":rules},indent=2)+"\n")
        evaluation={w:estimate(blocks[2],files[2],w,args.eval_depth,"eval",home)
                    for w in sorted(set(rules.values())-{None})}
        rows=[]
        for rule,w in rules.items():
            y,count=evaluation[w] if w else (None,0)
            error=abs(y-truth) if y is not None else None
            rows.append(dict(process=proc,seed=seed,symbols_per_block=n,rule=rule,
                             word=w,support=count,truth=truth,estimate=y,absolute_error=error,
                             within_005=int(error is not None and error<=tolerance)))
        return rows

    jobs=[(proc,seed,n) for n in sorted(set(args.symbols)) for proc in processes for seed in range(1,args.seeds+1)]
    rows=[]
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        for future in cf.as_completed([ex.submit(one,job) for job in jobs]):
            block=future.result();rows.extend(block)
            if len(rows)%36==0: print(f"{len(rows)//3}/{len(jobs)} path-length evaluations",flush=True)
    rows.sort(key=lambda r:(r["symbols_per_block"],r["process"],r["seed"],r["rule"]))
    with (out/"validation.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(f"Completed {len(jobs)} path-length evaluations: {out/'validation.csv'}",flush=True)


if __name__=="__main__":
    main()
