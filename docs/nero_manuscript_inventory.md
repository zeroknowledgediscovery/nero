# Current NERO manuscript: files, inputs and build

**Active paper:** `tex/main2.tex` and `tex/main2.bib`. **Historical PNAS:** `tex/main.tex`, `tex/main.pdf` and their existing auxiliary source files and `tex/Figures/`.

## Minimal build

From the repository root:
```bash
bash tex/build_main2.sh
```
The script uses `paper_data/nero_manuscript/combined_figures/build_figures.sh` to generate all three vector figure PDFs from committed plotting tables, then runs `latexmk` from `tex/` to create `main2.pdf`. The resulting PDF is intentionally ignored. The consolidated source contains all manuscript sections, figures and supplementary tables inline; it does not `\\input` older manuscript fragments.

## Figure source and frozen inputs

| Output | Essential source code | Frozen inputs |
| --- | --- | --- |
| Figure 1 (five panels) | `paper_data/nero_manuscript/combined_figures/figure1.tex`, `style.tex` | `figure1/rates.csv`, `figure1/curves.csv`, `sync_figure/ranks.csv`, `sync_figure/offsets.csv` |
| Figure 2 (five panels) | `paper_data/nero_manuscript/combined_figures/figure2.tex`, `style.tex` | `figure2/data/hist_steps.csv`, `archive_human.csv`, `archive_ai.csv`, `standard_human.csv`, `standard_ai.csv`; `figure3/inputs/uspd_q_scores.csv`, `matched_q_scores.csv` processed by `figure3/build_data.py` |
| Figure 3 (four panels) | `paper_data/nero_manuscript/combined_figures/figure3.tex`, `build_translation_panels.py`, `style.tex` | `translation_figure/data/{published_fr,published_de,pub_summary_fr,pub_summary_de,mt_summary_fr,mt_summary_de}.csv`; `results/cross_language_gutenberg/expanded/results/{theme_pairs,french_window_compression}.csv` |

All paths in the first two columns are relative to `paper_data/nero_manuscript/` where indicated. The figure-building script copies the necessary data into `combined_figures/data/` before compilation.

## Upstream analyses retained for reproducibility

- **Human/model corpus and classification:** `notebooks/paper_results012.ipynb` with frozen `notebooks/results012/` (especially `document_eligibility.csv`, `source_files.csv`, and `test_predictions.csv`). `paper_data/nero_manuscript/figure2/regenerate_summaries.py` and `prepare_plot_csvs.py` regenerate the descriptive English plotting tables.
- **Known-rate calibration and letter-sensitivity validation:** `entropy_calibration/synthetic/` and `entropy_calibration/expanded/`, including `runs/synthetic/validation.csv`, `compression_reference/summary.csv` and `runs/english_eight/letter_results.csv`.
- **Language-pair preparation, offline replay and translation data:** `results/cross_language_gutenberg/expanded/`, including `run_offline.py`, source/edition manifests, frozen per-cutoff data and paired-results CSVs. These remain in place; the final figures require only the subset listed above.
- **Recent detector and feature-development research:** `notebooks/results013/`, other notebooks and `results/detector_comparison_008/` are retained for provenance; they are **not directly required** for rebuilding the three current main-text figures.
- **Historical figure drafts and experimental data:** older snippets, `figures/`, `data/`, `translation_figure/` and standalone figure sources inside `paper_data/nero_manuscript/` remain retained for audit. They should not be confused with the combined three-figure publication suite.

## Branch and manuscript preservation

The research branch `research/nero-translation-expansion-20261212` (former head `8e4f8676a5d5b48412ad6a84b4e47b5f0f952c1d`) is fully merged in the ancestry of main through two-parent commit `997b2e6091ee833a53c22d49ab5e17cfffab00f1`. The five branch-exclusive workflows were copied unchanged to `docs/archive/nero_translation_workflows_20261212/`; they are **not active** under `.github/workflows` because their commands use retired paths and could launch translation workloads. Later scripts/results on main take precedence; earlier versions remain available via `git show 8e4f8676:path/to/file`.

Earlier NMI/IEEE manuscript files and the pre-migration R2 source are archived at `docs/manuscript_archive/`. The old PNAS `tex/main.tex`, tracked `main.pdf` and its support files were not modified. Jupyter checkpoints and substantive experimental outputs have been preserved; purely generated Python bytecode caches were discarded as reproducible artifacts. No data analysis, model fitting or PDF build was performed during this repository refactor.

## Remaining checks

Run `bash tex/build_main2.sh` on a machine with LaTeX and Python 3 to verify PDF render; ensure graphics and bibliography render as expected. When satisfied, delete the now-merged research branch through GitHub's branch UI or `git push origin --delete research/nero-translation-expansion-20261212`. The branch-delete API is not available in the connected GitHub actions here.
