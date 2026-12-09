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
