#!/usr/bin/env bash
# Each input file is a distinct process/session using the same start-of-day state.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if [[ $# -ne 3 ]]; then
  echo 'Usage: bash scripts/daily.sh INITIAL_STATE SESSION_DIRECTORY OUTPUT_DIRECTORY' >&2
  exit 2
fi
STATE=$(cd -- "$1" && pwd)
SESSIONS=$(cd -- "$2" && pwd)
OUT=$3
[[ ! -e "$OUT" ]] || { echo 'Output already exists; use a fresh directory.' >&2; exit 1; }
[[ -x "$ROOT/build/frontend" ]] || { echo 'Run bash scripts/build.sh first.' >&2; exit 1; }
for file in users.txt games.txt collection.txt; do [[ -f "$STATE/$file" ]] || { echo "Missing $file" >&2; exit 1; }; done
export LC_ALL=C
shopt -s nullglob
inputs=("$SESSIONS"/*.txt)
(( ${#inputs[@]} > 0 )) || { echo 'No session inputs found.' >&2; exit 1; }
mkdir -p -- "$OUT"
OUT=$(cd -- "$OUT" && pwd)
# Keep a failed run for inspection; publish COMPLETE only after success.
mkdir "$OUT/old" "$OUT/inputs" "$OUT/sessions"
cp "$STATE/users.txt" "$STATE/games.txt" "$STATE/collection.txt" "$OUT/old/"
: > "$OUT/merged.txt"
for input in "${inputs[@]}"; do
  name=$(basename -- "$input" .txt)
  cp -- "$input" "$OUT/inputs/$name.txt"
  "$ROOT/build/frontend" "$OUT/old/users.txt" "$OUT/old/games.txt" "$OUT/old/collection.txt" "$OUT/sessions/$name.daily.txt" < "$input" > "$OUT/sessions/$name.console.txt" 2>&1
  [[ -s "$OUT/sessions/$name.daily.txt" ]] || { echo "Session $name produced no logout record" >&2; exit 1; }
  cat -- "$OUT/sessions/$name.daily.txt" >> "$OUT/merged.txt"
done
"${PYTHON:-python3}" "$ROOT/Backend.py" --users "$OUT/old/users.txt" --games "$OUT/old/games.txt" --collection "$OUT/old/collection.txt" --transactions "$OUT/merged.txt" --output "$OUT/new" > "$OUT/backend.log" 2>&1
printf 'Daily run complete\n' > "$OUT/COMPLETE"
printf 'Daily run: %s\n' "$OUT"
