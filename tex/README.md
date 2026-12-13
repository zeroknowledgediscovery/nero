# Manuscripts in tex

**Current:** `main2.tex` and `main2.bib`, built from the latest NERO consolidated manuscript. Its PGFPlots figures, frozen data and scripts are in `../paper_data/nero_manuscript/`.

**Legacy PNAS:** `main.tex`, `main.pdf`, and their support files (including `Figures/`, `BibLib1.bib`, `tom.bib`, `SIpnas.tex`, `methods.tex`, the PNAS class and bibliography style) are preserved.

**Other legacy drafts:** Earlier NMI and IEEE manuscript sources/PDFs are in `../docs/manuscript_archive/`.

Build the current article from the repository root:

```bash
bash tex/build_main2.sh
```

This first rebuilds all three vector figures from frozen tables, then produces `tex/main2.pdf`. The PDF is a locally generated build artifact, not a tracked file. `tex/main.pdf` is the historical PNAS PDF.
