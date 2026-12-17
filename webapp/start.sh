#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
# Even an existing venv may be missing packages after a partial install.
if [[ ! -x .venv/bin/python ]]; then
  "$PYTHON" -m venv .venv
fi
if ! .venv/bin/python -c 'import numpy, lightgbm, sklearn, fitz, fastapi, uvicorn, python_multipart' >/dev/null 2>&1; then
  echo "Installing or repairing NERO web app dependencies..."
  if ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
    .venv/bin/python -m ensurepip --upgrade
  fi
  .venv/bin/python -m pip install -r requirements.txt
  .venv/bin/python -c 'import numpy, lightgbm, sklearn, fitz, fastapi, uvicorn, python_multipart'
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
