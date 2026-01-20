"""Core report generation logic (example).
"""

import csv
import json
from io import StringIO
from pathlib import Path
from typing import Iterable, List, Dict, Any


def _load_json_items(path: Path) -> List[Dict[str, Any]]:
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        # Allow a simple wrapper form like {"items": [...]}.
        items = data.get("items", [])
    else:
        items = data
    return list(items)


def generate_report_rows(items: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Convert input records into rows to be written to CSV.

    For simplicity, this example keeps only the ``id`` and ``value``
    columns instead of modeling a realistic, wide report schema.
    """

    rows: List[Dict[str, Any]] = []
    for item in items:
        rows.append({"id": item.get("id"), "value": item.get("value")})
    return rows


def render_csv(rows: Iterable[Dict[str, Any]]) -> str:
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=["id", "value"])
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def generate_report_from_file(input_path: str) -> str:
    path = Path(input_path)
    items = _load_json_items(path)
    rows = generate_report_rows(items)
    return render_csv(rows)
