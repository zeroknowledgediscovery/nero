#!/usr/bin/env python3
"""Randomly sample and compute five deep atlases and prepare the field images for main2.tex.

Rows: Gutenberg, GPT-5, arXiv, US public-domain, Gemini; columns: frequency, IID enrichment, recurrence.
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
from deep_atlas import build, normalize
from deep_atlas_pgfplots import render_fields

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
COHORTS = [("gutenberg", "Gutenberg"), ("gpt5", "GPT-5"), ("arxiv", "arXiv"), ("uspd", "US public domain"), ("gemini", "Gemini 2.5 Pro")]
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
    values = np.full((3, depth + 1, bins), np.nan)
    sizes = np.ones(depth + 1, dtype=np.int32)
    for k, rows in rings.items():
        rows.sort(key=lambda r: int(r["sector"]))
        B = len(rows)
        if B != min(bins, int(rows[0]["union_size"])) or any(int(r["sectors"]) != B for r in rows) or [int(r["sector"]) for r in rows] != list(range(1, B + 1)):
            raise ValueError(f"{data}: inconsistent sectors at depth {k}")
        if sum(int(r["occurrences"]) for r in rows) != n_files * (window - k + 1):
            raise ValueError(f"{data}: incorrect occurrence total at depth {k}")
        sizes[k] = B
        values[0, k, :B] = [float(r["uniform"]) for r in rows]
        values[1, k, :B] = [float(r["iid"]) for r in rows]
        rec = np.array([float(r["recurrence"]) for r in rows])
        if not np.all(np.isfinite(rec) & (rec >= 0) & (rec <= 1)):
            raise ValueError(f"{data}: invalid recurrence at depth {k}")
        values[2, k, :B] = -np.log10(np.maximum(rec, 1e-5))
    values[1, 1, :sizes[1]] = 0.0
    return values, sizes

def corpus_files(args, cohort):
    """Discover source files in one corpus root, without a fixed manifest."""
    patterns = {"gutenberg": "Guten_index*.txt",
                "arxiv": "PAPERS_*.txt",
                "gpt5": "gpt_five*.txt", "uspd": "*.txt", "gemini": "*.txt"}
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
    elif cohort == "gemini":
        candidates = sorted(p for p in (REPO / "api_data_collection/generated_txt").glob("*gemini*") if p.is_dir() and "2.5" in p.name.lower() and "pro" in p.name.lower())
        if os.environ.get("NERO_GEMINI_DIR"):
            candidates.insert(0, Path(os.environ["NERO_GEMINI_DIR"]).expanduser())
    elif cohort == "uspd":
        candidates = [REPO / "entropy_calibration/lower_tail/runs/replacement_v1/recovered/uspd"]
        if os.environ.get("NERO_USPD_DIR"):
            candidates.insert(0,Path(os.environ["NERO_USPD_DIR"]).expanduser())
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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--table-data",type=Path,default=Path(os.environ.get("NERO_TABLE_DATA",str(DEFAULT_TABLE))),help="Local folder containing gutenberg/ and arxiv_entropy/")
    p.add_argument("--gutenberg-dir",type=Path,help="Override Gutenberg text directory")
    p.add_argument("--gpt5-dir",type=Path,help="Override GPT-5 text directory")
    p.add_argument("--arxiv-dir",type=Path,help="Override arXiv text directory")
    p.add_argument("--gemini-dir",type=Path,help="Gemini 2.5 Pro text directory")
    p.add_argument("--uspd-dir",type=Path,help="Recovered US public-domain raw text directory")
    p.add_argument("--n-files","--n",type=int,default=5,help="Random eligible files per cohort")
    p.add_argument("--data-root",type=Path,default=HERE/"runs",help="Parent for a new unique run directory (never reused)")
    p.add_argument("--render-only",type=Path,help="Existing run directory; validate saved CSVs and render without corpus access")
    p.add_argument("--fields-dir",type=Path,default=REPO/"tex"/"Figures"/"Atlas",help="PNG inputs to the inline Figure 1 layout")
    p.add_argument("--depth",type=int,default=100)
    p.add_argument("--frequency-depth",type=int,default=10, help="Maximum length filling the first disk, independent of saved run settings (default 10)")
    p.add_argument("--bins",type=int,default=512)
    p.add_argument("--window",type=int,default=80000)
    p.add_argument("--pixels",type=int,default=1600)
    p.add_argument("--iid-limit",type=float,default=.25,help="Shared IID color limit (bits/character)")
    p.add_argument("--frequency-limit",type=float,default=.25)
    p.add_argument("--frequency-cmap",default="RdBu_r")
    p.add_argument("--iid-cmap",default="PuOr_r")
    p.add_argument("--recurrence-cmap",default="viridis_r")
    p.add_argument("--seed",type=int,default=42)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--stochastic",dest="stochastic",action="store_true")
    modes.add_argument("--regular-grid",dest="stochastic",action="store_false")
    p.set_defaults(stochastic=True)
    a=p.parse_args()
    if a.render_only is not None:
        source = a.render_only.expanduser().resolve()
        meta = json.loads((source / "selection.json").read_text())
        for key in ("n_files", "depth", "bins", "window", "seed"):
            setattr(a, key, meta[key])
    if a.seed<0 or a.n_files<1 or not 1<=a.depth<=a.window or a.bins<1 or a.pixels<100 or not np.isfinite(a.iid_limit) or a.iid_limit<=0:
        p.error("invalid depth, window, bins, pixels or IID limit")
    if not np.isfinite(a.frequency_limit) or a.frequency_limit <= 0: p.error("--frequency-limit must be positive")
    if a.frequency_depth < 1: p.error("--frequency-depth must be positive")
    a.frequency_depth = min(a.frequency_depth, a.depth)
    print(f"Displayed lengths: frequency 1–{a.frequency_depth}, IID and recurrence 1–{a.depth}", flush=True)
    if a.fields_dir.resolve() == (REPO/"tex"/"Figures"/"Atlas").resolve() and (
        a.depth != 100 or a.frequency_depth != 10 or a.frequency_limit != .25 or a.iid_limit != .25):
        p.error("For custom ranges pass --fields-dir DIR and adjust the corresponding TeX labels.")
    if a.render_only is not None:
        cohorts = [(label, load_cohort(source / f"deep_{key}", a.depth, a.bins, a.window, a.n_files)) for key,label in COHORTS]
        render_dir = Path(tempfile.mkdtemp(prefix="render_", dir=source))
        settings = {key: getattr(a,key) for key in ("seed","depth","frequency_depth","pixels","stochastic","frequency_limit","iid_limit","frequency_cmap","iid_cmap","recurrence_cmap")}
        (render_dir / "render_settings.json").write_text(json.dumps(settings,indent=2)+"\n")
        render_fields(cohorts,a,render_dir)
        return
    # Independent deterministic random stream per cohort. All selections are
    # completed before computation, so missing inputs fail early.
    streams = np.random.SeedSequence(a.seed).spawn(len(COHORTS))
    selections = {key: sample_cohort(a, key, random.Random(int(stream.generate_state(1)[0])))
                  for (key, _), stream in zip(COHORTS, streams)}
    a.data_root.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=f"n{a.n_files}_L{a.depth}_seed{a.seed}_", dir=a.data_root))
    manifest = {"seed": a.seed, "n_files": a.n_files, "depth": a.depth,
                "frequency_depth": min(a.frequency_depth,a.depth), "bins": a.bins, "window": a.window, "selection": "random without replacement among readable eligible files",
                "cohorts": selections}
    (run / "selection.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Fresh run directory: {run}", flush=True)
    cohorts = [(label, compute_cohort(a, run, key, selections[key])) for key,label in COHORTS]
    render_fields(cohorts,a,run)
    print(f"Selection and sector statistics: {run}", flush=True)

if __name__=="__main__":
    main()
