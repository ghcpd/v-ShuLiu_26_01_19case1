"""Unit tests for report_generator module.

This module contains tests for the core report generation logic,
including tests for valid inputs, edge cases, and error conditions.
Tests are written to work with both pytest and unittest.
"""

import json
import tempfile
import unittest
from pathlib import Path

from src.report_generator import (
    generate_report_rows,
    render_csv,
    generate_report_from_file,
    _load_json_items,
)


class TestLoadJsonItems(unittest.TestCase):
    """Tests for _load_json_items function."""

    def test_load_array_format(self):
        """Test loading JSON that is a plain array."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([{"id": 1, "value": 10}, {"id": 2, "value": 20}], f)
            f.flush()
            path = Path(f.name)

        try:
            items = _load_json_items(path)
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0]["id"], 1)
            self.assertEqual(items[1]["value"], 20)
        finally:
            path.unlink()

    def test_load_object_with_items(self):
        """Test loading JSON that is an object with 'items' key."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"items": [{"id": 1, "value": 100}]}, f)
            f.flush()
            path = Path(f.name)

        try:
            items = _load_json_items(path)
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["id"], 1)
            self.assertEqual(items[0]["value"], 100)
        finally:
            path.unlink()

    def test_load_empty_array(self):
        """Test loading empty JSON array."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([], f)
            f.flush()
            path = Path(f.name)

        try:
            items = _load_json_items(path)
            self.assertEqual(items, [])
        finally:
            path.unlink()

    def test_load_object_with_empty_items(self):
        """Test loading JSON object with empty items list."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"items": []}, f)
            f.flush()
            path = Path(f.name)

        try:
            items = _load_json_items(path)
            self.assertEqual(items, [])
        finally:
            path.unlink()

    def test_load_object_without_items_key(self):
        """Test loading JSON object that doesn't have 'items' key returns empty list."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"data": [{"id": 1}]}, f)
            f.flush()
            path = Path(f.name)

        try:
            items = _load_json_items(path)
            self.assertEqual(items, [])
        finally:
            path.unlink()


class TestGenerateReportRows(unittest.TestCase):
    """Tests for generate_report_rows function."""

    def test_basic_conversion(self):
        """Test basic conversion of items to rows."""
        items = [{"id": 1, "value": 10}, {"id": 2, "value": 20}]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], {"id": 1, "value": 10})
        self.assertEqual(rows[1], {"id": 2, "value": 20})

    def test_empty_input(self):
        """Test with empty input list."""
        items = []
        rows = generate_report_rows(items)
        self.assertEqual(rows, [])

    def test_missing_id_field(self):
        """Test handling of records missing the 'id' field."""
        items = [{"value": 100}]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]["id"])
        self.assertEqual(rows[0]["value"], 100)

    def test_missing_value_field(self):
        """Test handling of records missing the 'value' field."""
        items = [{"id": 42}]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], 42)
        self.assertIsNone(rows[0]["value"])

    def test_extra_fields_ignored(self):
        """Test that extra fields in input are not included in output."""
        items = [{"id": 1, "value": 10, "extra": "ignored", "another": 999}]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 1)
        self.assertEqual(set(rows[0].keys()), {"id", "value"})

    def test_mixed_records(self):
        """Test handling of records with various missing fields."""
        items = [
            {"id": 1, "value": 10},
            {"id": 2},
            {"value": 30},
            {},
        ]
        rows = generate_report_rows(items)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0], {"id": 1, "value": 10})
        self.assertEqual(rows[1], {"id": 2, "value": None})
        self.assertEqual(rows[2], {"id": None, "value": 30})
        self.assertEqual(rows[3], {"id": None, "value": None})


class TestRenderCsv(unittest.TestCase):
    """Tests for render_csv function."""

    def test_basic_render(self):
        """Test basic CSV rendering."""
        rows = [{"id": 1, "value": 10}, {"id": 2, "value": 20}]
        csv_text = render_csv(rows)
        lines = csv_text.strip().splitlines()
        self.assertEqual(len(lines), 3)  # header + 2 data rows
        self.assertEqual(lines[0], "id,value")
        self.assertEqual(lines[1], "1,10")
        self.assertEqual(lines[2], "2,20")

    def test_render_empty(self):
        """Test rendering empty rows produces header only."""
        rows = []
        csv_text = render_csv(rows)
        lines = csv_text.strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0], "id,value")

    def test_render_with_none_values(self):
        """Test rendering rows with None values."""
        rows = [{"id": None, "value": 10}, {"id": 2, "value": None}]
        csv_text = render_csv(rows)
        lines = csv_text.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0], "id,value")
        self.assertEqual(lines[1], ",10")
        self.assertEqual(lines[2], "2,")

    def test_header_always_present(self):
        """Test that header row is always id,value (from quick_check.py)."""
        rows = [{"id": 1, "value": 100}]
        csv_text = render_csv(rows)
        self.assertIn("id,value", csv_text)


class TestGenerateReportFromFile(unittest.TestCase):
    """Tests for generate_report_from_file function (end-to-end)."""

    def test_full_pipeline_array_format(self):
        """Test full pipeline with array JSON format."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([{"id": 1, "value": 10}, {"id": 2, "value": 20}], f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            self.assertIn("id,value", csv_text)
            self.assertIn("1,10", csv_text)
            self.assertIn("2,20", csv_text)
        finally:
            Path(path).unlink()

    def test_full_pipeline_object_format(self):
        """Test full pipeline with object JSON format (items key)."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump({"items": [{"id": 1, "value": 123}]}, f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            self.assertIn("id,value", csv_text)
            self.assertIn("1,123", csv_text)
        finally:
            Path(path).unlink()

    def test_full_pipeline_empty_input(self):
        """Test full pipeline with empty input."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([], f)
            f.flush()
            path = f.name

        try:
            csv_text = generate_report_from_file(path)
            lines = csv_text.strip().splitlines()
            self.assertEqual(len(lines), 1)  # header only
            self.assertEqual(lines[0], "id,value")
        finally:
            Path(path).unlink()

    def test_nonexistent_file_raises(self):
        """Test that a nonexistent file raises an error."""
        with self.assertRaises(FileNotFoundError):
            generate_report_from_file("/nonexistent/path/file.json")

    def test_invalid_json_raises(self):
        """Test that invalid JSON raises an error."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            f.write("not valid json {{{")
            f.flush()
            path = f.name

        try:
            with self.assertRaises(json.JSONDecodeError):
                generate_report_from_file(path)
        finally:
            Path(path).unlink()


if __name__ == "__main__":
    unittest.main()
