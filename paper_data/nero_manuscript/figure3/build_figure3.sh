#!/usr/bin/env bash
# Regenerate the Figure 3 CSVs and PDF offline from the checkout.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
case "${1:-}" in
  ""|--csv-only) ;;
  *) printf 'Usage: %s [--csv-only]\n' "$0" >&2; exit 2 ;;
esac
if (( $# > 1 )); then
  printf 'Usage: %s [--csv-only]\n' "$0" >&2; exit 2
fi
python3 build_data.py
if [[ "${1:-}" != "--csv-only" ]]; then
  pdflatex -interaction=nonstopmode -halt-on-error figure3.tex
fi
