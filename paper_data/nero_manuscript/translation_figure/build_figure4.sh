#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
analysis="$repo/results/cross_language_gutenberg/expanded"
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
python3 "$analysis/run_offline.py" replay --out "$temp/replay"
mkdir -p "$here/data"
cp "$temp/replay/figure_data/"* "$here/data/"
if [[ ${1:-} != --csv-only ]]; then
  cd "$here"
  pdflatex -halt-on-error -interaction=nonstopmode translation_figure.tex
fi
