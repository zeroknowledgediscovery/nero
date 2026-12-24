# Frozen research candidate: nero-long-edit-response-v1-20261223

Frozen by Ishanu on December 23, 2026 after reproducing the same results locally. This is the 0.960 AUC broad unified candidate, **not** the retrospective 0.9675 Q02-adjusted variant.

## Locked inference

- Reference: analysis commit `fb437168cb726debe0bbe8375f26c5f24a7b4b28`. Native executable, LightGBM base model, feature schema and extraction code fingerprints are in `frozen_manifest.json`. The existing webapp and deployment model are unchanged.
- Apply the MCC >60K base classifier to the entire normalized input (60,001–80,000 characters, English). For length outside this domain, do not use this candidate as validated. Preserve original full-window score `s` for gating; do not replace it with the matched-prefix score.
- Route `s <= 0.001` and `s > 0.23659514347019941` around the rewrite stage. Otherwise rewrite the whole document using the fixed neutral editing instruction, in contiguous roughly 8,000-character blocks at word boundaries. Keep every segment in order, apply the specified length and similarity QC, and retain original and rewritten outputs before any response scoring. Prior development documents sometimes used ~1,600-word chunks; the prospective procedure fixes the 8,000-character rule. No detector-guided retries or selection.
- Score equal-length normalized original/edited prefixes. Require strict Q02 and all 26 positive finite letter medians; calculate the six ordered features as implemented in `frozen_inference.py`. Use the frozen scaler and logistic coefficients from the 37 earlier training rewrites, not a refit.
- Unified logit: low-score bypass `logit(s)-logit(0.001)`; high-score bypass `3+logit(s)-logit(0.23659514347019941)`; routed case is the standardized logistic linear predictor. Return its sigmoid. The unified score is a ranking statistic, not a calibrated authorship probability.
- **Primary operating point:** AI iff unified logit > -0.06005927028101919 (score approximately 0.48498969415131). The gate governs whether rewriting occurs, not the final decision at this threshold; a low bypass very close to the boundary can still flag. Secondary, pre-specified high-specificity operating point: logit > 0 (score > 0.5). No tunable per-test threshold or Q02 adjustment.
- Unavailable extraction, rewrite, or paired features: explicit abstention, not a Human classification. Preserve failed attempts and report coverage; do not silently drop them from operational rates.

## Exact frozen parameters and verification

The fitted parameter JSON is retained privately rather than committed to this public repository. Filename: `nero_long_edit_response_v1_parameters.json`. It contains the exact scaler mean, scale, coefficients and intercept from the archived candidate. Its SHA-256 is in the manifest; `load_params` rejects any changed file. The private runtime archive `nero_long_edit_response_v1_runtime.zip` also contains the parameter file and the exact Python source snapshot used for the historical extraction. The current main-branch engine is not byte-identical to that snapshot. Extract the archive and use its `code/` on PYTHONPATH when computing new native metrics; verify source hashes, binary/model hashes and LightGBM 4.7.0 before running. The native executable and base model remain in their existing private storage. The public statistical reproducibility script remains available separately to recreate the exploration.

```bash
python -m pip install -r requirements.txt
python frozen_inference.py --params /private/nero_long_edit_response_v1_parameters.json --verify
```

This verifies the locked model against all 80 archived predictions without fitting anything or selecting any threshold. Expected: AUC 0.960; primary 35/40 AI and 1/40 human false flags; secondary 33/40 AI and 0/40 human false flags.

## Prospective evaluation (next experiment, not yet run)

Preselect 50 new independently generated long humanized AI passages and 300 independent human documents at comparable lengths, with documented authorship and distinct source groups, excluding every training, calibration and previously examined comparison document and near-duplicate. Include contemporary verified human writing where feasible, and a separate ordinary-AI control set (report separately). Record exact source/normalized window hashes, generation/authoring evidence, model/version, rewrite instructions, actual editor model/interface/date and raw rewrite outputs. Use blinded labels during scoring when practical. The historical editing provider's exact weight snapshot may not be reproducible; lock the prospective editor version and record it before seeing any detector results. If unavailable or changed, disclose the change; do not pretend the historical edit is bit-for-bit reproducible.

Run the frozen configuration once on the independent cohort. Report AUC with source-group bootstrap 95% CI, coverage and unscored counts, sensitivity and specificity with intervals at both fixed thresholds, and paired comparison to original NERO. GPTZero comparisons use identical original source passages, saved raw version/score and vendor decision, separately report continuous AUC and default decisions; any calibrated comparison threshold must be set on separate development controls before the independent test. Do not initiate paid API calls without fresh authorization. Report all attempted cases and any missingness. Never use new labels or scores to select, repair or tune v1; a later change must receive a new version and new held-out validation.

The 80-case result is the selection benchmark for v1, not the prospective validation sample. No deployment or manuscript changes were made as part of the freeze.
