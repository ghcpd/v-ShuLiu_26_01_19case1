"""CI entry point script.

This is now a thin wrapper that invokes run_tests.py and
properly propagates its exit code so CI can correctly
detect test failures.
"""

import sys
import subprocess
from pathlib import Path


def main() -> int:
    """Run tests via run_tests.py and return its exit code."""
    project_root = Path(__file__).resolve().parents[1]
    run_tests_script = project_root / "run_tests.py"
    
    if not run_tests_script.exists():
        print(f"[ci_placeholder] ERROR: {run_tests_script} not found")
        return 1
    
    print("[ci_placeholder] Running tests via run_tests.py...")
    result = subprocess.run(
        [sys.executable, str(run_tests_script)],
        cwd=project_root
    )
    
    print(f"[ci_placeholder] Tests exit code = {result.returncode}")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
