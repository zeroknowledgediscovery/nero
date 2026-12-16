#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
if [[ ! -x .venv/bin/python ]]; then
  "$PYTHON" -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
fi
if [[ ! -f "${NERO_MODEL:-models/full_profile_99sp.txt}" ]]; then
  echo "No 99%-specificity classifier found. Building and calibrating from the frozen archive (no NERO reruns)."
  if [[ -n "${NERO_MODEL:-}" ]]; then
    echo "Custom NERO_MODEL is missing; provide a valid model, or unset NERO_MODEL." >&2
    exit 1
  fi
  .venv/bin/python build_model.py
fi
exec .venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port "${PORT:-8000}"
