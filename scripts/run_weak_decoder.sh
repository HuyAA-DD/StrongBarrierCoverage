#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
mkdir -p logs

default_datasets="100_0 100_1 100_2 100_3 100_4 100_5 100_6 100_7 100_8 100_9 150_0 150_1 150_2 150_3 150_4 150_5 150_6 150_7 150_8 150_9 200_0 200_1 200_2 200_3 200_4 200_5 200_6 200_7 200_8 200_9 250_0 250_1 250_2 250_3 250_4 250_5 250_6 250_7 250_8 250_9 300_0 300_1 300_2 300_3 300_4 300_5 300_6 300_7 300_8 300_9"
read -r -a datasets <<< "${DATASETS:-$default_datasets}"

# The ablation is intentionally restricted to the paper's default setting.
readonly GAMMA="0.5"
readonly BETA="1.0"
readonly K="2.0"

MAX_JOBS=${MAX_JOBS:-2}
RUN_LOG=${RUN_LOG:-logs/weak_decoder_runs.log}

pick_python() {
  local candidate

  if [ -n "${PYTHON_BIN:-}" ] && { command -v "$PYTHON_BIN" >/dev/null 2>&1 || [ -x "$PYTHON_BIN" ]; }; then
    echo "$PYTHON_BIN"
    return 0
  fi

  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      echo "$candidate"
      return 0
    fi
  done

  echo "No Python interpreter found. Set PYTHON_BIN to a valid interpreter." >&2
  exit 1
}

if ! [[ "$MAX_JOBS" =~ ^[1-9][0-9]*$ ]]; then
  echo "MAX_JOBS must be a positive integer." >&2
  exit 1
fi

PYTHON_BIN="$(pick_python)"
./scripts/create_result_folder.sh

echo "Using Python: $PYTHON_BIN"
echo "Weak-decoder setting: gamma=$GAMMA beta=$BETA k=$K"
echo "Results: results/result/{f,pareto,r}/weak_decoder"

run_dataset() {
  local dataset="$1"

  local folder=uniform
  [[ "$dataset" == gmm_* ]] && folder=gmm
  if [ ! -f "dataset/${folder}/${dataset}.txt" ]; then
    echo "Missing dataset file: dataset/${folder}/${dataset}.txt" >&2
    return 1
  fi

  "$PYTHON_BIN" algorithms/common_decoder.py "$dataset" \
    --gamma "$GAMMA" \
    --beta "$BETA" \
    --k "$K"
}

for dataset in "${datasets[@]}"; do
  while [ "$(jobs -pr | wc -l)" -ge "$MAX_JOBS" ]; do
    wait -n
  done

  run_dataset "$dataset" &
  pid=$!
  printf '%s dataset=%s gamma=%s beta=%s k=%s pid=%s\n' \
    "$(date +"%Y-%m-%dT%H:%M:%S")" \
    "$dataset" "$GAMMA" "$BETA" "$K" "$pid" >> "$RUN_LOG"
done

wait
echo "All weak-decoder datasets completed."
