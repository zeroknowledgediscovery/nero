#!/usr/bin/env python3
"""Generate independent known-rate paths on binary and 26-letter alphabets."""
import argparse, math, random, string, sys
from pathlib import Path
from run import digest, write_csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"synthetic"))
from run_known_rate_suite import PROCESSES, generate, rng_for
def entropy(p):return -sum(x*math.log2(x) for x in p if x)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--paths",type=int,default=20)
    p.add_argument("--lengths",type=int,nargs="+",default=[80000,1000000])
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);(a.out/"texts").mkdir(exist_ok=True)
    if a.paths<1 or min(a.lengths)<100:p.error("invalid paths or lengths")
    rows=[];alphabet=string.ascii_lowercase
    probs=[1/i for i in range(1,27)];probs=[x/sum(probs) for x in probs]
    truths={k:v[2] for k,v in PROCESSES.items()}
    truths.update(iid26_uniform=math.log2(26),iid26_skew=entropy(probs),
                  markov26=entropy([.8+.2/26]+[.2/26]*25))
    for proc,truth in truths.items():
        for i in range(a.paths):
            for n in sorted(set(a.lengths)):
                rng=rng_for(2026121402,proc,str(n),i)
                if proc in PROCESSES:
                    kind,prob,_=PROCESSES[proc];txt=generate(n,kind,prob,rng);letters="ab"
                else:
                    letters=alphabet
                    if proc.startswith("iid26"):txt="".join(rng.choices(letters,weights=probs if proc.endswith("skew") else None,k=n))
                    else:
                        state=rng.choice(letters);x=[state]
                        for _ in range(n-1):
                            if rng.random()>=.8:state=rng.choice(letters)
                            x.append(state)
                        txt="".join(x)
                doc=f"{proc}-{i:03}-{n}";f=(a.out/"texts"/(doc+".txt")).resolve();raw=txt.encode("ascii")
                if f.exists() and f.read_bytes()!=raw:raise ValueError("frozen path mismatch")
                f.write_bytes(raw)
                rows.append(dict(document=doc,category=proc,group="synthetic",path=str(f),kind="normalized",
                    sha256=digest(raw),window=n,alphabet=letters,anchor="a",crop_key=doc,truth=truth))
    write_csv(a.out/"manifest.csv",rows)
if __name__=="__main__":main()
