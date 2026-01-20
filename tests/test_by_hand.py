"""Another hand-written test script that does not follow
unittest/pytest conventions.

This script is part of the "legacy tests" story in this
repository and is intentionally not wired into a proper
test runner or CI pipeline.
"""

from pathlib import Path

from src.report_generator import generate_report_from_file


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[1]
    sample = base_dir / "sample.json"
    if not sample.is_file():
        sample.write_text("{\"items\":[{\"id\":1,\"value\":123}]}", encoding="utf-8")

    csv_text = generate_report_from_file(str(sample))
    print("[test_by_hand] CSV output:\n", csv_text)
