"""CI placeholder script - thin wrapper around run_tests.py.

This script runs the unified test entry point (run_tests.py) and
propagates its exit code. This ensures CI correctly detects test
failures.

Usage:
    python scripts/ci_placeholder.py

Exit codes:
    0 - All tests passed
    Non-zero - At least one test failed or an error occurred

For CI pipelines, you can call this script or directly call:
    python run_tests.py
Both will behave identically.
"""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Run tests via run_tests.py and propagate exit code."""
    # Determine project root (parent of scripts/)
    project_root = Path(__file__).resolve().parents[1]
    run_tests_script = project_root / "run_tests.py"

    if not run_tests_script.exists():
        print(f"[ci_placeholder] Error: {run_tests_script} not found", file=sys.stderr)
        return 1

    # Run the unified test entry point
    result = subprocess.run(
        [sys.executable, str(run_tests_script)],
        cwd=str(project_root),
    )

    # Propagate the exit code from run_tests.py
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
