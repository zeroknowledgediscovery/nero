# Length-matched 10,000-character classifier pilot (2026-12-17)

This is an executed offline research experiment, not a released serving model. Inputs: the [full length sweep](../../classifier_length_sweep/full_5k/README.md), its exact 10k rows and the SHA-256-verified published profile tarball. No source texts, binaries, fitted weights or production changes.

- 1,422 originally strict 80k documents (884 human, 538 AI) from the original deployment calibration fold; 1,084 connected groups after verifying original group IDs and linking identical 10k crop hashes. One nested 10k excerpt per document. 1,155 have all 26 letter medians; the remaining 267 have 21–25.
- One prespecified seed-42 five-way group-disjoint rotation: three folds fit, the next fold calibrates a threshold to at least 99% empirical human specificity, one fold tests. Every eligible document gets exactly one held-out score and decision. Fixed paper LightGBM settings (400 trees, same 5,599 columns); no hyperparameter tuning or score-dependent selection.
- Strict 10k requires all 26 letters; partial 10k requires at least 20 positive finite letter medians (prespecified; all documents met this rule). For incomplete profiles, strict-alphabet summaries/ranks stay missing, the fixed-letter estimate is used if defined, and exact per-letter profile features retain observed zero versus missing information. **Q02 is not redefined** on a smaller alphabet. Partial-profile classifier scores are a separate supervised outcome.
- The frozen 80k-trained baseline is scored at 10k with its current 0.30 cutoff. AUC comparisons are threshold-independent; rate comparisons use different operating points.

| Method | AUC (group-bootstrap 95% CI) | Coverage | Specificity, scored | Sensitivity, scored |
|---|---:|---:|---:|---:|
| Frozen 80k model | .879529 [.859767,.897063] | .812236 | .817365 | .770021 |
| 10k strict | .990148 [.986004,.993973] | .812236 | .985030 | .874743 |
| 10k partial | .988759 [.985090,.992374] | 1.000000 | .986425 | .868030 |

On the identical 1,155 previously scorable documents, partial-model AUC .993068 vs .879529 frozen: paired difference .113539 [95% CI .096681,.132499]. Strict-model paired improvement .110619 [.093506,.130194]. Partial coverage 100% is observed in this sample only; the associated percentile coverage interval is degenerate and not proof of population coverage. For the 267 newly scorable documents (216 human, 51 AI), partial AUC .954611, specificity .995370 and sensitivity .490196. For all 40 GPT-5 documents, 14 had positive predictions under the partial model; small cohort and no generator-exclusion evaluation. Overall partial AUC differs from strict AUC on different denominators: use paired AUC for comparison.

The intervals are 2,000 percentile bootstrap resamples of connected document groups, conditional on the fitted cross-validation models. No refitting within bootstrap. The original held-out cohort is not a new external cohort, and selecting true-80k strict documents limits representativeness for intrinsically short texts. Thresholds are fold-specific; not a single deployable operating point.

## Reproduce

From the repository root with the pinned webapp environment (LightGBM 4.7.0, scikit-learn 1.9.0; executed NumPy 2.3.5):

```bash
R=entropy_calibration/lower_tail/runs/replacement_v1
webapp/.venv/bin/python webapp/train_10k.py \
  --profiles "$R/length_sweep_full_5k" \
  --out "$R/classifier_10k_pilot" --jobs 4 --bootstrap 2000
```

Alternatively download `nero-length-sweep-profiles.tar.gz` from the linked GitHub release and pass that file to `--profiles`; its checksum is verified. The script matches every profile document, length, crop hash, letter coverage and strict Q02 against the committed score and selection tables. The original local directory is trusted for numerical profile bytes; the release tarball additionally has a frozen SHA-256. Use a fresh output directory for a changed protocol. No native executable needed. Four synthetic unit tests passed.

Results: [summary.csv](summary.csv), [folds.csv](folds.csv), [predictions.csv](predictions.csv), [protocol.json](protocol.json). Next: regenerate 10k profiles for the larger archive, keep the existing calibration-fold pilot separate (already inspected), and use a fresh group-disjoint validation design before considering a distinct short-text serving model.
