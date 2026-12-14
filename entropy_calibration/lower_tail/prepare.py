#!/usr/bin/env python3
"""Inventory frozen paper cohorts; emit only resolved source paths, never silently substitute."""
import argparse, collections, os, re, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"expanded"))
from common import ROOT, read_csv, write_csv
PAPER=ROOT/"paper_data/nero_manuscript"
EXP=ROOT/"entropy_calibration/expanded"
TR=ROOT/"results/cross_language_gutenberg/expanded/results"
API=ROOT/"api_data_collection"
FIELDS="document group category path kind sha256 window anchor alphabet crop_key panel theme pair side work target cohort title".split()
AI={"gpt4o_api":"api_gpt4o","gpt40_api":"api_gpt4.0","gpt5":"api_gpt5.0","claude":"api_claude_sonnet_4.0",
    "gemini":"api_gemini_2.5_pro","gpt35_legacy":"web_gpt3.5","gpt4o_legacy":"web_gpt4o"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--archive-root",type=Path,default=Path(os.environ.get("NERO_ARCHIVE_ROOT",ROOT.parent/"recogai_new/nero/nero-data/table_data")))
    p.add_argument("--gutenberg-dir",type=Path);p.add_argument("--arxiv-dir",type=Path)
    p.add_argument("--extra-arxiv-dir",type=Path,action="append",default=[])
    p.add_argument("--extra-ai-dir",type=Path,action="append",default=[],help="Search additional raw AI archive roots for exact filenames")
    p.add_argument("--uspd-dir",type=Path);p.add_argument("--loc-dir",type=Path)
    p.add_argument("--extra-gutenberg-dir",type=Path,action="append",default=[],help="Additional full-book cache, searched only after the primary archive")
    p.add_argument("--translation-data",type=Path,default=TR)
    p.add_argument("--verify",action="store_true",help="Normalize and hash all resolved texts; exclude and audit short or mismatched sources before scoring")
    p.add_argument("--archive-variable-window",action="store_true",help="Separate sensitivity: use min(80000, normalized length) for archive only; requires --verify")
    p.add_argument("--translation-window",type=int,help="Explicit sensitivity window; default preserves frozen 60k/80k translation protocol")
    p.add_argument("--overrides",type=Path,help="CSV: dataset,document,path,kind,sha256 (optional)")
    a=p.parse_args();
    if a.archive_variable_window and not a.verify:p.error("--archive-variable-window requires --verify")
    a.out.mkdir(parents=True,exist_ok=True)
    pg=a.gutenberg_dir or a.archive_root/"gutenberg/human_generated_text"
    ax=a.arxiv_dir or a.archive_root/"arxiv_entropy/papers"
    us=a.uspd_dir or Path(os.environ.get("NERO_USPD_DIR",API/"ai_data/us-pd/generated_text"))
    loc=a.loc_dir or Path(os.environ.get("NERO_LOC_DIR",API/"ai_data/loc-pd/generated_text"))
    overrides={(r["dataset"],r["document"]):r for r in read_csv(a.overrides)} if a.overrides else {}
    indices={}
    def find(d,names):
        d=Path(d)
        if d not in indices:
            idx=collections.defaultdict(list)
            if d.is_dir():
                for f in d.rglob("*"):
                    if f.is_file():idx[f.name].append(f.resolve())
            indices[d]=idx
        hits={f for n in names for f in indices[d].get(n,[])}
        return next(iter(hits)) if len(hits)==1 else None
    def book(id):
        names=[f"Guten_index{id}.txt",f"pg{id}.txt",f"{id}.txt",f"{id}-0.txt"]
        for root in [pg,*a.extra_gutenberg_dir]:
            path=find(root,names)
            if path:return path
        return None
    def ai_file(cohort,filename):
        legacy={"gpt35_legacy":"ai_longform_gpt3.5","gpt4o_legacy":"ai_longform_gpt4o","gpt40_legacy":"ai_longform_gpt4.0"}
        if cohort in legacy and filename.isdecimal():
            d=a.archive_root/legacy[cohort]/"generated_text"
            if cohort=="gpt40_legacy":
                # Older GPT-4 filenames contain the exact numeric row ID plus model/version or session suffix.
                hits=sorted(f for f in d.glob(filename+"_*.txt") if f.is_file())
                return hits[0].resolve() if len(hits)==1 else None
            name=f"{filename}_GPT-3.5.txt" if cohort=="gpt35_legacy" else f"ai_out_long{filename}.txt"
            roots=[d,API/"generated_txt"/AI[cohort]]
            for root in roots:
                path=find(root,[name])
                if path:return path
            return None
        if cohort not in AI:return None
        old={"gpt4o_api":"openai/gpt4o","gpt40_api":"openai/gpt4.0","gpt5":"openai/gpt5",
             "claude":"claude_sonnet_4","gemini":"gemini_2.5_pro"}
        roots=[API/"generated_txt"/AI[cohort]]
        if cohort in old:roots.append(API/"ai_data"/old[cohort]/"generated_text")
        if cohort in old:roots.append(a.archive_root.parent/"api_data_collection"/old[cohort]/"generated_text")
        roots.extend(a.extra_ai_dir)
        for root in roots:
            path=find(root,[filename])
            if path:return path
        return None
    manifests=collections.defaultdict(list);audit=[]
    def add(dataset,document,group,category,path,kind="repo_text",sha256="",window=80000,anchor="q",**meta):
        override=overrides.get((dataset,document))
        if override:
            path=Path(override["path"]);kind=override.get("kind") or kind;sha256=override.get("sha256") or sha256
        row=dict.fromkeys(FIELDS,"")
        row.update(document=document,group=group,category=category,path=str(Path(path).resolve()) if path else "",
                   kind=kind,sha256=sha256,window=window,anchor=anchor,**meta)
        status="resolved" if path and Path(path).is_file() else "missing_or_ambiguous"
        reason=""; normalized_length=""
        if status=="resolved" and a.verify:
            from run import normalize_input, digest
            try:
                raw=Path(path).read_bytes(); h=digest(raw)
                if sha256 and h!=sha256:raise ValueError("raw hash mismatch")
                normalized_length=len(normalize_input(raw,kind))
                if normalized_length<int(window):
                    if dataset=="archive" and a.archive_variable_window and normalized_length>0:
                        row["window"]=normalized_length
                    else:raise ValueError(f"short normalized input: {normalized_length} < {window}")
                row["sha256"]=h
            except Exception as e:
                status="ineligible";reason=str(e)
        audit.append(dict(dataset=dataset,document=document,category=category,status=status,path=row["path"],
            normalized_length=normalized_length,window=row["window"],reason=reason))
        if status=="resolved":manifests[dataset].append(row)
    # Exact frozen archive eligibility, not the historical >= length subset.
    archive=[r for r in read_csv(ROOT/"notebooks/results012/document_eligibility.csv") if r["all_document_eligible"].lower()=="true"]
    if len(archive)!=8357:raise ValueError(f"expected 8357 archive rows, got {len(archive)}")
    for r in archive:
        c=r["cohort"];fn=r["document_id"];id=r["identity"];kind="repo_text";path=None
        if c in ("gutenberg","gutenberg_legacy"):
            path=book(id);kind="gutenberg_text"
        elif c=="arxiv":
            # Exact revision/name only; no guessed version or replacement.
            names=[fn,Path(fn).with_suffix(".pdf").name,fn.removeprefix("PAPERS_"),Path(fn.removeprefix("PAPERS_")).with_suffix(".pdf").name]
            roots=[ax,*a.extra_arxiv_dir]
            if len(a.archive_root.parents)>=3:roots.append(a.archive_root.parents[2]/"code/data/arxiv")
            for root in roots:
                path=find(root,names)
                if path:break
            kind="arxiv_pdf" if path and path.suffix.lower()==".pdf" else "arxiv_text"
        elif c in ("us_pd","loc_pd"):path=find(us if c=="us_pd" else loc,[fn])
        else:path=ai_file(c,fn)
        add("archive",r["row_id"],"AI" if r["label"]=="1" else "human",c,path,kind,cohort=c)
    # Reuse source hashes from the frozen balanced selection, not its prefix windows.
    for r in read_csv(EXP/"runs/english_work_eight/corpus_manifest.csv"):
        path=Path(r["source_path"])
        if not path.is_file():
            if r["source_kind"]=="gutenberg_text":path=book(r["source_id"])
            elif r["source_kind"].startswith("arxiv"):path=find(ax,[Path(r["source_path"]).name])
            else:path=find(API/"generated_txt",[Path(r["source_path"]).name])
        add("balanced",r["document"],r["group"],r["category"],path,r["source_kind"],r["source_sha256"],title=r["title"])
    for r in read_csv(PAPER/"figure3/inputs/uspd_q_scores.csv"):
        id=r["item_id"];path=find(us,[id+".txt",id+"_djvu.txt"])
        add("uspd",id,"human","Transcripts" if any(w in r["title"].lower() for w in ("oral history","transcript")) else "Other texts",
            path,"repo_text",r["raw_sha256"],title=r["title"])
    family={"gpt4_12":("gpt40_api","gpt_4zero"),"gpt4o_48":("gpt4o_api","gpt_4o"),"gpt5_48":("gpt5","gpt_five")}
    for r in read_csv(PAPER/"figure3/inputs/matched_q_scores.csv"):
        panel=r["panel"];cohort,stem=family[panel];pair=panel+":"+r["topic"]+":"+r["pg"]
        for side,group,path,kind in (("human","human",book(r["pg"]),"gutenberg_text"),
                ("ai","AI",ai_file(cohort,stem+r["topic"]+".txt"),"repo_text")):
            add("matched",pair+":"+side,group,panel,path,kind,panel=panel,theme=r["theme"],pair=pair,side=side,
                crop_key=pair)
    for r in read_csv(TR/"manifest.csv"):
        for side in ("en","target"):
            c=r["cohort"]; pair=":".join((c,r["work"],r["target"]))
            path=a.translation_data/r[side+"_path"]
            add("translation",pair+":"+side,"translation",c,path,"translation",r[side+"_sha"],
                window=a.translation_window or int(r["window"]),anchor="q" if r["target"]=="fr" else "v",
                crop_key=r["work"],pair=pair,side=side,work=r["work"],target=r["target"],cohort=c,title=r["title"])
    write_csv(a.out/"inventory.csv",audit)
    for ds in sorted({r["dataset"] for r in audit}):
        rows=manifests[ds]
        write_csv(a.out/(ds+".csv"),rows,fields=FIELDS)
        counts=collections.Counter(r["status"] for r in audit if r["dataset"]==ds)
        print(ds,dict(counts))
    summary=collections.Counter((r["dataset"],r["category"],r["status"],r["reason"].split(":")[0]) for r in audit)
    write_csv(a.out/"inventory_summary.csv",[dict(dataset=d,category=c,status=s,reason=reason,n=n) for (d,c,s,reason),n in sorted(summary.items())])
    print("Inspect inventory.csv and inventory_summary.csv; missing paths require explicit overrides, not replacement texts. Length and hash validation occurs at scoring.")
if __name__=="__main__":main()
