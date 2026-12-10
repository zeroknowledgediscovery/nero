#!/usr/bin/env python3
"""Per-path sync selection and length sensitivity on interleaved XOR."""
import argparse
import collections
import concurrent.futures
import json
import math
import os
from pathlib import Path
import statistics as st
import subprocess

from run_known_rate_suite import generate, rng_for, save_csv


def counts(data, k):
    return collections.Counter(zip((data[i:i+k] for i in range(len(data)-k)), data[k:]))


def options(left, right, k, support):
    a, b = counts(left, k), counts(right, k)
    rows = {}
    for w in {w for w, _ in a} & {w for w, _ in b}:
        sa, sb = sum(a[w, c] for c in "ab"), sum(b[w, c] for c in "ab")
        if min(sa, sb) >= support:
            rows[w] = (min(sa, sb), (a[w, "b"]/sa + b[w, "b"]/sb)/2)
    return rows


def phase_count(word):
    # The streams at alternating positions are independent XOR block sequences.
    def fits(v):
        return sum(all(v[i:i+3].count("b") % 2 == 0
                       for i in range(k, len(v)-2, 3)) for k in range(3))
    return fits(word[::2]) * fits(word[1::2])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True, help="new output directory")
    p.add_argument("--binary", type=Path, default=Path(__file__).resolve().parents[1] / "bin" / "nero_new")
    p.add_argument("--lengths", nargs="+", type=int, default=[50000, 250000, 1000000])
    p.add_argument("--paths", type=int, default=3)
    p.add_argument("--seed", type=int, default=20261211)
    p.add_argument("--depth", type=int, default=20000)
    p.add_argument("--check-depth", type=int, default=200000)
    p.add_argument("--max-cutoff", type=int, default=40)
    p.add_argument("--min-half-support", type=int, default=50)
    p.add_argument("--jobs", type=int, default=2)
    args = p.parse_args()
    if not (min(args.lengths) >= 100 and args.paths >= 1 and min(args.depth,args.check_depth,args.jobs,args.min_half_support)>0 and args.max_cutoff>=0):
        p.error("invalid length, depth, paths, support or cutoff")
    binary = args.binary.resolve()
    if not os.access(binary, os.X_OK):
        p.error(f"binary is not executable: {binary}")
    out = args.out.resolve()
    out.mkdir()
    settings = {**vars(args), "binary": str(binary), "out": str(out), "truth": 2/3,
                "support": max(args.min_half_support, args.max_cutoff+1)}
    (out/"settings.json").write_text(json.dumps(settings,indent=2)+"\n")
    env = {**os.environ,"OMP_NUM_THREADS":"1","OMP_THREAD_LIMIT":"1"}
    support = settings["support"]
    all_rows=[]
    screen_rows=[]
    for n in sorted(set(args.lengths)):
      for path in range(1,args.paths+1):
        data = generate(n,"interleave",0.5,rng_for(args.seed,"xor_interleaved","per-path",path))
        halves=[data[:n//2],data[n//2:]]
        texts={"whole":data, "left":halves[0], "right":halves[1]}
        home=out/f"n{n}-path{path:02d}"
        home.mkdir()
        paths={k:home/f"{k}.txt" for k in texts}
        for k,x in texts.items():
            paths[k].write_text(x+"\n")
        by_k={k:options(*halves,k,support) for k in range(1,11)}
        candidate=set()
        oracle=[]
        for k,info in by_k.items():
            if not info:
                continue
            # Per length: the two predictive extremes and the most-supported word.
            candidate.add(min(info,key=lambda w:(info[w][1],-info[w][0],w)))
            candidate.add(min(info,key=lambda w:(-info[w][1],-info[w][0],w)))
            candidate.add(min(info,key=lambda w:(-info[w][0],w)))
            oracle.extend(w for w in info if phase_count(w)==1)
        # Separate known-phase diagnostic; the search rule never sees this group.
        exact=min(oracle,key=lambda w:(len(w),-by_k[len(w)][w][0],w)) if oracle else None

        def call(job):
            tag,word,d=job
            dest=home/f"{tag}-d{d}-{word}.json"
            inp=paths[tag]
            cmd=[str(binary),"-f",str(inp),"-w",*map(str,("ab".index(c) for c in word)),
                 "-x","0","-R","1","-d",str(d),"-M",str(args.max_cutoff),"--shared-counts","-o",str(dest)]
            subprocess.run(cmd,check=True,capture_output=True,timeout=180,env=env)
            val=json.loads(dest.read_text())["entropy_rate"]
            if len(val)!=args.max_cutoff+1 or not all(map(math.isfinite,val)):
                raise RuntimeError(f"invalid rates: {dest}")
            return job,st.median(val)

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            full=dict(pool.map(call,[("whole",w,args.depth) for w in sorted(candidate)]))
            groups={cap:sorted((w for w in candidate if len(w)<=cap),
                                key=lambda w:(full["whole",w,args.depth],len(w),w))[:4]
                    for cap in (5,10)}
            shortlisted=set().union(*map(set,groups.values()))
            sub=dict(pool.map(call,[(part,w,args.depth) for w in sorted(shortlisted) for part in ("left","right")]))
            selected={}
            for cap,words in groups.items():
                if not words:
                    raise RuntimeError(f"no supported candidates under cap {cap}, path {path}, length {n}")
                # Require a low rate on both halves, not just one favorable segment.
                selected[cap]=min(words,key=lambda w:(max(sub["left",w,args.depth],sub["right",w,args.depth]),
                                                      len(w),-by_k[len(w)][w][0],w))
            need={*selected.values(), *( [exact] if exact else [])}
            results=dict(pool.map(call,[("whole",w,d) for w in sorted(need)
                                         for d in sorted({args.depth,args.check_depth}) if ("whole",w,d) not in full]))
            results.update(full)
        for w in sorted(candidate):
            screen_rows.append(dict(symbols=n,path=path,word=w,min_half_support=by_k[len(w)][w][0],
                                    phase_pairs=phase_count(w),estimate=full["whole",w,args.depth]))
        for rule,w in [("max_word_5",selected[5]),("max_word_10",selected[10]),("oracle_phase",exact)]:
            all_rows.append(dict(symbols=n,path=path,rule=rule,word=w,
                                 min_half_support=by_k[len(w)][w][0] if w else None,
                                 phase_pairs=phase_count(w) if w else None,
                                 screen_depth=args.depth,estimate=results["whole",w,args.depth] if w else None,
                                 check_depth=args.check_depth,check_estimate=results["whole",w,args.check_depth] if w else None))
        print(n,path,[(r["rule"],r["word"],r["check_estimate"]) for r in all_rows[-3:]],flush=True)
        save_csv(out/"per_path.csv",all_rows)
        save_csv(out/"screen.csv",screen_rows)


if __name__=="__main__":
    main()
