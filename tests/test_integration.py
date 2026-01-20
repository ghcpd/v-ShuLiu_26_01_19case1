"""Integration tests for the report generation tool.

This module contains integration/end-to-end tests that verify
the complete workflow from input JSON files to CSV output.
These tests capture the checks from the legacy scripts:
- scripts/quick_check.py
- tests/test_by_hand.py
- tests/smoke_test.sh

Tests are written to work with both pytest and unittest.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.report_generator import generate_report_from_file


class TestIntegrationBasic(unittest.TestCase):
    """Basic integration tests for the report generation workflow."""

    def test_sample_data_with_items_wrapper(self):
        """Test with sample data in items wrapper format.

        This replicates the check from quick_check.py which creates
        sample data with {"items": [...]} format.
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = {"items": [{"id": 1, "value": 10}, {"id": 2, "value": 20}]}
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)

            # Check from quick_check.py: header must be present
            self.assertIn("id,value", csv_text)

            # Verify data rows
            self.assertIn("1,10", csv_text)
            self.assertIn("2,20", csv_text)
        finally:
            Path(path).unlink()

    def test_sample_data_direct_array(self):
        """Test with sample data as direct array format.

        This replicates the check from test_by_hand.py which uses
        direct array format.
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = [{"id": 1, "value": 123}]
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)

            # Header check
            self.assertIn("id,value", csv_text)

            # Data check
            self.assertIn("1,123", csv_text)
        finally:
            Path(path).unlink()

    def test_csv_output_line_count(self):
        """Test that CSV output has correct number of lines."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = [{"id": i, "value": i * 10} for i in range(5)]
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            lines = [line for line in csv_text.strip().splitlines() if line]
            # 1 header + 5 data rows
            self.assertEqual(len(lines), 6)
        finally:
            Path(path).unlink()


class TestRunReportScript(unittest.TestCase):
    """Tests for the run_report.py script (CLI interface).

    This replaces the checks from smoke_test.sh, providing
    cross-platform Python tests for the script runner.
    """

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures for the class."""
        cls.project_root = Path(__file__).resolve().parents[1]
        cls.run_report_script = cls.project_root / "scripts" / "run_report.py"

    def test_run_report_with_valid_file(self):
        """Test running the report script with valid input."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = [{"id": 1, "value": 10}]
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            # Run as module to ensure imports work correctly
            result = subprocess.run(
                [sys.executable, "-m", "scripts.run_report", path],
                capture_output=True,
                text=True,
                cwd=str(self.project_root),
            )
            self.assertEqual(result.returncode, 0, f"stderr: {result.stderr}")
            self.assertIn("id,value", result.stdout)
            self.assertIn("1,10", result.stdout)
        finally:
            Path(path).unlink()

    def test_run_report_without_arguments(self):
        """Test running the report script without arguments fails."""
        result = subprocess.run(
            [sys.executable, "-m", "scripts.run_report"],
            capture_output=True,
            text=True,
            cwd=str(self.project_root),
        )
        self.assertNotEqual(result.returncode, 0)

    def test_run_report_with_nonexistent_file(self):
        """Test running the report script with nonexistent file fails."""
        result = subprocess.run(
            [sys.executable, "-m", "scripts.run_report", "/nonexistent/file.json"],
            capture_output=True,
            text=True,
            cwd=str(self.project_root),
        )
        self.assertNotEqual(result.returncode, 0)


class TestEdgeCases(unittest.TestCase):
    """Edge case tests to ensure robustness."""

    def test_large_dataset(self):
        """Test with a larger dataset to ensure no performance issues."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = [{"id": i, "value": i * 100} for i in range(1000)]
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            lines = [line for line in csv_text.strip().splitlines() if line]
            self.assertEqual(len(lines), 1001)  # header + 1000 rows
        finally:
            Path(path).unlink()

    def test_special_characters_in_values(self):
        """Test handling of special characters in values."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            # Note: These values might contain CSV-special chars
            data = [{"id": "test,comma", "value": "test\"quote"}]
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            # Should not raise, CSV module handles escaping
            self.assertIn("id,value", csv_text)
        finally:
            Path(path).unlink()

    def test_unicode_content(self):
        """Test handling of unicode content."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = [{"id": "日本語", "value": "émoji 🎉"}]
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            self.assertIn("id,value", csv_text)
            # Content should be preserved
            self.assertIn("日本語", csv_text)
        finally:
            Path(path).unlink()

    def test_numeric_string_ids(self):
        """Test handling of numeric strings vs actual numbers."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            data = [
                {"id": "001", "value": "100"},
                {"id": 1, "value": 100},
            ]
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            self.assertIn("id,value", csv_text)
            # Both should be in output
            self.assertIn("001", csv_text)
        finally:
            Path(path).unlink()


if __name__ == "__main__":
    unittest.main()
