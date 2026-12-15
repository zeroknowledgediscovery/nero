"""Differential polar atlas from the archived English pilot sector table."""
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
    p.add_argument("--input",type=Path,default=Path(__file__).with_name("english_polar_pilot.csv"))
    p.add_argument("--out",type=Path,default=Path(__file__).with_name("english_polar_delta.png"))
    p.add_argument("--limit",type=float,default=.25)
    p.add_argument("--pixels",type=int,default=1500)
    args=p.parse_args()
    if args.limit<=0 or args.pixels<100:
        p.error("positive limit and at least 100 pixels required")
    with args.input.open(newline="") as f:
        rows=list(csv.DictReader(f))
    fields=["uniform_log2_per_symbol","iid_log2_per_symbol"]
    rings={}
    for k in range(1,11):
        block=sorted((r for r in rows if int(r["length"])==k),key=lambda r:int(r["sector"]))
        n=int(block[0]["sectors"])
        assert [int(r["sector"]) for r in block]==list(range(1,n+1))
        assert all(int(r["sectors"])==n for r in block)
        rings[k]=[np.array([float(r["gpt5_"+s])-float(r["human_"+s]) if r["gpt5_"+s] and r["human_"+s] else np.nan for r in block]) for s in fields]
    print("length,mean_abs_frequency_delta,mean_abs_iid_delta")
    for k,ds in rings.items():
        print(k,*[np.nanmean(np.abs(v)) for v in ds],sep=",")
    R=np.log(11)
    x=np.linspace(-R,R,args.pixels)
    X,Y=np.meshgrid(x,x)
    rr=np.hypot(X,Y)
    theta=np.mod(np.arctan2(X,Y),2*np.pi)/(2*np.pi)
    ring_index=np.floor(np.exp(rr)).astype(int)
    fig,axes=plt.subplots(1,2,figsize=(11,6),layout="constrained")
    cmap=plt.get_cmap("RdBu_r").copy()
    cmap.set_bad((0,0,0,0))
    for j,(ax,title) in enumerate(zip(axes,["A   Frequency contrast","B   IID-relative contrast"])):
        im=np.full(rr.shape,np.nan)
        for k,ds in rings.items():
            vals=ds[j]
            n=len(vals)
            mask=ring_index==k
            im[mask]=vals[np.minimum((theta[mask]*n).astype(int),n-1)]
        ax.imshow(im,extent=(-R,R,-R,R),origin="lower",cmap=cmap,vmin=-args.limit,vmax=args.limit,interpolation="nearest")
        for k in range(2,12):
            ax.add_patch(Circle((0,0),np.log(k),fill=False,edgecolor="#888888",linewidth=.35,alpha=.55))
        ax.set_title(title,fontsize=15,fontweight="bold",pad=10)
        ax.set_axis_off()
    fig.suptitle("GPT-5 − Gutenberg",fontsize=19,fontweight="bold")
    cb=fig.colorbar(ScalarMappable(norm=Normalize(-args.limit,args.limit),cmap=cmap),ax=axes,orientation="horizontal",shrink=.72,aspect=40,pad=.025,extend="both")
    cb.set_label("Difference (bits / character)   •   blue: Gutenberg enriched   •   red: GPT-5 enriched",fontsize=10)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.out,dpi=200,bbox_inches="tight",facecolor="white")
    plt.close(fig)

if __name__=="__main__":
    main()
