from pathlib import Path
import numpy as np
import pandas as pd
import shutil
HERE=Path(__file__).resolve().parent
DATA=HERE/"data"
def main(root):
    out=DATA
    out.mkdir(exist_ok=True)
    genre_source=root/"human_ai_genre_match_values.csv"
    if not genre_source.exists():
        genre_source=root/"output/pdf/human_ai_genre_match_values.csv"
    g=pd.read_csv(genre_source)
    base = root.parent/"revised_figures"/"data"
    if base.exists():
        for name in ("hist.csv","archive_human.csv","archive_ai.csv","pooled.csv","pooled_ci.csv","logo.csv","published.csv","human_mt.csv","ai_mt.csv"):
            if (base/name).exists():
                shutil.copyfile(base/name, out/name)
    g=g[g.shared4==1]
    genres=["Romance","Fantasy","Science fiction","Detective/crime"]
    cohorts=["Gutenberg","gpt4o_api","gemini","claude","gpt5"]
    for i,cohort in enumerate(cohorts):
        rows=[]
        for j,genre in enumerate(genres):
            values=g[(g.genre==genre)&(g.cohort==cohort)].q02
            p25,med,p75=np.quantile(values,[.25,.5,.75])
            rows.append(dict(x=j+(i-2)*.155,n=len(values),p25=p25,median=med,p75=p75))
        pd.DataFrame(rows).to_csv(out/f"genre_{cohort}.csv",index=False)
    d=pd.read_csv(root/"gutenberg_publication_q02.csv")
    p=d[d.kind!="single_source"].groupby("work_key").agg(year=("year","min"),q02=("q02","median")).reset_index()
    p[["year","q02"]].to_csv(out/"time_gutenberg_points.csv",index=False)
    def bins(x,year_col):
        z=x.groupby("work_key").agg(year=(year_col,"min"),q02=("q02","median")).reset_index()
        z["decade"]=z.year//10*10
        t=z.groupby("decade").q02.agg(n="size",median="median",p25=lambda s:s.quantile(.25),p75=lambda s:s.quantile(.75)).reset_index()
        t["x"]=t.decade+4.5
        return t
    t=bins(d[d.kind!="single_source"],"year")
    s=bins(d[d.unflagged==1],"ht_year")
    t[t.n>=10].to_csv(out/"time_gutenberg_decade.csv",index=False)
    s[(s.n>=10)&(s.decade>=t.loc[t.n>=10,"decade"].min())&(s.decade<=t.loc[t.n>=10,"decade"].max())].to_csv(out/"time_gutenberg_sensitivity.csv",index=False)
    r=pd.read_csv(root/"temporal_reference_80k.csv")
    a=r[r.source=="arxiv"].copy()
    a["x"]=(a.start.astype(int)+a.end.astype(int))/2
    a[a.n>=5].to_csv(out/"time_arxiv.csv",index=False)
    a[a.n<5].to_csv(out/"time_arxiv_sparse.csv",index=False)
    a=r[r.source=="AI"].copy()
    dt=pd.to_datetime(a.start)
    a["x"]=dt.dt.year+(dt.dt.dayofyear-1)/365.25
    legacy=a.label.str.contains("legacy")
    paired=a.label.str.startswith(("GPT-4 (","GPT-4o ("))
    a.loc[legacy,"x"]-=.035
    a.loc[~legacy&paired,"x"]+=.035
    a.loc[~legacy].to_csv(out/"time_ai.csv",index=False)
    a.loc[legacy].to_csv(out/"time_ai_legacy.csv",index=False)
    print("Gutenberg",len(p),p.q02.median(),"arXiv",r[r.source=="arxiv"].n.sum(),"AI",r[r.source=="AI"].n.sum())
if __name__=="__main__":
    import sys
    main(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parent)
