"""One-off manual check script.

This script contains a few hard-coded assertions to help
developers sanity-check behavior quickly, but it is not
integrated into any unified test entry point or CI flow.
"""

import json
from pathlib import Path

from src.report_generator import generate_report_from_file


def main() -> None:
    base_dir = Path(__file__).resolve().parents[1]
    sample = base_dir / "sample.json"
    if not sample.is_file():
        data = {"items": [{"id": 1, "value": 10}, {"id": 2, "value": 20}]}
        sample.write_text(json.dumps(data), encoding="utf-8")

    csv_text = generate_report_from_file(str(sample))
    print("[quick_check] generated CSV:\n", csv_text)

    if "id,value" not in csv_text:
        print("[quick_check] header missing!")
    else:
        print("[quick_check] header ok")


if __name__ == "__main__":
    main()
