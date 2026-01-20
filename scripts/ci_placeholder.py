"""Thin CI wrapper that delegates to run_tests.py."""

import subprocess
import sys
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, str(project_root / "run_tests.py")])
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
