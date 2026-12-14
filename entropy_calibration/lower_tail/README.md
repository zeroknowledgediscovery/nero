# Candidate paper replacement — lower-tail synchronization aggregation (2026-12-14)

Separate from the current q/v manuscript. No existing result, figure or TeX source is overwritten. All commands run from repository root without internet. Python 3.10+, the frozen bin/nero_new, and pdftotext (PDF sources only) are needed.

## Definition and experiment

For each of 26 lowercase letters, keep all 41 cutoffs m=0,...,40 and take the median of finite strictly positive rates (zeros are the existing missing sentinel). Across letter medians compute minimum, linearly interpolated Q.02, Q.05 and Q.50; retain fixed q (or historical v for German pairs) on the identical crops. With all 26 letters Q.02 is the mean of the smallest two. The pilot candidate Q.02 was chosen after seeing the 240-document pilot, not as independent validation. Require a positive profile for each letter for candidate scores; keep missing coverage and fixed scores rather than treating zeros as entropy. Space excluded. All 41 rates, anchor supports, window starts, hashes and per-window compression rates remain in document checkpoints. New archive is an 80k eligible subset until coverage is proven. No silent replacement of texts, no mixing shorter windows.

Primary English design: one independent uniformly selected contiguous 80k normalized-symbol excerpt per cutoff (the SAME excerpt for all letters at each cutoff), seed 20261211; secondary seed 20261214. Translation pairs replay historical normalized relative positions shared between sides, seeds 20261212/20261213, using their existing 80k published and 60k machine-translation windows. To test 80k for all translations, prepare a separate inventory with --translation-window 80000; explicitly report coverage changes. For matched English fiction, share relative random positions within each pair; original exact crop stream was not archived here. Each cutoff is scored using -M m; only its mth rate is retained. Mode shared is a distinct efficient sensitivity protocol: one random 80k excerpt per document/seed, all 41 cutoffs per letter from one -M 40 invocation. Do not pool these protocols.

## 1. Resolve source texts and audit coverage

    git pull --ff-only
    B=entropy_calibration/lower_tail
    R=$B/runs/replacement_v1
    python3 $B/prepare.py --out "$R/manifests" --verify \
      --archive-root "$HOME/Dropbox/ZED/Research/recogai_new/nero/nero-data/table_data" \
      --translation-data /path/to/offline-kit/data

The translation-data directory must contain texts/ with the frozen SHA-named bodies, as used by results/cross_language_gutenberg/expanded/run_offline.py estimate. If the kit is elsewhere, use the correct directory. No translation calls required if frozen text bodies are present. Missing archive/US PD/legacy files or ambiguous basenames can be resolved by --gutenberg-dir, --arxiv-dir, --uspd-dir, --loc-dir, or --overrides CSV columns dataset,document,path,kind,sha256. Exact archived row identity is required. Inspect inventory.csv BEFORE scoring. There are five manifests: archive (8357 attempted archived IDs), balanced (240), uspd (89), matched (216 sides of 108 pairs), translation (two sides per frozen work-language pair). The inventory records unresolved, short and hash-mismatched sources. Resolved rows only are emitted. A partial run is not the full paper cohort. Preserve this inventory with results.

## 2. Pilot and computation

    python3 "$B/run.py" "$R/manifests/balanced.csv" --out "$R/balanced_shared" \
      --mode shared --jobs 8 --seeds 20261211 20261214
    python3 "$B/run.py" "$R/manifests/balanced.csv" --out "$R/balanced" \
      --jobs 8 --seeds 20261211 20261214

Start with shared-mode balanced data to verify binary, timing, output, and crop/anchor handling. The default per-cutoff runner makes up to 26*41=1066 calls per document per seed, versus 26 calls for shared. 8357 complete archive rows require up to 8,908,562 calls per seed. This is an upper bound, not a measured runtime. Start each larger cohort after measuring the pilot. Use an appropriate local worker count; each binary process has one OpenMP thread. Document-seed checkpoints resume on identical manifests, binary, script and protocol; failures are in errors.csv. A completed document is not re-evaluated on resume. Interrupted individual documents restart. Do not change a frozen protocol in place.

    for cohort in archive uspd matched; do
      python3 "$B/run.py" "$R/manifests/$cohort.csv" --out "$R/$cohort" \
        --jobs 8 --seeds 20261211
      python3 "$B/report.py" "$R/$cohort/scores.csv" --out "$R/$cohort/report"
    done
    python3 "$B/run.py" "$R/manifests/translation.csv" --out "$R/translation" \
      --jobs 8 --seeds 20261212 20261213
    python3 "$B/report.py" "$R/translation/scores.csv" --out "$R/translation/report"
    python3 "$B/report.py" "$R/balanced/scores.csv" --out "$R/balanced/report"

For a cheaper full-archive **separate** sensitivity, pass --mode shared and a different --out. All quantiles are derived from the same calls. scores.csv is document/seed level, summary.csv contains cohort quantiles and threshold counts, auc.csv contains tie-correct directional AUC on common complete records for all candidate methods (and compressors); no ROC hull tuning. report.py emits paired differences and ratios, within-theme bootstrap intervals (20k draws), translated theme gaps, and repeat-seed differences. No figure PDFs generated yet.

## 3. Calibration

    python3 "$B/synthetic.py" --out "$R/synthetic_inputs" --paths 20 --lengths 80000 1000000
    python3 "$B/run.py" "$R/synthetic_inputs/manifest.csv" --out "$R/synthetic" \
      --mode shared --jobs 8 --seeds 20261211
    python3 "$B/report.py" "$R/synthetic/scores.csv" --out "$R/synthetic/report"

Known-rate binary controls reuse existing generators; additional IID uniform, IID skewed and symmetric Markov 26-letter controls have analytic entropy rates. Use source alphabet, not 26 absent letters for binary. For a binary alphabet Q.02 is 98% minimum + 2% maximum, not the average of the bottom two; do not conflate these. Synthetic runs use entire independent path for calibration. Compare absolute error, signed bias and fraction within .05 bpc; missing estimates count as failures for the latter. Further known-rate Lorenz and existing word-shuffle reanalysis remain TODO.

## 4. Figure/manuscript replacement gate

Current combined_figures/figure2.tex panels: archived histogram/cohort distributions; balanced corpus; US PD transcript comparison; theme-matched English fiction. Figure 3 panels: published ratios, machine ratios, translated theme-paired gaps, French compression ratio. Candidate results must cover all panels with actual counts, paired source IDs and new range/axis checks. Existing Figure 2/3 TeX and data unchanged. Generate independent plot CSVs from chosen method, copy templates into a separate figure build directory, adjust axes/counts dynamically, and compile only after checking missingness and complete pair counts. French compression panel previously used common-positive fixed-anchor cutoffs; candidate report currently uses ratios of independent medians on the same randomized crop schedule. Implement explicitly defined common-cutoff sensitivity before claiming equivalence. Add paired AUC confidence intervals, genre/topic-specific tables, and any detector-model retraining on original group-disjoint split after raw profiles exist; old fixed-q feature models are not replacement results. Revisit Figure 1 calibration and Supplementary anchor sensitivity before manuscript replacement.

## Status

Pilot Q.02 exact from previously audited 240-document fixed-prefix order statistics (pilot_q02_scores.csv): directional AUC all human .869630, Gutenberg .853222, arXiv .902444; Gutenberg vs GPT-4 .850000, GPT-4o .917778, GPT-5 .715000, Claude .856111, Gemini .927222. Exploratory only; no randomized full corpus or candidate calibration run has been executed in chat. New Python sources prepared via GitHub connector, not locally smoke-tested against binary. Source availability, runtime, coverage, and results must be checked on lightsabr/darksabr. Keep handoff.md current and do not replace main manuscript pending review.
