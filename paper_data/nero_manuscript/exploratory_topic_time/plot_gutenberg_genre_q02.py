"""Rank Gutenberg catalog genres by median Q02 and produce violin/box variants.

Usage: python plot_gutenberg_genre_q02.py gutenberg_genre_q02_values.csv output/pdf
Input rows are one document per matched subject keyword (overlapping genres).
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

def plot(data, output, kind, ref):
    order = data.groupby("topic").q02.median().sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(6.6, 5.75))
    fig.subplots_adjust(left=.37, right=.92, top=.92, bottom=.145)
    color = "#2D657B"
    dark = "#143D4C"
    for i, topic in enumerate(order):
        v = data.loc[data.topic == topic, "q02"].to_numpy()
        lo, q1, med, q3, hi = np.quantile(v, [.05,.25,.50,.75,.95])
        if kind == "violin":
            # Scott bandwidth; truncate the visual density to the observed range.
            xs = np.linspace(v.min(), v.max(), 160)
            ys = gaussian_kde(v)(xs)
            ys = .37*ys/ys.max()
            ax.fill_between(xs, i-ys, i+ys, color=color, alpha=.24,
                            edgecolor="none", zorder=2)
            ax.plot(xs, i-ys, color=color, lw=.85, zorder=3)
            ax.plot(xs, i+ys, color=color, lw=.85, zorder=3)
            ax.hlines(i, lo, hi, color=dark, lw=.85,zorder=4)
            ax.add_patch(Rectangle((q1,i-.095),q3-q1,.19,
                                    fc="white",ec=dark,lw=1.1,zorder=5))
            ax.vlines(med, i-.13, i+.13, color=dark,lw=2,zorder=6)
        else:
            ax.hlines(i, lo, hi, color=dark, lw=1.25,zorder=3)
            ax.vlines([lo,hi],i-.11,i+.11,color=dark,lw=1.2,zorder=3)
            ax.add_patch(Rectangle((q1,i-.26),q3-q1,.52,
                                    fc="#C3DCE6",ec=dark,lw=1.3,zorder=4))
            ax.vlines(med,i-.26,i+.26,color=dark,lw=2.2,zorder=5)
        ax.text(1.025,i,str(len(v)),transform=ax.get_yaxis_transform(),
                va="center",ha="left",fontsize=8.5,fontweight="bold",clip_on=False)
    ax.axvline(ref, lw=1.25,color="#777777",ls=(0,(3,2)),zorder=1)
    ax.set_yticks(np.arange(len(order)),order,fontsize=9,fontweight="bold")
    ax.set_ylim(len(order)-.48,-.52)
    ax.set_xlim(.2,1.9)
    ax.set_xticks(np.arange(.2,1.81,.2))
    ax.tick_params(axis="x",width=1.4,length=4,pad=4,labelsize=9)
    for t in ax.get_xticklabels():t.set_fontweight("bold")
    ax.tick_params(axis="y",width=0,length=0,pad=6)
    ax.xaxis.grid(True,color="#D7D7D7",lw=.65)
    ax.set_axisbelow(True)
    for s in ax.spines.values():s.set_linewidth(1.35);s.set_color("#262626")
    ax.set_xlabel(r"NERO entropy-rate estimate, $Q_{0.02}$ (bits/character)",
                  fontsize=10,fontweight="bold",labelpad=7)
    ax.text(1.025,1.012,"n",transform=ax.transAxes,ha="left",va="bottom",
            fontsize=9,fontweight="bold")
    ax.set_title("Gutenberg genres",fontsize=13,fontweight="bold",loc="left",pad=8)
    fig.text(.5,.025,"Box: IQR  •  whisker: 5th–95th percentile  •  dashed: Gutenberg median",
             fontsize=8,ha="center",va="bottom",color="#333333")
    output.mkdir(parents=True,exist_ok=True)
    stem=output/f"gutenberg_genre_q02_{kind}"
    fig.savefig(stem.with_suffix(".pdf"),facecolor="white")
    fig.savefig(stem.with_suffix(".png"),dpi=250,facecolor="white")
    plt.close(fig)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("csv",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--reference",type=float,default=1.154875)
    a=p.parse_args()
    data=pd.read_csv(a.csv)
    assert not data.duplicated(["topic","id"]).any()
    assert (data.q02>0).all()
    for kind in ["violin","box"]:
        plot(data,a.out,kind,a.reference)

if __name__=="__main__":main()
