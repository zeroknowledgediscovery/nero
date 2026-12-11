# Figure 1 expansion — run plan and archive audit (2026-12-11)

Status: planned; full lab run not observed. Source code and corpus location audit only.

## Data sources

Current NERO GitHub main at 86c3fe26c7b9c3eda885c2b2f4b48a92285bf38b:

| Stratum | Raw source relative to NERO root | Audit |
|---|---|---|
| GPT-4 | api_data_collection/generated_txt/api_gpt4.0 | 50 .txt files listed |
| GPT-4o | api_data_collection/generated_txt/api_gpt4o | 307 .txt files listed |
| Claude Sonnet 4 | api_data_collection/generated_txt/api_claude_sonnet_4.0 | 1,000 listed (API listing limit); alternate ai_data/claude_sonnet_4/generated_text also exists |
| Gemini 2.5 Pro | api_data_collection/generated_txt/api_gemini_2.5_pro | 1,000 listed (API limit) |
| GPT-5 | api_data_collection/generated_txt/api_gpt5.0 | 219 listed |
| Gutenberg fiction/nonfiction | ../recogai_new/nero/nero-data/table_data/gutenberg/human_generated_text | verified Dropbox folder and Gutenberg filename example |
| arXiv | ../recogai_new/nero/nero-data/table_data/arxiv_entropy/papers | 50 raw entries listed, 46 with pre-Nov-2022 IDs matching legacy CSV and >=80k raw bytes before pilot exclusion/normalization |
| LOC public domain | raw location not verified | only detection CSV and entropy JSON in current repo; searches for sample filename found JSON only |
| US public domain | raw location not verified | only detection CSV and entropy JSON in current repo; searches for sample filename found JSON only |

Dropbox root for human archive: /ZED/Research/recogai_new/nero/nero-data/table_data. Relative paths assume current checkout is /ZED/Research/nero (or corresponding locally synced folder). The exact local mount is unknown. Older /ZED/Research/recogai_/nero/nero-data/table_data copies also exist. Archive versions and normalization may reduce eligibility. No raw LOC/US text was located in inspected locations; do not infer absence from the user's entire lab filesystem. The 150k length-test text folder is a derivative benchmark, not substituted.

## Intended full design

- Synthetic: five known-rate generators, 100 independent paths per process, fresh seed 2026121301; 50k/100k/200k/500k/1M nested windows; three synchronization rules; 7,500 held-out evaluations.
- English: ten strata of 30 fresh 80k normalized windows, seed 2026121302, 26 letters per document = 7,800 evaluations. Pilot IDs and exact window hashes excluded. No score-based selection. Freeze checksums/manifest before scoring; stop if quotas unmet.
- Pinned corrected binary and unchanged cutoffs/support/depth; one thread per process. Summary uses 2,000 paired stratified path-bootstrap replicates for synthetic recovery. Optional eight-stratum 240-window design is separate and requires explicit invocation, not a replacement of the full experiment.

## Commands (from NERO root)

```bash
cd entropy_calibration/expanded
bash run_offline.sh --inventory
JOBS=12 bash run_offline.sh --synthetic-only
# Only when the ten raw-text strata are available:
JOBS=12 bash run_offline.sh
# Alternative only if the narrower cohort is accepted:
# JOBS=12 bash run_offline.sh --available-eight
```

Actual execution logs: runs/run_record.tsv (UTC, Git HEAD, command, stage start/exit), runs/run_<id>.log. Protocol/checkpoint and figure CSV locations in README. Local run logs are gitignored; intentionally export the run record and summary CSVs after completion. Do not mark results as completed based on this plan alone.


### Lab inventory observed (2026-12-11)
User ran `bash run_offline.sh --inventory` on the local checkout and reported the output. Confirmed existing directories `/home/ishanu/Dropbox/ZED/Research/recogai_new/nero/nero-data/table_data/gutenberg/human_generated_text` and sibling `arxiv_entropy/papers`. Raw candidate counts (pilot IDs already excluded where applicable): Gutenberg fiction 2078, nonfiction 1049, arXiv 46, LOC PD 0, US PD 0, GPT-4o 307, GPT-4 50, Claude Sonnet 4 990, Gemini 2.5 Pro 990, GPT-5 209; total 5719. Default LOC/US PD raw directories missing. Inventory establishes raw candidate counts, not normalized length eligibility or unique windows. Recommended explicit eight-stratum alternative for Fig 1 (240 documents / 6240 letter evaluations, balanced 30 per stratum; 90 human and 150 AI), no changes to synthetic design (7500 evaluations). This is a recommendation, not confirmed author approval or completed experiment. Next: from expanded folder run `python3 prepare_english.py --available-eight` to verify eligibility, especially arXiv and GPT-4; if successful `JOBS=12 bash run_offline.sh --available-eight`. Eight-stratum outputs in runs/english_work_eight, runs/english_eight, runs/figure1_data_eight. Preserve the ten-stratum plan separately. No synthetic/English scoring completion reported yet. Inventory output is user-reported; no other run state inferred.


### Expanded calibration completion reported and Figure 1 renderer (2026-12-11)
Author reports the runs completed locally. The ignored `runs/` outputs are not present in GitHub; exact results, selected stratum counts, logs and completion status have not yet been independently verified. Added standalone `entropy_calibration/expanded/figure1.tex` and `build_figure1.py` to consume the six summary CSVs directly (no estimator rerun). Run `python3 build_figure1.py --data runs/figure1_data_eight` from expanded/ (or `--data runs/figure1_data` for ten strata); resulting PDF is `runs/figure1_data_eight/figure1.pdf` and reproducible plotting inputs, metadata/checksums and LaTeX log in figure1_build/. Builder rejects incomplete synthetic length grids or non-expanded cohort counts. Panel a medians and 5th–95th percentiles and panel b signed relative-error distribution at 500k (override --symbols), panel c five-length log-scale recovery with pointwise 95% stratified path-bootstrap intervals, panels d/e IQRs (e also full range), panel f ranks including fourth+ and incomplete. New annotations/counts derived from actual local CSVs, not pilot hardcoding. Main manuscript unchanged. Next: build on lab machine, inspect figure and upload PDF/summary CSVs for review, preserve run record and source manifests. 
