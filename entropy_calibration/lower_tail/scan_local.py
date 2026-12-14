#!/usr/bin/env python3
"""Find original missing archive sources by exact historical filename on local disks.

Read-only scan of explicitly supplied roots. Byte-identical copies are equivalent;
different contents with the same candidate name remain unresolved. No network access.
"""
import argparse, collections, hashlib, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"expanded"))
from common import ROOT, read_csv, write_csv

def names(r):
    c,fn,ident=r["cohort"],r["document_id"],r["identity"]
    if c=="arxiv":
        return {fn,Path(fn).with_suffix(".pdf").name,fn.removeprefix("PAPERS_"),
                Path(fn.removeprefix("PAPERS_")).with_suffix(".pdf").name}
    if c in ("gutenberg","gutenberg_legacy"):
        return {f"Guten_index{ident}.txt",f"pg{ident}.txt"} # no generic numeric aliases
    if c=="gpt35_legacy" and fn.isdecimal():return {f"{fn}_GPT-3.5.txt"}
    if c=="gpt4o_legacy" and fn.isdecimal():return {f"ai_out_long{fn}.txt"}
    if c=="gpt40_legacy" and fn.isdecimal():return set() # existing prepare handles directory-specific mapping
    if c=="us_pd":return {fn,Path(fn).stem+"_djvu.txt"}
    return {fn}

def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path)
    p.add_argument("--root",type=Path,action="append",required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--base-overrides",type=Path,help="Existing verified overrides (e.g. matched books); preserved")
    a=p.parse_args()
    missing={r["document"] for r in read_csv(a.inventory)
             if r["dataset"]=="archive" and r["status"]=="missing_or_ambiguous"}
    frozen={r["row_id"]:r for r in read_csv(ROOT/"notebooks/results012/document_eligibility.csv")
            if r["all_document_eligible"].lower()=="true"}
    if missing-set(frozen):raise ValueError("inventory contains unknown archive IDs")
    wanted=collections.defaultdict(set)
    for id in missing:
        for n in names(frozen[id]):wanted[n].add(id)
    hits=collections.defaultdict(set);seen=set();errors=[]
    def err(e):errors.append(dict(path=str(getattr(e,"filename","")),error=str(e)))
    for root in a.root:
        root=root.expanduser().resolve()
        if not root.is_dir():raise ValueError(f"Not a directory: {root}")
        for d,dirs,files in os.walk(root,followlinks=True,onerror=err):
            try:st=os.stat(d);key=(st.st_dev,st.st_ino)
            except OSError as e:err(e);dirs[:]=[];continue
            if key in seen:dirs[:]=[];continue
            seen.add(key)
            dirs[:]=sorted(x for x in dirs if x not in (".git","__pycache__",".venv","venv","node_modules"))
            for f in files:
                if f not in wanted:continue
                path=Path(d,f)
                try:
                    if not path.is_file():continue
                    path=path.resolve()
                    for id in wanted[f]:hits[id].add(path)
                except OSError as e:err(e)
    base=read_csv(a.base_overrides) if a.base_overrides else []
    overrides={(r["dataset"],r["document"]):r for r in base}
    audit=[];candidates=[];hash_cache={}
    for id in sorted(missing):
        r=frozen[id];byhash=collections.defaultdict(list);failed=False
        for path in sorted(hits[id]):
            try:
                if path not in hash_cache:hash_cache[path]=digest(path)
                h=hash_cache[path];byhash[h].append(path)
                candidates.append(dict(document=id,path=str(path),sha256=h))
            except OSError as e:err(e);failed=True
        status="missing";path="";h=""
        if failed:status="read_error"
        elif len(byhash)>1:status="ambiguous_content"
        elif len(byhash)==1:
            h,paths=next(iter(byhash.items()));path=str(paths[0]);status="exact_name_unique_content"
            c=r["cohort"]
            kind=("arxiv_pdf" if Path(path).suffix.lower()==".pdf" else "arxiv_text") if c=="arxiv" else (
                  "gutenberg_text" if c in ("gutenberg","gutenberg_legacy") else "repo_text")
            if ("archive",id) not in overrides:
                overrides["archive",id]=dict(dataset="archive",document=id,path=path,kind=kind,sha256=h)
            else:status="existing_override_preserved"
        audit.append(dict(document=id,cohort=r["cohort"],status=status,files=len(hits[id]),
                          unique_hashes=len(byhash),path=path,sha256=h,
                          provenance="historical name match; not historical hash verification" if path else ""))
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/"local_candidates.csv",candidates,fields=["document","path","sha256"])
    write_csv(a.out/"local_scan.csv",audit,fields=["document","cohort","status","files","unique_hashes","path","sha256","provenance"])
    write_csv(a.out/"local_scan_errors.csv",errors,fields=["path","error"])
    write_csv(a.out/"overrides.csv",list(overrides.values()),fields=["dataset","document","path","kind","sha256"])
    print("Missing archive IDs:",len(missing),"directories visited:",len(seen))
    print(dict(collections.Counter(r["status"] for r in audit)))
    print("Scan errors:",len(errors),"; inspect provenance and candidates before using overrides.")
if __name__=="__main__":main()
