# Paired word-order perturbation after within-word scrambling

Use the same five full Gutenberg books (PG479, 3702, 3999, 2193, 4431) and standard NERO configuration as the preceding word/letter experiment.

For each book retain the original, then generate five independent within-word scrambles. Each word occurrence is independently permuted, retaining its own letters, length, position and the original space positions. For each replicate, permute the exact scrambled tokens from that replicate. Do not scramble them again. This second stage preserves the entire scrambled word multiset and all character counts; only token order changes.

```bash
python3 entropy_calibration/scrambled_word_shuffle/run.py --jobs 8
```

55 evaluations total: 5 original plus 25 matched pairs. Same frozen nero_new binary and flags: -w 16 -d 200000 -M 40 -x 0 -R 1 --shared-counts. Median of positive finite estimates across cutoffs 0--40; gzip level 6 and XZ preset 1 on the same ASCII payload. No change in anchor or estimator settings. Raw archive resolved by the same flags/environment variables as word_letter_shuffle. Use --prepare-only for input staging without scoring, --out for a fresh run.

Primary comparison is scrambled_word_shuffle minus scrambled within each book and replicate. Output under runs/five_books/: paired_order_effects.csv (25 pairs, each method's two estimates and difference), paired_order_summary.csv (per-book median, range and sign counts), scores.csv (full cutoff profiles), summary.csv, pooled.csv, manifest.csv and perturbation_checks.csv (including parent scrambled input hash). Pooled primary effect is the median across five book-level median paired deltas; permutations are not independent books.

A change after token-order shuffling indicates sensitivity to cross-token organization for this perturbation. A null response would reinforce the previous word-order insensitivity observation under the fixed-q protocol. Independent within-token scrambling also removes predictable spelling and changes q's immediate context; thus its effect cannot be interpreted as purely a semantic perturbation. No known true source rates are claimed. Local run pending; previous experiment untouched.
