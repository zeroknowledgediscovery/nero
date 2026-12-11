#!/usr/bin/env python3
"""Select and freeze 80k windows using local archives only."""
import argparse
import collections
import json
import os
from pathlib import Path
import re
import sys
from common import HERE, ROOT, atomic, digest, freeze, read_csv, sha, write_csv

sys.path.insert(0,str(HERE.parent/"english"))
from prepare_corpus import normalize, extract

STRATA = ("Gutenberg fiction","Gutenberg nonfiction","arXiv","LOC public domain",
          "US public domain","GPT-4o","GPT-4","Claude Sonnet 4","Gemini 2.5 Pro","GPT-5")
API=ROOT/"api_data_collection"
AI = {
 "GPT-4o":(API/"generated_txt/api_gpt4o","gpt_4o"),
 "GPT-4":(API/"generated_txt/api_gpt4.0","gpt_4zero"),
 "Claude Sonnet 4":(API/"generated_txt/api_claude_sonnet_4.0","claude_sonnet"),
 "Gemini 2.5 Pro":(API/"generated_txt/api_gemini_2.5_pro","gemini_25_pro"),
 "GPT-5":(API/"generated_txt/api_gpt5.0","gpt_five"),
}
TABLES={"LOC public domain":API/"ai_data/loc-pd/loc-pd_detection.csv",
        "US public domain":API/"ai_data/us-pd/us-pd_detection.csv"}
SEED=2026121302
N=80000
SLUG={s:f"s{i:02d}" for i,s in enumerate(STRATA)}

def priority(category,identity):
    return digest(f"{SEED}/{category}/{identity}".encode())

def files_at(dirs):
    return sorted({p.resolve() for d in dirs if d.is_dir()
                   for p in d.rglob("*") if p.is_file() and p.suffix.lower() in (".txt",".pdf")})

def candidate(category,id,title,kind,path,topic=""):
    return dict(document=SLUG[category]+"_"+digest(id.encode())[:20],
        group="AI" if category in AI else "human",category=category,title=title,
        source_kind=kind,source_id=id,source_path=str(path),topic=topic)

def choose_unique(paths, key):
    out=collections.defaultdict(list)
    for p in paths:
        k=key(p)
        if k is not None: out[k].append(p)
    # Ambiguous file identities are excluded, not resolved by a score or filename order.
    return {k:v[0] for k,v in out.items() if len(v)==1}

def pg_id(p):
    m=re.fullmatch(r"(?:Guten_index|pg)?(\d+)(?:-0)?\.txt",p.name,re.I)
    return str(int(m.group(1))) if m else None

def arxiv_id(p):
    m=re.fullmatch(r"(?:PAPERS_)?(\d{4}\.\d{4,5})(?:v\d+)?\.(?:txt|pdf)",p.name,re.I)
    if not m:return None
    return m.group(1)

def candidates(a):
    pilot=read_csv(HERE.parent/"english"/"corpus_manifest.csv")
    old_pg={r["source_id"] for r in pilot if r["source_kind"]=="gutenberg_text"}
    old_ax={re.sub(r"v\d+$","",r["source_id"]) for r in pilot if r["source_kind"]=="arxiv_pdf"}
    old_ai={(r["category"],r["source_id"]) for r in pilot if r["group"]=="AI"}
    old_hash={r["window_sha256"] for r in pilot}
    out=[]
    pg=choose_unique(files_at(a.gutenberg_dir),pg_id)
    seen=set()
    for r in read_csv(a.gutenberg_metadata):
        id=r["id"].strip()
        if id not in pg or id in old_pg or id in seen: continue
        subjects=r["Subjects"].lower()
        fiction=bool(re.search(r"\bfiction\b",subjects)) and not re.search(r"\bnon[- ]?fiction\b",subjects)
        nonfiction=bool(re.search(r"\b(history|biography|autobiography|philosophy|science|economics|theology|religion|politics|travel|essays|letters|non[- ]?fiction)\b",subjects))
        if fiction: cat="Gutenberg fiction"
        elif nonfiction and not re.search(r"\b(poetry|drama|plays|novels|stories)\b",subjects):
            cat="Gutenberg nonfiction"
        else:continue
        seen.add(id)
        out.append(candidate(cat,id,r["Title"],"gutenberg_text",pg[id]))
    ax=choose_unique(files_at(a.arxiv_dir),arxiv_id)
    known=set()
    for r in read_csv(ROOT/"paper_data/legacy/arxiv_entropy/arxiv_table.csv"):
        m=re.fullmatch(r"PAPERS_(\d{4}\.\d{4,5})(?:v\d+)?\.txt",next(iter(r.values())))
        if m:known.add(m.group(1))
    for id,p in ax.items():
        if id not in known or id in old_ax or int(id[:4])>=2211:continue
        out.append(candidate("arXiv",id,p.stem,"arxiv_pdf" if p.suffix.lower()==".pdf" else "arxiv_text",p))
    for cat,dirs in (("LOC public domain",a.loc_dir),("US public domain",a.uspd_dir)):
        paths=choose_unique(files_at(dirs),lambda p:p.name if p.suffix.lower()==".txt" else None)
        ids={next(iter(r.values())) for r in read_csv(TABLES[cat])}
        for id in sorted(ids & paths.keys()):
            out.append(candidate(cat,id,Path(id).stem,"local_text",paths[id]))
    for cat,(default,stem) in AI.items():
        extra=[Path(x.split("=",1)[1]) for x in a.ai_dir if x.split("=",1)[0]==cat]
        paths=files_at(extra or [default])
        def key(p):
            m=re.fullmatch(re.escape(stem)+r"(\d+)\.txt",p.name)
            return m.group(1) if m else None
        for id,p in choose_unique(paths,key).items():
            if (cat,id) in old_ai:continue
            out.append(candidate(cat,id,f"{cat} archive topic {id}","repo_text",p,id))
    if len({r["document"] for r in out})!=len(out):raise RuntimeError("Duplicate candidate IDs")
    out.sort(key=lambda r:(STRATA.index(r["category"]),priority(r["category"],r["source_id"])))
    return out,old_hash

def default_dirs(a):
    # The older archive is a sibling of the current NERO checkout in Dropbox Research.
    # Prefer one archive copy, not duplicates from multiple synced checkouts.
    root=Path(os.environ["NERO_ARCHIVE_ROOT"]).expanduser() if os.environ.get("NERO_ARCHIVE_ROOT") else ROOT.parent/"recogai_new/nero/nero-data/table_data"
    defaults={
        "gutenberg_dir":("NERO_GUTENBERG_DIR",[root/"gutenberg/human_generated_text",ROOT.parent/"recogai_/nero/nero-data/table_data/gutenberg/human_generated_text"]),
        "arxiv_dir":("NERO_ARXIV_DIR",[root/"arxiv_entropy/papers",ROOT.parent/"recogai_/nero/nero-data/table_data/arxiv_entropy/papers"]),
        "loc_dir":("NERO_LOC_DIR",[API/"ai_data/loc-pd/generated_text",API/"ai_data/loc-pd/human_generated_text"]),
        "uspd_dir":("NERO_USPD_DIR",[API/"ai_data/us-pd/generated_text",API/"ai_data/us-pd/human_generated_text"]),
    }
    for name,(env,options) in defaults.items():
        if not getattr(a,name):
            override=os.environ.get(env)
            chosen=Path(override).expanduser() if override else next((p for p in options if p.is_dir()),options[0])
            setattr(a,name,[chosen])
        print(name+": "+", ".join(str(p.resolve())+(" [exists]" if p.is_dir() else " [missing]") for p in getattr(a,name)),flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work",type=Path,default=HERE/"runs"/"english_work")
    ap.add_argument("--per-stratum",type=int,default=30)
    ap.add_argument("--gutenberg-dir",type=Path,action="append",default=[])
    ap.add_argument("--arxiv-dir",type=Path,action="append",default=[])
    ap.add_argument("--loc-dir",type=Path,action="append",default=[])
    ap.add_argument("--uspd-dir",type=Path,action="append",default=[])
    ap.add_argument("--gutenberg-metadata",type=Path,default=ROOT/"human_text_categories/guten.csv")
    ap.add_argument("--ai-dir",action="append",default=[],metavar="CATEGORY=PATH",
                    help="Override one model's archive directory; repeat as needed")
    ap.add_argument("--inventory",action="store_true",help="Report raw candidate counts and paths, without scoring or freezing a manifest")
    ap.add_argument("--available-eight",action="store_true",help="Explicit separate 240-document design excluding LOC and US PD; never silently substitute")
    a=ap.parse_args()
    default_dirs(a)
    strata=tuple(c for c in STRATA if not (a.available_eight and c in TABLES))
    if a.available_eight and a.work==HERE/"runs"/"english_work":a.work=HERE/"runs"/"english_work_eight"
    if a.per_stratum<1:ap.error("--per-stratum must be positive")
    for x in a.ai_dir:
        if "=" not in x or x.split("=",1)[0] not in AI:ap.error(f"Invalid --ai-dir: {x}")
    work=a.work.resolve();work.mkdir(parents=True,exist_ok=True)
    manifest=work/"corpus_manifest.csv"
    if a.inventory:
        pool,_=candidates(a)
        pool=[r for r in pool if r["category"] in strata]
        found=collections.Counter(r["category"] for r in pool)
        write_csv(work/"inventory.csv",[dict(category=c,raw_candidates=found[c],target=a.per_stratum,raw_quota_met=int(found[c]>=a.per_stratum)) for c in strata])
        for c in strata:print(f"{c}: {found[c]} raw candidates / {a.per_stratum} required")
        print("Candidate inventory only; normalized length and duplication still require staging.")
        return
    protocol=dict(per_stratum=a.per_stratum,symbols=N,seed=SEED,strata=list(strata),
                  selector_sha256=sha(__file__),normalize_sha256=sha(HERE.parent/"english"/"prepare_corpus.py"))
    freeze(work/"selection_protocol.json",protocol)
    if manifest.exists():
        rows=read_csv(manifest)
        if collections.Counter(r["category"] for r in rows)!=dict.fromkeys(strata,a.per_stratum):
            raise RuntimeError("Frozen manifest has incorrect stratum counts")
        for r in rows:
            buf=(work/"windows"/(r["document"]+".txt")).read_bytes()
            if len(buf)!=N+1 or not buf.endswith(b"\n") or digest(buf[:-1])!=r["window_sha256"]:
                raise RuntimeError(f"Frozen window mismatch: {r['document']}")
        print(f"Verified frozen manifest: {len(rows)} windows");return
    pool,seen_hash=candidates(a)
    pool=[r for r in pool if r["category"] in strata]
    write_csv(work/"candidates.csv",pool,fields=["document","group","category","title","source_kind","source_id","source_path","topic"])
    found=collections.Counter(r["category"] for r in pool)
    print("Offline candidate counts:",dict(found),flush=True)
    if any(found[c]<a.per_stratum for c in strata):
        raise SystemExit("Insufficient local raw archives. See candidates.csv; provide the four human directory flags or model archive overrides. No NERO scores computed.")
    selected=[];log=[];counts=collections.Counter()
    for r in pool:
        c=r["category"]
        if counts[c]>=a.per_stratum:continue
        try:
            raw=Path(r["source_path"]).read_bytes()
            txt=normalize(extract(raw,r["source_kind"]),r["source_kind"])
            if len(txt)<N:raise ValueError(f"short normalized source: {len(txt)}")
            buf=txt[:N].encode("ascii")
            h=digest(buf)
            if h in seen_hash:raise ValueError("duplicate normalized prefix (including pilot)")
            seen_hash.add(h)
            atomic(work/"windows"/(r["document"]+".txt"),buf+b"\n")
            selected.append(dict(r,symbols=N,source_sha256=digest(raw),window_sha256=h,
                                 source_normalized_symbols=len(txt),window_start=0))
            counts[c]+=1
            log.append(dict(document=r["document"],category=c,status="selected",reason=""))
        except (OSError,UnicodeError,ValueError) as e:
            log.append(dict(document=r["document"],category=c,status="excluded",reason=str(e)))
        except Exception as e:
            # PDF extraction errors are explicit exclusions; unexpected errors abort.
            import subprocess
            if not isinstance(e,subprocess.CalledProcessError):raise
            log.append(dict(document=r["document"],category=c,status="excluded",reason=str(e)))
    write_csv(work/"selection_log.csv",log)
    print("Eligible selected counts:",dict(counts),flush=True)
    if any(counts[c]!=a.per_stratum for c in strata):
        raise SystemExit("Insufficient eligible 80k windows; see selection_log.csv. No manifest frozen; no scoring allowed.")
    write_csv(manifest,selected)
    print(f"Frozen {len(selected)} windows: {manifest}")
if __name__=="__main__":
    main()
