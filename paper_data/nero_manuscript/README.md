# NERO: reproducibility assets for tex/main2.tex (2026-12-13)

The active manuscript source is `tex/main2.tex` (repository root). The original R2 manuscript is archived at `docs/manuscript_archive/NERO_NMI_R2_2026-12-13.tex` and is not the active source. This revision develops the Shannon–McMillan–Breiman and Brudno interpretations of entropy rate before the empirical results. The paper uses a shared research-article layout for NMI and APS consideration. Historical manuscripts are unchanged. Confirm author declarations before submission.

## Build

From the repository root:

```bash
bash paper_data/nero_manuscript/combined_figures/build_figures.sh
cd tex
latexmk -pdf -interaction=nonstopmode -halt-on-error main2.tex
```

The consolidated manuscript is a single TeX source (plus bibliography and three locally compiled vector figure PDFs). The combined figure suite retains all original panels and adds two translation panels. It uses the frozen generated calibration, archive, synchronization and translation CSVs, regenerates the US-PD and theme-matched English plotting CSVs from the frozen score tables, and computes the translation confidence intervals and common-cutoff summaries from frozen per-pair outputs. No NERO or translation reruns are required. Figure 1 has five panels (synthetic validation and q selection); Figure 2 has five panels (archive, standardized and matched comparisons); Figure 3 has four panels (published and machine translations, translated matched differences and common-cutoff compression). All use the approved compact boxed-axis PGFPlots style. Tables S1 and S2 are retained inline. Earlier figure folders and standalone translation manuscript are retained for provenance but are not inputs to the main manuscript.

The [translation analysis](../../results/cross_language_gutenberg/expanded/README.md) documents the cohorts, crop draws and offline decoding. The [per-work French compression results](../../results/cross_language_gutenberg/expanded/results/french_window_compression.csv) give the NERO, gzip and XZ ratios for the same passages.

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
- The values in Supplementary Table S1 are generated from runs/english_eight/letter_results.csv under entropy_calibration/expanded/. The script checks document IDs across letters. Figure 1 and this table use frozen scores with no estimator calls. The table rows are inlined in the consolidated manuscript. The earlier expanded calibration PDF in the runs directory is retained as an experimental record.
- Combined Figure 2 uses the original Figure 2 and Figure 3 source tables and frozen scores described in their own READMEs. For theme means and sign counts group figure3/inputs/matched_q_scores.csv by panel and theme and subtract ai_q from human_q within each row. No additional fits.
- Legacy ROC, subgroup and feature plots remain in the repository for provenance and are excluded from the manuscript. The text retains the generator-holdout range from Notebook 012.
- Source revision used: 2d22faf9be13468259096a6722309069152cd137. Notebook 012 run: 09869ffb9937f04cd24f620b5c2cda0dd46e36b7; pilot calibration: 5862ac5c7a731cdf4f09b6c85390fb1859c3912a. Topic analysis: 3a6282dd7a4d83329045f5614d8cbe1f53fdfd18.

## Outstanding

Verify historic input settings, model/checkpoint provenance, author disclosures, and independent matched-genre/prompt validation. No temperature, coherence or frontier-capacity result is invented. The older supplementary methods are not imported wholesale because their old assumptions and cohorts conflict with the new evaluation; relevant PFSA derivation is integrated in calibration.tex.

## Current versus historical files

`tex/main2.tex` imports only the three PDFs produced by `combined_figures/build_figures.sh`; its bibliography is `tex/main2.bib`. The active plotting code is `combined_figures/{figure1,figure2,figure3}.tex` and `build_translation_panels.py`. The figure generator reads the committed calibration tables from `figure1/`, the synchronization diagnostics in `sync_figure/`, the pooled and standardized summaries from `figure2/data/`, and the US-PD/theme-matched source scores in `figure3/inputs/` (processed by `figure3/build_data.py`). Published/machine translation plotting coordinates are in `translation_figure/data/`; translation-pair summaries and French compression data reside in `results/cross_language_gutenberg/expanded/results/`.

The remaining files here (`data/`, `figures/`, earlier `calibration.tex`, translation snippets and standalone figures) are preserved experimental and manuscript development records. They are **not inputs to the current consolidated manuscript build**. Do not delete them merely because they are not used in the final figures. The five branch-specific GitHub Actions workflows are archived outside the active workflow directory under `docs/archive/nero_translation_workflows_20261212/`.
