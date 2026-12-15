"""Deep polar atlas: exact observed-prefix statistics, then sampled rendering.

Build with five local text files (in manifest order); render archived data directly.
No enumeration of unobserved strings. NumPy sorts bounded suffixes once.
"""
import argparse, csv, json, re
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Circle
from atlas_style import atlas_cmap

HERE=Path(__file__).resolve().parent
HEADER=["length","sector","sectors","union_size","words_in_sector","occurrences","uniform","iid","recurrence"]

def normalize(s):
    s=re.sub(r"\s"," ",s.lower())
    return re.sub(r" +"," ",re.sub(r"[^a-z ]","",s))

def build(paths,out,L=100,Bmax=512,window=80000):
    docs=[normalize(Path(p).read_text(encoding="utf-8",errors="replace"))[:window] for p in paths]
    if any(len(s)!=window for s in docs): raise ValueError("Each normalized input must reach the window length")
    D=len(docs); N=window
    if not 1<=L<=N: raise ValueError("depth must be in 1..window")
    x=np.stack([np.frombuffer(s.encode("ascii"),dtype=np.uint8) for s in docs])
    # Sort bounded suffixes, NUL padding shorter suffixes; no cross-doc words.
    padded=np.pad(x,((0,0),(0,L-1)))
    suffix=np.ascontiguousarray(np.lib.stride_tricks.sliding_window_view(padded,L,axis=1))
    keys=suffix.reshape(D*N,L).view("S%d"%L).ravel()
    order=np.argsort(keys,kind="stable")
    d,p=np.divmod(order,N)
    lcp=np.zeros(D*N,dtype=np.int32)
    same=np.ones(D*N-1,dtype=bool)
    for j in range(L):
        same &= suffix[d[1:],p[1:],j]==suffix[d[:-1],p[:-1],j]
        # NUL padding is not a character.
        same &= p[1:]+j<N
        same &= p[:-1]+j<N
        lcp[1:]+=same
    marg=np.stack([np.bincount(z,minlength=128)/N for z in x])
    # Zero marginals need exact support tracking, not a tiny pseudo-count.
    logs=np.log(np.where(marg>0,marg,1))
    prefixes=[]; zeros=[]
    for a in range(D):
        prefixes.append(np.pad(np.cumsum(logs[a,x],axis=1),((0,0),(1,0))))
        zeros.append(np.pad(np.cumsum(marg[a,x]==0,axis=1),((0,0),(1,0))))
    out.mkdir(parents=True,exist_ok=True)
    stats=[]; writer=None; f=None
    try:
        for k in range(1,L+1):
            if (k-1)%10==0:
                if f: f.close()
                f=(out/f"sectors_{k:03}_{min(k+9,L):03}.csv").open("w",newline="")
                writer=csv.writer(f); writer.writerow(HEADER)
            valid=np.flatnonzero(p+k<=N)
            starts=np.r_[0,np.flatnonzero((np.diff(valid)!=1)|(lcp[valid[1:]]<k))+1]
            counts=np.diff(np.r_[starts,len(valid)])
            rep=valid[starts]; rd,rp=d[rep],p[rep]
            M=len(rep); B=min(Bmax,M); bins=np.arange(M,dtype=np.int64)*B//M
            num=np.bincount(bins,minlength=B)
            occ=np.bincount(bins,weights=counts,minlength=B)
            recur=np.bincount(bins,weights=counts*(counts>1),minlength=B)
            Q=np.zeros(B)
            for a in range(D):
                logw=prefixes[a][rd,rp+k]-prefixes[a][rd,rp]
                logw[zeros[a][rd,rp+k]-zeros[a][rd,rp]>0]=-np.inf
                # Normalize by total observed-union IID mass using max shift.
                w=np.exp(logw-np.max(logw))
                Q+=np.bincount(bins,weights=w,minlength=B)/w.sum()/D
            total=D*(N-k+1)
            assert occ.sum()==total
            P=occ/total
            U=np.log2(P/(num/M))/k
            with np.errstate(divide="ignore"):
                I=np.log2(P/Q)/k if k>1 else np.zeros(B)
            R=recur/occ
            for b in range(B): writer.writerow([k,b+1,B,M,num[b],int(occ[b]),U[b],I[b],R[b]])
            single=int(np.sum(counts==1))
            stats.append(dict(k=k,distinct=M,total=total,singletons=single,unique_fraction=M/total,singleton_occ_fraction=single/total,recurring_occ_fraction=1-single/total,mean_abs_uniform=float(np.mean(np.abs(U))),mean_abs_iid=float(np.mean(np.abs(I)))))
    finally:
        if f: f.close()
    (out/"summary.json").write_text(json.dumps(dict(documents=list(map(str,paths)),depth=L,max_sectors=Bmax,window=N,stats=stats),indent=2)+"\n")

def render(data,out,pixels=1400,seed=42,stochastic=False):
    rings={}
    for path in sorted(data.glob("sectors_*.csv")):
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                rings.setdefault(int(row["length"]),[]).append(row)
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
    fig,axes=plt.subplots(1,3,figsize=(14,5.5))
    fig.subplots_adjust(left=.025,right=.98,top=.8,bottom=.25,wspace=.12)
    for ax,field,title,lim in zip(axes,["uniform","iid","recurrence"],["A  Frequency enrichment","B  IID-adjusted enrichment","C  Recurrence"],[.25,.4,5]):
        img=np.full(rad.shape,np.nan)
        for k,rows in rings.items():
            rows=sorted(rows,key=lambda z:int(z["sector"]))
            assert [int(z["sector"]) for z in rows]==list(range(1,len(rows)+1))
            vals=np.array([float(z[field]) for z in rows])
            if field=="iid" and k==1: vals[:]=0
            if field=="recurrence": vals=-np.log10(np.maximum(vals,1e-5))
            mask=inside&(depth==k)
            img[mask]=vals[np.minimum((theta[mask]*len(vals)).astype(int),len(vals)-1)]
        cmap=plt.get_cmap("viridis_r") if field=="recurrence" else atlas_cmap()
        norm=Normalize(0,5,clip=True) if field=="recurrence" else Normalize(-lim,lim,clip=True)
        rgba=cmap(norm(np.ma.masked_invalid(img))); rgba[~inside,3]=0
        ax.imshow(rgba,extent=(-R,R,-R,R),origin="lower",interpolation="nearest")
        ax.set_axis_off(); ax.set_title(title,fontsize=14,fontweight="bold")
        for k in sorted(set([d for d in [1,5,10,25,50,100,L] if d<=L])):
            ax.add_patch(Circle((0,0),np.log(k+1),fill=False,edgecolor="#777",linewidth=.45,alpha=.65))
        cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation="horizontal",fraction=.045,pad=.07,extend="neither" if field=="recurrence" else "both")
        if field=="recurrence":
            cb.set_ticks([0,1,2,3,4,5],labels=["100%","10%","1%","0.1%","0.01%","≤0.001%"])
            cb.set_label("Recurring occurrence fraction (log scale)")
        else: cb.set_label("bits / character")
    fig.suptitle(f"Gutenberg: polar atlas to depth {L}",fontsize=22,fontweight="bold")
    fig.text(.5,.875,"Stratified random pixel evaluation" if stochastic else "Regular pixel evaluation",ha="center",fontsize=11)
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out,dpi=200,bbox_inches="tight",facecolor="white")
    plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--texts",nargs="+",type=Path,help="If given, recompute from local texts")
    p.add_argument("--data",type=Path,default=HERE/"deep_gutenberg")
    p.add_argument("--out",type=Path,default=HERE/"output"/"gutenberg_deep100.png")
    p.add_argument("--depth",type=int,default=100)
    p.add_argument("--bins",type=int,default=512)
    p.add_argument("--window",type=int,default=80000)
    p.add_argument("--pixels",type=int,default=1400)
    p.add_argument("--stochastic",action="store_true")
    p.add_argument("--seed",type=int,default=42)
    a=p.parse_args()
    if a.texts: build(a.texts,a.data,a.depth,a.bins,a.window)
    render(a.data,a.out,a.pixels,a.seed,a.stochastic)
