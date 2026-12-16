#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
fig="$repo/paper_data/nero_manuscript/revised_figures"
pred="$repo/entropy_calibration/lower_tail/runs/replacement_v1/archive_variable_shared_cv_nb012/cv_oof_predictions.csv"
# Add the pooled group-bootstrap intervals if the original predictions are present.
if [[ -f "$pred" && ! -f "$fig/data/pooled_ci.csv" ]]; then
  python3 "$repo/entropy_calibration/lower_tail/bootstrap_pooled_figure.py" "$pred" --out "$fig/data/pooled_ci.csv"
fi
# Regenerate deterministic topic/time summaries from the archived matched data if requested.
if [[ "${REGENERATE_TOPIC_TIME:-0}" == 1 || ! -f "$fig/data/topic_time/gutenberg_detailed_topics.csv" ]]; then
  python3 "$fig/prepare_topic_time.py"
fi
cd "$repo/tex"
mkdir -p Figures/External
# TikZ tracks picture tokens. Invalidate the corresponding hashes for changed inputs.
for name in nero-fig1 nero-fig2 nero-figS1; do
  pdf="Figures/External/$name.pdf"
  inputs=("$fig/data")
  if [[ $name == nero-fig1 ]]; then inputs=(Figures/Atlas); fi
  if [[ ! -f $pdf || main2.tex -nt $pdf ]] ||
     [[ -d ${inputs[0]} && -n $(find "${inputs[0]}" -type f -newer "$pdf" -print -quit) ]]; then
    rm -f "Figures/External/$name.md5"
  fi
done
latexmk -pdf -shell-escape -interaction=nonstopmode -halt-on-error main2.tex
