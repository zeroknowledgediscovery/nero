# Exploratory polar atlases

This folder is separate from the manuscript. The previously committed sector statistics are intentionally retained one directory above to avoid duplicating data or breaking earlier paths.

From the repository root:

```sh
python3 -m pip install numpy matplotlib
python3 visualization/polar_atlas/english_polar_cohort15.py --out visualization/polar_atlas/output
python3 visualization/polar_atlas/english_polar_delta.py --out visualization/polar_atlas/output/english_polar_delta.png
```

Input tables: ../english_polar_cohort15.csv (15 documents), ../english_polar_cohort15_manifest.json (provenance), ../english_polar_pilot.csv (original pair). The scripts reproduce the figures from these archived numerical tables without requiring raw text or NERO binaries.

**Geometry and color semantics.** Block length l occupies the full half-open annulus [ln(l), ln(l+1)), including radius zero for l=1. The IID-relative single-character field is identically zero by definition, including its cohort contrasts. The frequency field is generally nonzero there. Neutral values are light gray (#d4d4d4), undefined values are pale ochre (#f2d8a7), and the exterior is transparent on a white figure background. Signed infinite enrichment contrasts saturate at the relevant endpoint, not at zero. No empty central disk is inserted. The mean color limits default to ±0.6 and contrasts to ±0.25 bits/character. 

**Interpretation.** The 15-document convenience sample averages empirical probabilities and document-specific conditional IID references before the log transform, with five documents per cohort and 80,000 normalized characters per document. All cohorts share the same observed-union sector bins at each length. Coordinates vary by length and are not a fixed prefix hierarchy. This is a descriptive experiment; genre confounding and sampling variation prevent inference about authorship or entropy rate. Earlier scripts at ../ are preserved unchanged for historical reproducibility.

Run the lightweight geometry/color checks:
```sh
python3 visualization/polar_atlas/test_atlas_style.py
```

## Four-cohort deep composite (depth 100, portrait PDF)

From the repository root:

```sh
python3 visualization/polar_atlas/deep_atlas_composite.py --n-files 5 --seed 42
```

Every invocation discovers existing Gutenberg, GPT-5, arXiv and recovered US public-domain texts, randomly samples the requested number per cohort without replacement, and computes all four sets of sector statistics from scratch. No prior sector tables or fixed document manifest are required. Eligible files must have at least 80,000 normalized characters by default; the first 80,000 are used. Same seed and unchanged eligible corpus reproduce the selection. Files that are too short or unreadable are skipped. There is no arXiv date filter.

GPT-5 files are discovered under api_data_collection/generated_txt/api_gpt5.0/. Local Dropbox roots are detected automatically; override with --table-data or NERO_TABLE_DATA if needed. US-PD defaults to entropy_calibration/lower_tail/runs/replacement_v1/recovered/uspd/ (verified recovered corpus); override with --uspd-dir or NERO_USPD_DIR. Individual other corpus roots: --gutenberg-dir, --gpt5-dir, --arxiv-dir. Filename patterns are Guten_index*.txt, gpt_five*.txt, PAPERS_*.txt and *.txt in the dedicated US-PD root.

Each invocation writes a unique directory under runs/ with selection.json (source paths, normalized-window SHA-256 hashes, seed, parameters), four freshly computed sets of sector CSVs and summaries, and a pgfplots/ folder containing eight field images, two palette gradients, composite.tex and compiled composite.pdf. The default figure is output/deep100_composite.pdf (overwritten on successful runs); use --out to retain distinct PDFs. Existing cached cohorts are neither read nor modified. To recompile the TeX without rerunning statistics, enter the generated pgfplots folder and run pdflatex -interaction=nonstopmode -halt-on-error composite.tex.

Requires numpy, matplotlib, pdflatex, PGFPlots and standalone. The portrait figure has four cohort rows and two metric columns, A–H panel labels, no overall title. PGFPlots places the CSV-derived high-resolution raster fields via addplot graphics; labels, colorbar ticks and radial guides are vector elements. This hybrid avoids hundreds of thousands of TeX sector paths; it is not a fully vector rendering or a direct CSV-to-TeX patch plot. Default 1600 x 1600 raster pixels per panel (change --pixels), shared violet–gray–orange IID scale ±0.25 bits/character, shared logarithmic recurrence scale, stratified stochastic pixel coordinates (seed 42; --regular-grid disables jitter). Each cohort retains its own observed-union ranks; angular differences are not matched sequence contrasts. For finer IID contrast use --iid-limit 0.15; use 0.55 for less clipping. The underlying IID computation uses document-pair prefix arrays and may require substantial memory at large --n-files.
