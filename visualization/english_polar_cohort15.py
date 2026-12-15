"""Plot cohort mean and contrast atlases from the archived 15-document table."""
import argparse
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Circle

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=Path(__file__).with_name("english_polar_cohort15.csv"))
    p.add_argument("--out",type=Path,default=Path(__file__).parent)
    p.add_argument("--mean-limit",type=float,default=.6)
    p.add_argument("--delta-limit",type=float,default=.25)
    p.add_argument("--pixels",type=int,default=1200)
    args=p.parse_args()
    if min(args.mean_limit,args.delta_limit)<=0 or args.pixels<100:
        p.error("positive limits and at least 100 pixels required")
    with args.input.open(newline="") as f: rows=list(csv.DictReader(f))
    rings={}
    for k in range(1,11):
        r=sorted((r for r in rows if int(r["length"])==k),key=lambda r:int(r["sector"]))
        n=int(r[0]["sectors"])
        assert [int(x["sector"]) for x in r]==list(range(1,n+1))
        rings[k]=r
    R=np.log(11); x=np.linspace(-R,R,args.pixels); X,Y=np.meshgrid(x,x)
    rad=np.hypot(X,Y); theta=np.mod(np.arctan2(X,Y),2*np.pi)/(2*np.pi)
    ring_index=np.floor(np.exp(rad)).astype(int)
    cmap=plt.get_cmap("RdBu_r").copy(); cmap.set_bad("#ffffff")
    labels=["Gutenberg (n=5)","GPT-5 (n=5)","arXiv (n=5)","GPT-5 − Gutenberg","GPT-5 − arXiv"]
    args.out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans","font.weight":"bold","axes.labelweight":"bold"})
    for field,title in [("uniform","Length-normalized frequency enrichment"),("iid","IID-adjusted enrichment")]:
        fig=plt.figure(figsize=(11.5,8.7),facecolor="white")
        gs=fig.add_gridspec(4,6,height_ratios=[1,.07,1,.07],hspace=.42,wspace=.18,left=.035,right=.965,top=.89,bottom=.08)
        axes=[fig.add_subplot(gs[0,j:j+2]) for j in [0,2,4]]+[fig.add_subplot(gs[2,j:j+2]) for j in [1,3]]
        for k,r in rings.items():
            h,a,g=[np.array([float(z[c+"_"+field]) for z in r]) for c in ["gutenberg","arxiv","gpt5"]]
            with np.errstate(invalid="ignore"):
                vals=[h,g,a,g-h,g-a]
            for j,v in enumerate(vals[3:]):
                finite=v[np.isfinite(v)]
                print(field,k,labels[j+3],len(finite),np.mean(np.abs(finite)))
        for j,ax in enumerate(axes):
            lim=args.mean_limit if j<3 else args.delta_limit
            img=np.full(rad.shape,np.nan)
            for k,r in rings.items():
                h,a,g=[np.array([float(z[c+"_"+field]) for z in r]) for c in ["gutenberg","arxiv","gpt5"]]
                with np.errstate(invalid="ignore"):
                    vals=[h,g,a,g-h,g-a][j]
                vals=np.clip(vals,-lim,lim) # signed infinite contrasts saturate; undefined remains NaN
                n=len(vals); mask=ring_index==k
                img[mask]=vals[np.minimum((theta[mask]*n).astype(int),n-1)]
            ax.imshow(img,origin="lower",extent=(-R,R,-R,R),cmap=cmap,vmin=-lim,vmax=lim,interpolation="nearest")
            for k in range(2,12):
                ax.add_patch(Circle((0,0),np.log(k),fill=False,edgecolor="#777777",alpha=.35,linewidth=.35))
            ax.set_axis_off(); ax.set_title(labels[j],fontsize=14,fontweight="bold",pad=5)
        for row,lim,label in [(1,args.mean_limit,"Mean enrichment (bits/character)"),(3,args.delta_limit,"Difference (bits/character)")]:
            cax=fig.add_subplot(gs[row,1:5])
            cb=fig.colorbar(ScalarMappable(norm=Normalize(-lim,lim),cmap=cmap),cax=cax,orientation="horizontal",extend="both",ticks=[-lim,-lim/2,0,lim/2,lim])
            cb.set_label(label,fontsize=10,labelpad=2); cb.ax.tick_params(labelsize=9,length=2)
        fig.suptitle(title,fontsize=20,fontweight="bold",y=.976)
        fig.text(.5,.923,"Five documents per cohort  •  80,000 normalized characters each  •  block lengths 1–10",ha="center",fontsize=11,fontweight="normal")
        fig.savefig(args.out/("english_polar_cohort15_"+field+".png"),dpi=200,bbox_inches="tight",pad_inches=.12)
        plt.close(fig)

if __name__=="__main__":
    main()
