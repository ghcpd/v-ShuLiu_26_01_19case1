"""Unit tests for report_generator module.

This file contains unit tests covering the core logic of the report generator,
including tests migrated from quick_check.py and test_by_hand.py, plus
additional edge case coverage.
"""

import json
import tempfile
import unittest
from pathlib import Path

from src.report_generator import (
    generate_report_from_file,
    generate_report_rows,
    render_csv,
    _load_json_items,
)


class TestLoadJsonItems(unittest.TestCase):
    """Tests for _load_json_items function."""

    def test_load_json_array(self):
        """Test loading a JSON file with a direct array of items."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([{"id": 1, "value": 10}, {"id": 2, "value": 20}], f)
            temp_path = f.name

        try:
            items = _load_json_items(Path(temp_path))
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0]["id"], 1)
            self.assertEqual(items[1]["value"], 20)
        finally:
            Path(temp_path).unlink()

    def test_load_json_with_items_wrapper(self):
        """Test loading a JSON file with items wrapped in a dict."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"items": [{"id": 1, "value": 100}]}, f)
            temp_path = f.name

        try:
            items = _load_json_items(Path(temp_path))
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["id"], 1)
            self.assertEqual(items[0]["value"], 100)
        finally:
            Path(temp_path).unlink()

    def test_load_empty_array(self):
        """Test loading an empty JSON array."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([], f)
            temp_path = f.name

        try:
            items = _load_json_items(Path(temp_path))
            self.assertEqual(items, [])
        finally:
            Path(temp_path).unlink()

    def test_load_empty_items_wrapper(self):
        """Test loading a JSON object with empty items list."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"items": []}, f)
            temp_path = f.name

        try:
            items = _load_json_items(Path(temp_path))
            self.assertEqual(items, [])
        finally:
            Path(temp_path).unlink()

    def test_load_dict_without_items_key(self):
        """Test loading a dict without an 'items' key returns empty list."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"other_key": [1, 2, 3]}, f)
            temp_path = f.name

        try:
            items = _load_json_items(Path(temp_path))
            self.assertEqual(items, [])
        finally:
            Path(temp_path).unlink()


class TestGenerateReportRows(unittest.TestCase):
    """Tests for generate_report_rows function."""

    def test_generate_rows_typical_input(self):
        """Test generating rows from typical input items."""
        items = [{"id": 1, "value": 10}, {"id": 2, "value": 20}]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], {"id": 1, "value": 10})
        self.assertEqual(rows[1], {"id": 2, "value": 20})

    def test_generate_rows_empty_input(self):
        """Test generating rows from empty input."""
        rows = generate_report_rows([])
        self.assertEqual(rows, [])

    def test_generate_rows_missing_fields(self):
        """Test generating rows when some fields are missing."""
        items = [{"id": 1}, {"value": 20}, {}]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], {"id": 1, "value": None})
        self.assertEqual(rows[1], {"id": None, "value": 20})
        self.assertEqual(rows[2], {"id": None, "value": None})

    def test_generate_rows_extra_fields_ignored(self):
        """Test that extra fields in input are ignored."""
        items = [{"id": 1, "value": 10, "extra": "ignored"}]
        rows = generate_report_rows(items)
        self.assertEqual(rows[0], {"id": 1, "value": 10})


class TestRenderCsv(unittest.TestCase):
    """Tests for render_csv function."""

    def test_render_csv_typical(self):
        """Test rendering typical rows to CSV."""
        rows = [{"id": 1, "value": 10}, {"id": 2, "value": 20}]
        csv_text = render_csv(rows)
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 3)  # header + 2 data rows
        self.assertIn("id,value", lines[0])
        self.assertIn("1,10", lines[1])
        self.assertIn("2,20", lines[2])

    def test_render_csv_empty(self):
        """Test rendering empty rows produces just the header."""
        csv_text = render_csv([])
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 1)
        self.assertIn("id,value", lines[0])

    def test_render_csv_with_none_values(self):
        """Test rendering rows with None values."""
        rows = [{"id": None, "value": None}]
        csv_text = render_csv(rows)
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 2)

    def test_csv_header_present(self):
        """Test migrated from quick_check.py: verify header is present."""
        rows = [{"id": 1, "value": 10}]
        csv_text = render_csv(rows)
        self.assertIn("id,value", csv_text)


class TestGenerateReportFromFile(unittest.TestCase):
    """Tests for generate_report_from_file function."""

    def test_generate_from_file_array(self):
        """Test generating report from a JSON array file."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([{"id": 1, "value": 10}, {"id": 2, "value": 20}], f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            self.assertIn("id,value", csv_text)
            self.assertIn("1,10", csv_text)
            self.assertIn("2,20", csv_text)
        finally:
            Path(temp_path).unlink()

    def test_generate_from_file_with_items_wrapper(self):
        """Test generating report from a JSON file with items wrapper.
        
        This test is migrated from test_by_hand.py.
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"items": [{"id": 1, "value": 123}]}, f)
            temp_path = f.name

        try:
            csv_text = generate_report_from_file(temp_path)
            self.assertIn("id,value", csv_text)
            self.assertIn("1,123", csv_text)
        finally:
            Path(temp_path).unlink()

    def test_generate_from_file_invalid_json(self):
        """Test that invalid JSON raises appropriate error."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            f.write("not valid json")
            temp_path = f.name

        try:
            with self.assertRaises(json.JSONDecodeError):
                generate_report_from_file(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_generate_from_nonexistent_file(self):
        """Test that nonexistent file raises FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            generate_report_from_file("/nonexistent/path/to/file.json")


if __name__ == "__main__":
    unittest.main()
