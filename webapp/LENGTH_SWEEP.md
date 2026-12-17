# Offline length sensitivity of the deployed classifier

From the root of the existing synced NERO checkout:

```bash
git pull --ff-only
webapp/.venv/bin/python webapp/length_sweep.py --n-per-class 100 --jobs 8
```

Uses **no internet, API, PDF conversion or new model fitting** once the repo
and existing local artifacts are available. The existing webapp environment
must have the pinned inference dependencies installed. The default model is
`webapp/models/full_profile_99sp.txt` with its matching JSON sidecar; the
script verifies it is the original frozen deployment artifact. The archive
inputs and exact frozen hash checks are the same as `build_model.py`:

- `entropy_calibration/lower_tail/runs/replacement_v1/manifests_variable/archive.csv`
- `entropy_calibration/lower_tail/runs/replacement_v1/archive_variable_shared/{protocol.json,scores.csv,checkpoints/}`
- `notebooks/results012/{split_manifest.csv,document_eligibility.csv}`
- Optional independent membership audit: `archive_variable_shared_cv_nb012/cv_oof_predictions.csv` under the same run root.

The runner reconstructs the original model's calibration-fold membership
using the exact archive input order, connected group IDs and seed-42 split,
not the older Notebook 012 train/test column. Only strict documents with true
80k normalized windows from that holdout are eligible. This is a calibration-fold
length-transfer sensitivity, not an independent external test. The cutoff is
frozen at its original 99%-specificity calibration operating point.

Sample 100 human and 100 AI documents once, seed 42, randomly within class,
without looking at scores or short-window availability. For each document use
nested prefixes of its verified archived 80,000-character excerpt at
1,000; 2,000; 4,000; 8,000; 12,000; 20,000; 30,000; 40,000; 60,000; 80,000.
Recompute 26 letter profiles (41 cutoffs) at each shorter length using
the frozen native executable; reuse the exact archived 80k profile, and
apply the same deployed 5,599-feature classifier to every complete profile.
With 200 documents the nine new lengths require at most 46,800 native calls.
Some calls are skipped when an anchor is absent. Runtime is machine dependent.

## Expanded 5K–80K sweep (recommended after the initial pilot)

Use all eligible human and AI documents in the deployed model's exact
group-disjoint calibration fold. This preserves more data than forcing
equal class counts. The script prints the exact class counts, document
count, connected-group count and upper bound on native calls at startup.

```bash
git pull --ff-only
R=entropy_calibration/lower_tail/runs/replacement_v1
webapp/.venv/bin/python webapp/length_sweep.py \
    --all-eligible --jobs 12 --bootstrap 2000 \
    --path-map "/D1/Dropbox=$HOME/Dropbox" \
    --reuse-profiles "$R/length_sweep" \
    --out "$R/length_sweep_full_5k"
```

The expanded default length grid is 5K, 8K, 10K, 12K, 16K, 20K, 25K, 30K,
40K, 50K, 60K, 70K, and 80K normalized characters. All documents are selected
before running. Existing 80K profiles are reused from the frozen archive;
`--reuse-profiles` also reuses compatible pilot reconstructions where the
exact document ID, length and crop hash match. The prior output is untouched.
If the pilot folder is unavailable, omit the reuse option. Run the same
command again to resume from checkpoints. An optional `--prepare-only` run
verifies eligible sources and prints final class counts without native calls.
The expanded run is substantially more expensive than the pilot; native
calls are bounded by 12 * 26 * selected documents before reuse.

The main summary gives pointwise percentile 95% connected-group-bootstrap
intervals for available-case AUC, paired difference versus matched 80K
AUC, overall/class-specific coverage, sensitivity, specificity, and
correct decisions per attempted document. The fixed operating threshold
is unchanged. Rate denominators are recalculated in each group-bootstrap
replicate; no scorable members of a class means the corresponding rate is
undefined. The `*_ci_degenerate` flags identify percentile bounds with no
empirical variation (e.g. 100% observed coverage); these are not proof of
perfect population performance. Intervals are pointwise, not simultaneous,
and conditional on the fixed fitted classifier and this source population.
Increasing cohort size, not increasing bootstrap draws, is the principal
means of improving precision. AUC remains undefined at lengths where no
complete profiles from either class can be compared.

### Options

Quick small pilot (separate output, then use a different output for the full run):

```bash
webapp/.venv/bin/python webapp/length_sweep.py --n-per-class 10 --jobs 8 \
    --out entropy_calibration/lower_tail/runs/length_pilot
```

Larger balanced sweep (200 per class, if enough held-out documents):

```bash
webapp/.venv/bin/python webapp/length_sweep.py --n-per-class 200 --jobs 12 \
    --out entropy_calibration/lower_tail/runs/length_400
```

Use `--prepare-only` to check the sample selection, archive and raw source
hashes without any native calls; rerun the same command without it to start.
Use `--lengths 1000 4000 20000 80000` for a shorter sweep (always include
80,000), `--seed 43` for another sample, `--bootstrap 0` to disable the
group-bootstrap CIs, or `--cohorts gutenberg gpt5 gemini` to limit to exact
archive cohort names (must still have enough of both classes).
If source locations differ between computers, `--path-map OLD=NEW`
may be supplied multiple times; retain the original frozen manifest bytes.
For custom locations see `--help`.

### Results and resuming

Default output: `entropy_calibration/lower_tail/runs/replacement_v1/length_sweep/`.

- `selection.csv`: fixed document IDs, labels, connected groups, cohorts, source/crop hashes.
- `protocol.json`: frozen run settings and model hash.
- `profiles/`: per-document/length reconstruction checkpoints.
- `scores.csv`: exact prediction score, Q02, decision, valid letter count and error status per document/length.
- `summary.csv`: per-length ROC AUC among scored documents, scored/attempted coverage by class, sensitivity and specificity at the unchanged deployed cutoff, correct decisions divided by all attempted documents (abstentions count as unavailable, not correct), 80k AUC on the same scored IDs, paired AUC changes and 95% group-bootstrap intervals.
- `cohort_summary.csv`: coverage and fixed-cutoff outcomes by source cohort.

Run the same command again to resume; successful window profiles are reused and
native errors are retried. Change the output directory for different sample
sizes, lengths or other frozen settings. Missing letters are **abstentions** per
the actual webapp, never automatically labeled Human. Binary failures are
separately reported and cause nonzero exit after writing summaries. At small
lengths the available-case AUC can describe a selective subset; interpret it
with class-specific coverage and the paired 80k reference. At all lengths,
the unchanged cutoff measures transfer of the deployed operating point, not
sensitivity at a newly optimized 99% specificity. A single prefix per document
does not measure variation across crop positions. The pilot sample is balanced artificially; the expanded sample uses all eligible held-out texts. Neither sample's observed precision estimates a real-world prevalence.

Smoke test:
```bash
(cd webapp && .venv/bin/python -m unittest discover -s tests -p test_length_sweep.py -v)
```
