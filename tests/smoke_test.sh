#!/bin/sh
# A very small smoke-test script intended only for Unix-like
# environments; it does not run on Windows as-is.

set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_ROOT"

python -m scripts.run_report sample.json || echo "smoke test failed"
