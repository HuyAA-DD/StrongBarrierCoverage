#!/usr/bin/env bash
set -euo pipefail

WRAPPER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$WRAPPER_DIR/run_datasets.sh"

split_csv() {
  local csv="$1"
  local -n out_ref="$2"
  local raw_value
  IFS=',' read -r -a out_ref <<< "$csv"
  for idx in "${!out_ref[@]}"; do
    raw_value="${out_ref[$idx]//[[:space:]]/}"
    out_ref[$idx]="$raw_value"
  done
}

# One-parameter sweeps.
# Defaults match the values you described earlier.
gamma_csv=${GAMMA_VALUES:-0.3,0.7,0.9}
beta_csv=${BETA_VALUES:-0.5,1.5,2.0}
k_csv=${K_VALUES:-1.5,2.5,3.0}

GAMMA_VALUES=()
BETA_VALUES=()
K_VALUES=()

split_csv "$gamma_csv" GAMMA_VALUES
split_csv "$beta_csv" BETA_VALUES
split_csv "$k_csv" K_VALUES

# Fixed values for the other parameters when sweeping one parameter at a time.
DEFAULT_GAMMA=${DEFAULT_GAMMA:-0.5}
DEFAULT_BETA=${DEFAULT_BETA:-1.0}
DEFAULT_K=${DEFAULT_K:-2.0}

run_case() {
  local gamma_value="$1"
  local beta_value="$2"
  local k_value="$3"

  echo "[CASE] gamma=$gamma_value beta=$beta_value k=$k_value"
  GAMMA="$gamma_value" BETA="$beta_value" K="$k_value" "$RUNNER"
}

for gamma_value in "${GAMMA_VALUES[@]}"; do
  run_case "$gamma_value" "$DEFAULT_BETA" "$DEFAULT_K"
done

for beta_value in "${BETA_VALUES[@]}"; do
  run_case "$DEFAULT_GAMMA" "$beta_value" "$DEFAULT_K"
done

for k_value in "${K_VALUES[@]}"; do
  run_case "$DEFAULT_GAMMA" "$DEFAULT_BETA" "$k_value"
done