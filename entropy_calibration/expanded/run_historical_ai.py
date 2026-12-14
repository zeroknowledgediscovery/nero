#!/usr/bin/env python3
"""Historical automatic synchronization on frozen English human/AI windows."""
import argparse, collections, concurrent.futures, gzip, hashlib, lzma, math, os
from pathlib import Path
import re, statistics as st, subprocess, sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from common import atomic, digest, freeze, read_csv, sha, write_csv
HISTORICAL_BLOB="e263ad98841dfd38d263c5659f9b4770bb4c8ff7"
ALPHABET=b"abcdefghijklmnopqrstuvwxyz "

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path,required=True)
    p.add_argument("--work",type=Path,default=HERE/"runs/english_work_eight")
    p.add_argument("--reference",type=Path,default=HERE/"runs/english_eight/letter_results.csv")
    p.add_argument("--out",type=Path,default=HERE/"runs/historical_ai_pilot")
    p.add_argument("--per-stratum",type=int,default=5)
    p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--timeout",type=int,default=14400)
    a=p.parse_args()
    if min(a.per_stratum,a.jobs,a.timeout)<1:p.error("positive settings required")
    binary=a.binary.resolve()
    raw=binary.read_bytes()
    blob=hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
    if blob!=HISTORICAL_BLOB:raise ValueError("Unexpected historical binary: "+blob)
    manifest=a.work/"corpus_manifest.csv"
    groups=collections.defaultdict(list)
    for r in read_csv(manifest):groups[r["category"]].append(r)
    if len(groups)!=8 or any(len(v)<a.per_stratum for v in groups.values()):
        raise ValueError("Expected eight frozen strata with enough documents")
    selected=[r for cat,rs in sorted(groups.items()) for r in sorted(rs,key=lambda r:r["document"])[:a.per_stratum]]
    refs={r["document"]:r for r in read_csv(a.reference) if r["letter"]=="q"}
    out=a.out.resolve()
    for sub in ("numeric","configs","logs"): (out/sub).mkdir(parents=True,exist_ok=True)
    freeze(out/"protocol.json",dict(binary_sha256=sha(binary),runner_sha256=sha(__file__),manifest_sha256=sha(manifest),reference_sha256=sha(a.reference),per_stratum=a.per_stratum,selection="sorted document ID within frozen stratum",cutoff=20,sync_depth=27**3,sync_tolerance=.001,max_depth=200000,epsilon=1e-6,omega_sync="",symbols=80000))
    write_csv(out/"selected.csv",selected)
    env=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    def run(r):
        d=r["document"]
        raw=(a.work/"windows"/(d+".txt")).read_bytes()
        seq=raw[:-1]
        if not raw.endswith(b"\n") or len(seq)!=80000 or digest(seq)!=r["window_sha256"] or set(seq)-set(ALPHABET):
            raise ValueError("Window mismatch: "+d)
        if d not in refs:raise ValueError("Missing fixed-q reference: "+d)
        numeric=out/"numeric"/(d+".dat")
        atomic(numeric,b"\n".join(str(ALPHABET.index(x)).encode() for x in seq)+b"\n")
        cfg=out/"configs"/(d+".cfg")
        atomic(cfg,("#DATA_TYPE\nsymbolic\n#EPS\n1e-06\n#MINIMUM_NO_OF_OCC\n20\n#DATA_DIR\nup\n#DATA_LENGTH\n80000\n#MIN_DEV_SYNC_SEARCH_\n0.001\n#SYN_PREF_LENGTH_\n19683\n#MAX_DEPTH\n200000\n#OMEGA_SYNC\n\n").encode())
        proc=subprocess.run([str(binary),"-c",str(cfg),"-f",str(numeric),"-v","1"],env=env,capture_output=True,timeout=a.timeout)
        atomic(out/"logs"/(d+".stdout"),proc.stdout);atomic(out/"logs"/(d+".stderr"),proc.stderr)
        txt=proc.stdout.decode(errors="replace")
        rates=[x.strip() for x in txt.splitlines() if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?",x.strip())]
        sync=re.search(r"(?im)^\s*sync:\s*([^\r\n]+)",txt)
        if proc.returncode or len(rates)!=1 or not sync or not re.search(r"\d",sync.group(1)):
            raise RuntimeError("Historical execution failed: "+d)
        h=float(rates[0])
        if not math.isfinite(h) or not 0<=h<=math.log2(27)+1e-5:raise ValueError("Invalid entropy: "+d)
        q=refs[d]
        return dict(document=d,group=r["group"],category=r["category"],title=r["title"],symbols=len(seq),historical_adaptive=h,sync_string=sync.group(1).strip(),fixed_q_same_cutoff=float(q["h20"]),fixed_q_median=float(q["median_nonzero"]) if q["median_nonzero"] else "",gzip=8*len(gzip.compress(seq,compresslevel=9,mtime=0))/len(seq),xz=8*len(lzma.compress(seq,preset=9))/len(seq))
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for f in concurrent.futures.as_completed([pool.submit(run,r) for r in selected]):
            row=f.result();rows.append(row)
            print(f"{len(rows)}/{len(selected)} {row['category']} {row['document']} historical={row['historical_adaptive']} q={row['fixed_q_median']} sync={row['sync_string']}",flush=True)
    rows.sort(key=lambda r:(r["category"],r["document"]))
    write_csv(out/"scores.csv",rows)
    summary=[]
    for cat in sorted(groups):
        rr=[r for r in rows if r["category"]==cat]
        s=dict(category=cat,group=rr[0]["group"],n=len(rr))
        for key in ("historical_adaptive","fixed_q_same_cutoff","fixed_q_median","gzip","xz"):
            vv=[r[key] for r in rr if r[key]!=""]
            s[key]=st.median(vv) if vv else ""
        summary.append(s);print(s)
    write_csv(out/"summary.csv",summary)
    print("Results:",out/"summary.csv")

if __name__=="__main__":main()
