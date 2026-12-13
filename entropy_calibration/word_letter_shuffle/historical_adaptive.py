#!/usr/bin/env python3
"""Evaluate the historical entropyrate executable with automatic getSync."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics as st
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "expanded"))
from common import digest, freeze, sha, read_csv, write_csv, atomic

HISTORICAL_BLOB = "e263ad98841dfd38d263c5659f9b4770bb4c8ff7"
ALPHABET = "abcdefghijklmnopqrstuvwxyz "
BOOKS = [479, 3702, 3999, 2193, 4431]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, required=True,
                   help="Original entropyrate/bin/entropy executable")
    p.add_argument("--source", type=Path, default=HERE/"runs"/"five_books")
    p.add_argument("--out", type=Path, default=HERE/"runs"/"historical_adaptive")
    p.add_argument("--books", type=int, nargs="+", default=BOOKS)
    p.add_argument("--cutoffs", type=int, nargs="+", default=[20])
    p.add_argument("--sync-depth", type=int, default=27**3)
    p.add_argument("--sync-tolerance", type=float, default=.001)
    p.add_argument("--max-depth", type=int, default=200000)
    p.add_argument("--epsilon", type=float, default=1e-6)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--timeout", type=int, default=14400)
    p.add_argument("--allow-other-binary", action="store_true")
    a = p.parse_args()
    if (min(a.jobs,a.timeout,a.sync_depth,a.max_depth)<1 or
        not 0<a.sync_tolerance<1 or not 0<a.epsilon<1 or
        len(set(a.books))!=len(a.books) or len(set(a.cutoffs))!=len(a.cutoffs)
        or any(not 0<=m<=40 for m in a.cutoffs)):
        p.error("Invalid settings")
    binary = a.binary.expanduser().resolve()
    if not binary.is_file() or not os.access(binary,os.X_OK):
        raise RuntimeError(f"Not executable: {binary}")
    raw = binary.read_bytes()
    blob = hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
    if blob!=HISTORICAL_BLOB and not a.allow_other_binary:
        raise ValueError("Not the archived original entropyrate binary: "+blob)
    src = a.source.resolve()
    old = {(int(r["pg"]),r["condition"],int(r["replicate"])):r
           for r in read_csv(src/"scores.csv")}
    checks = [r for r in read_csv(src/"perturbation_checks.csv")
              if int(r["pg"]) in a.books and r["condition"] in ("original","word_shuffle")]
    expected = {(pg,c,k) for pg in a.books for c,ks in
                (("original",[-1]),("word_shuffle",range(5))) for k in ks}
    actual = {(int(r["pg"]),r["condition"],int(r["replicate"])) for r in checks}
    if actual!=expected or len(checks)!=len(expected) or len({r["input_sha256"] for r in checks})!=len(checks):
        raise ValueError("Expected the six distinct frozen inputs per book")
    out = a.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for d in ("numeric","configs","logs"):
        (out/d).mkdir(exist_ok=True)
    freeze(out/"protocol.json",dict(runner_sha256=sha(__file__),
        binary_sha256=sha(binary),binary_git_blob=blob,source=str(src),
        checks_sha256=sha(src/"perturbation_checks.csv"),scores_sha256=sha(src/"scores.csv"),
        books=a.books,cutoffs=a.cutoffs,alphabet=ALPHABET,sync_depth=a.sync_depth,
        sync_tolerance=a.sync_tolerance,max_depth=a.max_depth,epsilon=a.epsilon,
        data_format="numeric symbolic, one integer per line",omega_sync="empty",threads=1))
    env = dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    for opt, name in (("-h","help"),("-V","version")):
        proc = subprocess.run([str(binary),opt],env=env,capture_output=True,timeout=60)
        atomic(out/("binary_"+name+".txt"),proc.stdout+b"\n"+proc.stderr)
    jobs = []
    mapping = {ord(c):str(i).encode() for i,c in enumerate(ALPHABET)}
    for r in checks:
        pg,c,k = int(r["pg"]),r["condition"],int(r["replicate"])
        key = f"pg{pg}_{c}_{k}"
        payload = (src/"inputs"/(key+".txt")).read_bytes()
        if not payload.endswith(b"\n") or digest(payload[:-1])!=r["input_sha256"]:
            raise ValueError("Frozen input mismatch: "+key)
        seq = payload[:-1]
        if len(seq)!=int(r["symbols"]) or set(seq)-set(mapping):
            raise ValueError("Unexpected input symbols or length: "+key)
        path = out/"numeric"/(key+".dat")
        atomic(path,b"\n".join(mapping[x] for x in seq)+b"\n")
        for m in a.cutoffs:
            tag = f"{key}_m{m:02d}"
            cfg = out/"configs"/(tag+".cfg")
            # Put the documented blank OMEGA_SYNC at EOF; no fixed anchor.
            config = (f"#DATA_TYPE\nsymbolic\n#EPS\n{a.epsilon}\n"
                      f"#MINIMUM_NO_OF_OCC\n{m}\n#DATA_DIR\nup\n"
                      f"#DATA_LENGTH\n{len(seq)}\n#MIN_DEV_SYNC_SEARCH_\n{a.sync_tolerance}\n"
                      f"#SYN_PREF_LENGTH_\n{a.sync_depth}\n#MAX_DEPTH\n{a.max_depth}\n"
                      "#OMEGA_SYNC\n\n")
            atomic(cfg,config.encode())
            jobs.append((pg,c,k,tag,path,cfg,m,len(seq)))
    def score(job):
        pg,c,k,tag,path,cfg,m,n = job
        log = out/"logs"/(tag+".stdout")
        err = out/"logs"/(tag+".stderr")
        proc = subprocess.run([str(binary),"-c",str(cfg),"-f",str(path),"-v","1"],
                              env=env,capture_output=True,timeout=a.timeout)
        atomic(log,proc.stdout); atomic(err,proc.stderr)
        if proc.returncode:
            raise RuntimeError(f"{tag}: exit {proc.returncode}; inspect {err}")
        txt = proc.stdout.decode(errors="replace")
        lines = txt.splitlines()
        match = [x.strip() for x in lines if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?",x.strip())]
        sync = re.search(r"(?im)^\s*sync:\s*([^\r\n]+)",txt)
        if len(match)!=1 or not sync or not re.search(r"\d",sync.group(1)):
            raise ValueError(f"{tag}: expected one rate and nonempty reported sync; inspect {log}")
        h = float(match[0])
        if not math.isfinite(h) or not 0<=h<=math.log2(27)+1e-5:
            raise ValueError(f"{tag}: invalid entropy {h}")
        prev = old[pg,c,k]
        return dict(pg=pg,title=prev["title"],condition=c,replicate=k,symbols=n,cutoff=m,
                    historical_adaptive=h,sync_string=sync.group(1).strip(),
                    fixed_q_same_cutoff=float(prev[f"h{m:02d}"]),fixed_q_median=float(prev["nero"]),
                    gzip=float(prev["gzip"]),xz=float(prev["xz"]))
    rows = []
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for f in as_completed([pool.submit(score,j) for j in jobs]):
            row=f.result(); rows.append(row)
            print(f"{len(rows)}/{len(jobs)} PG{row['pg']} {row['condition']} {row['replicate']} m={row['cutoff']} historical={row['historical_adaptive']} sync={row['sync_string']}",flush=True)
    rows.sort(key=lambda r:(r["pg"],r["condition"],r["replicate"],r["cutoff"]))
    write_csv(out/"scores.csv",rows)
    methods=("historical_adaptive","fixed_q_same_cutoff","fixed_q_median","gzip","xz")
    originals={(r["pg"],r["cutoff"]):r for r in rows if r["condition"]=="original"}
    pairs=[]
    for row in rows:
        if row["condition"]!="word_shuffle": continue
        base=originals[row["pg"],row["cutoff"]]
        pair={k:row[k] for k in ("pg","title","replicate","cutoff")}
        for m in methods:
            pair[m+"_original"]=base[m]
            pair[m+"_shuffled"]=row[m]
            pair[m+"_delta"]=row[m]-base[m]
        pairs.append(pair)
    write_csv(out/"paired.csv",pairs)
    summary=[]
    for cutoff in a.cutoffs:
        for pg in a.books:
            rr=[r for r in pairs if r["pg"]==pg and r["cutoff"]==cutoff]
            for m in methods:
                ds=[r[m+"_delta"] for r in rr]
                summary.append(dict(pg=pg,cutoff=cutoff,method=m,
                    original=originals[pg,cutoff][m],median_shuffled=st.median(r[m+"_shuffled"] for r in rr),
                    median_delta=st.median(ds),min_delta=min(ds),max_delta=max(ds),
                    positive=sum(d>1e-10 for d in ds),negative=sum(d< -1e-10 for d in ds)))
    write_csv(out/"summary.csv",summary)
    pooled=[]
    for cutoff in a.cutoffs:
        for m in methods:
            rr=[r for r in summary if r["cutoff"]==cutoff and r["method"]==m]
            ds=[r["median_delta"] for r in rr]
            row=dict(cutoff=cutoff,method=m,books=len(rr),
                     median_original=st.median(r["original"] for r in rr),
                     median_shuffled=st.median(r["median_shuffled"] for r in rr),
                     median_paired_delta=st.median(ds),positive_books=sum(d>1e-10 for d in ds),
                     negative_books=sum(d< -1e-10 for d in ds))
            pooled.append(row);print(row)
    write_csv(out/"pooled.csv",pooled)
    print("Results:",out/"pooled.csv")

if __name__=="__main__":
    main()
