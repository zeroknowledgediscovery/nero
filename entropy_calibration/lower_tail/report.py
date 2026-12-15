#!/usr/bin/env python3
"""Create paired, calibration and repeatability tables from candidate scores."""
import argparse, collections, math, random, statistics, sys
from pathlib import Path
from run import METHODS, quant, positive, read_csv, write_csv
def num(x):
    return float(x) if x not in ("",None) else None
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scores",type=Path);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--common-nero",action="store_true",help="Use identical complete paired cases across every NERO estimate and compression comparator")
    p.add_argument("--manifest",type=Path,help="Require exact manifest document coverage per seed")
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    rows=read_csv(a.scores);methods=(*METHODS,"gzip","xz")
    if len({(r["seed"],r["document"]) for r in rows})!=len(rows):
        raise ValueError("duplicate document/seed")
    if a.manifest:
        manifest=read_csv(a.manifest); expected={r["document"]:r for r in manifest}
        if len(expected)!=len(manifest) or not expected:raise ValueError("invalid manifest")
        if not rows:raise ValueError("no score rows")
        for seed in {r["seed"] for r in rows}:
            if {r["document"] for r in rows if r["seed"]==seed}!=set(expected):
                raise ValueError("incomplete manifest coverage for seed "+seed)
        for r in rows:
            m=expected[r["document"]]
            if any(r.get(k)!=m.get(k) for k in ("pair","side","target","category","work","anchor","window")) or r.get("raw_sha256")!=m.get("sha256"):
                raise ValueError("manifest identity mismatch: "+r["document"])
    def valid(r):
        return r is not None and all((v:=num(r.get(m))) is not None and math.isfinite(v) and v>0 for m in methods)
    paired=collections.defaultdict(dict);cal=[];repeats=collections.defaultdict(dict)
    for r in rows:
        if r.get("pair"):
            d=paired[r["seed"],r["pair"]]
            if r["side"] in d:raise ValueError("duplicate pair side")
            d[r["side"]]=r
        repeats[r["document"]][r["seed"]]=r
        if r.get("truth"):
            for m in methods:
                v=num(r[m]);truth=float(r["truth"])
                cal.append(dict(document=r["document"],seed=r["seed"],process=r["category"],symbols=r["window"],
                    method=m,truth=truth,estimate=v,absolute_error=abs(v-truth) if v is not None else "",
                    within_005=int(v is not None and abs(v-truth)<=.05)))
    raw=[];summary=[]
    for (seed,pair),d in sorted(paired.items()):
        sides=("en","target") if "en" in d or "target" in d else ("human","ai")
        if a.manifest and set(d)!=set(sides):raise ValueError("incomplete pair: "+pair)
        common=all(valid(d.get(s)) for s in sides)
        for method in methods:
            x,y=[num(d[s][method]) if s in d and (common or not a.common_nero) else None for s in sides]
            meta=next(iter(d.values()))
            raw.append(dict(seed=seed,pair=pair,method=method,category=meta["category"],
                panel=meta.get("panel",""),theme=meta.get("theme",""),work=meta.get("work",""),
                target=meta.get("target",""),first=x,second=y,
                difference=(x-y if x is not None and y is not None else None),
                ratio=(y/x if x and y is not None else None)))
    if raw:
        write_csv(a.out/"pairs.csv",raw)
        groups=collections.defaultdict(list)
        for r in raw:
            keys=[(r["category"],r["target"],"all")]
            if r["theme"]:keys.append((r["category"],r["target"],r["theme"]))
            if r["target"] and r["category"].endswith("_argos"):keys.append(("all_argos",r["target"],"all"))
            for key in keys:groups[(r["seed"],r["method"],*key)].append(r)
        for (seed,method,cat,target,theme),rs in sorted(groups.items()):
            ok=[r for r in rs if r["difference"] is not None];v=[r["difference"] for r in ok]
            ratios=[r["ratio"] for r in ok if r["ratio"] is not None]
            lo=hi=""
            if v:
                strata=collections.defaultdict(list)
                for r in ok:strata[r["theme"]].append(r["difference"])
                rng=random.Random(42)
                bs=[statistics.mean(x for s in strata.values() for x in rng.choices(s,k=len(s))) for _ in range(20000)]
                lo,hi=quant(bs,.025),quant(bs,.975)
            summary.append(dict(seed=seed,method=method,category=cat,target=target,theme=theme,
                attempted=len(rs),scored=len(v),first_higher=sum(x>0 for x in v),second_higher=sum(x<0 for x in v),
                mean_difference=statistics.mean(v) if v else "",lower=lo,upper=hi,
                median_first=quant([r["first"] for r in ok],.5) if ok else "",
                median_second=quant([r["second"] for r in ok],.5) if ok else "",
                median_ratio=quant(ratios,.5) if ratios else "",ratio_q25=quant(ratios,.25) if ratios else "",
                ratio_q75=quant(ratios,.75) if ratios else ""))
        write_csv(a.out/"pair_summary.csv",summary)

    # Figure 3c: original theme-pair mapping, compare translated scores on both languages.
    translations={(r["seed"],r["work"],r["target"],r["side"]):r for r in rows if r.get("work") and r.get("target")}
    if len(translations)!=sum(bool(r.get("work") and r.get("target")) for r in rows):
        raise ValueError("duplicate translation work/target/side")
    if translations:
        from run import ROOT
        mapping=read_csv(ROOT/"results/cross_language_gutenberg/expanded/results/theme_map.csv")
        models={"gpt4_12":"gpt4","gpt4o_48":"gpt4o","gpt5_48":"gpt5"}
        theme_rows=[]
        for seed in sorted({r["seed"] for r in rows}):
            for item in mapping:
                family=models[item["panel"]]
                for lang in ("fr","de"):
                    # For cross-language theme comparisons require both sides of both works.
                    common=all(valid(translations.get((seed,work,lang,side)))
                        for work in ("pg"+item["pg"],family+"_"+item["topic"]) for side in ("en","target"))
                    for method in methods:
                        for side in ("en","target"):
                            h=translations.get((seed,"pg"+item["pg"],lang,side))
                            v=translations.get((seed,family+"_"+item["topic"],lang,side))
                            x,y=[num(t[method]) if t and (common or not a.common_nero) else None for t in (h,v)]
                            theme_rows.append(dict(seed=seed,family=family,target=lang,side=side,method=method,
                                theme=item["theme"],book=item["pg"],topic=item["topic"],
                                difference=x-y if x is not None and y is not None else None))
        write_csv(a.out/"translation_theme_pairs.csv",theme_rows)
        groups=collections.defaultdict(list)
        for r in theme_rows:groups[r["seed"],r["family"],r["target"],r["side"],r["method"]].append(r)
        summary=[]
        for key,rs in sorted(groups.items()):
            strata=collections.defaultdict(list)
            for r in rs:
                if r["difference"] is not None:strata[r["theme"]].append(r["difference"])
            v=[x for s in strata.values() for x in s];rng=random.Random(42)
            bs=[statistics.mean(x for s in strata.values() for x in rng.choices(s,k=len(s))) for _ in range(20000)] if v else []
            summary.append(dict(zip(("seed","family","target","side","method"),key),attempted=len(rs),scored=len(v),
                mean=statistics.mean(v) if v else "",lo=quant(bs,.025) if bs else "",hi=quant(bs,.975) if bs else "",
                human_higher=sum(x>0 for x in v)))
        write_csv(a.out/"translation_theme_summary.csv",summary)
    if cal:
        write_csv(a.out/"calibration.csv",cal)
        groups=collections.defaultdict(list)
        for r in cal:groups[r["process"],r["symbols"],r["method"]].append(r)
        s=[]
        for (proc,n,m),rs in sorted(groups.items()):
            errs=[r["absolute_error"] for r in rs if r["absolute_error"]!=""]
            signed=[r["estimate"]-r["truth"] for r in rs if r["estimate"] is not None]
            s.append(dict(process=proc,symbols=n,method=m,n=len(rs),scored=len(errs),
                median_absolute_error=quant(errs,.5) if errs else "",median_bias=quant(signed,.5) if signed else "",
                within_005=sum(r["within_005"] for r in rs)/len(rs)))
        write_csv(a.out/"calibration_summary.csv",s)
    delta=[]
    for d,rs in sorted(repeats.items()):
        seeds=sorted(rs)
        if len(seeds)<2:continue
        for s in seeds[1:]:
            for m in methods:
                x,y=num(rs[seeds[0]][m]),num(rs[s][m])
                delta.append(dict(document=d,method=m,seed_a=seeds[0],seed_b=s,
                    score_a=x,score_b=y,delta=y-x if x is not None and y is not None else None))
    if delta:write_csv(a.out/"repeatability.csv",delta)
if __name__=="__main__":main()
