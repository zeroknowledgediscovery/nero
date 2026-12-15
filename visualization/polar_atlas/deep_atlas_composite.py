#!/usr/bin/env python3
"""Randomly sample and compute three deep atlases and render a single six-panel figure.

Rows: IID-adjusted enrichment, recurrence. Columns: Gutenberg, GPT-5, arXiv.
Each cohort has its own observed-support rank space; not a differential atlas.
"""
import argparse
import csv
import json
import os
import hashlib
import random
from pathlib import Path
import tempfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Circle
from deep_atlas import build, normalize
from deep_atlas_bc import striking_iid_cmap

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
COHORTS = [("gutenberg", "Gutenberg"), ("gpt5", "GPT-5"), ("arxiv", "arXiv")]
DEFAULT_TABLE = Path.home() / "Dropbox/ZED/Research/recogai_new/nero/nero-data/table_data"
LEGACY_TABLE = Path("/ZED/Research/recogai_new/nero/nero-data/table_data")

def load_cohort(data, depth, bins, window, n_files):
    """Validate freshly computed sector tables before rendering."""
    meta = json.loads((data / "summary.json").read_text())
    if meta["depth"] != depth or meta["max_sectors"] != bins:
        raise ValueError(f"{data}: computed depth/bins differ")
    n = meta.get("window")
    if n is None:
        windows = {d["normalized_window"] for d in meta["documents"]}
        n = next(iter(windows)) if len(windows) == 1 else None
    if n != window or len(meta["documents"]) != n_files:
        raise ValueError(f"{data}: expected {n_files} documents with window {window}")
    rings = {}
    for path in sorted(data.glob("sectors_*.csv")):
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                rings.setdefault(int(row["length"]), []).append(row)
    if sorted(rings) != list(range(1, depth + 1)):
        raise ValueError(f"{data}: incomplete or unexpected depths")
    values = np.full((2, depth + 1, bins), np.nan)
    sizes = np.ones(depth + 1, dtype=np.int32)
    for k, rows in rings.items():
        rows.sort(key=lambda r: int(r["sector"]))
        B = len(rows)
        if B != min(bins, int(rows[0]["union_size"])) or any(int(r["sectors"]) != B for r in rows) or [int(r["sector"]) for r in rows] != list(range(1, B + 1)):
            raise ValueError(f"{data}: inconsistent sectors at depth {k}")
        if sum(int(r["occurrences"]) for r in rows) != n_files * (window - k + 1):
            raise ValueError(f"{data}: incorrect occurrence total at depth {k}")
        sizes[k] = B
        values[0, k, :B] = [float(r["iid"]) for r in rows]
        rec = np.array([float(r["recurrence"]) for r in rows])
        if not np.all(np.isfinite(rec) & (rec >= 0) & (rec <= 1)):
            raise ValueError(f"{data}: invalid recurrence at depth {k}")
        values[1, k, :B] = -np.log10(np.maximum(rec, 1e-5))
    values[0, 1, :sizes[1]] = 0.0
    return values, sizes

def corpus_files(args, cohort):
    """Discover source files in one corpus root, without a fixed manifest."""
    patterns = {"gutenberg": "Guten_index*.txt",
                "arxiv": "PAPERS_*.txt",
                "gpt5": "gpt_five*.txt"}
    relatives = {"gutenberg": "gutenberg/human_generated_text",
                 "arxiv": "arxiv_entropy/papers"}
    explicit = getattr(args, cohort + "_dir")
    roots = [args.table_data.expanduser(), DEFAULT_TABLE,
             REPO.parent / "recogai_new/nero/nero-data/table_data",
             REPO / "nero-data/table_data", LEGACY_TABLE]
    if explicit is not None:
        candidates = [explicit.expanduser()]
    elif cohort == "gpt5":
        candidates = [REPO / "api_data_collection/generated_txt/api_gpt5.0"]
    else:
        candidates = [root / relatives[cohort] for root in roots]
    candidates = list(dict.fromkeys(candidates))
    for directory in candidates:
        files = sorted({p.resolve() for p in directory.glob(patterns[cohort]) if p.is_file()})
        if files:
            print(f"{cohort}: discovered {len(files)} files in {directory}", flush=True)
            return files, directory
    raise FileNotFoundError(f"{cohort}: no {patterns[cohort]} files found; checked: " + ", ".join(map(str,candidates)))

def sample_cohort(args, cohort, rng):
    files, directory = corpus_files(args, cohort)
    # A random permutation followed by eligibility filtering yields a uniform
    # sample without replacement among files with enough normalized characters.
    rng.shuffle(files)
    selected, rejected = [], []
    for p in files:
        try:
            text = normalize(p.read_text(encoding="utf-8", errors="replace"))
        except OSError as e:
            rejected.append({"path": str(p), "reason": str(e)})
            continue
        if len(text) < args.window:
            rejected.append({"path": str(p), "reason": "short", "normalized_length": len(text)})
            continue
        window = text[:args.window]
        selected.append({"path": str(p), "normalized_length": len(text),
                         "window_sha256": hashlib.sha256(window.encode("ascii")).hexdigest()})
        print(f"  selected {len(selected)}/{args.n_files}: {p.name}", flush=True)
        if len(selected) == args.n_files:
            break
    if len(selected) != args.n_files:
        raise ValueError(f"{cohort}: only {len(selected)} eligible files among {len(files)}; requested {args.n_files}. Reduce --n-files or --window, or supply a larger corpus.")
    return {"source_dir": str(directory), "candidate_count": len(files),
            "selected": selected, "rejected_during_sampling": rejected}

def compute_cohort(args, run, cohort, selection):
    data = run / f"deep_{cohort}"
    paths = [Path(d["path"]) for d in selection["selected"]]
    print(f"Computing {cohort}: {len(paths)} files, depth {args.depth}", flush=True)
    build(paths, data, args.depth, args.bins, args.window)
    return load_cohort(data, args.depth, args.bins, args.window, args.n_files)

def render(cohorts, args):
    R = np.log(args.depth + 1)
    x = (np.arange(args.pixels) + .5) * (2 * R / args.pixels) - R
    X, Y = np.meshgrid(x, x)
    if args.stochastic:
        rng = np.random.default_rng(args.seed)
        step = 2 * R / args.pixels
        X += (rng.random(X.shape) - .5) * step
        Y += (rng.random(Y.shape) - .5) * step
    rad = np.hypot(X, Y)
    theta = np.mod(np.arctan2(X, Y), 2*np.pi) / (2*np.pi)
    inside = rad < R
    depth = np.clip(np.floor(np.exp(rad)).astype(np.int32), 1, args.depth)
    del X, Y, rad
    cmaps = [striking_iid_cmap(), plt.get_cmap("viridis_r")]
    norms = [Normalize(-args.iid_limit, args.iid_limit, clip=True), Normalize(0, 5, clip=True)]
    fig = plt.figure(figsize=(10.8, 7.1), facecolor="white")
    gs = fig.add_gridspec(2, 4, width_ratios=[1,1,1,.045], left=.085,right=.885,top=.94,bottom=.035,wspace=.085,hspace=.07)
    axes = [[fig.add_subplot(gs[i,j]) for j in range(3)] for i in range(2)]
    for j, (name, (values, sizes)) in enumerate(cohorts):
        sector = np.minimum((theta*sizes[depth]).astype(np.int32), sizes[depth]-1)
        for i in range(2):
            ax = axes[i][j]
            img = values[i, depth, sector]
            norm = norms[i]
            rgba = cmaps[i](norm(np.ma.masked_where(np.isnan(img), np.clip(img, norm.vmin, norm.vmax))))
            rgba[~inside,3] = 0
            ax.imshow(rgba, extent=(-R,R,-R,R), origin="lower", interpolation="nearest")
            for k in sorted(set(d for d in [1,5,10,25,50,75,100,args.depth] if d<=args.depth)):
                ax.add_patch(Circle((0,0), np.log(k+1), fill=False, edgecolor="#777777", linewidth=.4, alpha=.5))
            ax.set_axis_off()
            ax.text(.015,.985,chr(65+i*3+j),transform=ax.transAxes,ha="left",va="top",fontsize=13,fontweight="bold")
            if i==0:
                ax.set_title(name, fontsize=14, fontweight="bold", pad=5)
    fig.text(.022,.725,"IID-adjusted enrichment",rotation=90,ha="center",va="center",fontsize=11,fontweight="bold")
    fig.text(.022,.255,"Sequence recurrence",rotation=90,ha="center",va="center",fontsize=11,fontweight="bold")
    for i in range(2):
        cax = fig.add_subplot(gs[i,3])
        cb = fig.colorbar(ScalarMappable(norm=norms[i],cmap=cmaps[i]), cax=cax, extend="both" if i==0 else "neither")
        cb.ax.tick_params(labelsize=9,length=2)
        if i==0:
            cb.set_ticks([-args.iid_limit,-args.iid_limit/2,0,args.iid_limit/2,args.iid_limit])
            cb.set_label("bits/character", fontsize=10)
        else:
            cb.set_ticks([0,1,2,3,4,5],labels=["100%","10%","1%","0.1%","0.01%","≤0.001%"])
            cb.set_label("Recurring occurrences",fontsize=10)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.out,dpi=args.dpi,bbox_inches="tight",pad_inches=.04,facecolor="white")
    plt.close(fig)
    print(f"Saved {args.out}",flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--table-data",type=Path,default=Path(os.environ.get("NERO_TABLE_DATA",str(DEFAULT_TABLE))),help="Local folder containing gutenberg/ and arxiv_entropy/")
    p.add_argument("--gutenberg-dir",type=Path,help="Override Gutenberg text directory")
    p.add_argument("--gpt5-dir",type=Path,help="Override GPT-5 text directory")
    p.add_argument("--arxiv-dir",type=Path,help="Override arXiv text directory")
    p.add_argument("--n-files","--n",type=int,default=5,help="Random eligible files per cohort")
    p.add_argument("--data-root",type=Path,default=HERE/"runs",help="Parent for a new unique run directory (never reused)")
    p.add_argument("--out",type=Path,default=HERE/"output"/"deep100_composite.png")
    p.add_argument("--depth",type=int,default=100)
    p.add_argument("--bins",type=int,default=512)
    p.add_argument("--window",type=int,default=80000)
    p.add_argument("--pixels",type=int,default=1600)
    p.add_argument("--iid-limit",type=float,default=.25,help="Shared violet-orange IID color limit (bits/character)")
    p.add_argument("--dpi",type=int,default=300)
    p.add_argument("--seed",type=int,default=42)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--stochastic",dest="stochastic",action="store_true")
    modes.add_argument("--regular-grid",dest="stochastic",action="store_false")
    p.set_defaults(stochastic=True)
    a=p.parse_args()
    if a.seed<0 or a.n_files<1 or not 1<=a.depth<=a.window or a.bins<1 or a.pixels<100 or a.dpi<1 or not np.isfinite(a.iid_limit) or a.iid_limit<=0:
        p.error("invalid depth, window, bins, pixels, dpi or IID limit")
    # Independent deterministic random stream per cohort. All selections are
    # completed before computation, so missing inputs fail early.
    streams = np.random.SeedSequence(a.seed).spawn(len(COHORTS))
    selections = {key: sample_cohort(a, key, random.Random(int(stream.generate_state(1)[0])))
                  for (key, _), stream in zip(COHORTS, streams)}
    a.data_root.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=f"n{a.n_files}_L{a.depth}_seed{a.seed}_", dir=a.data_root))
    manifest = {"seed": a.seed, "n_files": a.n_files, "depth": a.depth,
                "bins": a.bins, "window": a.window, "selection": "random without replacement among readable eligible files",
                "cohorts": selections}
    (run / "selection.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Fresh run directory: {run}", flush=True)
    cohorts = [(label, compute_cohort(a, run, key, selections[key])) for key,label in COHORTS]
    render(cohorts,a)
    print(f"Selection and sector statistics: {run}", flush=True)

if __name__=="__main__":
    main()
