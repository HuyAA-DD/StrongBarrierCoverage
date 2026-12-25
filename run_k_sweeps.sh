#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$SCRIPT_DIR/run_datasets.sh"

gamma=${GAMMA:-0.5}
beta=${BETA:-1.0}
k_csv=${K_VALUES:-1.5,2.5,3.0}
datasets=${DATASETS:-"100_0 150_0 200_0 250_0 300_0"}

IFS=',' read -r -a k_values <<< "$k_csv"

for raw_k in "${k_values[@]}"; do
  k="${raw_k//[[:space:]]/}"
  if [ -z "$k" ]; then
    continue
  fi

  echo "[K CASE] gamma=$gamma beta=$beta k=$k"
  GAMMA="$gamma" BETA="$beta" K="$k" DATASETS="$datasets" "$RUNNER"
done
