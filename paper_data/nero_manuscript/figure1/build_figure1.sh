#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
python3 build_data.py
pdflatex -interaction=nonstopmode -halt-on-error figure1.tex
