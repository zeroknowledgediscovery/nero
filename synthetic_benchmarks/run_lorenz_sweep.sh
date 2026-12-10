#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: run_lorenz_sweep.sh [options]
  -d, --depth N       Candidate budget (default: 1000000)
  -M, --max-cutoff N  Inclusive maximum cutoff (default: 40)
  -w, --sync WORD     Letters (ab) or codes (0,1); default: 0 (a)
  --run N             One trajectory, 1–6; omit for all six
  --length N          One length, 8192, 32768, or 65536; omit for all three
  --control TYPE      symbol or continuous (default: symbol)
  -o, --out DIR       New output directory; omit for a temporary directory
  -h, --help          Show this help
USAGE
}
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source "$here/sync_args.sh"

die() { printf '%s\n' "$*" >&2; exit 2; }

depth=1000000
max_cutoff=40
sync=0
runs=(01 02 03 04 05 06)
lengths=(8192 32768 65536)
control=symbol
out=''
while (( $# )); do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    -d|--depth|-M|--max-cutoff|-w|--sync|--run|--length|--control|-o|--out)
      (( $# >= 2 )) || die "Missing value for $1"
      case "$1" in
        -d|--depth|-M|--max-cutoff)
          [[ $2 =~ ^[0-9]{1,10}$ ]] && (( 10#$2 < 2147483647 )) ||
            die "$1 requires a nonnegative integer below 2147483647"
          case "$1" in
            -d|--depth) depth=$((10#$2)) ;;
            *) max_cutoff=$((10#$2)) ;;
          esac ;;
        -w|--sync)
          parse_sync_word "$2" || die "$1 expects letters or comma-separated codes 0–25"
          sync=$2 ;;
        --run)
          [[ $2 =~ ^0?[1-6]$ ]] || die "$1 must be 1–6"
          printf -v one '%02d' "$((10#$2))"
          runs=("$one") ;;
        --length)
          case "$2" in
            8192|32768|65536) lengths=("$2") ;;
            *) die "$1 must be 8192, 32768, or 65536" ;;
          esac ;;
        --control)
          case "$2" in symbol|continuous) control=$2 ;; *) die "$1 must be symbol or continuous" ;; esac ;;
        -o|--out)
          [[ -n $2 ]] || die "$1 requires a directory"
          out=$2 ;;
      esac
      shift 2 ;;
    *) die "Unknown argument: $1 (see --help)" ;;
  esac
done

bin="$here/../bin/nero_new"
archive="$here/symbols.tar"
[[ -x $bin ]] || die "Executable not found: $bin"
[[ -r $archive ]] || die "Archive not found: $archive"
if [[ -n $out ]]; then
  mkdir -- "$out" || die "Choose a new output directory with an existing parent"
else
  out=$(mktemp -d "${TMPDIR:-/tmp}/nero-lorenz.XXXXXX")
fi
out=$(cd -- "$out" && pwd)
case "$control" in symbol) suffix=symbol_iaaft ;; continuous) suffix=iaaft ;; esac

inputs=()
for run in "${runs[@]}"; do
  for n in "${lengths[@]}"; do
    for kind in x "$suffix"; do
      inputs+=("lorenz/run_${run}_${n}_${kind}.txt.gz")
    done
  done
done
tar -xf "$archive" -C "$out" -- "${inputs[@]}"
parse_sync_word "$sync"
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1
printf 'Depth: %s; cutoffs: 0–%s; sync: %s (codes: %s); control: %s\n' "$depth" "$max_cutoff" "$sync_word" "${sync_codes[*]}" "$control"
for gz in "${inputs[@]}"; do
  f="$out/${gz%.txt.gz}"
  gzip -dc "$out/$gz" > "$f.txt"
  if ! grep -Fq -- "$sync_word" "$f.txt"; then
    echo "Warning: sync word $sync_word is absent from $gz; zero rates are unsupported" >&2
  fi
  "$bin" -f "$f.txt" -w "${sync_codes[@]}" -x 0 -R 1 -d "$depth" \
    -M "$max_cutoff" --shared-counts -o "$f.json"
done

python3 - "$out" "$depth" "$max_cutoff" "$sync_word" "${sync_codes[*]}" "$control" "$suffix" "${runs[*]}" "${lengths[*]}" <<'PY'
import csv
import json
import math
import statistics
import sys
from pathlib import Path

out, depth, max_cutoff, sync_word, sync, control, suffix, runs, lengths = sys.argv[1:]
sync_codes = list(map(int, sync.split()))
out = Path(out)
max_cutoff = int(max_cutoff)
runs, lengths = runs.split(), lengths.split()

def rates(run, n, kind):
    p = out / "lorenz" / f"run_{run}_{n}_{kind}.json"
    values = json.loads(p.read_text())["entropy_rate"]
    if len(values) != max_cutoff + 1 or not all(map(math.isfinite, values)):
        raise ValueError(f"{p}: expected {max_cutoff + 1} finite cutoff values")
    return values

with (out / "median_gaps.csv").open("w", newline="") as mf, (out / "cutoff_gaps.csv").open("w", newline="") as cf:
    medians, cutoffs = csv.writer(mf), csv.writer(cf)
    medians.writerow(["symbols", "run", "original_median", "surrogate_median", "original_minus_surrogate"])
    cutoffs.writerow(["symbols", "run", "cutoff", "original", "surrogate", "original_minus_surrogate"])
    print("symbols   " + "    ".join(f"run{r}" for r in runs))
    for n in lengths:
        row = []
        for run in runs:
            a, b = rates(run, n, "x"), rates(run, n, suffix)
            ma, mb = statistics.median(a), statistics.median(b)
            medians.writerow([n, run, ma, mb, ma-mb])
            cutoffs.writerows([n, run, k, x, y, x-y] for k, (x, y) in enumerate(zip(a, b)))
            row.append(f"{ma-mb:+.4f}")
        print(f"{int(n):7d}   " + "  ".join(row))

(out / "run_settings.json").write_text(json.dumps({
    "depth": int(depth), "max_cutoff": max_cutoff, "sync": sync_codes[0] if len(sync_codes) == 1 else sync_codes,
    "sync_word": sync_word, "sync_codes": sync_codes,
    "control": control, "runs": [int(r) for r in runs],
    "lengths": [int(n) for n in lengths], "reruns": 1, "crop": False,
    "shared_counts": True,
}, indent=2) + "\n")
PY
printf 'Profiles, gap CSVs, and settings: %s\n' "$out"
