#!/usr/bin/env python3
"""Recover missing public-domain sources by frozen IA ID or reviewed LOC title.

Reacquired OCR is not historical raw-hash verified. Public access only; ambiguous
title/edition matches are audited, not silently selected. No NERO-based selection.
"""
import argparse, collections, json, re, time, urllib.parse
from pathlib import Path
from run import ROOT, digest, read_csv, write_csv, normalize_input
from recover import download, put

FIELDS=["dataset","document","path","kind","sha256"]
def key(s):return re.sub(r"[^a-z0-9]","",s.lower())
def query(url):
    time.sleep(.5)
    return json.loads(download(url))
def ia_meta(id):
    return query("https://archive.org/metadata/"+urllib.parse.quote(id,safe=""))
def search(title):
    words=re.sub(r"[^\w ]"," ",title).split()
    # phrase first; broad fallback offers candidates for manual review
    terms=" ".join(words)
    params=[("q",'mediatype:texts AND title:"'+terms+'"'),("rows","100"),("output","json")]
    params += [("fl[]",f) for f in ("identifier","title","creator","date","collection","language")]
    x=query("https://archive.org/advancedsearch.php?"+urllib.parse.urlencode(params))["response"]
    if not x["docs"]:
        params[0]=("q","mediatype:texts AND title:("+" AND ".join(words)+")")
        x=query("https://archive.org/advancedsearch.php?"+urllib.parse.urlencode(params))["response"]
    return x["docs"],x["numFound"]
def public(m):
    rights=" ".join(str(m.get(k,"")) for k in ("rights","licenseurl","copyright","possible-copyright-status")).lower()
    yr=re.match(r"(\d{4})",str(m.get("date",m.get("year",""))))
    return (("public domain" in rights or "publicdomain" in rights or "no known copyright" in rights) or
            (yr and int(yr[1])<=1930))
def get_ocr(id,require_pd):
    meta=ia_meta(id);m=meta.get("metadata",{})
    if m.get("identifier")!=id:raise ValueError("IA identifier not confirmed")
    if str(m.get("access-restricted-item","")).lower() in ("true","1"):raise ValueError("access restricted")
    if require_pd and not public(m):raise ValueError("public-domain status needs review")
    fs=[f for f in meta.get("files",[]) if f.get("name","").endswith("_djvu.txt") and str(f.get("private","")).lower() not in ("true","1")]
    if len(fs)!=1:raise ValueError("expected one publicly downloadable OCR text")
    url="https://archive.org/download/"+urllib.parse.quote(id,safe="")+"/"+urllib.parse.quote(fs[0]["name"],safe="")
    raw=download(url)
    if raw.lstrip().lower().startswith((b"<!doctype html",b"<html")):raise ValueError("HTML instead of OCR")
    if fs[0].get("md5"):
        import hashlib
        if hashlib.md5(raw).hexdigest()!=fs[0]["md5"]:raise ValueError("IA OCR checksum mismatch")
    return raw,url,m
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--online",action="store_true");p.add_argument("--base-overrides",type=Path,required=True)
    p.add_argument("--reviewed",type=Path,help="CSV document,identifier; explicit reviewed LOC edition mappings")
    p.add_argument("--limit",type=int)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not a.online:p.error("Use --online to query and download public archive sources")
    frozen={r["row_id"]:r for r in read_csv(ROOT/"notebooks/results012/document_eligibility.csv")}
    inv=[r for r in read_csv(a.inventory) if r["dataset"]=="archive" and r["category"] in ("us_pd","loc_pd") and r["status"]=="missing_or_ambiguous"]
    reviews={r["document"]:r["identifier"] for r in read_csv(a.reviewed)} if a.reviewed else {}
    base=read_csv(a.base_overrides);keys={(r["dataset"],r["document"]) for r in base}
    if len(keys)!=len(base):raise ValueError("duplicate base IDs")
    results=[];candidates=[];overrides=[];used=set()
    # Never reuse a public-domain item already in the frozen US PD corpus.
    existing_ids={Path(r["document_id"]).stem for r in frozen.values() if r["cohort"]=="us_pd" and r["all_document_eligible"].lower()=="true"}
    for item in inv[:a.limit]:
        doc=item["document"];r=frozen[doc];cohort=r["cohort"];title=Path(r["document_id"]).stem
        row=dict(document=doc,cohort=cohort,identifier="",title=title,matched_title="",creator="",date="",source_url="",raw_sha256="",normalized_length="",historical_length=r["text_length"],length_matches="",status="",reason="")
        try:
            if cohort=="us_pd":id=title;mode="same_identifier"
            else:
                hits,total=search(title);exact=[h for h in hits if key(str(h.get("title","")))==key(title)]
                for h in hits:
                    candidates.append(dict(document=doc,identifier=h.get("identifier",""),title=h.get("title",""),creator=h.get("creator",""),date=h.get("date",""),exact_title=int(h in exact),total_search_results=total))
                if doc in reviews:id=reviews[doc];mode="reviewed_title"
                else:
                    if len(exact)!=1 or total>100:raise ValueError(f"review title candidates: {len(exact)} exact among {total} search hits")
                    id=exact[0]["identifier"];mode="unique_title"
                if id in existing_ids:raise ValueError("would duplicate a frozen US PD identifier")
            if id in used:raise ValueError("duplicate recovered item identifier")
            raw,url,m=get_ocr(id,require_pd=(cohort=="loc_pd"))
            if cohort=="loc_pd" and mode=="unique_title" and key(str(m.get("title","")))!=key(title):raise ValueError("metadata title differs")
            n=len(normalize_input(raw,"repo_text"))
            if n<=0:raise ValueError("empty normalized OCR")
            if ("archive",doc) in keys:raise ValueError("base override already exists")
            path=out/"texts"/(id+".txt");put(path,raw);h=digest(raw)
            row.update(identifier=id,matched_title=m.get("title",""),creator=m.get("creator",""),date=m.get("date",""),source_url=url,raw_sha256=h,normalized_length=n,length_matches=int(len(raw.decode("utf-8-sig"))==float(r["text_length"])) if r["text_length"] else "",status=mode+"_reacquired")
            overrides.append(dict(dataset="archive",document=doc,path=str(path),kind="repo_text",sha256=h));used.add(id)
        except Exception as e:row.update(status="unresolved",reason=str(e))
        results.append(row)
        write_csv(out/"public_recovery.csv",results)
        write_csv(out/"loc_candidates.csv",candidates,fields=["document","identifier","title","creator","date","exact_title","total_search_results"])
        write_csv(out/"combined_overrides.csv",base+overrides,fields=FIELDS)
        print(doc,row["status"],row["normalized_length"],row["reason"],flush=True)
    print(dict(collections.Counter(r["status"] for r in results)))
    print("Reacquired OCR and reviewed editions are not historical byte-verified; preserve audit.")
if __name__=="__main__":main()
