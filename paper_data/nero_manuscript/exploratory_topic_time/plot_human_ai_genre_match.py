"""Conservative prompt-to-Gutenberg genre crosswalk and Q02 comparison.

Run from paper_data/nero_manuscript/exploratory_topic_time:
    python plot_human_ai_genre_match.py --topics ../../../api_data_collection/ai_data/topics.json

AI-to-AI observations in 'shared' plots have identical prompt indices.
Human books are matched by broad catalog genre, not by specific narrative prompt.
"""
import argparse
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

GENRES = {"Romance": "Love stories", "Fantasy": "Fantasy fiction",
          "Science fiction": "Science fiction",
          "Detective/crime": "Detective and mystery stories"}
MODELS = ["Gutenberg", "gpt4o_api", "claude", "gemini", "gpt5"]
LABELS = ["Gutenberg", "GPT-4o", "Claude", "Gemini", "GPT-5"]
COLORS = ["#1D6078", "#6E7379", "#AE7548", "#5378AA", "#148B74"]

def label(frame, prompt):
    """Rules use narrative setup, never NERO estimates.
    Royal heroes lacking an explicit fantasy signal are excluded.
    Science fiction is a conservative robot-world subset; not all speculative prompts.
    Crime uses a human killer antagonist and an explicitly named investigator.
    """
    def has(pattern):
        return bool(re.search(pattern, prompt, flags=re.I))
    if frame == "Romance":
        return "Romance"
    if frame == "Fantasy hero" and (has(r"\b(?:witch|sprite|wizard|fairy|worlock|warlock|pixie|goblin)\b")
            or has(r"\b(?:magic|magical|spell|turn anybody into|turn anyone into|turn invisible)\b")):
        return "Fantasy"
    if frame == "Speculative world" and has(r"^In a world where robots\b"):
        return "Science fiction"
    if (frame == "Antagonist conflict" and has(r"\bis a killer fuelled by\b")
            and has(r"\b(?:detective|inspector|sergeant|police|officer|sheriff|sherif|DI|DC|PC|chief)\b")):
        return "Detective/crime"
    return None

def crosswalk(ai, human, topics):
    ai = ai[(ai.strict_80k == 1) & ai.model.isin(MODELS[1:])].copy()
    ai["genre"] = [label(fr, topics[int(idx)]) for fr, idx in zip(ai.narrative_template, ai.prompt_index)]
    ai = ai.dropna(subset=["genre"])
    ai = ai.rename(columns={"model":"cohort", "prompt_index":"id"})
    cols=["genre", "cohort", "id", "q02", "shared4"]
    ai = ai.rename(columns={"shared_4":"shared4"})[cols]
    h = human[human.window == 80000].copy()
    h["genre"] = h.topic.map({v:k for k,v in GENRES.items()})
    h = h.dropna(subset=["genre"])
    h["cohort"] = "Gutenberg"
    h["shared4"] = 1
    d = pd.concat([h[cols],ai],ignore_index=True)
    assert not d.duplicated(["genre","cohort","id"]).any()
    for gn in GENRES:
        ids=[set(d[(d.genre==gn)&(d.cohort==c)&(d.shared4==1)].id) for c in MODELS[1:]]
        assert all(x==ids[0] for x in ids)
    return d

def plot(d, output, common=True):
    if common:
        d=d[d.shared4==1].copy()
    fig,axes=plt.subplots(2,2,figsize=(7.2,4.65),sharex=True)
    fig.subplots_adjust(left=.205,right=.965,top=.80,bottom=.17,hspace=.45,wspace=.64)
    rng=np.random.default_rng(19)
    for ax,(gn,gt) in zip(axes.flat,GENRES.items()):
        gg=d[d.genre==gn]
        labels=[]
        for j,(c,l,color) in enumerate(zip(MODELS,LABELS,COLORS)):
            v=gg[gg.cohort==c].q02.to_numpy()
            labels.append(f"{l} ({len(v)})")
            if len(v)>=5:
                lo,q1,med,q3,hi=np.percentile(v,[5,25,50,75,95])
                ax.hlines(j,lo,hi,color=color,lw=1.1,zorder=3)
                ax.vlines([lo,hi],j-.10,j+.10,color=color,lw=1.0,zorder=3)
                ax.add_patch(Rectangle((q1,j-.235),q3-q1,.47,facecolor=color,
                                       alpha=.28,edgecolor=color,lw=1.2,zorder=4))
                ax.vlines(med,j-.235,j+.235,color=color,lw=2,zorder=5)
            if 0<len(v)<5 or (c!="Gutenberg" and len(v)<=8):
                jitter=np.zeros(len(v)) if len(v)<5 else rng.uniform(-.13,.13,len(v))
                ax.scatter(v,j+jitter,s=21,color=color,edgecolor="white",linewidth=.35,zorder=6)
        ax.set_yticks(range(5),labels,fontweight="bold",fontsize=8.1)
        for tick,color in zip(ax.get_yticklabels(),COLORS):
            tick.set_color(color)
        ax.set_ylim(4.55,-.55)
        ax.set_xlim(.2,1.85)
        ax.set_xticks([.4,.8,1.2,1.6])
        ax.tick_params(axis="y",length=0,pad=4)
        ax.tick_params(axis="x",length=3,width=1.2,pad=2,labelsize=8,labelbottom=True)
        for tick in ax.get_xticklabels(): tick.set_fontweight("bold")
        for spine in ax.spines.values(): spine.set_linewidth(1.3)
        ax.set_axisbelow(True)
        ax.xaxis.grid(color="#D8D8D8",lw=.65)
        title={"Romance":"Romance / love stories", "Fantasy":"Fantasy fiction",
               "Science fiction":"Science fiction (robots)",
               "Detective/crime":"Detective / crime fiction"}[gn]
        ax.set_title(title,loc="left",fontsize=10,fontweight="bold",pad=5)
    fig.text(.035,.95,"Genre-matched human and AI text",fontsize=13,fontweight="bold",va="top")
    subtitle="Identical prompts across AI models; human books matched by genre" if common else "All eligible AI texts per genre; prompt sets vary across models"
    fig.text(.035,.895,subtitle,fontsize=8.4,color="#444444",va="top")
    fig.supxlabel(r"NERO entropy-rate estimate, $Q_{0.02}$ (bits/character)",fontsize=10,fontweight="bold",y=.086)
    fig.text(.5,.040,"Box: IQR; whiskers: 5th–95th percentile; groups with n < 5 shown as points.",ha="center",fontsize=7.7)
    name="human_ai_genre_match" if common else "human_ai_genre_match_all_available"
    for ext in ["png","pdf"]:
        fig.savefig(output/f"{name}.{ext}",dpi=260,facecolor="white")
    plt.close(fig)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ai",type=Path,default=Path("ai_exact_prompt_q02.csv"))
    p.add_argument("--human",type=Path,default=Path("gutenberg_genre_q02_values.csv"))
    p.add_argument("--topics",type=Path,required=True)
    p.add_argument("--out",type=Path,default=Path("output"))
    a=p.parse_args()
    d=crosswalk(pd.read_csv(a.ai),pd.read_csv(a.human),json.loads(a.topics.read_text()))
    a.out.mkdir(parents=True,exist_ok=True)
    d.to_csv(a.out/"human_ai_genre_match_values.csv",index=False)
    for mode in [True,False]:
        plot(d,a.out,mode)
    print(d[d.shared4==1].groupby(["genre","cohort"]).q02.agg(["size","median"]).to_string())
if __name__=="__main__":
    main()
