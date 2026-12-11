# Expanded Figure 1 calibration — offline execution

No downloads, API calls, pip installs or model generation. Requires Python 3, the frozen Linux x86-64 `bin/nero_new` executable, this repository checkout, and locally available raw text archives. Poppler `pdftotext` is only required for local PDFs. The full benchmark is **100 fresh paths per each of five processes × five nested lengths × three rules = 7,500 held-out evaluations**, plus **300 fresh English windows × 26 letters = 7,800 letter evaluations**. Actual estimator calls exceed the synthetic evaluation count because selection uses two blocks and multiple nominated words. Existing pilot results and manuscript are unchanged.

## Full run (offline)

From the repository root:

```bash
cd entropy_calibration/expanded
JOBS=8 bash run_offline.sh \
  --gutenberg-dir /path/to/gutenberg/texts \
  --arxiv-dir /path/to/arxiv/texts_or_pdfs \
  --loc-dir /path/to/loc/texts \
  --uspd-dir /path/to/uspd/texts
```

Replace the four paths with the local archives on your machine. Repeated directory flags are allowed. Model directories default to repository conventions (GPT-4, GPT-4o, Claude, Gemini, GPT-5); use `--ai-dir 'GPT-4=/path/to/texts'` etc. if stored separately. The wrapper is intended for default output directories and full settings; for alternate work directories or sample counts run the individual scripts below.

Preparation prints candidate counts, checks 80k normalized symbols, logs exclusions, freezes source/window SHA-256s, and stops without scoring if a stratum is short. No source is chosen using existing NERO values or detector eligibility. Gutenberg metadata `human_text_categories/guten.csv` is used only for subject-based genre assignment; fiction is explicit and nonfiction is a conservative expository-subject heuristic (audit selected subjects/titles before submission). Gutenberg filenames must match ID (Guten_index<ID>.txt, pg<ID>.txt, <ID>.txt or <ID>-0.txt); arXiv filenames must encode an archived ID (PAPERS_YYMM.NNNN.txt or YYMM.NNNNN[vN].pdf/txt), before Nov 2022. LOC/US PD filenames must exactly match their repository detection table's first column. Ambiguous duplicate filenames are excluded. Model filenames must be base-generation stems with numeric ID (not rewrites). Pilot IDs and exact window hashes are excluded. Cross-generator shared topics are retained and recorded; the sample is not genre-matched or a random sample of English. Human raw-text directory availability and all 30-per-stratum quotas must be verified locally; derived CSVs alone are insufficient.

## Independent commands

```bash
# Synthetic needs no external text archives.
python3 run_synthetic.py --jobs 8

# After offline staging:
python3 run_english.py --jobs 8

# Build CSVs for Figure 1:
python3 summarize.py
```

For a short synthetic smoke test use a separate run directory:

```bash
python3 run_synthetic.py --seeds 1 --symbols 50000 --jobs 2 --out runs/smoke_synthetic
python3 summarize.py --only synthetic --synthetic runs/smoke_synthetic --out runs/smoke_figure_data
```

A small English smoke test uses `prepare_english.py --per-stratum 1 --work runs/smoke_work` plus the four human directory flags, then `run_english.py --work runs/smoke_work --out runs/smoke_english --jobs 2`. Use separate directories, never mix smoke and full results.

## Frozen protocol and restart

Fresh synthetic master seed 2026121301 differs from pilot 20261212. Each independent path is generated once at 3 million symbols; shorter blocks are nested prefixes of three disjoint blocks. Two selection blocks choose words using the unchanged original nominee rule; the third is evaluated without using the known rate in selection. Support >=60, cutoffs 0–40, candidate budgets 20,000 and 200,000, fixed a and caps 5/10, no crop, one rerun, one OpenMP thread. Missing evaluations count as misses; the 0.05 bits/symbol tolerance is unchanged. Checkpoints keep raw profiles, selected words and input block hashes; scratch inputs are deleted after each path/length. Retrying the identical command skips completed checkpoints. English caches validated per-letter JSONs atomically and recomputes ranks/offset diagnostics on completion. A failed executable is not a statistical miss; fix the failure and resume. Protocol hashes reject altered code/binary/manifest or length settings in existing run directories. Run one invocation per output directory. Adjust JOBS to available RAM/cores; processes are single-threaded.

## Results

- `runs/synthetic/validation.csv`, `protocol.json`, `checkpoints/`: all 7,500 rule-level rows and source/profile provenance.
- `runs/english_work/corpus_manifest.csv`, `candidates.csv`, `selection_log.csv`, `windows/`: 300 staged, checksum-verified text windows.
- `runs/english/letter_results.csv`, `rank_summary.csv`, `q_offset_entropy.csv`, `profiles/`: 7,800 letter rows and completeness-aware comparisons.
- `runs/figure1_data/`: synthetic estimates, normalized errors and common-bin histogram, recovery curve with pointwise 95% stratified path-bootstrap intervals, per-process recovery; English rank/support, letter delta medians/IQR/ranges and offset entropy medians/IQR. English summaries are descriptive, not source-independent confidence intervals.

Raw text and large results remain ignored by Git. Preserve the manifests, protocol and summary CSVs intentionally after reviewing them. This is an expanded experimental design, not completed results; run a smoke test before the full launch. No data from the 50-document pilot are pooled into the new run.
