#!/usr/bin/env python3
"""Render deep polar atlas panels B and C for any cohort.

Reuses the exact observed-support counting implementation in deep_atlas.py.
Use a separate --data directory for each cohort.
"""
import argparse
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, LinearSegmentedColormap
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Circle
from deep_atlas import build

def striking_iid_cmap():
    # Violet = IID depletion; orange = IID enrichment.
    # A narrow gray center makes small signed deep-block values visible.
    cmap=LinearSegmentedColormap.from_list("iid_violet_orange",[
        (0.00,"#3b075f"),(.15,"#6515ac"),(.32,"#8843e8"),
        (.43,"#b497f4"),(.50,"#d4d4d4"),
        (.57,"#ffc061"),(.68,"#ff8800"),(.85,"#e24c00"),
        (1.00,"#9c2600")],N=513)
    cmap.set_bad("#f2d8a7")
    return cmap

def render_bc(data,out,pixels=1600,seed=42,stochastic=False,iid_limit=.25,cohort=None):
    rings={}
    for path in sorted(data.glob("sectors_*.csv")):
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                rings.setdefault(int(row["length"]),[]).append(row)
    if not rings: raise FileNotFoundError(f'No sector CSVs in {data}')
    L=max(rings); R=np.log(L+1)
    assert sorted(rings)==list(range(1,L+1))
    axis=(np.arange(pixels)+.5)*2*R/pixels-R
    X,Y=np.meshgrid(axis,axis)
    if stochastic:
        # One uniformly random point per pixel; stratified stochastic rendering.
        rng=np.random.default_rng(seed); step=2*R/pixels
        X+=(rng.random(X.shape)-.5)*step
        Y+=(rng.random(Y.shape)-.5)*step
    rad=np.hypot(X,Y); theta=np.mod(np.arctan2(X,Y),2*np.pi)/(2*np.pi)
    inside=rad<R
    depth=np.clip(np.floor(np.exp(rad)).astype(int),1,L)
    fig,axes=plt.subplots(1,2,figsize=(10.5,5.4))
    fig.subplots_adjust(left=.025,right=.98,top=.8,bottom=.25,wspace=.12)
    for ax,field,title,lim in zip(axes,["iid","recurrence"],["B  IID-adjusted enrichment","C  Recurrence"],[iid_limit,5]):
        img=np.full(rad.shape,np.nan)
        for k,rows in rings.items():
            rows=sorted(rows,key=lambda z:int(z["sector"]))
            assert [int(z["sector"]) for z in rows]==list(range(1,len(rows)+1))
            assert all(int(z["sectors"])==len(rows) for z in rows)
            vals=np.array([float(z[field]) for z in rows])
            if field=="iid" and k==1: vals[:]=0
            if field=="recurrence": vals=-np.log10(np.maximum(vals,1e-5))
            mask=inside&(depth==k)
            img[mask]=vals[np.minimum((theta[mask]*len(vals)).astype(int),len(vals)-1)]
        cmap=plt.get_cmap("viridis_r") if field=="recurrence" else striking_iid_cmap()
        norm=Normalize(0,5,clip=True) if field=="recurrence" else Normalize(-lim,lim,clip=True)
        rgba=cmap(norm(np.ma.masked_where(np.isnan(img),np.clip(img,norm.vmin,norm.vmax)))); rgba[~inside,3]=0
        ax.imshow(rgba,extent=(-R,R,-R,R),origin="lower",interpolation="nearest")
        ax.set_axis_off(); ax.set_title(title,fontsize=14,fontweight="bold")
        for k in sorted(set([d for d in [1,5,10,25,50,75,100,L] if d<=L])):
            ax.add_patch(Circle((0,0),np.log(k+1),fill=False,edgecolor="#777",linewidth=.45,alpha=.65))
        cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation="horizontal",fraction=.045,pad=.07,extend="neither" if field=="recurrence" else "both")
        if field=="recurrence":
            cb.set_ticks([0,1,2,3,4,5],labels=["100%","10%","1%","0.1%","0.01%","≤0.001%"])
            cb.set_label("Recurring occurrence fraction (log scale)")
        else: cb.set_label("bits / character")
    name=cohort or data.name.removeprefix("deep_").replace("_"," ")
    name={"gpt5":"GPT-5","gutenberg":"Gutenberg","arxiv":"arXiv"}.get(name,name)
    fig.suptitle(f"{name}: deep polar atlas to depth {L}",fontsize=19,fontweight="bold")
    fig.text(.5,.875,"Stratified random pixel evaluation" if stochastic else "Regular pixel evaluation",ha="center",fontsize=11)
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out,dpi=220,bbox_inches="tight",facecolor="white")
    plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--texts",nargs="+",type=Path)
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--depth",type=int,default=100)
    p.add_argument("--bins",type=int,default=512)
    p.add_argument("--window",type=int,default=80000)
    p.add_argument("--pixels",type=int,default=1600)
    p.add_argument("--stochastic",action="store_true")
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--iid-limit",type=float,default=.25)
    p.add_argument("--cohort",help="Optional display name")
    a=p.parse_args()
    if not 1<=a.depth<=a.window or a.bins<1 or a.pixels<100 or not np.isfinite(a.iid_limit) or a.iid_limit<=0:
        p.error("require 1 <= depth <= window, positive bins and IID limit, pixels >= 100")
    if a.texts:
        if any(a.data.glob("sectors_*.csv")):
            p.error("Use a fresh --data directory for recomputation; omit --texts to render existing results.")
        build(a.texts,a.data,a.depth,a.bins,a.window)
    render_bc(a.data,a.out,a.pixels,a.seed,a.stochastic,a.iid_limit,a.cohort)

if __name__=="__main__":
    main()
