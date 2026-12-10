#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: run_pilot.sh [-d DEPTH] [-M MAX_CUTOFF]
  -d, --depth       Candidate budget (default: 20000)
  -M, --max-cutoff  Run cutoffs 0 through MAX_CUTOFF (default: 40)
  -h, --help        Show this help
USAGE
}

depth=20000
max_cutoff=40
while (( $# )); do
  case "$1" in
    -d|--depth|-M|--max-cutoff)
      if (( $# < 2 )) || [[ ! $2 =~ ^[0-9]{1,10}$ ]] ||
         (( 10#$2 >= 2147483647 )); then
        echo "$1 requires a nonnegative integer below 2147483647" >&2
        exit 2
      fi
      case "$1" in
        -d|--depth) depth=$((10#$2)) ;;
        *) max_cutoff=$((10#$2)) ;;
      esac
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
bin="$here/../bin/nero_new"
archive="$here/symbols.tar"
[[ -x $bin ]] || { echo "Executable not found: $bin" >&2; exit 1; }
[[ -r $archive ]] || { echo "Archive not found: $archive" >&2; exit 1; }
work=$(mktemp -d "${TMPDIR:-/tmp}/nero-pilot.XXXXXX")
tar -xf "$archive" -C "$work"
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1

inputs=(
  binary/run_01_iid
  binary/run_01_xor
  lorenz/run_01_8192_x
  lorenz/run_01_8192_symbol_iaaft
)

printf 'Candidate depth: %s; cutoffs: 0–%s\n' "$depth" "$max_cutoff"
for input in "${inputs[@]}"; do
  gzip -dc "$work/$input.txt.gz" > "$work/$input.txt"
  "$bin" -f "$work/$input.txt" -w 0 -x 0 -R 1 \
    -d "$depth" -M "$max_cutoff" --shared-counts -o "$work/$input.json"
done

python3 - "$work" "$max_cutoff" "${inputs[@]}" <<'PY'
import json
import math
import statistics
import sys
from pathlib import Path

root = Path(sys.argv[1])
expected = int(sys.argv[2]) + 1
for name in sys.argv[3:]:
    p = root / (name + ".json")
    rates = json.loads(p.read_text())["entropy_rate"]
    if len(rates) != expected or not all(map(math.isfinite, rates)):
        raise ValueError(f"{p}: expected {expected} finite rates, got {len(rates)} entries")
    print(f"{p.stem:30s} median={statistics.median(rates):.3f} bits/symbol")
PY
echo "Full profiles: $work"
