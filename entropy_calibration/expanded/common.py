"""Offline experiment helpers; no network access."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINARY_SHA = "9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486"

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def sha(path):
    return digest(Path(path).read_bytes())

def atomic(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(raw)
    os.replace(tmp, path)

def save_json(path, obj):
    atomic(path, (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode())

def freeze(path, obj):
    if path.exists():
        if json.loads(path.read_text()) != obj:
            raise RuntimeError(f"Protocol changed: {path}; use a fresh run directory")
    else:
        save_json(path, obj)

def write_csv(path, rows, fields=None):
    rows = list(rows)
    if fields is None:
        if not rows:
            raise ValueError(f"No rows for {path}")
        fields = list(rows[0])
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    atomic(path, out.getvalue().encode("utf-8"))

def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def binary_check(path):
    path = Path(path).resolve()
    if not os.access(path, os.X_OK):
        raise RuntimeError(f"Not executable: {path}")
    if sha(path) != BINARY_SHA:
        raise RuntimeError(f"Expected frozen nero_new SHA-256 {BINARY_SHA}; got {sha(path)}")
    return path
