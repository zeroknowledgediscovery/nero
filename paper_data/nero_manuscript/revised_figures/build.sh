#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for i in 1 2_compact; do
  latexmk -pdf -interaction=nonstopmode -halt-on-error "figure$i.tex"
done
