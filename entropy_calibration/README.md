# NERO calibration and English synchronization

This folder is a standalone manuscript add-on, not a revision to the existing NERO draft or its notebooks. The two experiments answer different questions:

1. **Known-rate calibration:** compare the held-out NERO estimate to an analytic rate under a frozen selection rule, with missing estimates counted as misses. Five generators × 12 paths × two lengths. See [synthetic/README.md](synthetic/README.md).
2. **English synchronization:** compare all 26 letter anchors on the same 50 length-controlled, archived documents. The manifest balances source categories for coverage, not genre for authorship inference. See [english/README.md](english/README.md). The text corpus has no known true entropy rate.

## Read or integrate

- `section.tex`: importable manuscript section, including the entropy-rate derivations, synchronization theory, protocol, results, and captions.
- `standalone.tex`: compile the section and both tracked PGFPlots figures by themselves.
- `figures/fig_known_rates.tex`: common-bin histogram of held-out signed normalized error. The separate benchmark tolerance uses absolute bits/symbol.
- `figures/fig_english_q.tex`: paired, all-letter difference-from-`q` heat map; incomplete profiles are shown explicitly.
- `references.bib`: the Fractal-net preprint with its separately hosted supplementary theory and the related arXiv PFSA treatment. They are different references.

From this folder, run:

```bash
python3 make_figures.py
latexmk -pdf -interaction=nonstopmode -halt-on-error standalone.tex
```

Figure sources and numeric macros are generated from the committed CSVs; TeX does not run Python. Use PGFPlots ≥1.18 with the `groupplots` library, plus `amsmath`, `amssymb`, `graphicx`, and `hyperref` for the documented build. To import the section into the current draft from another directory, set `\newcommand{\NeroCalibrationPath}{../entropy_calibration/}` (include the trailing slash), then `\input{../entropy_calibration/section.tex}`. Add the references to the paper's bibliography and the necessary figure packages to its preamble. Set the relative path from the directory in which LaTeX is invoked.

## Re-run from data

- Synthetic: the folder supplies a compressed fixture covering all five generators and hashes for all 360 deterministic input blocks. The full dataset is regenerated locally rather than checked in as a large archive. The held-out estimates, support counts, and protocol are in `synthetic/results/`.
- English: the source manifest pins source URLs or repository revision and each exact normalized window's SHA-256. Follow the corpus staging steps in `english/README.md`. Third-party raw documents are fetched from their original hosts rather than copied here.

Both experiments use the published Linux x86-64 `bin/nero_new` (SHA-256 `9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486`). The reproducibility scripts limit each NERO process to one OpenMP thread, use uncropped input, and preserve cutoff order. These are calibration/robustness experiments; they do not replace the NERO detector analysis.
