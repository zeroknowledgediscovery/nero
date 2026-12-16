#!/usr/bin/env bash
# Usage: bash visualization/polar_atlas/figure1.sh [previous_run_directory]
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if (( $# > 1 )); then echo "Usage: $0 [previous_run_directory]" >&2; exit 2; fi
if (( $# )); then
    python3 - "$1/selection.json" <<'PY'
import json, sys
from pathlib import Path
meta = json.loads(Path(sys.argv[1]).read_text())
if meta["depth"] != 100:
    raise SystemExit("Figure 1 requires a depth-100 run for columns 2 and 3.")
PY
    options=(--render-only "$1")
else
    options=(--n-files 10 --seed 42 --depth 100 --window 80000 --bins 512)
fi
python3 "$here/deep_atlas_composite.py" "${options[@]}" \
    --frequency-depth 10 --frequency-limit .25 --iid-limit .25 \
    --frequency-cmap RdBu_r --iid-cmap PuOr_r --recurrence-cmap viridis_r \
    --fields-dir "$here/../../tex/Figures/Atlas"
# TikZ hashes the picture tokens, not updated PNG contents.
rm -f "$here/../../tex/Figures/External/nero-fig1.md5"
