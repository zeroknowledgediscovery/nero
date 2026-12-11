#!/usr/bin/env python3
"""Run the frozen 26-letter English synchronization benchmark with nero_new."""
import argparse
import collections as C
import concurrent.futures as F
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import statistics as S
import string
import subprocess

from common import HERE, ROOT, binary_check, freeze, sha

LETTERS=string.ascii_lowercase

def entropy(counts):
    n=sum(counts.values())
    return -sum(v/n*math.log2(v/n) for v in counts.values() if v) if n else ""

def write(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--binary",type=Path,default=ROOT/"bin"/"nero_new")
    p.add_argument("--work",type=Path,default=HERE/"runs"/"english_work")
    p.add_argument("--manifest",type=Path,default=None)
    p.add_argument("--out",type=Path,default=HERE/"runs"/"english")
    p.add_argument("--jobs",type=int,default=4)
    p.add_argument("--timeout",type=int,default=900)
    args=p.parse_args()
    binary=binary_check(args.binary)
    if min(args.jobs,args.timeout)<1: p.error("invalid jobs or timeout")
    args.manifest=args.manifest or args.work/"corpus_manifest.csv"
    with args.manifest.open() as f:
        manifest=list(csv.DictReader(f))
    assert len(set(r["document"] for r in manifest))==len(manifest)
    meta={r["document"]:r for r in manifest}
    files={d:args.work/"windows"/(d+".txt") for d in meta}
    docs={}
    positions={}
    for d,path in files.items():
        raw=path.read_bytes()
        assert raw.endswith(b"\n"),d
        raw=raw[:-1]
        if hashlib.sha256(raw).hexdigest()!=meta[d]["window_sha256"] or len(raw)!=80_000 or set(raw)-set(b" abcdefghijklmnopqrstuvwxyz"):
            raise ValueError(f"Window validation failed: {d}")
        docs[d]=raw.decode("ascii")
        locations=C.defaultdict(list)
        for i,c in enumerate(docs[d][:-1]):
            locations[c].append(i)
        positions[d]=locations
    env=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    args.out.mkdir(exist_ok=True,parents=True)
    profiles=args.out/"profiles"
    profiles.mkdir(exist_ok=True)
    binary_hash=sha(binary)
    freeze(args.out/"protocol.json",dict(binary_sha256=binary_hash,manifest_sha256=sha(args.manifest),runner_sha256=sha(__file__),depth=200000,cutoff=40,threads=1))
    def run(job):
        d,c=job
        spectrum=profiles/(d+"-"+c+".json")
        seq=docs[d]
        anchors=positions[d][c]
        nexts=C.Counter(seq[i+1] for i in anchors)
        # If an anchor is absent, record the profile as missing rather than
        # permitting nero_new's zero sentinel to participate in a minimum.
        rates=[None]*41
        if anchors and not spectrum.exists():
            tmp=spectrum.with_name(spectrum.stem+".tmp.json")
            proc=subprocess.run([str(binary),"-f",str(files[d]),"-w",str(ord(c)-97),
               "-d","200000","-M","40","-x","0","-R","1","--shared-counts","-o",str(tmp)],
                env=env,capture_output=True,timeout=args.timeout)
            if proc.returncode:
                raise RuntimeError(f"nero_new failed: {d}/{c}: {proc.stderr.decode(errors='replace')}")
            values=json.loads(tmp.read_text())["entropy_rate"]
            if len(values)!=41 or any(not math.isfinite(x) or x<0 for x in values):
                raise ValueError(f"Invalid NERO output {d}/{c}")
            os.replace(tmp,spectrum)
        if anchors:
            rates=json.loads(spectrum.read_text())["entropy_rate"]
            if len(rates)!=41 or any(not math.isfinite(x) or x<0 for x in rates):
                raise ValueError(f"Inconsistent profile for {d}/{c}")
        nonzero=sum(x is not None and x>0 for x in rates)
        complete=int(nonzero==41)
        positive=[x for x in rates if x is not None and x>0]
        return dict(document=d,group=meta[d]["group"],category=meta[d]["category"],letter=c,symbols=len(seq),
                    occurrences=seq.count(c),usable_anchors=len(anchors),next_u=nexts["u"],
                    modal_next=nexts.most_common(1)[0][0] if nexts else "",
                    modal_next_fraction=max(nexts.values())/len(anchors) if anchors else "",
                    next_symbol_entropy=entropy(nexts),nonzero=nonzero,cutoffs=41,complete=complete,
                    median_rate=S.median(rates) if complete else "",median_nonzero=S.median(positive) if positive else "",
                    q_delta="",rank="",**{f"h{i:02}":h for i,h in enumerate(rates)})

    jobs=[(d,c) for d in docs for c in LETTERS]
    rows=[]
    with F.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for row in pool.map(run,jobs):
            rows.append(row)
            if len(rows)%26==0:
                print(f"{len(rows)}/{len(jobs)} {row['document']}",flush=True)
    by_doc=C.defaultdict(list)
    for r in rows: by_doc[r["document"]].append(r)
    out=[]
    for d,rs in by_doc.items():
        complete=sorted([r for r in rs if r["complete"]],key=lambda x:(x["median_rate"],x["letter"]))
        q=next(r for r in rs if r["letter"]=="q")
        best=complete[0] if complete else {}
        for r in complete:
            if q["complete"]:
                r["q_delta"]=r["median_rate"]-q["median_rate"]
            r["rank"]=1+sum(s["median_rate"]<r["median_rate"] for s in complete)
        below=[r["letter"] for r in complete if q["complete"] and r["median_rate"]<q["median_rate"]]
        out.append(dict(document=d,group=q["group"],category=q["category"],title=meta[d]["title"],
                    complete_letters=len(complete),q_complete=q["complete"],q_anchors=q["usable_anchors"],q_followed_by_u=q["next_u"],
                    q_entropy_next_symbol=q["next_symbol_entropy"],q_median_rate=q["median_rate"],q_rank=q["rank"],
                    winner=best.get("letter",""),winner_median_rate=best.get("median_rate",""),
                    margin=q["median_rate"]-best["median_rate"] if bool(best) and q["complete"] else "",
                    letters_below_q="".join(below)))
    write(args.out/"letter_results.csv",rows)
    write(args.out/"rank_summary.csv",out)
    rng=random.Random(26)
    diagnostic=[]
    for d,seq in docs.items():
        anchors=[i for i in positions[d]["q"] if (i+8)<len(seq)]
        if not anchors:
            continue
        ctrl=[i for i in range(len(seq)-8) if seq[i]!="q"]
        samples=[rng.sample(ctrl,len(anchors)) for _ in range(50)]
        for lag in range(1,9):
            diagnostic.append(dict(document=d,group=meta[d]["group"],category=meta[d]["category"],
                offset=lag,anchors=len(anchors),q_entropy=entropy(C.Counter(seq[i+lag] for i in anchors)),
                median_equal_count_random_anchor_entropy=S.median(entropy(C.Counter(seq[i+lag] for i in s)) for s in samples)))
    if diagnostic:
        write(args.out/"q_offset_entropy.csv",diagnostic)
    else:
        raise RuntimeError("No usable q anchors for offset analysis")
    (args.out/"run_metadata.json").write_text(json.dumps(dict(
       estimator=binary.name,sha256=binary_hash,flags="-x 0 -R 1 -M 40 -d 200000 --shared-counts",
       threads_per_process=1,documents=len(docs),letters=26,runs=len(rows)),indent=2)+"\n")
    assert len(rows)==26*len(docs)

if __name__=="__main__": main()
