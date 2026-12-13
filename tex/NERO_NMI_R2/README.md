# NERO — NMI revision 2 (2026-12-11)

Main source: NERO_NMI_R2.tex. This revision develops the Shannon–McMillan–Breiman and Brudno interpretations of entropy rate before the empirical results. The paper uses a shared research-article layout for NMI and APS consideration. Historical manuscripts are unchanged. Confirm author declarations before submission.

## Build

From the repository root, run

```bash
bash tex/NERO_NMI_R2/figure1/build_figure1.sh
bash tex/NERO_NMI_R2/figure2/build_figure2.sh
bash tex/NERO_NMI_R2/figure3/build_figure3.sh
bash tex/NERO_NMI_R2/translation_figure/build_figure4.sh
cd tex/NERO_NMI_R2
latexmk -lualatex -interaction=nonstopmode -halt-on-error NERO_NMI_R2.tex
```

The manuscript includes the four locally built standalone PDFs. Keep the repository layout. Supplementary Figure S1 is drawn inline using PGFPlots from tracked `sync_figure/ranks.csv` and `sync_figure/offsets.csv`; no extra figure PDF build is required. Regenerate these tables with `python3 sync_figure/build_data.py` from this directory if needed. The same PDF includes Supplementary Figure S1 (English synchronization diagnostics) and Tables S1–S2 (anchor sensitivity and archive coverage) and brief evaluation methods after the references. Figure 2 reports all archive cohorts and the standardized prefixes. Figure 3 shows US-PD random windows and paired fiction, including separate theme means. pdfLaTeX with sufficient memory also works.

## Published and machine translations

Figure 4 compares French and German NERO estimates with the English source for each work. The integrated and standalone manuscripts share the translation results, interpretation, methods and table. Build the standalone paper here with `latexmk -pdf NERO_Translations.tex`. The [translation analysis](../../results/cross_language_gutenberg/expanded/README.md) documents the cohorts, crop draws and offline decoding. The [per-work French compression results](../../results/cross_language_gutenberg/expanded/results/french_window_compression.csv) give the NERO, gzip and XZ ratios for the same passages.

## Worked interleaved parity example

Use the repository's entropy_calibration/expanded/runs/synthetic/validation.csv. Filter xor_interleaved to 1000000 symbols, compare per_path_5 and per_path_10 by seed, and check the word lengths and absolute_error. To reproduce the example, run the following in entropy_calibration/expanded/ with Python 3.

```python
import sys, csv
from collections import Counter
sys.path.insert(0, '../synthetic')
from run_known_rate_suite import PROCESSES, generate, rng_for
p = 'xor_interleaved'
with open('runs/synthetic/validation.csv', newline='') as f:
    rows = {(int(r['seed']), r['rule']): r for r in csv.DictReader(f)
            if r['process'] == p and int(r['symbols_per_block']) == 1000000}
for i in range(1, 101):
    short, long = (rows[i, 'per_path_' + cap] for cap in ('5', '10'))
    assert len(short['word']) == 5 and len(long['word']) == 9
    assert float(long['absolute_error']) < float(short['absolute_error'])
rng = rng_for(2026121301, p, 'block-validation', 1)
text = generate(3000000, *PROCESSES[p][:2], rng)[2000000:]
for cap in ('5', '10'):
    row = rows[1, 'per_path_' + cap]
    w = row['word']
    counts = Counter(text[j+len(w)] for j in range(len(text)-len(w)) if text.startswith(w, j))
    assert sum(counts.values()) == int(row['support'])
    print(w, counts, row['estimate'])
```

## Data provenance

- Base analysis: notebooks/results012/test_predictions.csv (4179 rows; recomputed tied-score empirical paired ROC, exact AUC agreement, cohort quantiles and paired corpus/generator AUCs); coverage.csv, model_metrics.csv, paired_auc_differences.csv copied as-is.
- Figure 1 uses entropy_calibration/expanded/compression_reference/summary.csv (packed gzip and XZ, NERO with word length caps 5 and 10). Recovery includes all 500 paths per length. MAE and medians use scored paths. To reproduce the additional 491-block comparison, run run_compression.py in entropy_calibration/expanded/ and join runs/compression/validation.csv with runs/synthetic/validation.csv by process, seed and symbols_per_block. At one million symbols keep only keys scored by all four methods and average absolute_error per method.
- Supplementary Table S1 is built from runs/english_eight/letter_results.csv under entropy_calibration/expanded/. The script checks document IDs across letters. Figure 1 and this table use frozen scores with no estimator calls. The earlier expanded calibration PDF in the runs directory is retained as an experimental record.
- Figures 2 and 3 use the source tables and frozen scores described in their own READMEs. For theme means and sign counts group figure3/inputs/matched_q_scores.csv by panel and theme and subtract ai_q from human_q within each row. No additional fits.
- Legacy ROC, subgroup and feature plots remain in the repository for provenance and are excluded from the manuscript. The text retains the generator-holdout range from Notebook 012.
- Source revision used: 2d22faf9be13468259096a6722309069152cd137. Notebook 012 run: 09869ffb9937f04cd24f620b5c2cda0dd46e36b7; pilot calibration: 5862ac5c7a731cdf4f09b6c85390fb1859c3912a. Topic analysis: 3a6282dd7a4d83329045f5614d8cbe1f53fdfd18.

## Outstanding

Verify historic input settings, model/checkpoint provenance, author disclosures, and independent matched-genre/prompt validation. No temperature, coherence or frontier-capacity result is invented. The older supplementary methods are not imported wholesale because their old assumptions and cohorts conflict with the new evaluation; relevant PFSA derivation is integrated in calibration.tex.
