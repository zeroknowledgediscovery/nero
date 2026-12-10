# Shared Bash parser for raw-text synchronization words.
# Produces sync_codes (argv) and sync_word (human-readable input prefix).
parse_sync_word() {
  local value=$1 i code byte
  local alphabet=abcdefghijklmnopqrstuvwxyz
  sync_codes=()
  sync_word=''
  if [[ $value =~ ^[a-z]+$ ]]; then
    sync_word=$value
    for ((i=0; i<${#value}; i++)); do
      printf -v byte '%d' "'${value:i:1}"
      sync_codes+=("$((byte-97))")
    done
  elif [[ $value =~ ^[0-9]{1,2}(,[0-9]{1,2})*$ ]]; then
    local -a tokens
    IFS=, read -r -a tokens <<< "$value"
    for code in "${tokens[@]}"; do
      code=$((10#$code))
      (( code <= 25 )) || return 1
      sync_codes+=("$code")
      sync_word+=${alphabet:code:1}
    done
  else
    return 1
  fi
}
