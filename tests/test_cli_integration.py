import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def _project_root() -> Path:
    return Path(__file__).resolve().parents[1]


class RunReportCLITests(unittest.TestCase):
    def test_run_report_script_outputs_csv(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = Path(tmp_dir) / "cli.json"
            data = {"items": [{"id": 7, "value": 14}, {"id": 8, "value": 16}]}
            input_path.write_text(json.dumps(data), encoding="utf-8")

            result = subprocess.run(
                [sys.executable, "-m", "scripts.run_report", str(input_path)],
                text=True,
                capture_output=True,
                cwd=_project_root(),
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            rows = list(csv.DictReader(io.StringIO(result.stdout)))
            self.assertEqual(rows, [{"id": "7", "value": "14"}, {"id": "8", "value": "16"}])

    def test_run_report_script_errors_on_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_path = Path(tmp_dir) / "does_not_exist.json"

            result = subprocess.run(
                [sys.executable, "-m", "scripts.run_report", str(missing_path)],
                text=True,
                capture_output=True,
                cwd=_project_root(),
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("input file not found", result.stdout)


if __name__ == "__main__":
    unittest.main()
