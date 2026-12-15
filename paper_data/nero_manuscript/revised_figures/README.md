# Revised manuscript figures
Run `bash build.sh` to build three standalone PGFPlots vector PDFs from committed CSVs. These are the approved three-figure layout; the prior combined_figures directory is preserved.
Figure 1: original binary adaptive-anchor rates/curves and offset diagnostic, new 240-document lowest-letter counts.
Figure 2: strict Q02 archive_variable_shared scores (7978 documents) and pilot_q02_scores.csv (240 balanced passages). Thick and thin intervals show distribution quantiles, not confidence intervals.
Figure 3: common pooled OOF AUCs; GPT-5 held-out OOF AUC and 95% group-bootstrap intervals; harmonized five-arm translation scores and paired cross-language ratio correlations, 95% source-pair bootstrap intervals (2000 repetitions, same resampled units across crop seeds). See handoff for exact archived paths and audit. Pooled intervals are optional until generated from the full local prediction archive using entropy_calibration/lower_tail/bootstrap_pooled_figure.py with --out data/pooled_ci.csv (absolute or correctly rooted path). No placeholder confidence intervals.

## Compact two-figure layout
The active manuscript now uses figure1.pdf and figure2_compact.pdf. The latter combines former Figures 2 and 3; all plotting CSVs and the earlier standalone sources are preserved. The balanced-passage distribution summary is now Supplementary Table S1. Run bash build.sh (or bash tex/build_main2.sh from repository root).
