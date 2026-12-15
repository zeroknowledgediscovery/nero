#!/usr/bin/env python3
"""Offline randomized-crop, all-letter NERO runner; separate from manuscript baseline."""
import argparse, collections, concurrent.futures, gzip, hashlib, json, lzma, math, os, random, statistics, string, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"expanded"))
from common import ROOT, binary_check, digest, freeze, read_csv, save_json, sha, write_csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"english"))
from prepare_corpus import normalize, extract

LETTERS=string.ascii_lowercase
METHODS=("minimum","q02","q05","all_median","fixed")
ENV=dict(os.environ,OMP_NUM_THREADS="1",OMP_THREAD_LIMIT="1")
def quant(v,p):
    v=sorted(v); i=(len(v)-1)*p; j=int(i)
    return v[j]+(i-j)*(v[min(j+1,len(v)-1)]-v[j])
def positive(v):
    return [x for x in v if x is not None and math.isfinite(x) and x>0]
def aggregate(profiles,anchor,alphabet=LETTERS):
    med={a:statistics.median(p) for a,v in profiles.items() if (p:=positive(v))}
    vals=sorted(med.items(),key=lambda x:(x[1],x[0]))
    # Strict comparable alphabet: do not silently redefine the quantile on fewer anchors.
    complete=len(vals)==len(alphabet)
    result={m:None for m in METHODS}
    result["fixed"]=med.get(anchor)
    if complete:
        x=[v for _,v in vals]
        result.update(minimum=x[0],q02=quant(x,.02),q05=quant(x,.05),all_median=quant(x,.5))
    return dict(result,valid_letters=len(vals),rank1=vals[0][0] if vals else "",
                rank2=vals[1][0] if len(vals)>1 else "",letter_medians=med)
def normalize_input(raw,kind):
    if kind=="translation":
        import re,unicodedata
        s=raw.decode("utf-8-sig").lower().replace("œ","oe").replace("æ","ae").replace("ß","ss")
        s="".join(c for c in unicodedata.normalize("NFKD",s) if not unicodedata.combining(c))
        return " ".join(re.sub(r"[^a-z\s]","",s).split()).encode("ascii")
    if kind=="normalized":
        s=raw.strip()
        if set(s)-set(b" abcdefghijklmnopqrstuvwxyz"):raise ValueError("invalid normalized input")
        return s
    return normalize(extract(raw,kind),kind).encode("ascii")
def call(binary,inp,dst,a,m,timeout):
    dst.unlink(missing_ok=True)
    proc=subprocess.run([str(binary),"-f",str(inp),"-w",str(ord(a)-97),"-d","200000",
        "-M",str(m),"-x","0","-R","1","--shared-counts","-o",str(dst)],
        env=ENV,capture_output=True,timeout=timeout)
    if proc.returncode:raise RuntimeError(proc.stderr.decode(errors="replace")[-1000:])
    v=json.loads(dst.read_text())["entropy_rate"]
    if len(v)!=m+1 or any(not isinstance(x,(float,int)) or not math.isfinite(x) or x<0 for x in v):
        raise ValueError("invalid binary profile")
    return v
def one(r,seed,mode,binary,out,timeout):
    path=Path(r["path"]); raw=path.read_bytes(); rawhash=digest(raw)
    if r.get("sha256") and rawhash!=r["sha256"]:raise ValueError("raw source hash mismatch")
    txt=normalize_input(raw,r["kind"]); n=int(r["window"]); alphabet=r.get("alphabet") or LETTERS
    if len(txt)<n:raise ValueError(f"short normalized input {len(txt)} < {n}")
    if not alphabet or len(set(alphabet))!=len(alphabet) or set(alphabet)-set(LETTERS):raise ValueError("invalid alphabet")
    key=digest(json.dumps([r,seed,mode,rawhash],sort_keys=True).encode())
    chk=out/"checkpoints"/(key+".json")
    if chk.exists():
        obj=json.loads(chk.read_text())
        if obj["key"]!=key or set(obj["profiles"])!=set(alphabet) or any(len(v)!=41 for v in obj["profiles"].values()):
            raise ValueError("invalid checkpoint")
        return obj
    # Preserve exact historical relative crop stream for the translation manifest.
    prefix="nero-fr-de-v1" if r.get("target") else "nero-lower-tail-v1"
    rng=random.Random(f'{prefix}:{seed}:{r.get("crop_key") or r["document"]}')
    rel=[rng.random() for _ in range(41)]
    if mode=="shared":rel=[rel[0]]*41
    starts=[int(u*(len(txt)-n+1)) for u in rel]
    profiles={a:[None]*41 for a in alphabet}; supports={a:[0]*41 for a in alphabet}
    gzip_rates=[];xz_rates=[];hashes=[]
    with tempfile.TemporaryDirectory(prefix="nero-") as td:
        inp=Path(td)/"input.txt"; dst=Path(td)/"output.json"
        for m,start in enumerate(starts):
            crop=txt[start:start+n]
            hashes.append(digest(crop))
            if mode=="shared" and m:
                gzip_rates.append(gzip_rates[0]);xz_rates.append(xz_rates[0]);continue
            inp.write_bytes(crop)
            gzip_rates.append(8*len(gzip.compress(crop,mtime=0))/n)
            xz_rates.append(8*len(lzma.compress(crop))/n)
            for a in alphabet:
                count=crop[:-1].count(a.encode())
                if mode=="shared":supports[a]=[count]*41
                else:supports[a][m]=count
                if not count:continue
                v=call(binary,inp,dst,a,40 if mode=="shared" else m,timeout)
                if mode=="shared":profiles[a]=v
                else:profiles[a][m]=v[m]
    obj=dict(key=key,document=r["document"],seed=seed,raw_sha256=rawhash,normalized_length=len(txt),
             starts=starts,crop_sha256=hashes,profiles=profiles,supports=supports,gzip=gzip_rates,xz=xz_rates)
    save_json(chk,obj)
    return obj
def auc(h,a):
    # Mann-Whitney with half credit for ties; lower score predicts AI.
    if not h or not a:return ""
    import bisect
    a=sorted(a)
    return sum((bisect.bisect_left(a,x)+bisect.bisect_right(a,x))/2 for x in h)/(len(h)*len(a))
def summarize(rows,out):
    groups=collections.defaultdict(list)
    for r in rows:
        for c in (r["category"],"ALL "+r["group"]):
            groups[r["seed"],c].append(r)
    summary=[];aucs=[]
    for (seed,c),rs in sorted(groups.items()):
        for method in (*METHODS,"gzip","xz"):
            v=[r[method] for r in rs if r[method] is not None]
            summary.append(dict(seed=seed,category=c,method=method,attempted=len(rs),scored=len(v),
                median=quant(v,.5) if v else "",p05=quant(v,.05) if v else "",p25=quant(v,.25) if v else "",
                p75=quant(v,.75) if v else "",p95=quant(v,.95) if v else "",
                below_080=sum(x<.8 for x in v),below_085=sum(x<.85 for x in v)))
    for seed in sorted({r["seed"] for r in rows}):
        rs=[r for r in rows if r["seed"]==seed and r["group"] in ("human","AI")]
        # All scores compared on identical complete-case records.
        rs=[r for r in rs if all(r[m] is not None for m in METHODS)]
        humans=[r for r in rs if r["group"]=="human"]; ai=[r for r in rs if r["group"]=="AI"]
        human_sets={"All human":humans,"Gutenberg":[r for r in humans if "gutenberg" in r["category"].lower()]}
        human_sets.update({c:[r for r in humans if r["category"]==c] for c in sorted({r["category"] for r in humans})})
        ai_sets={"All AI":ai,**{c:[r for r in ai if r["category"]==c] for c in sorted({r["category"] for r in ai})}}
        for h,hs in human_sets.items():
            for a,aa in ai_sets.items():
                for method in (*METHODS,"gzip","xz"):
                    aucs.append(dict(seed=seed,human=h,ai=a,method=method,n_human=len(hs),n_ai=len(aa),
                        auc=auc([r[method] for r in hs],[r[method] for r in aa])))
    write_csv(out/"summary.csv",summary)
    if aucs:write_csv(out/"auc.csv",aucs)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--binary",type=Path,default=ROOT/"bin/nero_new")
    p.add_argument("--seeds",type=int,nargs="+",default=[20261211]);p.add_argument("--jobs",type=int,default=8)
    p.add_argument("--mode",choices=("per-cutoff","shared"),default="per-cutoff")
    p.add_argument("--timeout",type=int,default=900);p.add_argument("--allow-incomplete",action="store_true")
    a=p.parse_args(); out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if min(a.jobs,a.timeout)<1 or len(set(a.seeds))!=len(a.seeds):p.error("invalid settings")
    binary=binary_check(a.binary); rows=read_csv(a.manifest)
    if not rows or len({r["document"] for r in rows})!=len(rows):raise ValueError("empty or duplicate manifest")
    # Fail once before scheduling thousands of jobs if a manifest was copied
    # from a checkout with a different mount point.
    missing=sorted({r["path"] for r in rows if not Path(r["path"]).is_file()})
    if missing:
        examples="\n".join(missing[:5])
        raise SystemExit(f"Manifest preflight: {len(missing)} distinct input paths missing. Rebase paths and verify hashes before running. Examples:\n{examples}")
    freeze(out/"protocol.json",dict(manifest_sha256=sha(a.manifest),binary_sha256=sha(binary),
        runner_sha256=sha(__file__),seeds=a.seeds,mode=a.mode,depth=200000,cutoffs=list(range(41))))
    jobs=[(r,s) for r in rows for s in a.seeds]; scores=[]; errors=[]
    def task(job):
        r,s=job
        try:return r,s,one(r,s,a.mode,binary,out,a.timeout),None
        except Exception as e:return r,s,None,str(e)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for i,(r,s,obj,err) in enumerate(pool.map(task,jobs),1):
            if err:errors.append(dict(document=r["document"],seed=s,error=err))
            else:
                q=aggregate(obj["profiles"],r.get("anchor") or "q",r.get("alphabet") or LETTERS)
                q.pop("letter_medians")
                scores.append(dict(**r,seed=s,raw_sha256=obj["raw_sha256"],normalized_length=obj["normalized_length"],
                    **q,gzip=statistics.median(obj["gzip"]),xz=statistics.median(obj["xz"])))
            print(f"{i}/{len(jobs)} {r['document']} {s} "+(err or str(scores[-1]["q02"])),flush=True)
    write_csv(out/"errors.csv",errors,fields=["document","seed","error"])
    if scores:write_csv(out/"scores.csv",scores);summarize(scores,out)
    if errors and not a.allow_incomplete:raise SystemExit(f"{len(errors)} failed document-seed jobs; see errors.csv")
if __name__=="__main__":main()
