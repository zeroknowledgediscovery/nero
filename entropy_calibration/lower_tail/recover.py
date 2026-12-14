#!/usr/bin/env python3
"""Recover exact translation/US-PD bodies and matched full books, without overwriting prior data."""
import argparse, collections, concurrent.futures, hashlib, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
from run import ROOT, digest, read_csv, write_csv, normalize_input
TR=ROOT/"results/cross_language_gutenberg/expanded/results"
PAPER=ROOT/"paper_data/nero_manuscript/figure3/inputs"
# Frozen workflow artifact IDs verified 2026-12-14; primary run then fallback shards.
PRIMARY=[16641670093,16641645608,16641557912,16641556009,16641435333,16641281083,16641261432,16641165676,16641155696,16641124263,16641084096,16641025607,16640991719,16640972598,16640894587,16640847577,16640778897,16640599462,16640573361,16640568574,16640506884,16640338314,16640254395,16640243576,16641860710,16641476974,16641466736,16641217739,16640529780,16640503582]
FALLBACK=[16641476488,16641378144,16641203422,16641119809,16641076096,16640986811,16640889433,16640699539,16640695523,16640531858,16640522346,16640518435,16640310010,16640280386,16640220414,16640105693,16639962099,16639878108,16639817517,16639705689,16639692867,16639488107,16639436596,16639259998,16639249060,16639193552,16639173522,16638774526]
REPO="zeroknowledgediscovery/nero"
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if path.read_bytes()!=raw:raise ValueError(f"Refusing to overwrite {path}")
        return
    tmp=path.with_name(path.name+".tmp");tmp.write_bytes(raw);os.replace(tmp,path)
def command(cmd):
    return subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
def download(url):
    return command(["curl","-fLsS","--retry","2","--connect-timeout","15","--max-time","120",url])
def get_artifact(id,out):
    dest=out/"artifacts"/f"{id}.zip";dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        if not zipfile.is_zipfile(dest):raise ValueError(f"Invalid cached artifact: {dest}")
        return dest
    tmp=dest.with_suffix(".part")
    try:
        with tmp.open("wb") as f:
            subprocess.run(["gh","api",f"repos/{REPO}/actions/artifacts/{id}/zip"],stdout=f,check=True)
        if not zipfile.is_zipfile(tmp):raise ValueError("Not a zip")
        os.replace(tmp,dest);return dest
    finally:tmp.unlink(missing_ok=True)
def translation(out,online,local_dirs):
    pairs=read_csv(TR/"manifest.csv")
    expected={r[s+"_sha"] for r in pairs for s in ("en","target")}
    dst=out/"translation_data"/"texts";dst.mkdir(parents=True,exist_ok=True)
    found={}
    for h in expected:
        p=dst/(h+".txt")
        if p.exists():
            if digest(p.read_bytes())!=h:raise ValueError(f"Bad cached text {p}")
            found[h]="cache"
    def ingest(raw,origin):
        h=digest(raw)
        if h in expected and h not in found:
            put(dst/(h+".txt"),raw);found[h]=origin
    def scan(zpath):
        with zipfile.ZipFile(zpath) as z:
            for info in z.infolist():
                if not info.is_dir() and info.filename.lower().endswith(".txt"):
                    ingest(z.read(info),f"{zpath.name}:{info.filename}")
    for d in local_dirs:
        if not d.exists():continue
        for p in d.rglob("*.txt"):
            if p.stem in expected and p.stem not in found:ingest(p.read_bytes(),str(p))
        for z in d.rglob("*.zip"):
            if len(found)==len(expected):break
            if zipfile.is_zipfile(z):scan(z)
    errors=[]
    for id in PRIMARY+FALLBACK:
        if len(found)==len(expected):break
        try:
            p=out/"artifacts"/f"{id}.zip"
            if not p.is_file():
                if not online:continue
                p=get_artifact(id,out)
            scan(p)
            print("translation",id,len(found),"/",len(expected),flush=True)
        except (OSError,ValueError,subprocess.CalledProcessError,zipfile.BadZipFile) as e:
            errors.append(dict(artifact=id,error=str(e)))
    write_csv(out/"translation_artifact_errors.csv",errors,fields=["artifact","error"])
    write_csv(out/"translation_recovery.csv",[dict(sha256=h,status="verified" if h in found else "missing",origin=found.get(h,"")) for h in sorted(expected)])
    n=sum(all(r[s+"_sha"] in found for s in ("en","target")) for r in pairs)
    print(f"Translations: {len(found)}/{len(expected)} unique text hashes; {n}/{len(pairs)} complete pairs",flush=True)
def uspd(out,online,dirs,jobs):
    rows=read_csv(PAPER/"uspd_q_scores.csv")
    dest=out/"uspd";dest.mkdir(parents=True,exist_ok=True)
    def one(r):
        id=r["item_id"];h=r["raw_sha256"];path=dest/(id+".txt")
        candidates=[path,*[d/name for d in dirs for name in (id+".txt",id+"_djvu.txt")]]
        errors=[]
        for p in candidates:
            if p.is_file():
                raw=p.read_bytes()
                if digest(raw)==h:
                    put(path,raw);return dict(item=id,status="verified",path=str(path),sha256=h,reason="")
                errors.append(f"hash mismatch: {p}")
        if online:
            try:
                raw=download(r["source_url"])
                if digest(raw)!=h:
                    put(out/"quarantine"/"uspd"/(id+"-"+digest(raw)+".txt"),raw)
                    errors.append("download differs from frozen hash")
                else:
                    put(path,raw);return dict(item=id,status="verified",path=str(path),sha256=h,reason="")
            except (OSError,subprocess.CalledProcessError,ValueError) as e:errors.append(str(e))
        return dict(item=id,status="unresolved",path="",sha256=h,reason="; ".join(errors))
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:results=list(pool.map(one,rows))
    write_csv(out/"uspd_recovery.csv",results)
    print("US PD:",dict(collections.Counter(r["status"] for r in results)),flush=True)
def books(out,online,dirs,jobs,allow_prefix):
    # The frozen translation source frame gives full-file hashes and 80k Unicode body-prefix hashes.
    reference={r["pg"]:r for r in read_csv(TR/"source_eligibility.csv") if r["cohort"]=="gutenberg" and r["status"]=="ready"}
    matched=read_csv(PAPER/"matched_q_scores.csv");ids=sorted({r["pg"] for r in matched})
    sys.path.insert(0,str(TR.parent))
    from stage import body
    from translate import SOURCE_CHARS
    dest=out/"books";dest.mkdir(parents=True,exist_ok=True)
    def one(id):
        ref=reference.get(id,{});path=dest/(id+".txt");errors=[]
        def verify(raw,origin):
            h=digest(raw)
            if len(normalize_input(raw,"gutenberg_text"))<80000:raise ValueError("short normalized book")
            if h==ref.get("raw_sha256"):status="full_hash_verified"
            else:
                prefix=body(raw.decode("utf-8-sig").replace("\r\n","\n"))[:SOURCE_CHARS].encode("utf-8")
                if digest(prefix)!=ref.get("sha256"):raise ValueError("frozen body-prefix hash mismatch")
                if not allow_prefix:raise ValueError("prefix verified only; use --allow-prefix-match to accept same edition with nonidentical full hash")
                status="prefix_verified_only"
            put(path,raw)
            return dict(pg=id,status=status,path=str(path),sha256=h,origin=origin,reason="")
        for p in [path,*[d/name for d in dirs for name in (f"Guten_index{id}.txt",f"pg{id}.txt",id+".txt",id+"-0.txt")]]:
            if p.is_file():
                try:return verify(p.read_bytes(),str(p))
                except (ValueError,UnicodeError,OSError) as e:errors.append(str(e))
        if online:
            for url in (f"https://gutenberg.pglaf.org/cache/epub/{id}/pg{id}.txt",f"https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt",f"https://www.gutenberg.org/ebooks/{id}.txt.utf-8"):
                try:return verify(download(url),url)
                except (ValueError,UnicodeError,OSError,subprocess.CalledProcessError) as e:errors.append(str(e))
        return dict(pg=id,status="unresolved",path="",sha256="",origin="",reason="; ".join(errors))
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:results=list(pool.map(one,ids))
    write_csv(out/"book_recovery.csv",results)
    print("Matched full books:",dict(collections.Counter(r["status"] for r in results)),flush=True)
    recovered={r["pg"]:r for r in results if r["path"]}
    overrides=[]
    for r in matched:
        if r["pg"] in recovered:
            x=recovered[r["pg"]];document=f'{r["panel"]}:{r["topic"]}:{r["pg"]}:human'
            overrides.append(dict(dataset="matched",document=document,path=x["path"],kind="gutenberg_text",sha256=x["sha256"]))
    write_csv(out/"matched_overrides.csv",overrides,fields=["dataset","document","path","kind","sha256"])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--only",choices=("translation","uspd","books","all"),default="all")
    p.add_argument("--online",action="store_true",help="Download exact frozen source URLs and GitHub artifacts; otherwise local only")
    p.add_argument("--local-kit",type=Path,action="append",default=[])
    p.add_argument("--book-dir",type=Path,action="append",default=[])
    p.add_argument("--uspd-dir",type=Path,action="append",default=[])
    p.add_argument("--allow-prefix-match",action="store_true")
    p.add_argument("--jobs",type=int,default=4)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.jobs<1:p.error("jobs must be positive")
    if a.only in ("translation","all"):
        if a.online and not shutil.which("gh"):p.error("Install and authenticate gh first")
        translation(out,a.online,a.local_kit)
    if a.only in ("uspd","all"):uspd(out,a.online,a.uspd_dir,a.jobs)
    if a.only in ("books","all"):books(out,a.online,a.book_dir,a.jobs,a.allow_prefix_match)
if __name__=="__main__":main()
