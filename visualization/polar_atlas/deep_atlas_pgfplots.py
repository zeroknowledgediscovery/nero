"""Prepare only the polar raster inputs for inline PGFPlots in tex/main2.tex."""
import shutil
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, ListedColormap, to_rgba
from matplotlib.image import imsave
from atlas_style import NEUTRAL, MISSING

def diverging(name):
    colors = plt.get_cmap(name)(np.linspace(0,1,513))
    x = np.linspace(-1,1,513)
    w = np.maximum(0,1-np.abs(x)/.20)[:,None]
    cmap = ListedColormap(colors*(1-w)+np.array(to_rgba(NEUTRAL))*w)
    cmap.set_bad(MISSING)
    return cmap

def render_fields(cohorts, args, run):
    """Use the same seeded pixel coordinates in every panel; only fields are raster."""
    work = run / "fields"
    work.mkdir()
    limits = [min(args.frequency_depth,args.depth), args.depth, args.depth]
    R = 1.0
    x = (np.arange(args.pixels) + .5) * (2*R/args.pixels) - R
    X,Y = np.meshgrid(x,x)
    if args.stochastic:
        rng = np.random.default_rng(args.seed)
        step = 2*R/args.pixels
        X += (rng.random(X.shape)-.5)*step
        Y += (rng.random(Y.shape)-.5)*step
    rad = np.hypot(X,Y)
    theta = np.mod(np.arctan2(X,Y),2*np.pi)/(2*np.pi)
    inside = rad < R
    radius = rad
    del X,Y,rad
    cmaps = [diverging(args.frequency_cmap),diverging(args.iid_cmap),plt.get_cmap(args.recurrence_cmap)]
    norms = [Normalize(-args.frequency_limit,args.frequency_limit,clip=True),Normalize(-args.iid_limit,args.iid_limit,clip=True),Normalize(0,5,clip=True)]
    for j,(_, (values,sizes)) in enumerate(cohorts):
        for i in range(3):
            depth = np.clip(np.floor(np.exp(radius*np.log(limits[i]+1))).astype(np.int32),1,limits[i])
            sector = np.minimum((theta*sizes[depth]).astype(np.int32),sizes[depth]-1)
            norm = norms[i]
            img = values[i,depth,sector]
            rgba = cmaps[i](norm(np.ma.masked_where(np.isnan(img),np.clip(img,norm.vmin,norm.vmax))))
            rgba[~inside,3] = 0
            imsave(work/f"field_{j}_{i}.png",rgba,origin="lower")
    # The gradient images use the exact same palette lookup as the data fields.
    for i,cmap in enumerate(cmaps):
        imsave(work/f"scale_{i}.png",cmap(np.tile(np.linspace(0,1,1024),(32,1))),origin="lower")
    args.fields_dir.mkdir(parents=True,exist_ok=True)
    for path in work.glob("*.png"):
        shutil.copy2(path,args.fields_dir/path.name)
    print(f"Copied 15 fields and 3 gradients to {args.fields_dir}. Compile tex/main2.tex for the figure.",flush=True)
