# Exploratory polar atlases

The five-cohort composite below supplies manuscript Figure 1. The previously committed sector statistics are intentionally retained one directory above to avoid duplicating data or breaking earlier paths.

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

## Manuscript Figure 1 and TikZ externalization

All three PGFPlots pictures are inline in tex/main2.tex. Figure 1 reads 15 polar field images and three horizontal gradients from tex/Figures/Atlas/. The field images packaged with this revision come from the archived 50/100/100 atlas. The first column was limited to lengths 1–10 at normalized radius log(11)/log(51). A fresh run samples lengths 1–10 directly. Labels, guide rings, positioning and axes are editable in the manuscript.

Run `bash tex/build_main2.sh` from the repository root. With `\tikzXtrue` the build uses shell escape and writes nero-fig1.pdf, nero-fig2.pdf and nero-figS1.pdf to tex/Figures/External/. It checks for updated input images, CSVs and TeX. When building manually after a data or macro change, remove the affected .md5 file to refresh that picture.

With those PDFs available, uncomment `\tikzXfalse` below `\tikzXtrue` and run `cd tex && latexmk -pdf main2.tex` without shell escape. To reuse a figure in another manuscript, copy the required PDF from Figures/External/ and use `\includegraphics[width=\linewidth]{Figures/External/nero-fig1.pdf}`. For editable Figure 1 copy the full figure environment, externalization preamble and Figures/Atlas/ inputs.

To replace the polar inputs while preserving a sampled cohort, run `bash visualization/polar_atlas/figure1.sh /path/to/run` using a depth-100 selection.json and five deep_* folders. Omit the directory for a fresh sample of 10 eligible documents per cohort (seed 42, 80,000 characters, 512 sectors). Python writes PNGs only. Rebuild the manuscript with the switch true after regenerating fields. The Python entry point deep_atlas_composite.py accepts --fields-dir for custom inputs to alternate layouts. If changing the depth or color limits, update the TeX labels and rings accordingly.

Dependencies include Python 3, NumPy and Matplotlib for new rasters, and TeX Live with latexmk, pdfLaTeX, PGFPlots and TikZ for the paper.
