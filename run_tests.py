#!/usr/bin/env python
"""Unified test entry point for the project.

This script discovers and runs all tests under tests/.
It prefers pytest if available, falling back to unittest discovery.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    Non-zero - At least one test failed or an error occurred
"""

import sys
import os
from pathlib import Path


def main() -> int:
    """Run tests and return an exit code (0=success, non-zero=failure)."""
    # Ensure we're running from the project root
    project_root = Path(__file__).resolve().parent
    os.chdir(project_root)

    # Add project root to path so imports work
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    tests_dir = project_root / "tests"

    # Try pytest first
    try:
        import pytest
        # Run pytest with the tests directory
        exit_code = pytest.main([str(tests_dir), "-v"])
        return exit_code
    except ImportError:
        pass

    # Fall back to unittest discovery
    import unittest

    loader = unittest.TestLoader()
    suite = loader.discover(str(tests_dir), pattern="test_*.py", top_level_dir=str(project_root))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return 0 if all tests passed, 1 otherwise
    if result.wasSuccessful():
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
