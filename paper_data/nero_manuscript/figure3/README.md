# Figure 3 — within-collection variation and paired fiction

From the repository root run `bash paper_data/nero_manuscript/figure3/build_figure3.sh`.
Use `--csv-only` for the plotting tables. Python 3, pdfLaTeX, Latin Modern,
standalone and PGFPlots 1.18 suffice. The script reads only the two tracked
tables in inputs/ and regenerates data/ and figure3.pdf. It reproduces the
analysis from frozen estimates. No estimator runs or model calls are needed.

Both experiments used fixed q and one random contiguous 80,000-symbol crop per
cutoff (seed 20261211). The 8,357 archive records and the standardized
prefix summaries are shown in Figure 2. Some source documents may recur.

- **a**. All 89 records from uspd_q_scores.csv. Catalog titles containing
  “oral history” or “transcript” identify 19 records. Other texts number 70.
  Jittered dots show individual scores. Open circles and bars give medians
  and interquartile ranges.
- **b**. From matched_q_scores.csv, subtract ai_q from human_q per row.
  Each dot is one pair, with vertical jitter. Open diamonds show means
  within romance and speculative fiction. Filled diamonds show overall
  means with equal weight per pair. Percentile intervals use 20,000 draws
  with replacement within theme, preserving counts (seed 42). They are
  conditional on selected pairs and crops. GPT-4o and GPT-5 share all 48
  Gutenberg identifiers. GPT-4 uses a subset of 12. Do not pool these as
  independent samples or interpret the intervals as model comparisons.

For the earlier three-panel figure with density ridges, see commit 7614e7d.
