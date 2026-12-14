#!/usr/bin/env python3
"""Resumable local GPU Binoculars scoring. Historical inputs/protocol not assumed identical."""
import argparse, collections, importlib.metadata, inspect, json, math, os, statistics, subprocess, sys
from pathlib import Path
from run import ROOT, digest, freeze, read_csv, save_json, sha, write_csv, extract, normalize_input

def finite(x):
    try:return math.isfinite(float(x))
    except (ValueError,TypeError):return False

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--select",choices=("missing","controls","reacquired","all"),default="missing")
    p.add_argument("--controls-per-cohort",type=int,default=5)
    p.add_argument("--limit",type=int)
    p.add_argument("--shards",type=int,default=1);p.add_argument("--shard",type=int,default=0)
    p.add_argument("--observer",default="tiiuae/falcon-7b")
    p.add_argument("--performer",default="tiiuae/falcon-7b-instruct")
    p.add_argument("--tokens",type=int,default=512)
    p.add_argument("--text-mode",choices=("raw","normalized"),default="raw")
    p.add_argument("--fp32",action="store_true")
    p.add_argument("--plan",action="store_true",help="Write selected job list, no GPU or model downloads")
    a=p.parse_args()
    if not 0<=a.shard<a.shards or a.tokens<2 or a.controls_per_cohort<1 or (a.limit is not None and a.limit<1):p.error("invalid settings")
    old={r["row_id"]:r for r in read_csv(ROOT/"notebooks/results012/document_eligibility.csv") if r["all_document_eligible"].lower()=="true"}
    rows=read_csv(a.manifest)
    if len({r["document"] for r in rows})!=len(rows):raise ValueError("duplicate manifest IDs")
    jobs=[];controls=collections.Counter()
    for r in sorted(rows,key=lambda r:r["document"]):
        id=r["document"]
        if id not in old:raise ValueError("not an archive manifest: "+id)
        v=old[id]["binoculars_score"]
        if r["group"]!=("AI" if old[id]["label"]=="1" else "human"):raise ValueError("label mismatch: "+id)
        path=r["path"].replace("\\","/")
        reacquired="/recovered/arxiv/" in path or "/recovered/public/" in path or "/replacements/" in path
        if a.select=="missing" and finite(v):continue
        if a.select=="reacquired" and not reacquired:continue
        if a.select=="controls":
            if not finite(v) or reacquired or controls[r["cohort"]]>=a.controls_per_cohort:continue
            controls[r["cohort"]]+=1
        jobs.append(dict(r,binoculars_historical=v if finite(v) else ""))
    jobs=jobs[a.shard::a.shards][:a.limit]
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not jobs:raise ValueError("no selected jobs")
    write_csv(out/"jobs.csv",jobs)
    print("Selected",len(jobs),dict(collections.Counter(r["cohort"] for r in jobs)),flush=True)
    if a.plan:return
    import torch
    import transformers
    from binoculars import Binoculars
    if not torch.cuda.is_available():raise RuntimeError("CUDA GPU required for this runner")
    upstream=Path(inspect.getfile(Binoculars)).resolve()
    try: upstream_commit=subprocess.check_output(["git","-C",str(upstream.parent),"rev-parse","HEAD"],text=True,stderr=subprocess.DEVNULL).strip()
    except subprocess.CalledProcessError:upstream_commit=""
    protocol=dict(manifest_sha256=sha(a.manifest),jobs_sha256=sha(out/"jobs.csv"),runner_sha256=sha(__file__),
        observer=a.observer,performer=a.performer,tokens=a.tokens,text_mode=a.text_mode,dtype="float32" if a.fp32 else "bfloat16",
        torch=torch.__version__,transformers=transformers.__version__,upstream_commit=upstream_commit,
        upstream_files={f.name:sha(f) for f in sorted(upstream.parent.glob("*.py"))},
        gpus=[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())])
    # Pretrained checkpoint revisions are recorded after loading and included in resume validation.
    bino=Binoculars(observer_name_or_path=a.observer,performer_name_or_path=a.performer,
        use_bfloat16=not a.fp32,max_token_observed=a.tokens)
    protocol["model_revisions"]={k:getattr(m.config,"_commit_hash",None) for k,m in
        [("observer",bino.observer_model),("performer",bino.performer_model)]}
    freeze(out/"protocol.json",protocol)
    fields=["document","cohort","group","raw_sha256","text_mode","input_sha256","tokens","binoculars_historical","binoculars_new","difference","status","error"]
    results=[]
    for i,r in enumerate(jobs,1):
        doc=r["document"];row=dict(document=doc,cohort=r["cohort"],group=r["group"],raw_sha256="",text_mode=a.text_mode,
            input_sha256="",tokens="",binoculars_historical=r["binoculars_historical"],binoculars_new="",difference="",status="",error="")
        try:
            raw=Path(r["path"]).read_bytes();h=digest(raw)
            if r.get("sha256") and h!=r["sha256"]:raise ValueError("manifest raw hash mismatch")
            row["raw_sha256"]=h
            txt=extract(raw,r["kind"]) if a.text_mode=="raw" else normalize_input(raw,r["kind"]).decode("ascii")
            if not txt.strip():raise ValueError("empty text")
            # Reference Binoculars truncates internally. Do not pass NERO's crop or strip punctuation.
            row["input_sha256"]=digest(txt.encode("utf-8"))
            key=digest(json.dumps([doc,h,row["input_sha256"]],sort_keys=True).encode())
            chk=out/"checkpoints"/(key+".json")
            if chk.exists():
                row=json.loads(chk.read_text())
                if row["document"]!=doc or row["raw_sha256"]!=h or not finite(row["binoculars_new"]):raise ValueError("invalid checkpoint")
            else:
                ids=bino.tokenizer(txt,truncation=True,max_length=a.tokens,return_token_type_ids=False)["input_ids"]
                row["tokens"]=len(ids)
                if len(ids)<2:raise ValueError("fewer than two tokens")
                v=float(bino.compute_score(txt))
                if not math.isfinite(v):raise ValueError("nonfinite score")
                row["binoculars_new"]=v
                if finite(row["binoculars_historical"]):row["difference"]=v-float(row["binoculars_historical"])
                row["status"]="scored"
                save_json(chk,row)
        except Exception as e:
            row["status"]="error";row["error"]=str(e)
            if isinstance(e,torch.cuda.OutOfMemoryError):torch.cuda.empty_cache()
        results.append(row)
        write_csv(out/"scores.csv",results,fields=fields)
        print(f"{i}/{len(jobs)} {doc} {row['status']} {row['binoculars_new']} {row['error']}",flush=True)
    diffs=[abs(float(r["difference"])) for r in results if finite(r["difference"])]
    save_json(out/"summary.json",dict(attempted=len(results),scored=sum(r["status"]=="scored" for r in results),
        controls=len(diffs),median_absolute_difference=statistics.median(diffs) if diffs else None,
        maximum_absolute_difference=max(diffs) if diffs else None))
    if any(r["status"]=="error" for r in results):raise SystemExit("Some documents failed; inspect scores.csv and rerun with identical settings.")
if __name__=="__main__":main()
