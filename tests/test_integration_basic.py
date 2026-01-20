"""Integration tests for the report generation tool.

These tests validate end-to-end workflows and include checks
that were previously in quick_check.py and smoke tests.
"""

import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.report_generator import generate_report_from_file


class TestIntegrationBasic(unittest.TestCase):
    """Basic integration tests covering typical usage scenarios."""
    
    def setUp(self):
        """Set up temporary directory for test files."""
        self.tmpdir = TemporaryDirectory()
        self.tmppath = Path(self.tmpdir.name)
    
    def tearDown(self):
        """Clean up temporary directory."""
        self.tmpdir.cleanup()
    
    def test_sample_file_generation(self):
        """Test the sample file scenario from quick_check.py."""
        sample = self.tmppath / "sample.json"
        data = {"items": [{"id": 1, "value": 10}, {"id": 2, "value": 20}]}
        sample.write_text(json.dumps(data), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        # Validate header is present (from quick_check.py)
        self.assertIn("id,value", csv_text, "CSV header should be present")
        
        # Validate data rows
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 3)  # header + 2 data rows
        self.assertIn("1,10", csv_text)
        self.assertIn("2,20", csv_text)
    
    def test_array_format_json(self):
        """Test JSON file with direct array format."""
        sample = self.tmppath / "array.json"
        data = [{"id": 1, "value": 100}, {"id": 2, "value": 200}]
        sample.write_text(json.dumps(data), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        self.assertIn("id,value", csv_text)
        self.assertIn("1,100", csv_text)
        self.assertIn("2,200", csv_text)
    
    def test_wrapped_format_json(self):
        """Test JSON file with wrapped format (items key)."""
        sample = self.tmppath / "wrapped.json"
        data = {"items": [{"id": 3, "value": 300}]}
        sample.write_text(json.dumps(data), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        self.assertIn("id,value", csv_text)
        self.assertIn("3,300", csv_text)
    
    def test_large_dataset(self):
        """Test with a larger dataset to ensure scalability."""
        sample = self.tmppath / "large.json"
        items = [{"id": i, "value": i * 10} for i in range(100)]
        data = {"items": items}
        sample.write_text(json.dumps(data), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 101)  # header + 100 data rows
        
        # Spot check a few rows
        self.assertIn("0,0", csv_text)
        self.assertIn("50,500", csv_text)
        self.assertIn("99,990", csv_text)
    
    def test_unicode_data(self):
        """Test handling of Unicode characters in data."""
        sample = self.tmppath / "unicode.json"
        data = {"items": [
            {"id": "test-αβγ", "value": "café"},
            {"id": "test-中文", "value": 42}
        ]}
        sample.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        self.assertIn("id,value", csv_text)
        # Just ensure it doesn't crash - CSV encoding will handle it
        self.assertIsInstance(csv_text, str)
        self.assertGreater(len(csv_text), 10)
    
    def test_empty_values(self):
        """Test handling of empty and null values."""
        sample = self.tmppath / "empty.json"
        data = {"items": [
            {"id": 1, "value": ""},
            {"id": 2, "value": None},
            {"id": "", "value": 10}
        ]}
        sample.write_text(json.dumps(data), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        lines = csv_text.strip().split("\n")
        self.assertEqual(len(lines), 4)  # header + 3 data rows
    
    def test_numeric_edge_cases(self):
        """Test various numeric edge cases."""
        sample = self.tmppath / "numbers.json"
        data = {"items": [
            {"id": 0, "value": 0},
            {"id": -1, "value": -999},
            {"id": 999999, "value": 999999},
            {"id": 1.5, "value": 3.14159}
        ]}
        sample.write_text(json.dumps(data), encoding="utf-8")
        
        csv_text = generate_report_from_file(str(sample))
        
        self.assertIn("0,0", csv_text)
        self.assertIn("-1,-999", csv_text)
        self.assertIn("999999,999999", csv_text)


if __name__ == "__main__":
    unittest.main()
