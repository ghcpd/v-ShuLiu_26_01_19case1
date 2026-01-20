"""Unified test entry point.

Prefers pytest when available; otherwise falls back to unittest
discovery. Exit code reflects success (0) or failure (>0).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    os.chdir(base_dir)

    exit_code = 1
    try:
        import pytest  # type: ignore
    except ImportError:
        pytest = None

    if pytest is not None:
        exit_code = pytest.main(["tests"])
    else:
        import unittest

        loader = unittest.TestLoader()
        suite = loader.discover("tests")
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        exit_code = 0 if result.wasSuccessful() else 1

    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
