"""Unified test entry point.

This script discovers and runs all tests under tests/ directory,
preferring pytest if available, falling back to unittest otherwise.
Exit code is 0 if all tests pass, non-zero otherwise.
"""

import sys
import subprocess
from pathlib import Path


def main() -> int:
    """Run all tests and return exit code (0 = success, non-zero = failure)."""
    project_root = Path(__file__).parent
    tests_dir = project_root / "tests"
    
    if not tests_dir.exists():
        print(f"Tests directory not found: {tests_dir}")
        return 1
    
    # Try pytest first
    try:
        import pytest
        print("Running tests with pytest...")
        # Run pytest programmatically to get proper exit code
        exit_code = pytest.main([str(tests_dir), "-v"])
        return exit_code
    except ImportError:
        print("pytest not available, falling back to unittest...")
    
    # Fallback to unittest
    try:
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(tests_dir), "-v"],
            cwd=project_root,
            capture_output=False
        )
        return result.returncode
    except Exception as e:
        print(f"Error running tests: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
