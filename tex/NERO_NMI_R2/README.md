# NERO — NMI revision 2 (2026-12-10)

Main source: NERO_NMI_R2.tex. This is a new, standalone manuscript based on the June 5 NMI draft in Dropbox (post-PNAS Nexus), not the old PNAS main.tex. The historical manuscripts are unchanged. Informal brainstorming appended after the old end-document is not evidence. Author declarations are carried over and should be confirmed before submission.

## Build

From this directory: `latexmk -lualatex -interaction=nonstopmode -halt-on-error NERO_NMI_R2.tex` (or `latexmk -pdf` if the TeX memory limit permits the full ROC tables). Requires PGFPlots 1.18, groupplots, natbib, lineno and standard article packages. All six figures use PGFPlots reading CSV tables, with no external raster or vector figure inclusion. The calibration section is copied from entropy_calibration/section.tex with local paths and section levels adapted. Its heat-map missingness/negative-dot annotations are retained from the frozen generated figure; the matrix values are read from CSV. All plotted empirical series use CSV input. The ROC diagonal is analytic.

## Data provenance

- Base analysis: notebooks/results012/test_predictions.csv (4179 rows; recomputed tied-score empirical paired ROC, exact AUC agreement, cohort quantiles and paired corpus/generator AUCs); coverage.csv, model_metrics.csv, paired_auc_differences.csv copied as-is.
- Calibration: entropy_calibration/figures/fig_known_rates.tex and fig_english_q.tex (generated from synthetic/results/validation.csv and english/letter_results.csv.gz by entropy_calibration/make_figures.py). Extracted numerical coordinate tables verbatim into data/known_hist_*.csv and data/q_matrix_*.csv, preserving the source figure support annotations. Macros copied from the frozen figure directory. Calibration summary copied from synthetic/results/summary.csv.
- Topic and genre CSVs copied from entropy_calibration/english. gpt5_topic.csv is the GPT-5 subset of heldout_topic_auc.csv (excluding pooled row).
- Geometry: notebooks/results013/pilot_geometry.json. ROC hull, fixed generator-holdout and feature ablation summary CSVs transcribed from handoff.md (six-decimal values); not newly fitted. Exact hull is descriptive. No use of old 0.989 result as current performance.
- Source revision used: 2d22faf9be13468259096a6722309069152cd137. Notebook 012 run: 09869ffb9937f04cd24f620b5c2cda0dd46e36b7; calibration: 5862ac5c7a731cdf4f09b6c85390fb1859c3912a. Topic analysis: 3a6282dd7a4d83329045f5614d8cbe1f53fdfd18.

## Outstanding

Compile and visually inspect PDF in lab; remote GitHub connector cannot invoke TeX on the checkout. Verify historic input settings, model/checkpoint provenance, author disclosures, full notebook 013, and independent matched-genre/prompt validation. No temperature, coherence or frontier-capacity result is invented. The older supplementary methods are not imported wholesale because their old assumptions and cohorts conflict with the new evaluation; relevant PFSA derivation is integrated in calibration.tex. Add audited historical theory where warranted.
