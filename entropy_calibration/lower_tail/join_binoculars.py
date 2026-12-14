#!/usr/bin/env python3
"""Attach archived Binoculars scores to archive NERO results without recomputing.

Keep historical comparator and source-provenance labels separate. A row-ID match
does not establish raw byte identity. Never use historical scores for newly
generated replacement documents in paired comparisons.
"""
import argparse, collections, math
from pathlib import Path
from run import ROOT, read_csv, write_csv

def finite(v):
    try:return math.isfinite(float(v))
    except (TypeError,ValueError):return False

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scores",type=Path,help="Archive NERO scores.csv")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--arxiv-audit",type=Path)
    p.add_argument("--public-audit",type=Path)
    p.add_argument("--replacement-audit",type=Path,help="CSV document IDs for newly generated replacements")
    a=p.parse_args()
    frozen=[r for r in read_csv(ROOT/"notebooks/results012/document_eligibility.csv")
            if r["all_document_eligible"].lower()=="true"]
    old={r["row_id"]:r for r in frozen}
    if len(old)!=8357 or len(frozen)!=len(old):raise ValueError("unexpected historical archive")
    provenance={}
    for path,label in [(a.arxiv_audit,"reacquired_arxiv"),(a.public_audit,"reacquired_public")]:
        if path:
            for r in read_csv(path):
                if r["status"]!="unresolved":provenance[r["document"]]=label
    if a.replacement_audit:
        for r in read_csv(a.replacement_audit):provenance[r["document"]]="new_replacement"
    rows=read_csv(a.scores);joined=[];seen=set()
    for r in rows:
        id=r["document"];k=(id,r["seed"])
        if k in seen:raise ValueError(f"duplicate document/seed {k}")
        seen.add(k)
        if id not in old:raise ValueError(f"not a frozen archive ID: {id}")
        x=old[id];v=x["binoculars_score"];ok=finite(v)
        if r["group"]!=("AI" if x["label"]=="1" else "human"):raise ValueError(f"label mismatch: {id}")
        source=provenance.get(id,"archive_path_unverified")
        # Path fallback protects against accidental joins of known recovery directories
        # when explicit audit files were omitted. No path is proof of byte identity.
        path=r["path"].replace("\\","/")
        if source=="archive_path_unverified":
            if "/recovered/arxiv/" in path:source="reacquired_arxiv"
            elif "/recovered/public/" in path:source="reacquired_public"
            elif "/replacements/" in path:source="new_replacement"
        joined.append(dict(r,binoculars_historical=v if ok else "",
                           binoculars_source_file=x["source_file"],
                           binoculars_source_status=source,
                           binoculars_comparison_status=("missing_historical_score" if not ok else
                               "requires_new_binoculars" if source=="new_replacement" else
                               "same_id_reacquired_bytes_unverified" if source.startswith("reacquired_") else
                               "historical_id_join_raw_hash_unverified")))
    if not joined:raise ValueError("empty archive score file")
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/"scores_with_historical_binoculars.csv",joined)
    counts=collections.Counter((r["seed"],r["category"],r["binoculars_comparison_status"]) for r in joined)
    write_csv(a.out/"binoculars_coverage.csv",[dict(seed=s,category=c,status=t,n=n) for (s,c,t),n in sorted(counts.items())])
    print(dict(collections.Counter(r["binoculars_comparison_status"] for r in joined)))
    print("Historical scores retained for reference; no new Binoculars inference or paired AUC performed.")
if __name__=="__main__":main()
