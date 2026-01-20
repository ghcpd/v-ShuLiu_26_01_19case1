"""Unit tests for report_generator module.

These tests exercise the core logic with various input scenarios,
including edge cases and error conditions.
"""

import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.report_generator import (
    generate_report_rows,
    render_csv,
    generate_report_from_file,
    _load_json_items
)


class TestGenerateReportRows(unittest.TestCase):
    """Tests for generate_report_rows function."""
    
    def test_simple_items(self):
        """Test basic conversion of items to rows."""
        items = [
            {"id": 1, "value": 10},
            {"id": 2, "value": 20}
        ]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], {"id": 1, "value": 10})
        self.assertEqual(rows[1], {"id": 2, "value": 20})
    
    def test_empty_items(self):
        """Test with empty input."""
        rows = generate_report_rows([])
        self.assertEqual(rows, [])
    
    def test_missing_fields(self):
        """Test items with missing id or value fields."""
        items = [
            {"id": 1},  # missing value
            {"value": 20},  # missing id
            {}  # missing both
        ]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], {"id": 1, "value": None})
        self.assertEqual(rows[1], {"id": None, "value": 20})
        self.assertEqual(rows[2], {"id": None, "value": None})
    
    def test_extra_fields_ignored(self):
        """Test that extra fields in items are ignored."""
        items = [
            {"id": 1, "value": 10, "extra": "ignored", "another": 999}
        ]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0], {"id": 1, "value": 10})


class TestRenderCsv(unittest.TestCase):
    """Tests for render_csv function."""
    
    def test_header_present(self):
        """Test that CSV header is present (from quick_check.py)."""
        rows = [{"id": 1, "value": 10}]
        csv_text = render_csv(rows)
        self.assertIn("id,value", csv_text)
    
    def test_basic_csv_output(self):
        """Test basic CSV rendering."""
        rows = [
            {"id": 1, "value": 10},
            {"id": 2, "value": 20}
        ]
        csv_text = render_csv(rows)
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 3)  # header + 2 rows
        # Handle both Unix and Windows line endings
        self.assertEqual(lines[0].strip(), "id,value")
        self.assertIn("1,10", lines[1])
        self.assertIn("2,20", lines[2])
    
    def test_empty_rows(self):
        """Test rendering empty rows list."""
        csv_text = render_csv([])
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 1)  # just header
        # Handle both Unix and Windows line endings
        self.assertEqual(lines[0].strip(), "id,value")
    
    def test_none_values(self):
        """Test rendering rows with None values."""
        rows = [{"id": None, "value": None}]
        csv_text = render_csv(rows)
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 2)
        # CSV writer renders None as empty string
        self.assertIn(",", lines[1])


class TestLoadJsonItems(unittest.TestCase):
    """Tests for _load_json_items function."""
    
    def test_load_array(self):
        """Test loading JSON array directly."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "test.json"
            data = [{"id": 1, "value": 10}, {"id": 2, "value": 20}]
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            items = _load_json_items(tmpfile)
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0], {"id": 1, "value": 10})
    
    def test_load_wrapped_items(self):
        """Test loading JSON object with 'items' key."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "test.json"
            data = {"items": [{"id": 1, "value": 10}]}
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            items = _load_json_items(tmpfile)
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0], {"id": 1, "value": 10})
    
    def test_load_dict_without_items(self):
        """Test loading JSON object without 'items' key."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "test.json"
            data = {"other": "value"}
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            items = _load_json_items(tmpfile)
            self.assertEqual(items, [])


class TestGenerateReportFromFile(unittest.TestCase):
    """End-to-end tests for generate_report_from_file."""
    
    def test_simple_file(self):
        """Test basic file-based report generation (from test_by_hand.py)."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "sample.json"
            data = {"items": [{"id": 1, "value": 123}]}
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            csv_text = generate_report_from_file(str(tmpfile))
            self.assertIn("id,value", csv_text)
            self.assertIn("1,123", csv_text)
    
    def test_multiple_items(self):
        """Test file with multiple items."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "sample.json"
            data = {"items": [
                {"id": 1, "value": 10},
                {"id": 2, "value": 20},
                {"id": 3, "value": 30}
            ]}
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            csv_text = generate_report_from_file(str(tmpfile))
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 4)  # header + 3 rows
    
    def test_empty_file(self):
        """Test file with empty items array."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "empty.json"
            data = {"items": []}
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            csv_text = generate_report_from_file(str(tmpfile))
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 1)  # just header
    
    def test_malformed_records(self):
        """Test file with records missing required fields."""
        with TemporaryDirectory() as tmpdir:
            tmpfile = Path(tmpdir) / "malformed.json"
            data = {"items": [
                {"id": 1, "value": 10},
                {"id": 2},  # missing value
                {"value": 30}  # missing id
            ]}
            tmpfile.write_text(json.dumps(data), encoding="utf-8")
            
            csv_text = generate_report_from_file(str(tmpfile))
            lines = csv_text.strip().split("\n")
            self.assertEqual(len(lines), 4)  # header + 3 rows
            # Should handle None values gracefully


if __name__ == "__main__":
    unittest.main()
