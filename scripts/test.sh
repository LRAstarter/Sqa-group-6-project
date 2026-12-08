#!/usr/bin/env bash
# Build the selected frontend, check its supplied expectations, then run pytest.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
bash "$ROOT/scripts/build.sh"
RUN=$(mktemp -d "$ROOT/test_run_XXXXXX")
"${PYTHON:-python3}" "$ROOT/scripts/run_frontend_tests.py" "$RUN/frontend"
cd "$ROOT"
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${PYTHON:-python3}" -m pytest tests -v --junitxml="$RUN/pytest.xml"
echo "Test evidence: $RUN"
