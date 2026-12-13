#!/usr/bin/env python3
"""Paired within-word letter scrambling, then permutation of the same scrambled tokens."""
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
import statistics as st
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "expanded"))
from common import ROOT, binary_check, digest, freeze, sha, write_csv, atomic
sys.path.insert(0, str(HERE.parent / "english"))
from prepare_corpus import normalize

BOOKS = [(479,"Little Lord Fauntleroy"), (3702,"Foul Play"),
         (3999,"An Attic Philosopher in Paris"), (2193,"A Ward of the Golden Gate"),
         (4431,"Evan Harrington, Volume 5")]
CONDITIONS = ("original","scrambled","scrambled_word_shuffle")
METHODS = ("nero","gzip","xz")
FLAGS = ["-w","16","-d","200000","-M","40","-x","0","-R","1","--shared-counts"]

def shuffle_words(text, seed):
    words = text.split(" ")
    random.Random(seed).shuffle(words)
    return " ".join(words)

def scramble_within_words(text, seed):
    # Independently permute the letters of each token in its original position.
    rng = random.Random(seed)
    words = []
    for word in text.split(" "):
        letters = list(word)
        rng.shuffle(letters)
        words.append("".join(letters))
    return " ".join(words)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    root = Path(os.environ.get("NERO_ARCHIVE_ROOT",
                   str(ROOT.parent/"recogai_new/nero/nero-data/table_data")))
    p.add_argument("--archive", type=Path, default=Path(os.environ.get(
                   "NERO_GUTENBERG_DIR",str(root/"gutenberg/human_generated_text"))))
    p.add_argument("--out",type=Path,default=HERE/"runs"/"five_books")
    p.add_argument("--binary",type=Path,default=ROOT/"bin"/"nero_new")
    p.add_argument("--replicates",type=int,default=5)
    p.add_argument("--seed",type=int,default=20261215)
    p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--timeout",type=int,default=1800)
    p.add_argument("--symbols",type=int,default=0,help="0 = full book; otherwise take normalized prefix, ending at a whole word")
    p.add_argument("--prepare-only",action="store_true")
    a=p.parse_args()
    if min(a.replicates,a.jobs,a.timeout)<1 or (a.symbols!=0 and a.symbols<80000):
        p.error("Invalid settings")
    a.out.mkdir(parents=True,exist_ok=True)
    files=a.out/"inputs"; files.mkdir(exist_ok=True)
    profiles=a.out/"profiles"; profiles.mkdir(exist_ok=True)
    manifest=[]; jobs=[]; checks=[]; staged=[]
    for pg,title in BOOKS:
        path=a.archive/f"Guten_index{pg}.txt"
        raw=path.read_bytes()
        seq=normalize(raw.decode("utf-8-sig"),"gutenberg_text")
        if len(seq)<80000 or (a.symbols and len(seq)<a.symbols):
            raise ValueError(f"Insufficient source length: {path}")
        if a.symbols and len(seq)>a.symbols:
            seq=seq[:a.symbols].rsplit(" ",1)[0]
        if "q" not in seq or set(seq)-set(" abcdefghijklmnopqrstuvwxyz"):
            raise ValueError(f"Ineligible normalized text: {path}")
        manifest.append(dict(pg=pg,title=title,source=str(path.resolve()),
                         source_sha256=digest(raw),normalized_sha256=digest(seq.encode()),
                         symbols=len(seq),q_count=seq.count("q")))
        counts=Counter(seq); original_words=seq.split(" ")
        scrambled_by_rep={}
        token_signatures=[sorted(w) for w in original_words]
        unigram=-sum(v/len(seq)*math.log2(v/len(seq)) for v in counts.values())
        def add(condition, rep, text):
            if len(text)!=len(seq) or Counter(text)!=counts:
                raise ValueError("Character multiset changed")
            if condition=="scrambled":
                if [sorted(w) for w in text.split(" ")]!=token_signatures:
                    raise ValueError("Within-token letter multiset or token order changed")
                scrambled_by_rep[rep]=text
            if condition=="scrambled_word_shuffle":
                if Counter(text.split(" "))!=Counter(scrambled_by_rep[rep].split(" ")):
                    raise ValueError("Scrambled word multiset changed")
                if text==scrambled_by_rep[rep]:
                    raise ValueError("Scrambled token permutation unchanged")
            if condition!="original" and text==seq:
                raise ValueError("Permutation unchanged")
            key=f"pg{pg}_{condition}_{rep}"
            b=text.encode("ascii")
            staged.append((key,b+b"\n"))
            checks.append(dict(pg=pg,condition=condition,replicate=rep,
                       input_sha256=digest(b),symbols=len(b),q_count=text.count("q"),
                       unigram_entropy=unigram,
                       paired_scrambled_sha256=(digest(scrambled_by_rep[rep].encode())
                                                if condition=="scrambled_word_shuffle" else "")))
            jobs.append((pg,title,condition,rep,key))
        add("original",-1,seq)
        for rep in range(a.replicates):
            seed=a.seed+100000*pg+rep
            scrambled=scramble_within_words(seq,seed)
            add("scrambled",rep,scrambled)
            add("scrambled_word_shuffle",rep,shuffle_words(scrambled,seed+10000))
    if len({r["input_sha256"] for r in checks})!=len(checks):
        raise ValueError("Duplicate inputs")
    freeze(a.out/"design.json",dict(runner_sha256=sha(__file__),
              normalization_sha256=sha(HERE.parent/"english"/"prepare_corpus.py"),
              books=manifest,seed=a.seed,replicates=a.replicates,symbols=a.symbols,
              scramble="independent uniform permutation of each token; token order fixed",
              second_stage="permute the exact scrambled tokens from the corresponding replicate",flags=FLAGS))
    for key, payload in staged:
        atomic(files/(key+".txt"),payload)
    write_csv(a.out/"manifest.csv",manifest)
    write_csv(a.out/"perturbation_checks.csv",checks)
    if a.prepare_only:
        print(f"Prepared {len(jobs)} distinct verified inputs.")
        return
    binary=binary_check(a.binary)
    freeze(a.out/"estimator.json",dict(binary_sha256=sha(binary),flags=FLAGS,
              threads=1,gzip_level=6,xz_preset=1))
    env=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
    def score(job):
        pg,title,condition,rep,key=job
        path=files/(key+".txt")
        raw=path.read_bytes()[:-1]
        output=profiles/(key+".json")
        if not output.exists():
            tmp=profiles/(key+".tmp.json")
            proc=subprocess.run([str(binary),"-f",str(path),*FLAGS,"-o",str(tmp)],
                      env=env,capture_output=True,timeout=a.timeout)
            if proc.returncode:
                raise RuntimeError(f"{key}: {proc.stderr.decode(errors='replace')}")
            vals=json.loads(tmp.read_text())["entropy_rate"]
            if len(vals)!=41 or any(not math.isfinite(x) or x<0 for x in vals):
                raise ValueError(f"Invalid profile: {key}")
            os.replace(tmp,output)
        vals=json.loads(output.read_text())["entropy_rate"]
        if len(vals)!=41 or any(not math.isfinite(x) or x<0 for x in vals):
            raise ValueError(f"Invalid cached profile: {key}")
        positive=[v for v in vals if v>0]
        return dict(pg=pg,title=title,condition=condition,replicate=rep,
                    symbols=len(raw),q_count=raw.count(b"q"),
                    positive_cutoffs=len(positive),nero=st.median(positive) if positive else None,
                    gzip=8*len(gzip.compress(raw,compresslevel=6,mtime=0))/len(raw),
                    xz=8*len(lzma.compress(raw,preset=1))/len(raw),
                    **{f"h{i:02}":v for i,v in enumerate(vals)})
    rows=[]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for row in pool.map(score,jobs):
            rows.append(row)
            print(f"{len(rows)}/{len(jobs)} PG{row['pg']} {row['condition']} {row['replicate']} NERO={row['nero']} gzip={row['gzip']:.6f} XZ={row['xz']:.6f}",flush=True)
    originals={r["pg"]:r for r in rows if r["condition"]=="original"}
    for row in rows:
        for method in METHODS:
            ref=originals[row["pg"]][method]
            row[method+"_delta"]=row[method]-ref if row[method] is not None and ref is not None else None
    # Primary contrast: shuffle order after scrambling, paired by book AND seed.
    scrambled={(r["pg"],r["replicate"]):r for r in rows if r["condition"]=="scrambled"}
    pairs=[]
    for row in rows:
        if row["condition"]!="scrambled_word_shuffle":
            continue
        base=scrambled[(row["pg"],row["replicate"])]
        pair=dict(pg=row["pg"],title=row["title"],replicate=row["replicate"])
        for method in METHODS:
            x,y=base[method],row[method]
            pair[method+"_scrambled"]=x
            pair[method+"_shuffled"]=y
            pair[method+"_delta"]=y-x if x is not None and y is not None else None
        pairs.append(pair)
    write_csv(a.out/"paired_order_effects.csv",pairs)
    pair_summary=[]
    for pg,title in BOOKS:
        for method in METHODS:
            rr=[r for r in pairs if r["pg"]==pg]
            d=[r[method+"_delta"] for r in rr if r[method+"_delta"] is not None]
            pair_summary.append(dict(pg=pg,title=title,method=method,replicates=len(rr),
                 paired=len(d),median_delta=st.median(d) if d else None,
                 min_delta=min(d) if d else None,max_delta=max(d) if d else None,
                 positive=sum(x>0 for x in d),negative=sum(x<0 for x in d),
                 unchanged_1e_10=sum(abs(x)<=1e-10 for x in d)))
    write_csv(a.out/"paired_order_summary.csv",pair_summary)
    write_csv(a.out/"scores.csv",rows)
    summary=[]
    for pg,title in BOOKS:
        for condition in CONDITIONS:
            subset=[r for r in rows if r["pg"]==pg and r["condition"]==condition]
            for method in METHODS:
                vals=[r[method] for r in subset if r[method] is not None]
                deltas=[r[method+"_delta"] for r in subset if r[method+"_delta"] is not None]
                summary.append(dict(pg=pg,title=title,condition=condition,method=method,
                           original=originals[pg][method],replicates=len(subset),scored=len(vals),
                           median=st.median(vals) if vals else None,
                           median_delta=st.median(deltas) if deltas else None,
                           min_delta=min(deltas) if deltas else None,max_delta=max(deltas) if deltas else None))
    write_csv(a.out/"summary.csv",summary)
    pooled=[]
    for condition in CONDITIONS:
        for method in METHODS:
            subset=[r for r in summary if r["condition"]==condition and r["method"]==method]
            vals=[r["median"] for r in subset if r["median"] is not None]
            deltas=[r["median_delta"] for r in subset if r["median_delta"] is not None]
            pooled.append(dict(condition=condition,method=method,books=len(vals),
                       paired_books=len(deltas),median=st.median(vals) if vals else None,
                       median_paired_delta=st.median(deltas) if deltas else None,
                       positive_books=sum(d>0 for d in deltas)))
    write_csv(a.out/"pooled.csv",pooled)
    print("\nEqual-book-weighted summary (bits per normalized character):")
    for r in pooled:
        print(r)
    print("\nPrimary paired contrast: scrambled+word shuffle minus scrambled")
    for method in METHODS:
        d=[r["median_delta"] for r in pair_summary
           if r["method"]==method and r["median_delta"] is not None]
        print(f"{method}: median of book-level paired deltas={st.median(d) if d else None}; "
              f"books={len(d)}; positive={sum(x>0 for x in d)}; negative={sum(x<0 for x in d)}")
    print(f"\nResults: {a.out/'paired_order_summary.csv'}")
if __name__=="__main__":
    main()
