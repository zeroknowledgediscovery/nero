# NERO Figure 3: cohort, genre, and matched-fiction results

From the repository root, run:

```bash
bash tex/NERO_NMI_R2/figure3/build_figure3.sh
```

This regenerates `data/` and `figure3.pdf` offline. Use `--csv-only` to
regenerate just the tables. The build requires Python 3 and, for the PDF,
a local LaTeX installation with pdfLaTeX, standalone and PGFPlots (compat
1.18). It needs no raw texts, private files, prior ZIPs, NERO binary,
network, or new model generations.

The archive and standardized window inputs come from tracked NERO data.
The matched-fiction and US-PD inputs are the frozen per-document q scores
in `inputs/`, projected from the seeded random-80K pilots (December 11,
2026; seed 20261211; one contiguous crop per cutoff; identical q anchor).
The US-PD source identifiers, public OCR links and hashes are recorded
in its CSV. The build reproduces the analyses and rendering, not the
underlying raw-text NERO runs.

- **a:** Notebook 012's 8,357 eligible archived records in 13 cohorts. Scores
  are medians of positive finite archived cutoff estimates; raw scalar
  entropy_rate columns are not used. Input tables are checksum-verified.
- **b:** 30 per Gutenberg fiction, Gutenberg nonfiction, and arXiv stratum
  from the standardized Figure 2 figure input (fixed normalized prefixes);
  and 89 US-PD OCR reruns (random 80K windows per cutoff). q held fixed.
  US-PD transcripts are labeled by “oral history” or “transcript” in
  archive titles. These are selected reference samples, not a genre
  breakdown covering all 8,357 texts. LOC is shown in panel a only.
- **a/b:** Gaussian smoothing uses a common bandwidth of 0.06 bits/symbol.
  Each ridge is normalized to the same peak height to compare shape, not
  prevalence. Circles are empirical medians; bars show IQR.
- **c:** From the random 80K pilot, fixed-q per-text medians, using the larger
  panel for each model. Dots are paired Gutenberg-minus-model differences,
  jittered vertically for readability. Diamond and whiskers are the mean
  and a 95% within-theme paired bootstrap interval (20,000 draws, seed 42),
  conditional on the chosen pairs and window draw. The model panels overlap
  in their human references and should not be pooled.

The R2 manuscript includes the standalone PDF as Figure 3. Build it before compiling the manuscript.

Panel a displays 0–2 bits/symbol. The density estimation, medians, IQRs,
and counts are calculated on the full archive, without filtering by rate.
