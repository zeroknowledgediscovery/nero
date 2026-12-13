# NERO Figure 2 — descriptive entropy-rate signature

From the NERO repository root:

```bash
bash paper_data/nero_manuscript/figure2/build_figure2.sh
```

The script rebuilds the CSVs and writes `figure2.pdf` in this directory.
It needs Python 3 and a local LaTeX installation with standalone, PGFPlots and
optional Latin Modern fonts. No internet, API keys, raw text, model generation, or NERO runs
are required. To regenerate the tables without LaTeX, run
`python3 paper_data/nero_manuscript/figure2/regenerate_summaries.py` from the repo root.
With the committed plot tables already present, you can also run
`pdflatex -interaction=nonstopmode -halt-on-error figure2.tex` in this directory.

## Data provenance and interpretation

* Panel a: 8,357 eligible archived records from `notebooks/results012/document_eligibility.csv` (5,465 human, 2,892 AI); median of positive finite values in the 41-component `rates` arrays from all 13 tables in `notebooks/results012/source_files.csv`. Every eligible row matched its archived source; all 4,179 test predictions in `notebooks/results012/test_predictions.csv` matched the negative recomputed median to tolerance 1e-8. **Do not use the scalar `entropy_rate` column in the archive; it does not match the median-nonzero definition.** Histogram counts for all 8,357 records are included; panel a focuses on 0–1.5 bits/symbol, excluding 158 human and zero AI records at or above 1.5 (denominators remain the full class sizes). The full histogram extends to 3.85.
* Panel b: all 13 archived source cohorts, including the single remaining legacy Gutenberg record (a point, not a distribution). Logarithmic x axis to show both tightly clustered literary/AI estimates and wider scientific/public-domain variation.
* Panel c: `entropy_calibration/expanded/runs/english_eight/letter_results.csv`. Score each window by the median of finite, strictly positive `q` cutoff estimates, just as in the archive. Do not impute missing values or treat zero placeholders as entropy estimates. All 240 windows are scored (30 per stratum); `data/standardized_coverage.csv` records the number of usable cutoffs for each window. The all-41 criterion remains a Figure 1 synchronization diagnostic (216/240 complete), not a Figure 2 filter. GPT-5's 14 partial profiles provide 24–40 usable estimates; including them changes its group median from 0.8753 to 0.8310 bits/symbol. Some window medians therefore use different numbers of cutoffs. These windows were not matched by topic. Historical and standardized settings differ, so these are not controlled length comparisons.
* Thin intervals show 5th–95th percentiles; thick intervals are IQR; white-centred markers are medians. Intervals are descriptive, not sampling confidence intervals. The archived mixture is not genre-balanced. No threshold-response plot and no unexecuted matched-topic panel.

Repository source snapshots: Notebook 012 eligibility blob da25f66de793465a6ad0d7f3944d7305c07bdc01; test predictions b67d7a9ed15518853116dcef28cd2a304a071b03. Expanded English results committed before fde30c3227e8265d7a233232e187723bad0629d6. Archive input paths and checksums in `notebooks/results012/source_files.csv`.
