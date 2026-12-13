#!/usr/bin/env python3
"""Paired sentence-order perturbations of local Gutenberg books."""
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
import re
import statistics as st
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "expanded"))
from common import ROOT, binary_check, digest, freeze, sha, write_csv, save_json, atomic
sys.path.insert(0, str(HERE.parent / "english"))
from prepare_corpus import normalize

# Split on sentence-terminal punctuation followed by whitespace, retaining
# punctuation until normalization. Conservative abbreviation guard.
BOUNDARY = re.compile(r"""[.!?]+["'”’)\]]*\s+""")
ABBR = re.compile(r"(?:\b(?:mr|mrs|ms|dr|prof|rev|st|sr|jr|etc|vs|fig|no|vol|gen|col|capt|lt|hon|messrs|mme|mlle)|\b[A-Za-z])\.$", re.I)

def strip_wrapper(raw):
    raw = re.split(r"\*\*\* START OF [^\r\n]*\*\*\*", raw, maxsplit=1)[-1]
    return re.split(r"\*\*\* END OF [^\r\n]*\*\*\*", raw, maxsplit=1)[0]

def split_sentences(raw):
    raw = strip_wrapper(raw)
    start = 0
    chunks = []
    for m in BOUNDARY.finditer(raw):
        end = m.end()
        before = raw[start:m.start()+1]
        if ABBR.search(before):
            continue
        chunks.append(raw[start:end])
        start = end
    chunks.append(raw[start:])
    units = [normalize(x, "repo_text") for x in chunks]
    units = [x for x in units if x]
    if " ".join(units) != normalize(raw, "repo_text"):
        raise ValueError("Segmentation changed normalized text; inspect boundary handling")
    return units

def permute(units, block, seed):
    blocks = [units[i:i+block] for i in range(0, len(units), block)]
    random.Random(seed).shuffle(blocks)
    return " ".join(x for b in blocks for x in b)

def entropy(counts):
    n = sum(counts.values())
    return -sum(v/n * math.log2(v/n) for v in counts.values()) if n else None

def offset_counts(seq, anchor, d):
    return Counter(seq[i+d] for i, c in enumerate(seq) if c == anchor and i+d < len(seq))

def tv(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return None
    return .5 * sum(abs(a[c]/na-b[c]/nb) for c in a.keys() | b.keys())

def boundary_fraction(units, anchor, depth):
    # Upper bound on the fraction of anchors whose next depth symbols
    # could encounter a changed sentence boundary (including final edge).
    n = sum(u.count(anchor) for u in units)
    return sum(u[-depth:].count(anchor) for u in units)/n if n else None

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("texts", nargs="+", type=Path, help="Raw Gutenberg text files (punctuation retained)")
    p.add_argument("--out", type=Path, default=HERE/"runs"/"pilot")
    p.add_argument("--binary", type=Path, default=ROOT/"bin"/"nero_new")
    p.add_argument("--anchor", default="q", choices=list("abcdefghijklmnopqrstuvwxyz"))
    p.add_argument("--replicates", type=int, default=12)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--seed", type=int, default=20261213)
    p.add_argument("--min-symbols", type=int, default=80000)
    p.add_argument("--max-symbols", type=int, default=0,
                   help="Optional cap at whole sentence boundary; 0 uses full book")
    p.add_argument("--blocks", type=int, nargs="+", default=[16,4,1])
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("--prepare-only", action="store_true")
    a = p.parse_args()
    if min(a.replicates,a.jobs,a.min_symbols,a.timeout,*a.blocks) < 1 or len(set(a.blocks)) != len(a.blocks):
        p.error("Positive settings and distinct block sizes required")
    if a.max_symbols and a.max_symbols < a.min_symbols:
        p.error("max-symbols must be zero or at least min-symbols")
    a.out.mkdir(parents=True, exist_ok=True)
    docs = {}
    manifest = []
    jobs = []
    for i, path in enumerate(a.texts):
        raw = path.read_bytes()
        units = split_sentences(raw.decode("utf-8-sig"))
        if a.max_symbols:
            selected, n = [], 0
            for u in units:
                if n+len(u)+bool(selected) > a.max_symbols:
                    break
                n += len(u)+bool(selected)
                selected.append(u)
            units = selected
        original = " ".join(units)
        if len(original) < a.min_symbols or len(units) < 2*max(a.blocks):
            raise ValueError(f"Insufficient text/sentences: {path}")
        if original.count(a.anchor) == 0:
            raise ValueError(f"Anchor absent: {path}")
        doc = f"{i:02d}_{path.stem}"
        docs[doc] = original
        manifest.append(dict(document=doc,source=str(path.resolve()),
                             source_sha256=digest(raw), normalized_sha256=digest(original.encode()),
                             symbols=len(original), sentences=len(units),
                             anchor_count=original.count(a.anchor),
                             mean_sentence_symbols=st.mean(map(len,units)),
                             **{f"anchor_within_{d}_of_sentence_end":boundary_fraction(units,a.anchor,d)
                                for d in (1,2,4,8,16,32,64)}))
        jobs.append((doc,"original",-1,original))
        for rep in range(a.replicates):
            seed = a.seed+100000*i+rep
            for block in a.blocks:
                jobs.append((doc,f"block_{block}",rep,permute(units,block,seed)))
            words = original.split()
            random.Random(seed).shuffle(words)
            jobs.append((doc,"word_shuffle",rep," ".join(words)))
    if len({x["source_sha256"] for x in manifest}) != len(manifest):
        raise ValueError("Duplicate source")
    protocol = dict(runner_sha256=sha(__file__),normalizer_sha256=sha(HERE.parent/"english"/"prepare_corpus.py"),
                    anchor=a.anchor,replicates=a.replicates,seed=a.seed,blocks=a.blocks,
                    min_symbols=a.min_symbols,max_symbols=a.max_symbols,
                    depth_budget=200000,max_cutoff=40,shared_counts=True,
                    manifest=manifest)
    freeze(a.out/"design.json",protocol)
    write_csv(a.out/"manifest.csv",manifest)
    # Freeze input permutations and audit local invariance before running NERO.
    files = a.out/"inputs"; files.mkdir(exist_ok=True)
    baseline = {d:{k:offset_counts(s,a.anchor,k) for k in (1,2,4,8,16,32,64)} for d,s in docs.items()}
    rows = []
    for doc, condition, rep, seq in jobs:
        orig = docs[doc]
        if len(seq)!=len(orig) or Counter(seq)!=Counter(orig) or Counter(seq.split())!=Counter(orig.split()):
            raise ValueError(f"Permutation changed symbol or word counts: {doc}/{condition}/{rep}")
        key = f"{doc}_{condition}_{rep}"
        path = files/(key+".txt")
        atomic(path,seq.encode("ascii")+b"\n")
        row = dict(document=doc,condition=condition,replicate=rep,
                   symbols=len(seq),anchor_count=seq.count(a.anchor),input_sha256=digest(seq.encode()))
        for d,ref in baseline[doc].items():
            counts=offset_counts(seq,a.anchor,d)
            row[f"offset{d}_entropy"]=entropy(counts)
            row[f"offset{d}_tv"]=tv(ref,counts)
        rows.append(row)
    write_csv(a.out/"perturbation_checks.csv",rows)
    if a.prepare_only:
        print(f"Prepared and verified {len(jobs)} inputs. No NERO scores computed.")
        return
    binary = binary_check(a.binary)
    freeze(a.out/"estimator.json",dict(binary_sha256=sha(binary),flags="-d 200000 -M 40 -x 0 -R 1 --shared-counts",threads=1))
    profiles = a.out/"profiles"; profiles.mkdir(exist_ok=True)
    env = dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    def score(job):
        doc,condition,rep,seq = job
        key=f"{doc}_{condition}_{rep}"
        output=profiles/(key+".json")
        if not output.exists():
            tmp=profiles/(key+".tmp.json")
            proc=subprocess.run([str(binary),"-f",str(files/(key+".txt")),
                "-w",str(ord(a.anchor)-97),"-d","200000","-M","40",
                "-x","0","-R","1","--shared-counts","-o",str(tmp)],
                env=env,capture_output=True,timeout=a.timeout)
            if proc.returncode:
                raise RuntimeError(f"{key}: {proc.stderr.decode(errors='replace')}")
            values=json.loads(tmp.read_text())["entropy_rate"]
            if len(values)!=41 or any(not math.isfinite(x) or x<0 for x in values):
                raise ValueError(f"Invalid NERO profile: {key}")
            os.replace(tmp,output)
        values=json.loads(output.read_text())["entropy_rate"]
        if len(values)!=41 or any(not math.isfinite(x) or x<0 for x in values):
            raise ValueError(f"Invalid cached profile: {key}")
        positive=[v for v in values if v>0]
        raw=seq.encode("ascii")
        return dict(document=doc,condition=condition,replicate=rep,
                    symbols=len(seq),anchor_count=seq.count(a.anchor),positive_cutoffs=len(positive),
                    nero=st.median(positive) if positive else None,
                    gzip=8*len(gzip.compress(raw,compresslevel=6,mtime=0))/len(raw),
                    xz=8*len(lzma.compress(raw,preset=1))/len(raw),
                    **{f"h{i:02}":v for i,v in enumerate(values)})
    results=[]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for row in pool.map(score,jobs):
            results.append(row)
            print(f"{len(results)}/{len(jobs)} {row['document']} {row['condition']} {row['replicate']} {row['nero']}",flush=True)
    base={r["document"]:r for r in results if r["condition"]=="original"}
    for r in results:
        for method in ("nero","gzip","xz"):
            ref=base[r["document"]][method]
            r[method+"_delta"]=r[method]-ref if r[method] is not None and ref is not None else None
    write_csv(a.out/"scores.csv",results)
    summary=[]
    for doc in docs:
        for condition in dict.fromkeys(r["condition"] for r in results):
            rs=[r for r in results if r["document"]==doc and r["condition"]==condition]
            for method in ("nero","gzip","xz"):
                deltas=[r[method+"_delta"] for r in rs if r[method+"_delta"] is not None]
                summary.append(dict(document=doc,condition=condition,method=method,
                    original=base[doc][method],replicates=len(rs),scored=len(deltas),
                    median_delta=st.median(deltas) if deltas else None,
                    min_delta=min(deltas) if deltas else None,max_delta=max(deltas) if deltas else None,
                    positive_deltas=sum(x>0 for x in deltas)))
    write_csv(a.out/"summary.csv",summary)
    print(f"Results: {a.out/'summary.csv'}")
if __name__=="__main__":
    main()
