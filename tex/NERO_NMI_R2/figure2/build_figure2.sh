#!/usr/bin/env bash
# Rebuild the tables and PDF from the local repository, without network or NERO.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
python3 regenerate_summaries.py
pdflatex -interaction=nonstopmode -halt-on-error figure2.tex
