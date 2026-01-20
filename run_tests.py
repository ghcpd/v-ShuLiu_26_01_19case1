#!/usr/bin/env python
"""Unified test entry point.

This script discovers and runs all tests under the `tests/` directory.
It prefers pytest if available, otherwise falls back to unittest discovery.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    Non-zero - At least one test failed or an error occurred
"""

import sys
from pathlib import Path


def main() -> int:
    """Run tests and return the appropriate exit code."""
    # Ensure the project root is in sys.path for imports
    project_root = Path(__file__).resolve().parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    tests_dir = project_root / "tests"

    # Try pytest first
    try:
        import pytest
        # Run pytest on the tests directory
        exit_code = pytest.main([str(tests_dir), "-v"])
        return exit_code
    except ImportError:
        pass

    # Fall back to unittest discovery
    import unittest

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(tests_dir), pattern="test_*.py")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return 0 if all tests passed, 1 otherwise
    if result.wasSuccessful():
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
