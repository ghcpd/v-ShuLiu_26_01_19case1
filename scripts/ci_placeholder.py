"""CI entry point script.

This script is a thin wrapper around run_tests.py that can be invoked
by CI systems. It properly propagates the exit code from the test runner
to signal success or failure to the CI system.

Usage:
    python scripts/ci_placeholder.py

Exit codes:
    0 - All tests passed
    Non-zero - At least one test failed or an error occurred
"""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Run the test suite and propagate the exit code.
    
    Returns:
        int: The exit code from run_tests.py (0 = success, non-zero = failure)
    """
    # Determine the project root (parent of scripts directory)
    project_root = Path(__file__).resolve().parents[1]
    run_tests_path = project_root / "run_tests.py"

    if not run_tests_path.is_file():
        print(f"[ci_placeholder] Error: run_tests.py not found at {run_tests_path}")
        return 1

    # Run the unified test entry point and propagate its exit code
    result = subprocess.run(
        [sys.executable, str(run_tests_path)],
        cwd=str(project_root),
    )

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
