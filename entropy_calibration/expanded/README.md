# Expanded Figure 1 calibration — offline execution

No downloads, API calls, pip installs or model generation. Requires Python 3, the frozen Linux x86-64 `bin/nero_new` executable, this repository checkout, and locally available raw text archives. Poppler `pdftotext` is only required for local PDFs. The full benchmark is **100 fresh paths per each of five processes × five nested lengths × three rules = 7,500 held-out evaluations**, plus **300 fresh English windows × 26 letters = 7,800 letter evaluations**. Actual estimator calls exceed the synthetic evaluation count because selection uses two blocks and multiple nominated words. Existing pilot results and manuscript are unchanged.

## Verified archive paths and exact offline commands

From the current NERO checkout, run:

```bash
cd entropy_calibration/expanded
bash run_offline.sh --inventory
JOBS=12 bash run_offline.sh --synthetic-only
```

The inventory is non-scoring and records candidate counts in runs/english_work/inventory.csv. Gutenberg and arXiv default to the verified sibling Dropbox archive under `../recogai_new/nero/nero-data/table_data/` relative to the NERO root: `gutenberg/human_generated_text` and `arxiv_entropy/papers`. An older `recogai_` copy is a fallback if the primary directory is absent. Set `NERO_ARCHIVE_ROOT` to the local table_data directory if the current checkout is not next to that archive. All five AI model directories are under the current repo's `api_data_collection/generated_txt/` (Claude defaults to api_claude_sonnet_4.0). See RUN_PLAN.md for exact locations.

LOC and US PD raw text were NOT found in the current GitHub or inspected Dropbox archives; their CSVs and JSON profiles cannot regenerate the text. Do not use entropy JSON or truncated length-test copies as raw documents. Supply the raw text locations from the lab if available, via `NERO_LOC_DIR` and `NERO_USPD_DIR` or the original directory flags. Once inventory and staging meet every quota, the original full run is:

```bash
JOBS=12 bash run_offline.sh
```

If the two public-domain sources cannot be recovered, an explicit **separate** 240-document/6,240-letter run is available; this is not the approved 300-document design. Use it only if intentionally accepting the narrower cohort:

```bash
JOBS=12 bash run_offline.sh --available-eight
```

It retains 30 fresh windows in each of the other eight strata, fails if any quota is unmet, and writes english_work_eight, english_eight and figure1_data_eight. No implicit fallback or rescaling of the target. The synthetic run directory is shared and restartable. Inventory checks raw candidate IDs only; normalizing, exact duplicate checks and eligibility happen before scoring. For separate local directories use repeated --gutenberg-dir/--arxiv-dir/--loc-dir/--uspd-dir flags or --ai-dir 'GPT-4=/path/to/texts'. The launcher records actual stage commands, UTC starts/exits and Git HEAD in runs/run_record.tsv, and captures output in runs/run_<id>.log. The tracked RUN_PLAN.md records the intended experiment, not a claim that it has run.

Preparation prints candidate counts, checks 80k normalized symbols, logs exclusions, freezes source/window SHA-256s, and stops without scoring if a stratum is short. No source is chosen using existing NERO values or detector eligibility. Gutenberg metadata `human_text_categories/guten.csv` is used only for subject-based genre assignment; fiction is explicit and nonfiction is a conservative expository-subject heuristic (audit selected subjects/titles before submission). Gutenberg filenames must match ID (Guten_index<ID>.txt, pg<ID>.txt, <ID>.txt or <ID>-0.txt); arXiv filenames must encode an archived ID (PAPERS_YYMM.NNNN.txt or YYMM.NNNNN[vN].pdf/txt), before Nov 2022. LOC/US PD filenames must exactly match their repository detection table's first column. Ambiguous duplicate filenames are excluded. Model filenames must be base-generation stems with numeric ID (not rewrites). Pilot IDs and exact window hashes are excluded. Cross-generator shared topics are retained and recorded; the sample is not genre-matched or a random sample of English. Human raw-text directory availability and all 30-per-stratum quotas must be verified locally; derived CSVs alone are insufficient.

## Standard compression benchmark

From the repository root, run

```bash
cd entropy_calibration/expanded
python3 -m unittest -v test_compression
python3 run_compression.py --seeds 1 --jobs 2 --out runs/compression_smoke
python3 run_compression.py --jobs 8
```

Python standard library only, including gzip and lzma. No NERO executable,
network access, raw texts or model calls. Use the tracked runs/synthetic
protocol. The smoke run selects seed 1 of each source at **all five lengths**.
The full run regenerates 500 paths using the original generator and RNG,
retains only the third million-symbol block, and scores its five nested
prefixes independently. The first two blocks never train a compressor.
Each prefix starts a new stream. Five lengths from one path are dependent.

Primary comparison: gzip (DEFLATE level 6) and XZ (LZMA2 preset 1) on
binary data packed MSB first, a=0 and b=1, with no padding. An ASCII
sensitivity check uses one byte per a/b symbol. Neither stream includes
the file newline. Estimate = 8 × complete compressed bytes / original
symbols, including container metadata, with no clipping. A value above
one is possible even for a binary source. These are finite code lengths
for the specified codecs and representations. They do not bound the
accuracy of other entropy estimators.

Outputs under runs/compression/:

- validation.csv contains 10,000 compression measurements (2,500 blocks
  × two codecs × two encodings), including compressed sizes and block IDs.
- summary.csv reports source-specific and pooled recovery within 0.05
  bits/symbol, signed bias and mean absolute error. It also includes
  the three saved NERO rules when the reference validation.csv is present.
  Missing estimates count as misses. Bias and MAE use scored blocks only.
- checks.json reports third-block SHA-256 matches against available
  checkpoints (including the newline in the hash only), plus support
  and truth checks against saved fixed_a rows. Counts alone do not prove
  byte identity. A mismatch aborts summarization.
- protocol.json freezes settings and paths/ holds resumable results.
  Choose a fresh --out for a new seed count or script revision. Codec
  versions can affect sizes. Record the Python, zlib and liblzma versions
  when reproducing exact byte counts.

The tracked compression_reference/ directory contains the full reference
summary, protocol and verification counts (Python 3.12.16, zlib 1.3.2,
liblzma 5.8.1). This run verified the 25 seed-1 hashes available locally
and all 2,500 archived support counts. A full checkout can check more hashes.
NERO per_path_5 and per_path_10 use two additional selection blocks.
The compressors see only the evaluation block, so the adaptive comparison
has unequal access to selection data. fixed_a is the single-block baseline.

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


## Build the expanded Figure 1 PDF

From this directory after the experiment and summary stages complete:

```bash
python3 build_figure1.py --data runs/figure1_data_eight
xdg-open runs/figure1_data_eight/figure1.pdf
```

For the original ten-stratum run substitute `runs/figure1_data`. The builder reads existing CSVs and compiles with `pdflatex` (standalone, lmodern, PGFPlots 1.18); no NERO calls. Panels a/b default to 500k symbols per block; `--symbols 1000000` changes both. Panel a displays median and 5th–95th percentiles among supported paths, panel b supported signed relative errors, panel c the five-length recovery curve including unsupported misses with pointwise stratified path-bootstrap 95% intervals. Panel d medians/IQRs; panel e medians/IQRs/full ranges of paired differences for complete profiles; panel f includes rank 4+ and incomplete q profiles. Counts and annotations are data-driven. The figure uses the selected summary directory only; it does not mix pilot and expanded results. `--prepare-only` produces all plot-ready CSVs and TeX without compiling. Build log and input hashes are in `figure1_build/`. PDF remains separate from manuscript until approved.
