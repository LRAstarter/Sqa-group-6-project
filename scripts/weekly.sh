#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if [[ $# -ne 3 ]]; then
  echo 'Usage: bash scripts/weekly.sh INITIAL_STATE FIVE_DAY_SCENARIOS OUTPUT_DIRECTORY' >&2
  exit 2
fi
STATE=$(cd -- "$1" && pwd)
SCENARIOS=$(cd -- "$2" && pwd)
OUT=$3
[[ ! -e "$OUT" ]] || { echo 'Output already exists; use a fresh directory.' >&2; exit 1; }
for day in 1 2 3 4 5; do [[ -d "$SCENARIOS/day$day" ]] || { echo "Missing day$day" >&2; exit 1; }; done
mkdir -p -- "$OUT"
OUT=$(cd -- "$OUT" && pwd)
for day in 1 2 3 4 5; do
  bash "$ROOT/scripts/daily.sh" "$STATE" "$SCENARIOS/day$day" "$OUT/day$day"
  STATE="$OUT/day$day/new"
done
printf 'Five daily runs complete\n' > "$OUT/COMPLETE"
echo "Weekly run: $OUT"
