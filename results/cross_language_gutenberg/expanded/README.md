# French and German translations of English fiction

This experiment pairs each French or German text with its English source. It covers two different translation settings.

* Published editions come from a frozen Project Gutenberg MARC catalogue. The search first matches author and work, consolidates alternate editions, then applies documented edition and length checks. Each work counts once per target language. The earlier nine pairs in each language are included and rescored. The selected editions, directions, exclusions, and source checksums are in `results/published_eligibility.csv`.
* For machine translation, the source frame is the union of the two manuscript fiction panels. It contains 322 distinct English sources, comprising 78 Gutenberg books and 244 model-generated stories from five model families. We translate the first 80,000 Unicode characters of each eligible source into both languages. The output of a common translation engine is measured for every source group. The five model-family labels identify the English writers. `results/source_frame.csv` preserves membership in the original panels.

## Replay all numerical results offline

From the folder containing this file, run the following. The replay uses Python 3.11 or newer and the standard library.

```bash
python3 run_offline.py replay --out replay
```

The command reconstructs `pairs.csv`, `summary.csv`, `repeatability.csv`, the secondary theme-matched comparisons, and the plot coordinates from `results/cutoffs.csv.gz`. It verifies the regenerated numerical tables against the references. `language_concordance.csv` counts how often the same English source scored higher in French and lower in German. Each cutoff row includes the source and target text hashes, window starts, seed, anchor and both NERO estimates. English and target use the same anchor within a comparison. French uses q and German v. The two seeds are repeated measurements of the same works.

`summary.csv` reports the median of within-work ratios, their quartiles, the two marginal medians, their ratio, and a sensitivity estimate using cutoffs jointly usable on both sides. Filter on `subset=all` and `seed=20261212` for the primary result. `all_argos` pools distinct machine translations. Within each language, `*_argos` gives each source family separately. Each `theme_summary.csv` row compares the book and model output in the original theme pairing, first in English and then in translation, using this experiment's 60,000-symbol windows. These are secondary contrasts. Machine-translation ratios and independently published-edition ratios refer to different sources and window lengths.

## Rescore every frozen text offline

The accompanying offline kit contains this directory's code and frozen results, `data/inputs.csv`, the content-addressed English and translated texts in `data/texts/`, and the Linux x86-64 NERO executable. Extract the kit and change into its top-level directory.

```bash
chmod +x bin/nero_new
python3 run_offline.py estimate --data data --binary bin/nero_new --jobs 4 --out rescored
```

The estimator checks each text against its SHA-256 digest in `results/manifest.csv`. Each cutoff has one crop in each text at the same relative position. Primary and repeat seeds are 20261212 and 20261213. Published pairs use 80,000 normalized symbols and machine-translated pairs use 60,000. NERO uses depth 200,000, one rerun, 41 cutoffs (0 through 40) and shared counts. The document estimate is the median of its finite, strictly positive cutoff estimates. The work-level ratio divides the target estimate by the English estimate. Checkpoints let the same command resume an interrupted estimate.

## Regenerate the translations and scores without a network connection

The kit includes both official model packages and wheels for CPython 3.12 on Linux x86-64. With Python 3.12, venv and pip present, run the following from the extracted kit.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-index --only-binary=:all: --find-links runtime/wheels ctranslate2==4.9.2 sentencepiece==0.2.3 numpy==2.4.6 PyYAML==6.0.4
chmod +x bin/nero_new
.venv/bin/python run_offline.py full --data data --runtime runtime --binary bin/nero_new --jobs 4 --translation-threads 3 --out regenerated
```

The full run decodes every eligible English excerpt, saves its French and German text, checks each regenerated text against the saved digest in `translation_checks.csv`, and scores the published editions and new translations. It reports differences explicitly. Independent CPU runs sometimes choose different words with the same weights. The released German core replay compares those wordings and the resulting ratios for 96 English sources in `results/decoder_replay_summary.csv`. The individual independent ratios, cutoff rows and text manifest are stored as `decoder_replay.csv`, `decoder_replay_cutoffs.csv.gz` and `decoder_replay_manifest.csv`. The kit also contains the alternate German text bodies and the four archived French pilot translations. Those four could be regenerated byte for byte on the pilot-compatible local runtime. The freshly decoded French texts used in the expanded run have different hashes; their ratios and the original-pilot ratios are recorded under a common crop protocol. Numerical replay reconstructs this sensitivity analysis. Frozen-text estimation uses the archived wording exactly. Newly decoded text records the CPU description, thread count and requested instruction-set override. The program also verifies the model archives. A repeat run reuses only translation files whose input hash, model hash, version and output hash agree. To prepare equivalent wheels for a different platform while online, run `python3 fetch_runtime.py runtime` on that platform. The supplied NERO executable requires Linux x86-64.

To rebuild the text inputs from a repository checkout and a Gutenberg cache without the preassembled kit, use the commands below from the experiment directory. Omit `--fetch-books` if the numbered UTF-8 Gutenberg files already exist in `book-cache/`. The staging script checks every resulting text against the frozen digest before scoring. A changed source edition will be reported.

```bash
repo_root=$(git rev-parse --show-toplevel)
python3 stage_inputs.py --repo "$repo_root" --books book-cache --out data --fetch-books
python3.12 fetch_runtime.py runtime
```

The French Argos package is English→French 1.9 and the German package is English→German 1.3. The translator uses SentencePiece, CTranslate2 on CPU with int8 and beam width two. Segments are split at sentence or line boundaries and then at 128 input pieces. A segment reaching the 256-output-piece limit is divided and retried. At a single input piece, a constrained retry precedes copying that piece. Every intervention and empty decoded segment is recorded in `results/translation_audit.csv`. Counts apply to an entire excerpt. Extracting the published text uses the Gutenberg body delimiters. Multipart volumes are concatenated in the order listed in the manifest.

## Source selection and figure

The sources for the frame are `entropy_calibration/expanded/runs/english_work/corpus_manifest.csv` and `paper_data/nero_manuscript/figure3/inputs/matched_q_scores.csv`. See `frame.py capture --help` and `frame.py stage --help`. `catalog.py` accepts a local Gutenberg MARCXML ZIP and the earlier translation-pair CSV, `results/cross_language_gutenberg/title_ratios.csv`. `reviewed_editions.csv` preserves the edition adjudications. The frozen matches are in `results/catalog_candidates.csv`. `prepare.py published` reads a local cache of Gutenberg files. Its explicit `--fetch` flag enables acquisition when online. `collect.py` verifies and assembles complete experiment shards into the cutoff, audit and text files. The catalogue snapshot hash is recorded in `results/catalog.json`. Gutenberg edition IDs in the manifest can be resolved at `https://www.gutenberg.org/ebooks/ID`; a plus joins ordered volumes.

To rebuild the same vector figure in the offline kit with a local TeX installation that includes PGFPlots and the standalone class, run the following after the numerical replay.

```bash
mkdir -p figure/data
cp replay/figure_data/* figure/data/
(cd figure && pdflatex -halt-on-error -interaction=nonstopmode translation_figure.tex)
```

In the repository the manuscript source is `tex/main2.tex`, the retained standalone translation draft is `paper_data/nero_manuscript/NERO_Translations.tex`, and the figure source and its CSV inputs are in `paper_data/nero_manuscript/translation_figure/`. The older translation snippets remain in the asset directory for provenance; the active `tex/main2.tex` is standalone.
