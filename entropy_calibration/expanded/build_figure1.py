#!/usr/bin/env python3
"""Build the expanded calibration Figure 1 from local summary CSVs only."""
import argparse
import math
from pathlib import Path
import shutil
import string
import subprocess
from common import HERE, read_csv, write_csv, atomic, sha, save_json

PROCS=("iid_fair","iid_biased","markov_matched","xor_adjacent","xor_interleaved")
RULES=("fixed_a","per_path_5","per_path_10")
LENGTHS=(50000,100000,200000,500000,1000000)

def lookup(rows, fields):
    out={}
    for r in rows:
        k=tuple(r[f] for f in fields)
        if k in out:raise ValueError(f"Duplicate key {k}")
        out[k]=r
    return out

def number(s,scale=1):
    return float(s)*scale if s!="" else "nan"

def triple(row,keys,scale=1):
    return [number(row[k],scale) for k in keys]

def wide(prefixes,records,keys,scale=1):
    result={}
    for p,r in zip(prefixes,records):
        for k,v in zip((p,p+"lo",p+"hi"),triple(r,keys,scale)):
            result[k]=v
    return result

def make_data(data,build,at):
    est=lookup(read_csv(data/"synthetic_estimates.csv"),("process","symbols","rule"))
    rec=lookup(read_csv(data/"synthetic_recovery.csv"),("symbols","rule"))
    hist=lookup(read_csv(data/"synthetic_histogram.csv"),("symbols","rule","bin_center"))
    off=lookup(read_csv(data/"english_offset_entropy.csv"),("category","offset","method"))
    letters=lookup(read_csv(data/"english_letter_delta.csv"),("category","letter"))
    ranks=lookup(read_csv(data/"english_rank_support.csv"),("category",))
    # Do not accidentally compile a pilot/smoke run instead of the full expanded synthetic run.
    if set(rec)!={(str(n),r) for n in LENGTHS for r in RULES} or any(int(r["total"])!=500 for r in rec.values()):
        raise ValueError("Expected all 15 expanded synthetic summaries, each with 500 paths")
    rank=ranks["All",]
    n=int(rank["n"]);qc=int(rank["complete"])
    if n not in (240,300):raise ValueError("Expected 240 or 300 expanded English windows")
    if not 0<qc<=n:raise ValueError("No supported q windows or invalid completeness")
    write_csv(build/"known.csv",[dict(x=i,truth=est[p,str(at),RULES[0]]["truth"],
              **wide("abc",[est[p,str(at),r] for r in RULES],("median","p05","p95")))
              for i,p in enumerate(PROCS)])
    bins=sorted({float(k[2]) for k in hist if k[0]==str(at)})
    if not bins:raise ValueError("Missing histogram bins")
    rows=[dict(bin=b,**{k:int(hist[str(at),r,str(int(b)) if b.is_integer() else str(b)]["count"])
                         for k,r in zip("abc",RULES)}) for b in bins]
    nonzero=[i for i,r in enumerate(rows) if sum(r[k] for k in "abc")]
    if not nonzero:raise ValueError("No supported estimates")
    write_csv(build/"hist.csv",rows[max(0,min(nonzero)-1):max(nonzero)+2])
    write_csv(build/"recovery.csv",[dict(x=l,**wide("abc",[rec[str(l),r] for r in RULES],
              ("fraction","ci_low","ci_high"),100)) for l in LENGTHS])
    write_csv(build/"offset.csv",[dict(x=i,**wide("qr",[off["All",str(i),m] for m in ("q","random")],
              ("median","q25","q75"))) for i in range(1,9)])
    write_csv(build/"letters.csv",[dict(x=i,**dict(zip(("median","q1","q3","min","max"),
        triple(letters["All",c],("median","q25","q75"))+triple(letters["All",c],("low","high","high"))[:2])))
        for i,c in enumerate(string.ascii_lowercase)])
    counts=[int(rank[k]) for k in ("rank1","rank2","rank3","rank4plus","incomplete")]
    if sum(counts)!=n or sum(counts[:4])!=qc:raise ValueError("Inconsistent rank/support counts")
    write_csv(build/"rank.csv",[dict(y=i,count=c) for i,c in enumerate(counts)])
    anchors=int(rank["q_anchors"]);followed=int(rank["q_followed_by_u"])
    if not 0<=followed<=anchors or anchors==0:raise ValueError("Invalid anchor counts")
    # Numeric macros only, not arbitrary CSV strings.
    macros=dict(QComplete=qc,QAnchors=anchors,QFollowed=followed,QPercent=f"{100*followed/anchors:.1f}",
                RankMax=max(5,math.ceil(max(counts)*1.18)))
    atomic(build/"metadata.tex","".join("\\newcommand{\\"+k+"}{"+str(v)+"}\n" for k,v in macros.items()).encode())
    save_json(build/"figure_metadata.json",dict(symbols_per_block=at,documents=n,q_complete=qc,
        known_rate_intervals="5th to 95th percentile",recovery_intervals="pointwise stratified path bootstrap 95%",
        offset_intervals="IQR",letter_intervals="IQR and full range",
        source_sha256={f:sha(data/f) for f in ("synthetic_estimates.csv","synthetic_recovery.csv",
        "synthetic_histogram.csv","english_offset_entropy.csv","english_letter_delta.csv","english_rank_support.csv")},
        supported_at_plot_length={r:int(rec[str(at),r]["supported"]) for r in RULES}))
    print(f"Plotting {n} documents, {qc} complete q profiles, 500 synthetic paths per rule and length.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=HERE/"runs"/"figure1_data_eight")
    p.add_argument("--symbols",type=int,choices=LENGTHS,default=500000)
    p.add_argument("--prepare-only",action="store_true")
    args=p.parse_args()
    data=args.data.resolve()
    if not data.is_dir():p.error(f"Missing summary directory: {data}")
    build=data/"figure1_build";build.mkdir(exist_ok=True)
    make_data(data,build,args.symbols)
    shutil.copyfile(HERE/"figure1.tex",build/"figure1.tex")
    if args.prepare_only:
        print(f"Prepared PGFPlots sources: {build}");return
    compiler=shutil.which("pdflatex")
    if not compiler:raise SystemExit(f"pdflatex not found; sources prepared at {build}")
    log=build/"compile.log"
    with log.open("w") as f:
        result=subprocess.run([compiler,"-interaction=nonstopmode","-halt-on-error","figure1.tex"],
                cwd=build,stdout=f,stderr=subprocess.STDOUT)
    if result.returncode:raise SystemExit(f"LaTeX failed; see {log}")
    shutil.copyfile(build/"figure1.pdf",data/"figure1.pdf")
    print(f"PDF: {data/'figure1.pdf'}")
if __name__=="__main__":main()
