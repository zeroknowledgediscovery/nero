# Full-corpus length-conditioned classifier benchmark

This is an **offline research workflow**, not a webapp deployment. It builds four distinct
candidate LightGBM classifiers, evaluates them on the full recovered English archive, and
keeps fitted weights on the local machine. The 80k serving model is unchanged.

## Run from the NERO repository root

Requires the original local frozen native executable `bin/nero_new`, the same hash-verified
archive inputs and text sources used for the existing length sweep, and the existing webapp
Python environment (LightGBM 4.7.0, scikit-learn 1.9.0). Do not regenerate the frozen
manifest to fix paths. The script reads its original bytes and resolves local paths with
`--path-map`.

```bash
git pull --ff-only
R=entropy_calibration/lower_tail/runs/replacement_v1
OUT="$R/classifier_length_bands_v1"

# Preflight: validate archive inputs, count all attempted windows and native-call bound.
webapp/.venv/bin/python webapp/train_length_bands.py \
  --stage plan --out "$OUT"

set -o pipefail
# Compute/reuse profiles, cross-validate, calibrate and save four candidates.
# Use the path mapping appropriate to your machine; omit if already correct.
webapp/.venv/bin/python -u webapp/train_length_bands.py \
  --out "$OUT" --jobs 12 --train-jobs 8 --bootstrap 2000 \
  --path-map "/D1/Dropbox=$HOME/Dropbox" \
  2>&1 | tee "$OUT/run.log"
```

Repeat the same command to resume. For separate computation and fitting passes use
`--stage profiles` and then `--stage fit` with the same configuration. Profile checkpoints,
per-band feature arrays and completed CV folds are reusable. The default runner verifies and
reuses compatible local `$R/length_sweep_full_5k` and `$R/length_sweep` profile directories when present;
add `--reuse-profiles /path/to/another/run` for a compatible run. No existing model weights or
prior score outputs are reused in fitting. The original full-window profiles are also reused
after raw-source and exact window verification. Native reconstruction may dominate runtime:
the plan prints an upper bound before additional cache reuse. Allow substantial disk space for
profiles and per-band feature arrays. Paths and thread counts can change without changing the
statistical protocol; other protocol changes require a fresh output directory.

## Sampling and length bands

| Model | Exact inclusive length range (normalized characters) | Default training/test grid |
|---|---:|---|
| `0_5k` | 1–5,000 | 100, 500, 1,000, 2,000, 4,000, 5,000 |
| `5_10k` | 5,001–10,000 | 6,000, 8,000, 10,000 |
| `10_60k` | 10,001–60,000 | 12,000, 20,000, 40,000, 60,000 |
| `gt_60k` | 60,001–80,000 | 70,000, 80,000 |

Zero normalized characters are unscorable. Performance below 100 characters is not
established by the grid; it is measured only if naturally shorter archived texts exist.
The last band uses the current 80k inference window cap. No assertion about longer
uncapped excerpts is made. Override lengths with `--lengths` (at least one point in
each band, at most 80,000) in a **new** output directory.

All 8,167 recovered, nonempty documents are used, including the 189 whose original
profiles were incomplete. The initial 8,357-eligible-document archive includes 183
unavailable sources and seven normalized-empty documents, which are documented,
not silently reconstructed. The runner preserves all 8,167 recoverable source identities;
every eligible length is attempted for every document. Shorter documents contribute all
grid lengths they can supply plus their original archived length (whether or not on the
grid). No padding, length extrapolation, dropping incomplete profiles, or sampling by score.
Excerpts are nested prefixes of the exact original shared-window crop, rather than fresh
random positions. This makes reuse of past 10K and other length profiles possible.

Each model uses the same 5,599 ordered reconstruction features as the 10K pilot.
The scores use partial profiles with at least one positive finite letter median by default
(`--min-valid 1`); full-alphabet summaries and ranks are missing on incomplete profiles.
Q02 remains strict, and observed zeros are distinct from missing estimates.
An all-zero/absent profile is an abstention; no claim of dependable classification
of very short excerpts is made before validation. If desired, repeat with a stricter
`--min-valid` in a new output directory. Native/source errors are written explicitly;
the default stops before fitting while such errors remain. Resolve and resume
`--stage profiles`, or explicitly use `--allow-errors` to retain failed attempts as
abstentions in the analysis.

## Validation and final candidates

- Use the same seed-42 five grouped folds for all bands. Original connected group IDs,
  raw hashes, and exact crop hashes (including duplicate short prefixes) are joined
  transitively **before** assignment. All excerpts from related documents stay together.
- Five rotations: fit on three folds, calibrate on the next fold, evaluate on the remaining
  fold. Every scoreable excerpt receives one held-out prediction. No test score or
  label is used to fit or choose that fold's threshold. Parameters are the existing
  400-tree LightGBM specification; no tuning or automatic model selection.
- Each document has equal total training weight within a band (mean-normalized weights
  across scoreable excerpts). Evaluation uses one total unit per document across all
  attempted excerpts in the requested reporting population. Report both coverage and
  sensitivity/specificity conditional on scoring, and correct decisions per attempted
  document. The calibration cutoff targets 99% weighted empirical human specificity
  among scoreable calibration excerpts (at least 100 distinct calibration human
  documents); actual specificity on held-out groups is separately reported.
- After CV, optionally fit one final candidate per band on four folds and calibrate
  on the preselected remaining fold (fold 1). These four private model artifacts are
  **not** the exact models evaluated by the rotated CV; the CV validates the development
  procedure. Do not deploy until the operating points and length-specific performance
  are reviewed. `--no-models` performs validation without saving candidates.

## Output

Files appear under `$OUT`:

| File | Contents |
|---|---|
| `archive_scope.json` | Recovered vs missing/empty sources |
| `protocol.json`, `fit_protocol.json` | Frozen hashes, feature schema, model settings and validation design |
| `profile_index.csv`, `reconstruction_errors.csv` | Every attempted excerpt, valid-letter count, strict Q02 and failures |
| `fold_assignment.csv`, `fold_thresholds.csv` | Group and fold audit, calibration operating points, held-out fold results |
| `oof_predictions.csv` | Out-of-fold scores, decisions, thresholds and abstentions by document and length |
| `band_progress.csv` | Point estimates as each of the four bands finishes |
| `band_summary.csv` | Pooled document-weighted held-out AUC, coverage, specificity, sensitivity, correct/attempted and 95% CIs for each classifier |
| `length_summary.csv` | Same metrics at exact grid lengths and pooled non-grid full-source lengths |
| `cohort_summary.csv`, `human_vs_generator_summary.csv`, `support_summary.csv` | Descriptive performance by source cohort, human-vs-generator and valid-letter counts |
| `models/{0_5k,5_10k,10_60k,gt_60k}.{txt,json}` | Private LightGBM boosters and associated empirical calibration/feature metadata |

The band and length confidence intervals use 2,000 connected-group percentile bootstrap
resamples, keeping all document excerpts in the same resampled group. They condition on
the fitted models; no refitting inside bootstrap; pointwise rather than simultaneous.
Class/cohort strata with only one label have undefined AUC. Degenerate percentile bounds
are flagged, not asserted as population certainty. Band summary uses all attempted
excerpts, so a change in coverage must not be confused with a change in discrimination.
The full data set is reused for rotating internal validation, not independent external
validation or a leave-one-generator-out experiment. Per-generator comparisons are
subsets of the held-out group predictions.

The output directory's generated .gitignore protects the local profile caches, source-path
inventory, prediction/assignment files, and **private weights**. Review and publish only
sanitized numerical results after the run. Never add private models, source texts or
native runtime to the public repository.

## Local tests

```bash
webapp/.venv/bin/python -m unittest discover -s webapp/tests -p test_train_length_bands.py -v
```

Seven synthetic tests passed (including fitting and resuming a candidate), and fifteen
real archived 5K–80K profiles across the four bands were re-encoded with exact identity,
strict Q02 and feature checks. The full private-source reconstruction and training run
has **not** been executed in the chat environment; the native executable and original
local source material must be available on your machine.
