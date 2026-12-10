# English: exhaustive single-letter synchronization

This experiment compares every `a`–`z` sync letter on 50 distinct, fixed-length English passages. The space character remains in the input alphabet but is not a candidate. A sync letter is fixed for a run; no rate or author label selects a letter or selects a passage. The six strata are eight Project Gutenberg fiction, six Project Gutenberg nonfiction, six pre-November-2022 arXiv articles (three machine learning, three astronomy/cosmology), and ten saved generations each from Claude Sonnet 4, Gemini 2.5 Pro, and GPT-5. Treat this as a descriptive sensitivity study, not a genre-matched detector comparison, a new-model survey, or a random sample of English. Documents can have related writing topics (including archived prompt IDs and research groups).

## Inputs and provenance

`corpus_manifest.csv` is frozen, ordered, and contains source locators, versioned arXiv PDFs, one exact Git commit for machine-generated files, raw SHA-256 checksums, and checksums of the normalized windows. The Gutenberg links are live editions; the checksums detect changes. The staging script keeps raw and normalized text in ignored local cache directories. The archived sources are used via their original distribution rather than republished here. The ordered candidates and the first-eligible rule are in `prepare_corpus.py`; `selection_log.txt` records selection exclusions. In particular, the originally listed arXiv source `2108.03386v3` was unavailable at the versioned URL; the next eligible prelisted paper was used. The Claude archive ID 8 was too short, so the next eligible ID was used. No exclusions depend on NERO output.

The script downloads each frozen source, extracts arXiv PDFs with Poppler `pdftotext -enc UTF-8 -layout` (verified with v25.03.0), strips the Gutenberg distribution header and footer when marked, lowercases, discards non-ASCII-letter non-whitespace characters, and collapses whitespace to one space. It takes the first 80,000 normalized symbols and writes a single text line with a terminating newline for the CLI. The recorded window checksum excludes the newline. The CLI's raw reader may add one boundary space at line end consistently across runs. arXiv samples retain text extracted from paper front matter and may contain extraction artifacts, including mathematical and tabular material; they are not cleaned prose.

## Reproduce

Run in this folder with Python 3, `curl`, Poppler `pdftotext`, and the Linux `nero_new` executable from the NERO repository.

```bash
python3 prepare_corpus.py
python3 run_sweep.py --binary ../../bin/nero_new --out reproduced --jobs 3
gzip -dc letter_results.csv.gz | cmp - reproduced/letter_results.csv
cmp rank_summary.csv reproduced/rank_summary.csv
cmp q_offset_entropy.csv reproduced/q_offset_entropy.csv
```

If a live edition changes, the stager fails closed on the hash mismatch rather than silently substituting a new excerpt. Restore the matching raw source to `work/source_cache/<document>.txt` (or `.pdf` for arXiv) and rerun. A different PDF text extractor/version may alter a normalized hash even if raw bytes match. The binary for the reported results matches the repository `bin/nero_new` SHA-256 `9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486`. Settings: uncropped raw input, one rerun, one OpenMP thread, fixed letter, `--shared-counts`, candidate budget 200,000, 41 frequency thresholds (0–40). Each included document must have exactly 26 result rows.

## Result files and interpretation

- `letter_results.csv.gz`: compressed table of 1,300 document/letter rows, including all 41 returned rates (`h00`–`h40`), occurrence/support counts and first-symbol statistics. Rank 1 is the lowest rate. Rank and `median_rate` are assigned only for complete profiles (41 positive rates in this English protocol). Rare letters can return zero placeholders at unsupported cutoffs; these must not silently lower a median. `median_nonzero` is diagnostic only and not used for ranking. `q_delta` is letter median minus q median, only when both profiles are complete. Missing values are empty.
- `rank_summary.csv`: one row per document, q support, q rank, minimum competitor and margin. A rank-1 tie is counted as a lowest q result; `letters_below_q` distinguishes strict competitors.
- `q_offset_entropy.csv`: the empirical marginal entropy of the symbol at offsets 1–8 after q. For each document it uses the same eligible q anchors for all eight offsets, and, as a control, the median of 50 equal-count draws of random non-q anchors. This checks how far the lexical predictability extends. It is not a re-estimated NERO rate after removing `u`, a causal ablation, or a proof of hidden-state synchronization.
- `run_metadata.json`: executable hash, flags, document count, and sweep size.

The criteria distinguish two separate questions: whether q consistently yields a low, supported NERO score relative to other single letters, and whether that score is close to the true entropy rate. Only known-rate controls can directly answer the latter. A competitor's exceptionally low score can reflect a document-specific word/name, and a complete q profile is not a guarantee of repeatability on shorter windows.

## Frozen-run check

`q` gave a complete profile in 45/50 windows. It ranked first in 33, second in 11, and third in one. The five incomplete profiles had 30–38 usable `q` anchors. Only `j` and `z` ever had lower supported medians on the same window as a complete `q` profile. Across all 50 windows, 3,543 of 3,700 observed `q`s were followed by `u`: 2,967/2,971 outside arXiv and 576/729 in the arXiv stratum. These are descriptive results on the selected sources, not accuracy estimates or a universal “q is best” result.


## Exploratory genre, topic and generator results (2026-12-10)

Run `python3 analyze_subgroups.py` from this folder (standard library only). It regenerates:

- `genre_q_summary.csv`: complete-profile counts, rate ranges/medians, q rank and anchor support by source, plus arXiv ML versus astronomy.
- `genre_q_auc.csv`: complete-case zero-shot AUC for each human source versus each of the three saved generators. These 80k windows are not matched by genre; 5 incomplete q profiles are excluded, including 3 GPT-5 windows. Pooled AUC 0.8138 (19 human, 26 AI).
- `heldout_topic_auc.csv`: fixed Notebook 012 outer-test scores, joined by numeric `natural_group` topic ID to the 1,000 archived prompts. Six deterministic template families (164 antagonist, 182 competition, 175 life challenge, 165 hero/nemesis, 154 romance, 160 speculative-world prompts). Includes five current API cohorts, 1,326 AI rows across 500 distinct topics, and all 2,734 human controls (2,666 with finite Binoculars). Excludes 119 legacy AI rows whose prompt provenance was not established. The output reports document and distinct topic counts, NERO-only and paired NERO/Binoculars AUC, with ties half-weighted. The human controls are fixed across topics, not topic-matched. Rewrites are retained as in Notebook 012. No retraining or selection on these scores; descriptive and exploratory, not independent validation. No CIs computed; small GPT-4.0 and GPT-5 topic strata require caution. The source predictions use the historical NERO pipeline, not the 80k-window new-binary run. The script is a standard-library reproduction of the directly computed results; it has not been executed in a lab checkout.

The 50-window and larger held-out results are separate experiments; neither establishes genre-invariant detection. A future matched study should cross human and AI topic/genre under common generation prompts and normalization, using new test groups and group-aware uncertainty.
