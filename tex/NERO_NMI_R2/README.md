# NERO — NMI revision 2 (2026-12-11)

Main source: NERO_NMI_R2.tex. This is a new, standalone manuscript based on the June 5 NMI draft in Dropbox (post-PNAS Nexus), not the old PNAS main.tex. The historical manuscripts are unchanged. Informal brainstorming appended after the old end-document is not evidence. Author declarations are carried over and should be confirmed before submission.

## Build

From the repository root, run

```bash
bash tex/NERO_NMI_R2/figure1/build_figure1.sh
bash tex/NERO_NMI_R2/figure2/build_figure2.sh
bash tex/NERO_NMI_R2/figure3/build_figure3.sh
cd tex/NERO_NMI_R2
latexmk -lualatex -interaction=nonstopmode -halt-on-error NERO_NMI_R2.tex
```

The manuscript includes the three locally built standalone PDFs. Keep the repository layout. The same PDF includes Supplementary Figures S1–S3 (inline PGFPlots), Tables S1–S3 and detector methods after the references. Figure 2 reports all archive cohorts and the standardized prefixes. Figure 3 shows US-PD random windows and paired fiction, including separate theme means. pdfLaTeX with sufficient memory also works.

## Data provenance

- Base analysis: notebooks/results012/test_predictions.csv (4179 rows; recomputed tied-score empirical paired ROC, exact AUC agreement, cohort quantiles and paired corpus/generator AUCs); coverage.csv, model_metrics.csv, paired_auc_differences.csv copied as-is.
- Figure 1 uses entropy_calibration/expanded/compression_reference/summary.csv (packed gzip and XZ, NERO with word length caps 5 and 10). Recovery includes all 500 paths per length. MAE and medians use scored paths. To reproduce the additional 491-block comparison, run run_compression.py in entropy_calibration/expanded/ and join runs/compression/validation.csv with runs/synthetic/validation.csv by process, seed and symbols_per_block. At one million symbols keep only keys scored by all four methods and average absolute_error per method.
- Supplementary Table S1 is built from runs/english_eight/letter_results.csv under entropy_calibration/expanded/. The script checks document IDs across letters. Figure 1 and this table use frozen scores with no estimator calls. The earlier expanded calibration PDF in the runs directory is retained as an experimental record.
- Figures 2 and 3 use the source tables and frozen scores described in their own READMEs. For theme means and sign counts group figure3/inputs/matched_q_scores.csv by panel and theme and subtract ai_q from human_q within each row. No additional fits.
- Topic and genre CSVs copied from entropy_calibration/english. gpt5_topic.csv is the GPT-5 subset of heldout_topic_auc.csv (excluding pooled row).
- Geometry: notebooks/results013/pilot_geometry.json. ROC hull, fixed generator-holdout and feature ablation summary CSVs transcribed from handoff.md (six-decimal values); not newly fitted. Exact hull is descriptive. No use of old 0.989 result as current performance.
- Source revision used: 2d22faf9be13468259096a6722309069152cd137. Notebook 012 run: 09869ffb9937f04cd24f620b5c2cda0dd46e36b7; pilot calibration: 5862ac5c7a731cdf4f09b6c85390fb1859c3912a. Topic analysis: 3a6282dd7a4d83329045f5614d8cbe1f53fdfd18.

## Outstanding

Verify historic input settings, model/checkpoint provenance, author disclosures, full notebook 013, and independent matched-genre/prompt validation. No temperature, coherence or frontier-capacity result is invented. The older supplementary methods are not imported wholesale because their old assumptions and cohorts conflict with the new evaluation; relevant PFSA derivation is integrated in calibration.tex. Add audited historical theory where warranted.
