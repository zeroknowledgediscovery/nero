#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
bash "$repo/paper_data/nero_manuscript/combined_figures/build_figures.sh"
cd "$repo/tex"
latexmk -pdf -interaction=nonstopmode -halt-on-error main2.tex
