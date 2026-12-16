"""Compact comparable-topic Q02 plot from archived document-level memberships.

Usage: python plot_gutenberg_uspd_topics.py gutenberg_uspd_topic_q02.csv output/pdf
For n < 5, only show observed values; all USPD observations shown regardless of n.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D
p=argparse.ArgumentParser()
p.add_argument("data",type=Path)
p.add_argument("out",type=Path)
a=p.parse_args()
d=pd.read_csv(a.data)
assert (d.window==80000).all()
assert not d.duplicated(["cohort","topic","id"]).any()
assert d.loc[d.cohort=="US public domain","id"].nunique()==82
topics=["Fiction","Poetry","Drama & plays","Society & social science",
        "History & biography","Science & technology","Politics, law & economy",
        "Language & literary studies","Education","Oral-history transcripts"]
cohorts=["Gutenberg","US public domain"]
colors=["#25819B","#BD621F"]
dark=["#1C5266","#844016"]
fig,ax=plt.subplots(figsize=(7.2,5.0))
fig.subplots_adjust(left=.32,right=.78,top=.83,bottom=.205)
rng=np.random.default_rng(431)
for i,topic in enumerate(topics):
    for j,cohort in enumerate(cohorts):
        v=d.loc[(d.topic==topic)&(d.cohort==cohort),"q02"].to_numpy()
        y=i+(-.175 if j==0 else .175)
        if len(v)>=5:
            lo,q1,med,q3,hi=np.quantile(v,[.05,.25,.50,.75,.95])
            ax.hlines(y,lo,hi,color=dark[j],lw=1,zorder=3)
            ax.vlines([lo,hi],y-.07,y+.07,color=dark[j],lw=1,zorder=3)
            ax.add_patch(Rectangle((q1,y-.108),q3-q1,.216,fc=colors[j],
                                   ec=dark[j],alpha=.3,lw=1.0,zorder=4))
            ax.vlines(med,y-.12,y+.12,color=dark[j],lw=1.8,zorder=5)
        if j==1 or len(v)<5:
            jitter=rng.uniform(-.095,.095,len(v)) if len(v)>=5 else np.zeros(len(v))
            ax.scatter(v,np.full(len(v),y)+jitter,s=15,c=colors[j],
                       ec="white",lw=.35,zorder=6,alpha=.87)
        ax.text(1.11+j*.19,i,f"{len(v):,}" if len(v) else "—",
                transform=ax.get_yaxis_transform(),ha="center",va="center",
                color=dark[j],fontsize=8.5,fontweight="bold")
ax.axhline(8.5,color="#B0B0B0",lw=.8,zorder=1)
ax.set_xlim(.4,2.55);ax.set_xticks(np.arange(.4,2.5,.4))
ax.set_ylim(9.52,-.52)
ax.set_yticks(np.arange(10),topics,fontweight="bold",fontsize=9)
ax.tick_params(axis="y",length=0,pad=5)
ax.tick_params(axis="x",width=1.25,length=4,pad=4,labelsize=9)
for tick in ax.get_xticklabels(): tick.set_fontweight("bold")
for sp in ax.spines.values():sp.set_linewidth(1.35);sp.set_color("#262626")
ax.set_axisbelow(True);ax.xaxis.grid(True,lw=.65,color="#DADADA")
ax.set_xlabel(r"NERO $Q_{0.02}$ (bits/character)",fontsize=10,fontweight="bold",labelpad=6)
ax.text(1.11,1.02,"Gutenberg\nn",transform=ax.transAxes,ha="center",va="bottom",
        color=dark[0],fontsize=8,fontweight="bold")
ax.text(1.30,1.02,"US-PD\nn",transform=ax.transAxes,ha="center",va="bottom",
        color=dark[1],fontsize=8,fontweight="bold")
fig.text(.04,.947,"Entropy rate by comparable topic",fontsize=13,fontweight="bold")
handles=[Patch(fc=colors[0],ec=dark[0],alpha=.5,label="Gutenberg"),
         Line2D([0],[0],marker="o",color=colors[1],lw=0,markersize=5,label="US public domain")]
fig.legend(handles=handles,loc="upper right",bbox_to_anchor=(.96,.987),
           ncol=2,frameon=False,fontsize=8,handlelength=1.3,columnspacing=1.)
fig.text(.5,.055,"Boxes: IQR; whiskers: 5th–95th percentiles. All US-PD observations shown.",
         fontsize=8,ha="center",va="bottom",color="#333333")
fig.text(.5,.025,"Groups with fewer than five documents: points only. No matched Gutenberg oral-history transcripts.",
         fontsize=7.7,ha="center",va="bottom",color="#333333")
a.out.mkdir(parents=True,exist_ok=True)
for ext in ["png","pdf"]:
    fig.savefig(a.out/f"gutenberg_uspd_topic_q02.{ext}",dpi=260,facecolor="white")
