#!/usr/bin/env bash
# Arguments are passed to prepare_english.py; use default full-run settings.
set -euo pipefail
cd "$(dirname "$0")"
jobs="${JOBS:-4}"
python3 prepare_english.py "$@"
python3 run_synthetic.py --jobs "$jobs"
python3 run_english.py --jobs "$jobs"
python3 summarize.py
