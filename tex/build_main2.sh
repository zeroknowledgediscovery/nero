#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
fig="$repo/paper_data/nero_manuscript/revised_figures"
pred="$repo/entropy_calibration/lower_tail/runs/replacement_v1/archive_variable_shared_cv_nb012/cv_oof_predictions.csv"
# Add the pooled group-bootstrap intervals if the original predictions are present.
if [[ -f "$pred" && ! -f "$fig/data/pooled_ci.csv" ]]; then
  python3 "$repo/entropy_calibration/lower_tail/bootstrap_pooled_figure.py" "$pred" --out "$fig/data/pooled_ci.csv"
fi
bash "$fig/build.sh"
cd "$repo/tex"
latexmk -pdf -interaction=nonstopmode -halt-on-error main2.tex
