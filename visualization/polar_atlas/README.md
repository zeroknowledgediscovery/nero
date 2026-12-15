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

## Three-cohort deep composite (depth 100)

From the repository root:

```sh
python3 visualization/polar_atlas/deep_atlas_composite.py --n-files 5 --seed 42
```

Every invocation discovers existing Gutenberg, GPT-5 and arXiv text files, randomly samples the requested number per cohort without replacement, and computes all three sets of sector statistics from scratch. No prior sector tables or fixed document manifest are required. Eligible files must have at least 80,000 normalized characters by default; the first 80,000 are used. Sampling is reproducible with the same seed and corpus contents. Files that are too short or unreadable are skipped. There is no arXiv date filter.

GPT-5 files are discovered in api_data_collection/generated_txt/api_gpt5.0/ relative to the repository. Local Dropbox roots are detected automatically; override with --table-data or NERO_TABLE_DATA if needed. Individual corpus roots can be supplied with --gutenberg-dir, --gpt5-dir and --arxiv-dir. The filename patterns are Guten_index*.txt, gpt_five*.txt and PAPERS_*.txt, respectively.

Each invocation writes a unique subdirectory under runs/ containing selection.json (paths, normalized-window SHA-256 hashes, seed and parameters), the three freshly computed sets of sector CSVs, and their summaries. Set --data-root to change this parent. The default figure is output/deep100_composite.png (overwritten on each successful run); use --out to retain distinct figures. Existing deep_gutenberg/, deep_gpt5/ and deep_arxiv/ directories are neither used nor modified.

Default figure: 300 dpi, 2 rows x 3 columns, no overall title. Shared vivid violet–gray–orange IID scale ±0.25 bits/character (violet: depletion, orange: enrichment, gray: zero) and shared logarithmic recurrence scale. Default stratified stochastic pixels (seed 42); --regular-grid disables jitter. Each column has its own observed-union lexicographic ranks; aligned angular differences must not be interpreted as matched sequence contrasts. For finer IID contrast, pass --iid-limit 0.15; for less clipping, use --iid-limit 0.55. --out accepts PNG, PDF or SVG extensions. The current IID computation uses document-pair prefix arrays and may require substantial memory for large --n-files.
