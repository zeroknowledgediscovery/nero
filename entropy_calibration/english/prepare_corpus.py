#!/usr/bin/env python3
"""Freeze each stratum in an ordered source list, then stage one 80k window per source."""
import argparse
import concurrent.futures as cf
import csv
import hashlib
from pathlib import Path
import re
import subprocess

SNAPSHOT = "d62f384cce923b2c00c64890ecd366241c79861d"
GUTENBERG_FICTION = ((84,"Frankenstein"),(1342,"Pride and Prejudice"),(2701,"Moby-Dick"),
                    (74,"The Adventures of Tom Sawyer"),(768,"Wuthering Heights"),(1260,"Jane Eyre"),
                    (98,"A Tale of Two Cities"),(345,"Dracula"),(46,"A Christmas Carol"),(1184,"The Count of Monte Cristo"))
GUTENBERG_NONFICTION = ((3300,"The Wealth of Nations"),(2009,"On the Origin of Species"),
                       (1497,"The Republic"),(7370,"Second Treatise of Government"),
                       (205,"Walden, and On the Duty of Civil Disobedience"),(4363,"Beyond Good and Evil"),
                       (1232,"The Prince"),(1998,"Thus Spake Zarathustra"),(100,"The Complete Works of William Shakespeare"))
ARXIV = (("0704.2239v3","Studying Reionization with Ly-alpha Emitters"),("2108.03386v3","On the Opportunities and Risks of Foundation Models"),
         ("1910.10683v4","Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer"),
         ("2005.14165v4","Language Models are Few-Shot Learners"),
         ("2204.02311v5","PaLM: Scaling Language Modeling with Pathways"),
         ("1502.01589v3","Planck 2015 Results XIII: Cosmological Parameters"),
         ("1303.5076v3","Planck 2013 Results XVI: Cosmological Parameters"),
         ("2203.02155v1","Training language models to follow instructions with human feedback"),
         ("2207.05221v4","Language Models (Mostly) Know What They Know"))
AI_STRATA = (
    ("Claude Sonnet 4", "claude", "ai_data/claude_sonnet_4/generated_text/claude_sonnet{}.txt"),
    ("Gemini 2.5 Pro", "gemini", "generated_txt/api_gemini_2.5_pro/gemini_25_pro{}.txt"),
    ("GPT-5", "gpt5", "generated_txt/api_gpt5.0/gpt_five{}.txt"),
)

def sha(x):
    return hashlib.sha256(x).hexdigest()

def records():
    strata = []
    for category, entries, n in (("Gutenberg fiction", GUTENBERG_FICTION, 8),
                                 ("Gutenberg nonfiction", GUTENBERG_NONFICTION, 6)):
        strata.append((category,n,[dict(document=f"pg{i}",group="human",title=title,
            source_kind="gutenberg_text",source_id=str(i), source_revision="",
            url=f"https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt") for i,title in entries]))
    strata.append(("arXiv",6,[dict(document=f"arxiv{i}",group="human",title=title,
        source_kind="arxiv_pdf",source_id=i, source_revision=i.split("v")[-1],
        url=f"https://arxiv.org/pdf/{i}") for i,title in ARXIV]))
    for category, key, template in AI_STRATA:
        strata.append((category,10,[dict(document=f"{key}_{i}",group="AI",title=f"{category} archive ID {i}",
            source_kind="repo_text",source_id=str(i),source_revision=SNAPSHOT,
            url=f"https://raw.githubusercontent.com/zeroknowledgediscovery/nero/{SNAPSHOT}/api_data_collection/{template.format(i)}") for i in range(20)]))
    return strata

def normalize(text, kind):
    if kind == "gutenberg_text":
        text = re.split(r"\*\*\* START OF [^\r\n]*\*\*\*",text,maxsplit=1)[-1]
        text = re.split(r"\*\*\* END OF [^\r\n]*\*\*\*",text,maxsplit=1)[0]
    return ' '.join(re.sub(r'[^a-z\s]', '', text.lower()).split())

def extract(raw, kind):
    if kind == "arxiv_pdf":
        return subprocess.run(["pdftotext","-enc","UTF-8","-layout","-","-"],input=raw,
                              check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode("utf-8")
    return raw.decode("utf-8-sig")

def download(row, workspace):
    # Cache raw sources privately. They are not needed in a source-code checkout.
    path=workspace/"source_cache"/(row["document"]+(".pdf" if row["source_kind"]=="arxiv_pdf" else ".txt"))
    if path.exists():
        raw=path.read_bytes()
        return row,raw,None
    try:
        raw=subprocess.run(["curl","-fLsS","--retry","1","--retry-delay","1",
                            "--max-time","23",row["url"]],check=True,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
        path.write_bytes(raw)
        return row,raw,None
    except subprocess.CalledProcessError as e:
        return row,None,e.stderr.decode("utf-8",errors="replace").strip()

def stage(row,raw,err,workspace,n):
    if raw is None:
        return None,err
    try:
        text=normalize(extract(raw,row["source_kind"]),row["source_kind"])
        if len(text)<n:
            return None,f"short normalized source ({len(text)})"
        # Keep one contiguous prefix per distinct source; no selection on sync scores.
        buf=text[:n].encode("ascii")
        path=workspace/"windows"/(row["document"]+".txt")
        path.write_bytes(buf+b"\n")
        row.update(symbols=n,source_sha256=sha(raw),window_sha256=sha(buf),source_normalized_symbols=len(text),window_start=0)
        return row,None
    except (OSError,UnicodeError, subprocess.CalledProcessError) as e:
        return None,str(e)

def csv_write(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--work",type=Path,default=Path("work"))
    p.add_argument("--manifest",type=Path,default=Path("corpus_manifest.csv"))
    p.add_argument("--provisional",action="store_true",help="Use frozen candidate priorities to create a manifest")
    p.add_argument("--jobs",type=int,default=15)
    args=p.parse_args()
    for sub in ("source_cache","windows"):
        (args.work/sub).mkdir(parents=True,exist_ok=True)
    if args.provisional:
        strata=records()
        candidates=[{**r,"category":c} for c,n,rs in strata for r in rs]
    else:
        if not args.manifest.exists():
            p.error("pass the frozen corpus_manifest.csv (or --provisional to select and freeze)")
        with args.manifest.open() as f:
            candidates=list(csv.DictReader(f))
        strata=[(c,sum(x["category"]==c for x in candidates),
                 [x for x in candidates if x["category"]==c])
                for c in dict.fromkeys(x["category"] for x in candidates)]
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        fs={pool.submit(download,dict(r),args.work):r["document"] for r in candidates}
        results={}
        for fut in cf.as_completed(fs):
            key=fs[fut]
            results[key]=stage(*fut.result(),args.work,80_000)
    chosen=[]
    seen_hashes=set()
    for category,n,rs in strata:
        pool=[]
        for r in rs:
            x,err=results[r["document"]]
            if err:
                print(f"exclude {r['document']}: {err}")
                continue
            if x["window_sha256"] in seen_hashes:
                print(f"exclude {r['document']}: duplicate window")
                continue
            if not args.provisional and (x["source_sha256"]!=r["source_sha256"] or x["window_sha256"]!=r["window_sha256"]):
                raise SystemExit(f"source or staged window hash mismatch: {r['document']}")
            print(f"include {r['document']}: {x['source_normalized_symbols']} normalized characters")
            pool.append(x)
            seen_hashes.add(x["window_sha256"])
            if len(pool)==n: break
        if len(pool)<n:
            raise SystemExit(f"{category} has {len(pool)} eligible/reachable rather than {n}")
        chosen.extend(pool)
    if args.provisional: csv_write(args.manifest,chosen)
    print(f"Verified {len(chosen)} distinct 80,000-symbol inputs")

if __name__=="__main__": main()
