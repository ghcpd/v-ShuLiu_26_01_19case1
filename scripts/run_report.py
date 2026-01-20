"""Helper script to run report generation by hand."""

import sys
from pathlib import Path

from src.report_generator import generate_report_from_file


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m scripts.run_report <input.json>")
        raise SystemExit(1)

    input_path = sys.argv[1]
    if not Path(input_path).is_file():
        print(f"input file not found: {input_path}")
        raise SystemExit(1)

    csv_text = generate_report_from_file(input_path)
    print(csv_text)
