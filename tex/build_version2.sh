#!/usr/bin/env bash
# Optional convenience only. All figure inputs are tracked.
set -euo pipefail
cd "$(dirname "$0")"
exec latexmk -pdf -halt-on-error -interaction=nonstopmode version2.tex
