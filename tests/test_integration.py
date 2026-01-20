"""Integration and end-to-end tests for the report generator.

This file contains integration tests that exercise the full workflow
from JSON input to CSV output, including tests migrated from smoke_test.sh
and the hand-written test scripts.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.report_generator import generate_report_from_file


class TestEndToEndReportGeneration(unittest.TestCase):
    """End-to-end tests for the report generation workflow."""

    def test_full_workflow_with_sample_data(self):
        """Test migrated from quick_check.py: full workflow with sample data."""
        sample_data = {"items": [{"id": 1, "value": 10}, {"id": 2, "value": 20}]}
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(sample_data, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            
            # Verify header is present (from quick_check.py)
            self.assertIn("id,value", csv_text)
            
            # Verify all data rows are present
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 3)  # header + 2 data rows
            
            # Verify data integrity
            self.assertIn("1,10", csv_text)
            self.assertIn("2,20", csv_text)
        finally:
            Path(temp_path).unlink()

    def test_workflow_with_single_item(self):
        """Test migrated from test_by_hand.py: workflow with single item."""
        sample_data = {"items": [{"id": 1, "value": 123}]}
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(sample_data, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            
            # Verify output structure
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 2)  # header + 1 data row
            self.assertIn("1,123", csv_text)
        finally:
            Path(temp_path).unlink()

    def test_workflow_with_large_dataset(self):
        """Test report generation with a larger dataset."""
        items = [{"id": i, "value": i * 10} for i in range(100)]
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(items, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 101)  # header + 100 data rows
        finally:
            Path(temp_path).unlink()

    def test_workflow_preserves_data_order(self):
        """Test that the output preserves input data order."""
        items = [
            {"id": 3, "value": 30},
            {"id": 1, "value": 10},
            {"id": 2, "value": 20},
        ]
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(items, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            lines = csv_text.strip().split("\n")
            
            # Verify order is preserved (id=3 should come first)
            self.assertIn("3,30", lines[1])
            self.assertIn("1,10", lines[2])
            self.assertIn("2,20", lines[3])
        finally:
            Path(temp_path).unlink()


class TestRunReportScript(unittest.TestCase):
    """Integration tests for the run_report.py script.
    
    These tests cover the functionality previously tested by smoke_test.sh,
    now implemented in Python for Windows compatibility.
    """

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.project_root = Path(__file__).resolve().parents[1]
        cls.scripts_dir = cls.project_root / "scripts"

    def test_run_report_script_with_valid_input(self):
        """Test migrated from smoke_test.sh: run_report.py with valid input."""
        sample_data = [{"id": 1, "value": 42}]
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(sample_data, f)
            temp_path = f.name

        try:
            result = subprocess.run(
                [sys.executable, "-m", "scripts.run_report", temp_path],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
            )
            
            self.assertEqual(result.returncode, 0)
            self.assertIn("id,value", result.stdout)
            self.assertIn("1,42", result.stdout)
        finally:
            Path(temp_path).unlink()

    def test_run_report_script_missing_argument(self):
        """Test run_report.py exits with error when no argument provided."""
        result = subprocess.run(
            [sys.executable, "-m", "scripts.run_report"],
            cwd=str(self.project_root),
            capture_output=True,
            text=True,
        )
        
        self.assertNotEqual(result.returncode, 0)

    def test_run_report_script_nonexistent_file(self):
        """Test run_report.py exits with error for nonexistent file."""
        result = subprocess.run(
            [sys.executable, "-m", "scripts.run_report", "nonexistent.json"],
            cwd=str(self.project_root),
            capture_output=True,
            text=True,
        )
        
        self.assertNotEqual(result.returncode, 0)


class TestEdgeCases(unittest.TestCase):
    """Edge case tests for the report generation workflow."""

    def test_unicode_content(self):
        """Test handling of Unicode characters in data."""
        items = [{"id": "日本語", "value": "émoji 🎉"}]
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(items, f, ensure_ascii=False)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            self.assertIn("日本語", csv_text)
            self.assertIn("émoji 🎉", csv_text)
        finally:
            Path(temp_path).unlink()

    def test_numeric_string_values(self):
        """Test handling of numeric values stored as strings."""
        items = [{"id": "001", "value": "100"}]
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(items, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            self.assertIn("001,100", csv_text)
        finally:
            Path(temp_path).unlink()

    def test_mixed_item_formats(self):
        """Test handling of items with varying field presence."""
        items = [
            {"id": 1, "value": 10},
            {"id": 2},  # missing value
            {"value": 30},  # missing id
            {},  # missing both
        ]
        
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(items, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 5)  # header + 4 data rows
        finally:
            Path(temp_path).unlink()


if __name__ == "__main__":
    unittest.main()
