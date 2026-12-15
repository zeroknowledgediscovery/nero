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
python3 visualization/polar_atlas/deep_atlas_composite.py
```

The manifest selects the same five Gutenberg, GPT-5 and arXiv texts as the 15-document pilot. The script reuses complete matching caches in deep_gutenberg/, deep_gpt5/, deep_arxiv/ and computes missing caches from raw inputs. GPT-5 files resolve relative to the repository. Local Dropbox roots are detected automatically; override with --table-data or NERO_TABLE_DATA if needed. For example, --table-data "$HOME/Dropbox/ZED/Research/recogai_new/nero/nero-data/table_data". Use a fresh --data-root to recompute or change the analysis depth/window/bins. Default figure: output/deep100_composite.png, 300 dpi, 2 rows x 3 columns, no overall title. Shared IID scale ±0.55 bits/character and shared logarithmic recurrence scale. Default stratified stochastic pixels (seed 42); --regular-grid disables jitter. Each column has its own observed-union lexicographic ranks; aligned angular differences must not be interpreted as matched sequence contrasts. For finer IID contrast, pass --iid-limit 0.25. --out accepts PNG, PDF or SVG extensions.
