#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
mkdir -p "$ROOT/build"
"${CXX:-g++}" -std=c++17 -Wall -Wextra -pedantic "$ROOT"/src/*.cpp -o "$ROOT/build/frontend"
printf 'Built %s\n' "$ROOT/build/frontend"
