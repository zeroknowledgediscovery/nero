#!/usr/bin/env python3
"""Reacquire the same arXiv paper IDs, with explicit revision and provenance distinctions."""
import argparse, csv, hashlib, os, re, subprocess, time
from pathlib import Path
from run import ROOT, digest, read_csv, write_csv, normalize_input
from recover import put
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--include-unversioned",action="store_true",help="Use the currently served revision for archived IDs without a revision; not exact historical recovery")
    p.add_argument("--online",action="store_true",help="Explicitly permit PDF downloads")
    p.add_argument("--limit",type=int,help="Test on the first N selected papers")
    p.add_argument("--base-overrides",type=Path,help="Merge prior source overrides into a separate combined file")
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
            if not hasattr(fitz, 'VersionBind'):raise ImportError('not PyMuPDF')
        except ImportError:
            p.error('PyMuPDF is required: python3 -m pip install --user pymupdf (not fitz)')
    archived={r["row_id"]:r for r in read_csv(ROOT/"notebooks/results012/document_eligibility.csv")}
    missing=[r for r in read_csv(a.inventory) if r["dataset"]=="archive" and r["category"]=="arxiv" and r["status"]=="missing_or_ambiguous"]
    rows=[];overrides=[]
    base=read_csv(a.base_overrides) if a.base_overrides else []
    keys={(r["dataset"],r["document"]) for r in base}
    if len(keys)!=len(base):raise ValueError("duplicate base override IDs")
    for item in missing:
        r=archived[item["document"]];name=r["document_id"]
        m=re.fullmatch(r"PAPERS_(\d{4}\.\d{4,5}(?:v\d+)?)\.txt",name)
        legacy=re.fullmatch(r"PAPERS_([a-z][a-z.-]*)_(\d{7}(?:v\d+)?)\.txt",name)
        if m:id=m[1]
        elif legacy:id=legacy[1]+"/"+legacy[2]
        else:
            print("Unrecognized arXiv filename:",name,flush=True)
            continue
        versioned=bool(re.search(r"v\d+$",id))
        if not versioned and not a.include_unversioned:continue
        if a.limit is not None and len(rows)>=a.limit:break
        pdf=out/"pdfs"/(id.replace("/","_")+".pdf");text=out/"texts"/name
        url=f"https://arxiv.org/pdf/{id}"
        row=dict(document=r["row_id"],paper_id=id,revision_status="specified" if versioned else "current_revision_unverified",
                 source_url=url,archive_text_length=r["text_length"],extracted_characters="",length_matches="",normalized_length="",
                 pdf_sha256="",text_sha256="",status="",reason="")
        try:
            if not pdf.exists():
                if not a.online:raise ValueError("PDF unavailable locally")
                # One request at a time; wait between requests, including retries.
                time.sleep(3.1)
                raw=subprocess.run(["curl","-fLsS","--connect-timeout","20","--max-time","120",url],check=True,stdout=subprocess.PIPE).stdout
                if not raw.startswith(b"%PDF-"):raise ValueError("not a PDF")
                put(pdf,raw)
            raw=pdf.read_bytes()
            with fitz.open(stream=raw,filetype="pdf") as doc:
                s="\n".join(page.get_text() for page in doc)
            b=s.encode("utf-8")
            put(text,b)
            n=len(normalize_input(b,"arxiv_text"))
            old=r["text_length"]
            row.update(extracted_characters=len(s),length_matches=int(len(s)==float(old)) if old else "",
                normalized_length=n,pdf_sha256=digest(raw),text_sha256=digest(b),
                status="eligible_reacquired" if n>=80000 else "short")
            if n>0:
                overrides.append(dict(dataset="archive",document=r["row_id"],path=str(text),kind="arxiv_text",sha256=digest(b)))
        except Exception as e:
            row.update(status="unresolved",reason=str(e))
        rows.append(row)
        write_csv(out/"arxiv_recovery.csv",rows)
        write_csv(out/"arxiv_overrides.csv",overrides,fields=["dataset","document","path","kind","sha256"])
        print(id,row["status"],row["normalized_length"],flush=True)
    fields=["dataset","document","path","kind","sha256"]
    write_csv(out/"arxiv_overrides.csv",overrides,fields=fields)
    if a.base_overrides:
        collision=keys & {(r["dataset"],r["document"]) for r in overrides}
        if collision:raise ValueError(f"Reacquired sources conflict with existing overrides: {sorted(collision)}")
        write_csv(out/"combined_overrides.csv",base+overrides,fields=fields)
    if not rows:print("No selected missing arXiv IDs")
    print("Reacquired texts are not verified original bytes; use only in a separately labeled archive analysis.")
if __name__=="__main__":main()
