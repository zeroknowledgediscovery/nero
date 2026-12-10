#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: run_pilot.sh [options]
  -d, --depth N       Candidate budget (default: 20000)
  -M, --max-cutoff N  Inclusive maximum cutoff (default: 40)
  -w, --sync WORD     Letters (ab), codes (0,1), or both (default: 0)
  --test NAME         all, xor, iid, or lorenz (default: all)
  --run N             Replicate 1–6 (default: 1)
  -o, --out DIR       New output directory; omit for a temporary directory
  -h, --help          Show this help
USAGE
}
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source "$here/sync_args.sh"

die() { echo "$*" >&2; exit 2; }

depth=20000
max_cutoff=40
sync=0
test_set=all
run=01
out=''
while (( $# )); do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    -d|--depth|-M|--max-cutoff|-w|--sync|--test|--run|-o|--out)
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
          [[ $2 == both ]] || parse_sync_word "$2" || die "$1 expects letters, comma-separated codes 0–25, or both"
          sync=$2 ;;
        --test)
          case "$2" in all|xor|iid|lorenz) test_set=$2 ;; *) die "$1 must be all, xor, iid, or lorenz" ;; esac ;;
        --run)
          [[ $2 =~ ^0?[1-6]$ ]] || die "$1 must be 1–6"
          printf -v run '%02d' "$((10#$2))" ;;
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
  out=$(mktemp -d "${TMPDIR:-/tmp}/nero-pilot.XXXXXX")
fi
out=$(cd -- "$out" && pwd)

inputs=()
case "$test_set" in all|iid) inputs+=("binary/run_${run}_iid") ;; esac
case "$test_set" in all|xor) inputs+=("binary/run_${run}_xor") ;; esac
case "$test_set" in all|lorenz) inputs+=("lorenz/run_${run}_8192_x" "lorenz/run_${run}_8192_symbol_iaaft") ;; esac
members=()
for input in "${inputs[@]}"; do members+=("$input.txt.gz"); done
tar -xf "$archive" -C "$out" -- "${members[@]}"
for input in "${inputs[@]}"; do
  gzip -dc "$out/$input.txt.gz" > "$out/$input.txt"
done

# Read the numeric entropy_rate array emitted by nero_new, not average_entropy_rate.
# A partial or malformed array is an error: never report a median of truncated data.
profile_median() {
  LC_ALL=C awk -v want="$((max_cutoff + 1))" '
    !seen && match($0, /"entropy_rate"[[:space:]]*:[[:space:]]*\[/) {
      seen = 1
      $0 = substr($0, RSTART + RLENGTH)
    }
    seen && !closed {
      stop = index($0, "]")
      values = values (stop ? substr($0, 1, stop - 1) : $0)
      if (stop) closed = 1
    }
    END {
      n = split(values, a, ",")
      if (!seen || !closed || n != want) exit 2
      for (i = 1; i <= n; i++) {
        gsub(/[[:space:]]/, "", a[i])
        if (a[i] !~ /^[-+]?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?$/) exit 2
        print a[i]
      }
    }' "$1" | LC_ALL=C sort -g | LC_ALL=C awk '
    { x[NR] = $0 }
    END {
      if (NR == 0) exit 2
      k = int((NR + 1) / 2)
      printf "%.3f", (NR % 2 ? x[k] : (x[k] + x[k+1]) / 2)
    }'
}

export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1
if [[ $sync == both ]]; then syncs=(0 1); else syncs=("$sync"); fi
for code in "${syncs[@]}"; do
  parse_sync_word "$code"
  target=$out
  [[ $sync != both ]] || target="$out/sync-$code"
  printf 'Candidate depth: %s; cutoffs: 0–%s; sync: %s (codes: %s)\n' "$depth" "$max_cutoff" "$sync_word" "${sync_codes[*]}"
  for input in "${inputs[@]}"; do
    profile="$target/$input.json"
    mkdir -p -- "$(dirname -- "$profile")"
    if ! grep -Fq -- "$sync_word" "$out/$input.txt"; then
      echo "Warning: sync word $sync_word is absent from $input; zero rates are unsupported" >&2
    fi
    "$bin" -f "$out/$input.txt" -w "${sync_codes[@]}" -x 0 -R 1 -d "$depth" \
      -M "$max_cutoff" --shared-counts -o "$profile"
    median=$(profile_median "$profile") ||
      die "Expected $((max_cutoff+1)) valid cutoff values in $profile"
    printf '%-30s median=%s bits/symbol\n' "${input##*/}" "$median"
  done
done
printf 'Full profiles: %s\n' "$out"
