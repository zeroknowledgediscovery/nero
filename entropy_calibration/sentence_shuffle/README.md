# English sentence-order perturbation

Test whether the NERO estimate responds to organization above the sentence scale while keeping the same lexical material and anchor frequency. Start with Little Lord Fauntleroy (PG 479), the first fiction title in the frozen expanded English manifest. The raw book is available in the lab Gutenberg archive; do not use the already normalized windows because punctuation is needed for segmentation.

From the repository root:

```bash
ARCHIVE="${NERO_ARCHIVE_ROOT:-../recogai_new/nero/nero-data/table_data}/gutenberg/human_generated_text"
python3 entropy_calibration/sentence_shuffle/run.py "$ARCHIVE/Guten_index479.txt" --out entropy_calibration/sentence_shuffle/runs/pg479 --jobs 8
```

Default: entire book, original plus 12 seeded permutations each of blocks of 16, 4 and 1 sentence and a word-permutation control (49 scores per book). For only the sentence-order experiment, pass `--blocks 1` (word control is retained). To stage without scoring, use `--prepare-only`; inspect segmentation/diagnostic CSVs. An optional `--max-symbols` caps at a complete sentence boundary. For independent book replication, supply several raw paths in one command; do not treat permutations from the same book as independent authors.

The punctuation-based sentence splitter guards common abbreviations, but is heuristic, so audit a sample of boundaries before publication. Each unit is normalized using the existing English normalization, and the joined original must exactly reproduce normalization of the unsplit source. Every perturbation must preserve normalized character and word multisets, length and q count. Offsets 1,2,4,8,16,32,64 report marginal symbol entropy and total variation against the original distribution. The manifest reports the fraction of q positions sufficiently close to a sentence end to encounter a boundary at each offset; this upper bound is not a direct measurement of NERO weights. Cross-sentence character transitions may change, so the experiment tests sensitivity to sentence ordering rather than exact invariance of all short-range n-grams.

NERO uses the frozen nero_new binary, fixed q, 200000 candidate budget, cutoffs 0--40, --shared-counts, one thread and median of finite positive values. gzip (level 6) and XZ (preset 1) are paired code-length comparators on identical ASCII input. No fit to the data or change to NERO. The primary outcome is the median of shuffled-minus-original NERO estimates across permutations. Report all signs, including a null or negative response. A positive response with stable short-offset marginals supports sensitivity to longer-scale ordering; a null response could reflect preserved within-sentence structure or limited statistical sensitivity. Neither establishes the global population entropy rate of English or directly measures the distribution of internal NERO weights.

Outputs: design.json, estimator.json, manifest.csv, perturbation_checks.csv, scores.csv (full 41-cutoff profiles and paired differences), summary.csv (per-book medians and ranges), inputs/ and profiles/. Use one invocation per output directory; identical protocol required for restart. The manuscript and frozen published results are unchanged.

Status: runner committed, not executed on a real book in the chat runtime; local archive and executable required. 
