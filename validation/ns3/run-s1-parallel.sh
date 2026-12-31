#!/usr/bin/env bash
# Build and run the ns-3 S1 calibration with a bounded worker pool.
#
# This is the CPU-parallel companion to run-s1.sh. Each scenario/seed pair is
# a separate ns-3 process writing its own CSV and GNU-time log, so no two
# workers append to the same file. The parent assembles the outputs in the
# frozen seed-ledger order after every worker exits.
set -euo pipefail

NS3_DIR="${NS3_DIR:-$HOME/ns-3-dev}"
SEEDS="${SEEDS:-30}"
PARALLEL="${PARALLEL:-8}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
OUT="${OUT:-$REPO/output/hybrid/ns3_s1.csv}"
JOBS_FILE="$(dirname "$OUT")/ns3_s1_jobs.tsv"
PARTS_DIR="$(dirname "$OUT")/ns3_parts"
TIMING_OUT="$(dirname "$OUT")/ns3_s1_timing.csv"

if [ ! -d "$NS3_DIR" ]; then
  echo "ns-3 tree not found at $NS3_DIR; set NS3_DIR to an ns-3.49 checkout." >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")" "$PARTS_DIR"
rm -f "$PARTS_DIR"/*
cp "$HERE/s1-multipath-handover.cc" "$NS3_DIR/scratch/"

cd "$NS3_DIR"
./ns3 build >/dev/null
BIN="$(find build/scratch -maxdepth 1 -type f -name 'ns3.*s1-multipath-handover*' | head -1)"
if [ -z "$BIN" ]; then
  echo "ns-3 build did not produce the s1-multipath-handover binary." >&2
  exit 1
fi

: > "$JOBS_FILE"
for scenario in s0_nominal s1_handover; do
  for seed in $(seq 1 "$SEEDS"); do
    printf '%s\t%s\n' "$scenario" "$seed" >> "$JOBS_FILE"
  done
done

export BIN PARTS_DIR
xargs -P "$PARALLEL" -n 2 bash -c '
  scenario="$1"; seed="$2"
  part="$PARTS_DIR/${scenario}_${seed}.csv"
  timing="$PARTS_DIR/${scenario}_${seed}.time"
  /usr/bin/time -f "%e,%U,%S" -o "$timing" \
    "$BIN" --scenario="$scenario" --seed="$seed" --out="$part" --append=0
' _ < "$JOBS_FILE"

first=1
: > "$OUT"
printf 'scenario,seed,wall_s,user_s,sys_s\n' > "$TIMING_OUT"
while IFS=$'\t' read -r scenario seed; do
  part="$PARTS_DIR/${scenario}_${seed}.csv"
  if [ "$first" -eq 1 ]; then
    cat "$part" >> "$OUT"
    first=0
  else
    tail -n +2 "$part" >> "$OUT"
  fi
  IFS=, read -r wall user sys < "$PARTS_DIR/${scenario}_${seed}.time"
  printf '%s,%s,%s,%s,%s\n' "$scenario" "$seed" "$wall" "$user" "$sys" >> "$TIMING_OUT"
done < "$JOBS_FILE"

echo "ns-3 parallel workers: $PARALLEL"
echo "ns-3 replicates: $(($(wc -l < "$OUT") - 1))"
echo "CSV: $OUT"
echo "Timing: $TIMING_OUT"
