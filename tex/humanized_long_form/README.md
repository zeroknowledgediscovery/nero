# NERO long-form humanized-prose companion section

Standalone NMI-style manuscript draft. The original `tex/main2.tex` is unchanged. `section.tex` is the Results subsection; `methods.tex` specifies the mathematical procedure, sequential inference algorithm and statistics; `supplement.tex` contains supporting tables, full per-document score tables, model/API provenance and the complete generation protocol. `figure.tex` is native TikZ/PGFPlots using the same `paper` style, panel headings, teal/gray palette and typography as the NMI draft. `nmi_figure_style.tex` is copied from main2's preamble.

Compile from the repo root:
```bash
cd tex/humanized_long_form
latexmk -pdf main.tex
```

The figure CSVs and supplementary TeX are tracked, so Python is not needed for compilation. To regenerate them, install the experiment's requirements and run:
```bash
python -m pip install -r ../../humanized_astra_63_long_20261223/analysis_20261223/requirements.txt
python prepare_figure_data.py
# Optional: include the frozen fitted parameter table and verify all 80 archived predictions
python prepare_figure_data.py --params /private/nero_long_edit_response_v1_parameters.json
latexmk -pdf main.tex
```
The fitted coefficients are not committed; the optional hash-verified parameter table is written to gitignored `private_weights.tex`. Do not publish a PDF containing that table. No model fitting, external API or native binary is needed for the draft.

For later integration into the NMI manuscript, define `\humanizedroot` as `humanized_long_form` and `\humanizeddata` as `humanized_long_form/data` when compiling from `tex/`; insert `section.tex` in Results, `methods.tex` in Methods, and `supplement.tex` in the supplementary section. The NMI preamble already defines the PGFPlots style. `main.tex` is only the standalone preview wrapper. If needed, unstar or renumber subsection headings for the final manuscript. Neither the frozen detector nor the live manuscript has been changed.

The individual score tables are generated offline from the original archived results and the verified request provenance: `python prepare_score_table.py`. The full-precision joined table is `data/document_scores.csv`; the 80 request records are in `data/gptzero_request_provenance.csv`. No calls to GPTZero are made.
