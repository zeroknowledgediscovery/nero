# Long-form humanized AI: GPTZero and NERO editing-response analysis

**Frozen candidate (2026-12-23):** see [FROZEN.md](FROZEN.md), [frozen_manifest.json](frozen_manifest.json), and [frozen_inference.py](frozen_inference.py) for the locked, no-refit configuration and prospective evaluation plan. The 0.960 AUC candidate is preferred over the retrospective 0.9675 variant. The original exploratory reproduction below is retained unchanged.
Date: 2026-12-23. Cohort: the 40 AI passages in the parent folder, generated independently of detector feedback, and 40 Gutenberg human controls sampled without replacement from 111 previously assessed human texts (seed 20261223, sorted document IDs, distinct corpus groups). The human controls are exactly 70,000 normalized characters; the AI passages are 60,264–68,263 normalized characters. GPTZero received the original text with case, punctuation and formatting; NERO uses its normal preprocessing. The human excerpts were hash-verified against exact MCC fold-1 windows. GPTZero English model 5.0b is API version `2026-11-04-base`. All 80 GPTZero results were HUMAN_ONLY; no Mixed outputs.

## Results
| Method | AUC | Human false flags | Humanized AI detected |
|---|---:|---:|---:|
| GPTZero default | 0.921875 | 0/40 | 0/40 |
| Frozen NERO (cutoff 0.236595) | 0.869375 | 0/40 | 1/40 |
| Frozen NERO (cutoff 0.003) | 0.869375 | 4/40 | 17/40 |
| Original two-stage NERO (locked cutoff) | 0.917500 | 3/40 | 28/40 |
| Broader editing-response candidate (0.5 unified score) | 0.960000 | 0/40 | 33/40 |
| Broader candidate (threshold selected on prior control set) | 0.960000 | 1/40 | 35/40 |

The optimized retrospective variant reached AUC 0.9675. GPTZero's continuous nonhuman probability is `1 - P(human)`; its vendor default is different from retrospective threshold calibration. AUC 0.9175 preserves rank among bypass cases; assigning all bypass cases exact 0/1 gives 0.8721875.

## Reproduction (no API, binaries, or model weights required)

From this folder:

```bash
python -m pip install -r requirements.txt
python reproduce.py --out reproduced
python reproduce.py --sweeps --out reproduced
```

The first call fits the low-capacity candidate from archived per-letter medians and reproduces the headline AUC and exact decisions; it asserts the headline results. The second regenerates the three parameter sweep CSVs. Reports and all per-document scores are written to the requested output directory, leaving archived inputs unchanged. The supplied CSVs separate original scores, GPTZero outputs, older cascade, candidate predictions, and exploratory sweeps. Data/paired_medians_*.csv stores every paired 26-letter response, exact input and rewrite SHA-256s, raw Q02 and frozen classifier scores for 76 rewritten documents. These medians are sufficient statistics for the full response model, so no proprietary model or executable is needed to regenerate the numbers. The raw native profiles and complete rewritten texts are retained in the separately saved research archives; these are not required for the statistical reproduction.

## Two-stage protocol
Original frozen MCC >60K classifier, positive AI score s. Bypass if s <= 0.001 (Human), or s > 0.23659514347019941 (AI); otherwise apply a full meaning-preserving neutral AI editorial rewrite. The rewrite prompt was: "Rewrite the entire passage for clarity and readability, retaining all substantive details, order, viewpoint, tone, and approximate length. Do not summarize, add new information, or make changes based on any classifier feedback." All chunks were completed before NERO scoring; contiguous chunks, no selective editing, approximately 8,000 normalized characters per chunk (prior cohorts approximately 1,600 words). Compare equal-length normalized prefixes to control for length. All 26 supported letter medians are computed over finite strictly positive entropy estimates for 41 cutoff values. The 6 response features:
1. Change in classifier log odds.
2. Change in strict Q02.
3. Mean signed entropy shift among the three lowest original letter medians.
4. Median signed shift over the 26 letters.
5. Mean absolute shift over the 26 letters.
6. Fraction of letter medians increasing.

Fit standardized class-balanced ridge logistic regression, C=0.03, using 37 prior rewrites (10 AI, 27 human; disjoint from all 80 comparison documents). For the candidate, use a single logit statistic z: clear Human bypass logit(s)-logit(0.001), clear AI bypass 3+logit(s)-logit(0.23659514347019941), otherwise logit(p) where p is the response regression prediction. Sigmoid(z) is the unified score, not a calibrated posterior probability. The natural cutoff is z>0; the development-calibrated cutoff is approximately -0.06005927 (three false flags among 71 prior humans, with leave-one-out probabilities for development routed cases). Routing is unchanged. The candidate's fit and selection were exploratory using prior data; the comparison cohort has been examined previously and requires fresh prospective evaluation before deployment. The 0.9675 variant subtracts 3*(Q02-1.1) from z and was selected retrospectively.

## Optional raw re-scoring
`data/runtime_fingerprints.json` specifies the frozen private executable, classifier and feature-schema hashes. Supply authorized local copies only. `score_pair.py` takes the exact archived normalized original and rewritten texts for a document; it checks hashes, recomputes the native profiles, and checks all 52 medians and frozen classifier values. Use a repository checkout containing the original engine and training helper code; LightGBM 4.7.0 is also required.

```bash
python score_pair.py original.txt rewritten.txt --repo /path/to/nero --binary /private/nero_new --model /private/gt_60k.txt --document 01_laundry_committee_1971 --out verified_pair.json
python reconstruct_human_inputs.py --source-root /path/to/nero-data --out human_inputs
# Verify, with NO billable API calls:
python scan_gptzero.py ai --texts .. --out api_results_ai
python scan_gptzero.py human --texts human_inputs --out api_results_human
```

The scanner requires explicit `--send` and `GPTZERO_API_KEY` for any paid request; use only with authorization and review of the account limit. API outputs are version- and time-dependent. Saved per-document predictions, not future API responses, reproduce these results. The script never resubmits a document with an uncertain prior attempt. Do not commit credentials, raw API response IDs, account billing records, or proprietary runtime files.

## Files
- `results/gptzero_ai.csv`, `results/gptzero_human.csv`: separate GPTZero scores and NERO comparison fields, input hashes and model versions.
- `results/nero_ai_stage1.csv`, `results/nero_ai_frozen_cascade.csv`: all frozen original and rewrite stage outputs.
- `results/nero_broader_candidate.csv`: all 80 candidate outputs; summaries and sweeps separate.
- `results/nero_prior_111_human_97_ai_5_edited_ai.csv` and prior rewrite result CSVs: development evidence.
- `data/cohort_scores.csv`: all comparison and development records including bypass controls.
- `data/paired_medians_*.csv`: per-anchor before/after feature inputs with hashes, grouped by prior training, older held-out, additional human controls and new AI.
- Human sample manifests, exact MCC window hashes, and runtime fingerprints are in `data/`. The original AI generation manifest is in the parent folder.

## Standalone long-form section

Build the expanded 12-page section (three detector methods, paired AUC and fixed-cutoff uncertainty, matched false-flag budget table, six-feature response summaries and scatterplot, full mathematical methods, and generation protocol):

```bash
python -m pip install -r requirements.txt reportlab==4.4.10 matplotlib==3.10.8
python section.py /private/nero_long_edit_response_v1_parameters.json
```

The private parameter JSON is required and hash-checked. This verifies archived frozen scores without refitting before rendering `NERO_long_form_expanded.pdf`. The PDF includes fitted parameters and is retained privately. The three summary CSVs under `results/section_*.csv` are regenerated offline; the retrospective ROC threshold sweep is descriptive only. No private base classifier or paid API is required.
