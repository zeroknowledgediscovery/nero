"""CSV-derived polar fields with PGFPlots vector layout and PDF output."""
from pathlib import Path
import shutil
import subprocess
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

def render_pgfplots(cohorts, args, run):
    """Use the same seeded pixel coordinates in every panel; only fields are raster."""
    work = run / "pgfplots"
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
    layout_pdf([name for name,_ in cohorts],limits,norms,work,args.out)


def layout_pdf(names, limits, norms, work, output, frequency_zoom=1.0):
    """Typeset an atlas from field rasters. Zoom is only for archived longer disks."""
    # PGFPlots owns all typography, vector guide rings, panel geometry and ticks.
    tex = [r"\documentclass[tikz,border=2pt]{standalone}",
           r"\usepackage{pgfplots}", r"\pgfplotsset{compat=1.18}",
           r"\begin{document}",r"\begin{tikzpicture}"]
    size, pitch, x0 = 3.65, 3.82, .80
    for j,name in enumerate(names):
        y = (len(names)-1-j)*pitch + 1.05
        tex.append(r"\node[font=\sffamily\small\bfseries,rotate=90] at (0.24,"+f"{y+size/2:.5f}"+r") {"+name+r"};")
        for i in range(3):
            xx = x0+i*4.43
            label = chr(65+3*j+i)
            tex.append(r"\begin{axis}[hide axis,scale only axis,clip=false,enlargelimits=false,anchor=south west,"+
                       f"at={{({xx:.5f}cm,{y:.5f}cm)}},width={size}cm,height={size}cm,xmin=-1,xmax=1,ymin=-1,ymax=1]")
            zoom = frequency_zoom if i == 0 else 1.0
            if zoom > 1:
                tex.append(r"\begin{scope}\clip (axis cs:0,0) circle[radius="+f"{size/2}cm"+"];")
            tex.append(r"\addplot graphics"+f"[xmin={-zoom},xmax={zoom},ymin={-zoom},ymax={zoom}] "+r"{"+f"field_{j}_{i}.png"+"};")
            if zoom > 1:
                tex.append(r"\end{scope}")
            for k in sorted(set(d for d in [1,5,10,25,50,75,100,limits[i]] if d<=limits[i])):
                q = np.log(k+1)/np.log(limits[i]+1)
                tex.append(r"\addplot[gray,opacity=.30,line width=.15pt,no marks,domain=0:360,samples=121] ({"+f"{q:.8f}"+r"*cos(x)},{"+f"{q:.8f}"+r"*sin(x)});")
            tex.append(r"\node[anchor=north west,font=\sffamily\small\bfseries,inner sep=1pt] at (rel axis cs:0,1) {"+label+"};")
            tex.append(r"\end{axis}")
    top = (len(names)-1)*pitch + 1.05 + size
    for i,title in enumerate(["Frequency enrichment","IID-adjusted enrichment","Sequence recurrence"]):
        xx=x0+i*4.43
        center = xx + size/2
        # Independent text boxes keep titles inside their own columns.
        tex.append(r"\node[anchor=south,inner sep=0pt,font=\sffamily\bfseries\fontsize{8}{9}\selectfont] at ("
                   +f"{center:.5f},{top+.39:.5f}"+r") {"+title+r"};")
        tex.append(r"\node[anchor=south,inner sep=0pt,font=\sffamily\scriptsize] at ("
                   +f"{center:.5f},{top+.06:.5f}"+r") {1--"+str(limits[i])+r" characters};")
        # Shared horizontal color scales, same limits for every cohort.
        if i<2:
            lo,hi=norms[i].vmin,norms[i].vmax
            ticks=",".join(f"{v:.6g}" for v in np.linspace(lo,hi,3))
            labels=""
            xlabel="bits/character"
        else:
            lo,hi=0,5
            ticks="0,2,5"
            labels=r",xticklabels={100\%,1\%,$\leq$0.001\%}"
            xlabel=r"Recurring occurrences"
        tex.append(r"\begin{axis}[scale only axis,anchor=south west,axis x line*=bottom,axis y line=none,ytick=\empty,enlargelimits=false,"+
                   f"at={{({xx:.5f}cm,.65cm)}},width={size}cm,height=.16cm,xmin={lo:.8g},xmax={hi:.8g},ymin=0,ymax=1,xtick={{{ticks}}}"+
                   labels+r",tick label style={font=\tiny},xticklabel style={rotate=0},tick align=outside,major tick length=1.5pt,xlabel={"+xlabel+r"},xlabel style={font=\scriptsize,yshift=1pt}]")
        tex.append(r"\addplot graphics[xmin="+f"{lo:.8g},xmax={hi:.8g}"+r",ymin=0,ymax=1] {"+f"scale_{i}.png"+"};")
        tex.append(r"\end{axis}")
    tex += [r"\end{tikzpicture}",r"\end{document}"]
    (work/"composite.tex").write_text("\n".join(tex)+"\n",encoding="utf-8")
    engine = shutil.which("pdflatex")
    if engine is None:
        raise RuntimeError(f"Install pdflatex with pgfplots and standalone; then compile {work/'composite.tex'} from its directory.")
    result = subprocess.run([engine,"-interaction=nonstopmode","-halt-on-error","composite.tex"],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (work/"compile.log").write_text(result.stdout)
    if result.returncode:
        raise RuntimeError(f"PGFPlots compilation failed; inspect {work/'compile.log'}")
    output.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(work/"composite.pdf",output)
    print(f"Saved {output}; TeX and field images in {work}",flush=True)
