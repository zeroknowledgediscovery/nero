"""Publication-dated Gutenberg books, arXiv submission dates, model launch dates.

Read the frozen document-level publication-date audit and reference summaries.
The cross-source publication-year estimate is a proxy for authorship time.
A work is approximated by exact normalized title + author QID. Multiple ebooks
of a work are collapsed to median Q02 and earliest recorded date.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator

def summarize(v):
    q=np.quantile(v,[.05,.25,.5,.75,.95])
    return [len(v),*q]

def ref_summary(ar,m):
    rec=[]
    ar=ar.copy();ar["start"]=5*(ar.year//5)
    for start,g in ar.groupby("start"):
        end=min(int(start)+4,2026)
        rec.append(["arxiv",str(start),str(end),"",*summarize(g.q02)])
    for (cohort,model,date),g in m.groupby(["cohort","model","date"]):
        rec.append(["AI",date,date,model,*summarize(g.q02)])
    return pd.DataFrame(rec,columns=["source","start","end","label","n","p05","p25","median","p75","p95"])

def works(d,primary=True):
    x=d[d.kind!="single_source"] if primary else d[d.unflagged==1]
    time="year" if primary else "ht_year"
    return x.groupby("work_key").agg(year=(time,"min"),q02=("q02","median")).reset_index()

def bins(d,width):
    d=d.copy();d["start"]=width*(d.year//width)
    out=[]
    for b,g in d.groupby("start"):
        out.append([b,b+width-1,*summarize(g.q02)])
    return pd.DataFrame(out,columns=["start","end","n","p05","p25","median","p75","p95"])

def make(d,ref,out):
    p=works(d);s=works(d,False)
    bp=bins(p,10);bs=bins(s,10)
    fig,axs=plt.subplots(1,3,figsize=(10.5,3.75),sharey=True,
                          gridspec_kw={"width_ratios":[1.42,1.,1.12]})
    fig.subplots_adjust(left=.083,right=.984,top=.80,bottom=.21,wspace=.15)
    blue="#226B85";green="#38785E";orange="#AD5D29"
    for ax in axs:
        ax.set_ylim(.15,2.03);ax.set_yticks([.2,.6,1.,1.4,1.8])
        ax.set_axisbelow(True);ax.grid(True,color="#D7D7D7",lw=.62)
        for sp in ax.spines.values():sp.set_linewidth(1.25)
        ax.tick_params(axis="both",length=3.5,width=1.15,labelsize=8,pad=3)
        for t in ax.get_xticklabels()+ax.get_yticklabels():t.set_fontweight("bold")
    # Gutenberg: points only for sparsely supported decades, decade median/IQR otherwise.
    ax=axs[0]
    ax.scatter(p.year,p.q02,s=8,c=blue,edgecolors="none",alpha=.23,zorder=2)
    main=bp[bp.n>=10]
    years=(main.start+main.end)/2
    ax.fill_between(years,main.p25,main.p75,color=blue,alpha=.16,zorder=1)
    ax.plot(years,main["median"],"o-",color=blue,linewidth=1.6,markersize=4.4,zorder=4)
    alt=bs[(bs.n>=10)&(bs.start>=main.start.min())&(bs.start<=main.start.max())]
    ax.plot((alt.start+alt.end)/2,alt["median"],ls=(0,(3,2)),color="#777777",lw=1.05,zorder=3)
    # Count per supported decade, displayed above the data.
    for _,r in main.iterrows():
        ax.text((r.start+r.end)/2,1.94,str(int(r.n)),ha="center",va="center",fontsize=6.5,color=blue,fontweight="bold")
    ax.text(1741,1.94,"n",ha="left",va="center",fontsize=7,color=blue,fontweight="bold")
    ax.set_xlim(1738,1933);ax.set_xticks([1760,1800,1840,1880,1920])
    ax.set_title(f"a  Gutenberg ({len(p):,} works)",fontweight="bold",fontsize=11,loc="left",pad=7)
    ax.set_xlabel("Original publication year (proxy)",fontweight="bold",fontsize=9.3)
    ax.set_ylabel(r"NERO $Q_{0.02}$ (bits/character)",fontweight="bold",fontsize=10)
    ax.legend([Line2D([0],[0],color=blue,marker="o",lw=1.5),Line2D([0],[0],color="#777777",ls="--",lw=1.0)],
              ["Corroborated","Single-source sensitivity"],loc="lower left",frameon=False,fontsize=7.2,
              labelspacing=.35,handlelength=2)
    # arXiv submission-time bins; recent authorship is not verified.
    ax=axs[1];a=ref[ref.source=="arxiv"].copy();a.start=a.start.astype(int);a.end=a.end.astype(int)
    a=a.sort_values("start");t=(a.start+a.end)/2
    ok=a.n>=5
    ax.fill_between(t[ok],a.loc[ok,"p25"],a.loc[ok,"p75"],color=green,alpha=.18,zorder=1)
    ax.plot(t[ok],a.loc[ok,"median"],"o-",color=green,lw=1.55,ms=4.3,zorder=3)
    ax.scatter(t[~ok],a.loc[~ok,"median"],s=22,facecolor="white",edgecolor=green,zorder=4)
    for xx,(_,r) in zip(t,a.iterrows()):
        ax.text(xx,1.94,str(int(r.n)),ha="center",va="center",fontsize=6.4,color=green,fontweight="bold")
    ax.set_xlim(1989,2028);ax.set_xticks([1995,2005,2015,2025])
    ax.set_title(f"b  arXiv ({int(a.n.sum())})",fontweight="bold",fontsize=11,loc="left",pad=7)
    ax.set_xlabel("Initial submission year",fontweight="bold",fontsize=9.3)
    # AI: family launch dates with slight horizontal dodge for duplicate API/legacy.
    ax=axs[2];ai=ref[ref.source=="AI"].copy()
    dt=pd.to_datetime(ai.start)
    ai["x"]=dt.dt.year+(dt.dt.dayofyear-1)/365.25
    ax.axhline(p.q02.median(),color="#777777",ls=(0,(3,2)),lw=1.15,zorder=1)
    ax.text(2022.79,p.q02.median()+.035,"Gutenberg median",fontsize=7,color="#656565",ha="left",va="bottom")
    annot={
        "GPT-3.5":("GPT-3.5",(5,-17)),
        "GPT-4 (legacy)":("GPT-4",(1,-18)),
        "GPT-4 (API)":("",(0,0)),
        "GPT-4o (legacy)":("GPT-4o",(0,-17)),
        "GPT-4o (API)":("",(0,0)),
        "Gemini 2.5 Pro":("Gemini",(-23,-20)),
        "Claude Sonnet 4":("Claude",(2,-20)),
        "GPT-5":("GPT-5",(0,20))}
    for _,r in ai.iterrows():
        legacy="legacy" in r.label
        paired=("GPT-4 (" in r.label or "GPT-4o (" in r.label)
        xx=r.x+(-.035 if legacy else .035 if paired else 0)
        ax.errorbar(xx,r["median"],yerr=[[r["median"]-r.p25],[r.p75-r["median"]]],
                    fmt="o",ms=5.1,mfc="white" if legacy else orange,mec=orange,color=orange,
                    elinewidth=1.6,capsize=2.7,zorder=4)
        label,offset=annot[r.label]
        if label:
            ax.annotate(label,(xx,r["median"]),xytext=offset,textcoords="offset points",
                        fontsize=7.8,fontweight="bold",color="#6F3E21",ha="center",va="center")
    ax.set_xlim(2022.72,2025.83);ax.set_xticks([2023,2024,2025])
    ax.set_title(f"c  AI models ({int(ai.n.sum()):,})",fontweight="bold",fontsize=11,loc="left",pad=7)
    ax.set_xlabel("Model first-release year",fontweight="bold",fontsize=9.3)
    ax.legend([Line2D([0],[0],marker="o",mfc=orange,mec=orange,color="none"),
               Line2D([0],[0],marker="o",mfc="white",mec=orange,color="none")],
              ["API / named cohort","Legacy cohort"],loc="upper left",frameon=False,fontsize=7,
              labelspacing=.3,handletextpad=.35)
    fig.text(.083,.955,"Temporal variation of language entropy rate",fontsize=13.5,fontweight="bold",va="top")
    fig.text(.083,.89,"Publication dates corroborated independently; all cohorts use the same observation length.",fontsize=8.5,va="top",color="#444444")
    fig.text(.5,.075,"Bands and bars: interquartile range. Gutenberg dots: individual dated works; line: decade medians (n ≥ 10).",fontsize=8,ha="center")
    fig.text(.5,.035,"arXiv points: five-year bins (2025–26 is partial). AI dates: model launch, not text-generation date.",fontsize=8,ha="center")
    out.mkdir(parents=True,exist_ok=True)
    for ext in ["pdf","png"]:
        fig.savefig(out/f"nero_temporal_publication.{ext}",dpi=250,facecolor="white")
    plt.close(fig)
    bp.to_csv(out/"gutenberg_publication_decades.csv",index=False)
    bs.to_csv(out/"gutenberg_print_year_sensitivity_decades.csv",index=False)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--dates",type=Path,default=Path("gutenberg_publication_q02.csv"))
    ap.add_argument("--refs",type=Path,default=Path("temporal_reference_80k.csv"))
    ap.add_argument("--arxiv",type=Path)
    ap.add_argument("--ai",type=Path)
    ap.add_argument("--out",type=Path,default=Path("output"))
    a=ap.parse_args()
    if a.arxiv and a.ai:
        ref=ref_summary(pd.read_csv(a.arxiv),pd.read_csv(a.ai));ref.to_csv(a.refs,index=False)
    else:ref=pd.read_csv(a.refs)
    make(pd.read_csv(a.dates),ref,a.out)
if __name__=="__main__":main()
