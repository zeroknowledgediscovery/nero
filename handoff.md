# NERO handoff — Notebooks 010, 011, 012
Updated 2026-12-09. This is the authoritative continuation note for the NERO notebook analysis.

## Current state and next action

- [010](notebooks/paper_results010.ipynb) is unchanged: historical 005-anchored replication with legacy perplexity.
- [011](notebooks/paper_results011.ipynb) preserves all historical cells and saved outputs, then adds the full current-data comparison and subset analysis using the original 46 NERO features. Expanded sections are not yet executed.
- [012](notebooks/paper_results012.ipynb) is the full current-data NERO-only optimization notebook: new feature families, grouped train/test split, fixed baselines, inner grouped CV model selection and ensemble, subset sensitivity, feature ablation, paired group-bootstrap differences and unseen-generator experiments. No saved execution outputs yet.
- Latest notebook changes: 011 commit `416c64387c3d81f3eda7bb0bf49c83a44be49366`, 012 commit `17ec92da6045ae09cc2fa56b8fc81348be11c3bf`. Both on main.
- **Blocker:** the chat runtime cannot resolve github.com or access the lab filesystem, so the expanded notebooks were edited through the GitHub connector, not executed. Do not infer expanded document counts or AUCs from historical outputs. The next action is to pull and execute them in the lab environment.

## Historical assessment (saved notebook outputs)

| Metric | 010 | 011 historical |
|---|---:|---:|
| Historical cohort | 3299 | 3299 |
| Zero-shot NERO (all available, n=3298) | 0.830025 | 0.830021 |
| Scalar entropy | 0.714890 | 0.714883 |
| Random Forest | 0.867587 | 0.867491 |
| Gaussian Process | not reported | 0.859107 |
| LightGBM | not reported | 0.871485 |
| Legacy perplexity | 0.732387 | removed |
| NERO zero-shot paired | — | 0.879289 |
| Binoculars paired | — | 0.944871 |

Historical paired n=2611 (169 human, 2442 AI); no arXiv, legacy Gutenberg or legacy AI rows were paired. Trained historical AUCs used 1649 test rows, not the zero-shot paired population. The historical 46 features include 41 rates, scalar entropy, nonzero median and three redundant zero-mask count/fraction/SD summaries. This likely limits the representation, but the cause of any earlier ~0.95 result is not yet established.

## Shared expanded cohort and protocol

- Audit all 13 known full-document tables (4 human corpus families, 8 AI source cohorts, with current and legacy Gutenberg reconciled). Include current arXiv directly using full identifiers and its own recorded Binoculars scores. No YYMM-based score transfer or unverified historical arXiv append.
- Primary cohort: every distinct usable full-document record, regardless of length, including unknown lengths. Require a finite scalar entropy and 41 finite NERO components with at least one nonzero. Retain historical length policy (>=150,000 characters or permitted legacy unknown length) and verified >=150,000-character sensitivity. This choice makes "all documents" explicit, but changes comparability with the historical long-document paper analysis. Length-experiment derivative tables are not independent full documents.
- Prefer usable current Gutenberg records; retain legacy-only IDs and legacy fallback if a matching current record has invalid rates/entropy. Audit overlap. Other potential duplicates are grouped rather than claimed as deduplicated. Missing scores remain missing; no imputation.
- AI positive, negate raw Binoculars and median nonzero NERO. Compare exactly the same paired rows. Also give NERO-only available-case coverage and three-way comparisons with ZeroGPT. Legacy documents without Binoculars still enter NERO training/evaluation.
- StratifiedGroupKFold seed 42, first fold of two, group by AI topic index (including rewrite suffixes), arXiv unversioned ID, Gutenberg ID and exact rate fingerprint. Optional provenance override: notebooks/provenance_groups012.csv (cohort, document_id, provenance_group). Topic equivalence across legacy and current generators is conservative, not independently verified. No full semantic near-duplicate audit. Same outer split strategy in both expanded notebooks; verify row IDs and group manifests agree before comparing.
- All 15 nonempty human corpus combinations x 255 nonempty AI source combinations = up to 3,825 subsets per comparison mode. Use exact pair-count weighted AUC, assert the full-cohort result equals direct ROC AUC, report effective cohorts/counts and descriptive percentiles. The overlapping subsets are not independent, and percentiles are not CIs. Trained subsets use fixed held-out scores, no per-subset refit.

## 012 AUC optimization

- Expanded features: actual mean/SD/MAD/skew/kurtosis and quantiles of all/nonzero rates; zero run count/mean/SD/longest and position; local differences, variation and correlations; spectral/concentration summaries; relative dispersion and normalized components. Ordered features are exploratory and depend on the component ordering being meaningful. Do not describe components as temporal observations unless verified.
- Candidate families: LightGBM, ExtraTrees, RF, RBF SVC, regularized logistic regression and histogram gradient boosting. Three feature representations (base46, full, shape summary). Grouped 3-fold inner validation only, optimize pooled out-of-fold AUC. Compare top five singles and equal-weight two-/three-model blends; refit selected model(s) on all outer train rows. Sigmoid-transformed SVC scores used for blending, not calibrated probabilities. Test AUC never determines selection.
- Preserve fixed model baselines and feature ablation, plus group-bootstrap paired differences conditional on the trained models and split. Held-out generator analysis currently uses fixed LightGBM base46 and expanded models, not a separately tuned winner. GP optional (cubic training cost).
- No promise of 0.95 AUC. If 012 remains below historical performance, investigate prior cohort composition, data changes, provenance, length, and feature definitions before expanding search. Do not tune to the outer test set; use a new independent confirmation set for further optimization after reviewing outer-test results.

## Run and inspect

From the existing NERO lab checkout (repo root), with NumPy, pandas, Matplotlib, SciPy, scikit-learn, LightGBM, Jupyter and optional zedstat:

```bash
git pull --ff-only origin main
git cat-file -t 53b358b458ca4ad5fe3c5ffab85cfbd6443ab733
jupyter lab notebooks/paper_results011.ipynb notebooks/paper_results012.ipynb
```

Run all cells in 011, then 012. Historical 011 uses the frozen commit (fetch full history if necessary). 012 is independent of historical git objects. Can disable RUN_ABLATION / RUN_GENERATOR_HOLDOUT temporarily for quick smoke testing; keep RUN_TUNING=True for final optimized result. Do not commit generated results folders by default; share/export summary CSVs or executed notebooks intentionally. Record run commit and package versions.

011 expanded outputs: `notebooks/results011/expanded/`: coverage.csv, document_eligibility.csv, exclusions.csv, historical_length_policy_exclusions.csv, overall_auc.csv, heldout_auc.csv, split_manifest.csv, heldout_predictions.csv, zero_shot_subset_auc.csv, heldout_subset_auc.csv and corresponding plots/summaries; long-policy sensitivity files.

012 outputs: `notebooks/results012/`: coverage.csv, document_eligibility.csv, split_manifest.csv, model_metrics.csv, tuning_inner_cv.csv, tuning_blends.csv, tuning_selection.json, tuning_oof.csv, test_predictions.csv, paired_auc_differences.csv, feature_ablation.csv, heldout_generator_metrics.csv, zero_shot_all_subset_auc.csv, heldout_all_subset_auc.csv, long-policy counterparts, ROC/subset PDFs and run_info.json.

For the next chat: read this handoff first. Review actual coverage and exclusion counts (especially arXiv), exact split agreement, tuning inner AUC and selected members, outer all-NERO and paired AUC, 95%/99% specificity sensitivity, subset distributions and generator holdout results. Investigate any failed assertions before interpreting results. No expanded AUCs are available at this handoff.

## Earlier handoff (historical record)

# NERO handoff: Notebook 011 and the Binoculars comparison

## Start here

- Open [`notebooks/paper_results011.ipynb`](notebooks/paper_results011.ipynb) for the Binoculars analysis. [Notebook 010](notebooks/paper_results010.ipynb) is unchanged.
- Run from the repo root or `notebooks/` using a Python/Jupyter environment with NumPy, pandas, Matplotlib, scikit-learn, and LightGBM. `zedstat` is optional for the smoothed ROC summaries. For example, from a working NERO environment: `jupyter lab notebooks/paper_results011.ipynb`.
- Use a checkout with the historical commit `53b358b458ca4ad5fe3c5ffab85cfbd6443ab733`. Check with `git cat-file -t 53b358b458ca4ad5fe3c5ffab85cfbd6443ab733`. A shallow clone may need `git fetch --unshallow origin`. The notebook reads both frozen and current CSVs, not raw text, and does not run the Binoculars models.
- Outputs go to `notebooks/results011/`. Do not commit the generated output directory by default. Start with `binoculars_coverage.csv`, `paired_documents.csv`, and `subset_auc.csv`; the held-out comparison has its own `paired_test_documents.csv` and ROC exports.

## What carried over from 010

- The 005-anchored replication cohort, existing length rules (including historical fallbacks), conservative arXiv reconciliation, and 41-component NERO vector requirement.
- Zero-shot NERO is the median nonzero rate; the existing NERO-only Random Forest, Gaussian Process, and LightGBM still use the same 46 features and stratified 50/50 split. Binoculars is a benchmark, never a training feature. The untrained run needs no retraining; running all cells refits the three existing classifier baselines.
- ZeroGPT percentage remains a secondary baseline on its own available-case rows. Its curve is kept separate from the head-to-head plot. Cohort-combination ranges are descriptive, not confidence intervals.

## What changed

- Binoculars replaces the legacy perplexity comparator. The reader accepts both `binoculars_score` and `binoculars score`, rejects conflicting nonmissing aliases, and keeps absent or nonfinite scores missing.
- Both scorers use the exact same finite rows, identified by source cohort plus row ID. AI is positive, so both the median nonzero NERO rate and raw Binoculars score are negated. The trained overlay uses only the same paired documents from the held-out split. Coverage and sample counts are exported; unpaired rows still contribute to the original NERO-only and secondary analyses.
- The reference arXiv IDs do not establish full document identity for a current row by YYMM alone, so 011 does not transfer Binoculars by that match. The newer arXiv expansion and new Gutenberg API table are not substituted into 010's cohort. The legacy Gutenberg and three legacy GPT files contribute to NERO, but currently supply no Binoculars scores.

## Next in the NERO chat

1. Rerun 011 in the lab kernel and record the Git commit, package versions, paired counts by cohort, and exported outputs. Verify the original document IDs and group repeated/revised texts before using the comparison as a paper result.
2. Compare matched genre/length groups by human source and AI generator; keep arXiv separate from prose. Report paired AUC differences with document- or prompt-group uncertainty, and label the pooled replication as descriptive. The current split is stratified by class, not a held-out-generator test.
3. If feasible, add one matched, current frontier model before resubmission. Otherwise state the tested model versions and date range. Lead with the entropy result on the tested corpora; defer the separate TMI interpretation until the NERO cohort is frozen.

## First verification

Using the data at main `710bce5b4f32822d0fe6dd6af550dae8ebce558e` and the pinned 005 snapshot, the zero-shot pair had 2,611 documents (169 human and 2,442 AI): NERO AUC 0.8793 and Binoculars AUC 0.9449. No arXiv, legacy Gutenberg, or legacy GPT rows contributed to that pair. Treat these as a frozen-cohort sanity check, not an estimate for all genres or current models.

Compared with 010 on the same checkout: all 12 cohorts, row order, entropy values, NERO rate vectors, and the 46 classifier feature names matched.
