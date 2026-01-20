import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from src.report_generator import generate_report_from_file


class ReportGeneratorTests(unittest.TestCase):
    def _write_json(self, tmp_dir: Path, payload) -> Path:
        path = tmp_dir / "input.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def _parse_csv(self, csv_text: str):
        return list(csv.DictReader(io.StringIO(csv_text)))

    def test_generate_report_from_array(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = self._write_json(Path(tmp_dir), [{"id": 1, "value": 10}, {"id": 2, "value": 20}])

            csv_text = generate_report_from_file(str(input_path))

            rows = self._parse_csv(csv_text)
            self.assertEqual(rows, [{"id": "1", "value": "10"}, {"id": "2", "value": "20"}])

    def test_generate_report_from_items_object(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = self._write_json(Path(tmp_dir), {"items": [{"id": "a", "value": None}, {"id": "b", "value": 5}]})

            csv_text = generate_report_from_file(str(input_path))

            rows = self._parse_csv(csv_text)
            self.assertEqual(rows, [{"id": "a", "value": ""}, {"id": "b", "value": "5"}])

    def test_empty_input_writes_header_only(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = self._write_json(Path(tmp_dir), [])

            csv_text = generate_report_from_file(str(input_path))

            self.assertEqual(csv_text.splitlines()[0], "id,value")
            self.assertEqual(self._parse_csv(csv_text), [])

    def test_missing_fields_defaults_to_blank(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = self._write_json(Path(tmp_dir), [{"value": 42}, {"id": 2}])

            csv_text = generate_report_from_file(str(input_path))

            rows = self._parse_csv(csv_text)
            self.assertEqual(rows, [{"id": "", "value": "42"}, {"id": "2", "value": ""}])

    def test_malformed_record_raises(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = self._write_json(Path(tmp_dir), ["not-a-dict"])

            with self.assertRaises(AttributeError):
                generate_report_from_file(str(input_path))


if __name__ == "__main__":
    unittest.main()
