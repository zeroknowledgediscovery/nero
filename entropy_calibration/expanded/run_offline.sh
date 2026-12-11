#!/usr/bin/env bash
# Offline launcher, with a timestamped log and append-only local stage record.
set -euo pipefail
cd "$(dirname "$0")"
jobs="${JOBS:-4}"
mode=full
case "${1:-}" in
  --synthetic-only) mode=synthetic; shift ;;
  --inventory) mode=inventory; shift ;;
  --available-eight) mode=eight; shift ;;
esac
mkdir -p runs
stamp="$(date -u +%Y%m%dT%H%M%SZ)-$$"
record="runs/run_record.tsv"
log="runs/run_${stamp}.log"
if [[ ! -e "$record" ]]; then
  printf 'run_id\tutc\tmode\tstage\tstatus\tgit_commit\tcommand\n' > "$record"
fi
rev="$(git rev-parse HEAD 2>/dev/null || printf unknown)"
run_stage() {
  local stage="$1"; shift
  local cmd rc
  printf -v cmd '%q ' "$@"
  printf '%s\t%s\t%s\t%s\tSTART\t%s\t%s\n' "$stamp" "$(date -u +%FT%TZ)" "$mode" "$stage" "$rev" "$cmd" >> "$record"
  printf '[%s] %s\n' "$stage" "$cmd" | tee -a "$log"
  if "$@" 2>&1 | tee -a "$log"; then rc=0; else rc=$?; fi
  printf '%s\t%s\t%s\t%s\tEXIT_%s\t%s\t%s\n' "$stamp" "$(date -u +%FT%TZ)" "$mode" "$stage" "$rc" "$rev" "$cmd" >> "$record"
  return "$rc"
}
if [[ "$mode" == inventory ]]; then
  run_stage inventory python3 prepare_english.py --inventory "$@"
elif [[ "$mode" == synthetic ]]; then
  run_stage synthetic python3 run_synthetic.py --jobs "$jobs" "$@"
  if [[ $# -eq 0 ]]; then
    run_stage summary python3 summarize.py --only synthetic
  fi
elif [[ "$mode" == eight ]]; then
  run_stage prepare python3 prepare_english.py --available-eight --work runs/english_work_eight "$@"
  run_stage synthetic python3 run_synthetic.py --jobs "$jobs"
  run_stage english python3 run_english.py --work runs/english_work_eight --out runs/english_eight --jobs "$jobs"
  run_stage summary python3 summarize.py --english runs/english_eight --out runs/figure1_data_eight
else
  run_stage prepare python3 prepare_english.py "$@"
  run_stage synthetic python3 run_synthetic.py --jobs "$jobs"
  run_stage english python3 run_english.py --jobs "$jobs"
  run_stage summary python3 summarize.py
fi
