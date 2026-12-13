# Word and letter permutation experiment

Five Gutenberg fiction titles selected in frozen expanded English manifest order: PG479, PG3702, PG3999, PG2193, PG4431. Entire normalized books by default. Conditions: original; global word permutation (word multiset preserved); global letter permutation with all space positions fixed (avoids repeated-space normalization effects; preserves word lengths in this condition). Both permutations preserve length, all 27 symbol counts and q count. Five seeded permutations per condition per book by default, 55 inputs. No sentence experiments.

From repository root:

```bash
python3 entropy_calibration/word_letter_shuffle/run.py --jobs 8
```

Override raw Gutenberg directory with --archive; optional --symbols 80000 selects a prefix capped at a whole word boundary. Use a fresh --out for any changed protocol. --prepare-only stages and verifies the inputs without scoring.

Same frozen nero_new binary and standardized English call: -w 16 -d 200000 -M 40 -x 0 -R 1 --shared-counts, median of finite positive cutoff values. gzip level 6 and XZ preset 1 use the identical normalized ASCII payload without the file newline. Results in runs/five_books/{scores,summary,pooled,manifest,perturbation_checks}.csv. Pooled summaries give equal weight to books using within-book medians; permutation replicates are not independent books. No results yet; local execution required. No manuscript changes.
