# Report Generator Tool

A simple Python tool that reads JSON data and generates CSV reports.

## Overview

This tool takes JSON input files containing records with `id` and `value` fields and generates a CSV report. The tool supports two JSON formats:

1. **Array format**: A direct JSON array of objects
   ```json
   [{"id": 1, "value": 10}, {"id": 2, "value": 20}]
   ```

2. **Object with items**: An object with an `items` key containing the array
   ```json
   {"items": [{"id": 1, "value": 10}, {"id": 2, "value": 20}]}
   ```

## Requirements

- Windows 10+ or Unix-like OS
- Python 3.8+
- Optional: `pytest` for enhanced test output

## Usage

### Running a Report

From the project root directory:

```bash
python scripts/run_report.py <input.json>
```

Example:
```bash
python scripts/run_report.py sample.json
```

This will output the CSV report to stdout.

### Output Format

The generated CSV contains two columns:
- `id`: The identifier from the input record
- `value`: The value from the input record

Example output:
```csv
id,value
1,10
2,20
```

## Running Tests

### Unified Test Entry Point (Recommended)

Run all tests using the unified test entry script:

```bash
python run_tests.py
```

This script:
- Discovers and runs all tests under `tests/`
- Uses `pytest` if available, otherwise falls back to `unittest`
- Returns exit code 0 if all tests pass, non-zero otherwise

### CI Integration

For CI pipelines, use either:

```bash
python run_tests.py
```

or

```bash
python scripts/ci_placeholder.py
```

Both commands will:
- Run the full test suite
- Exit with code 0 only if all tests pass
- Exit with non-zero code if any test fails

**Important**: Always check the exit code to determine success/failure. Do not rely on parsing output text.

## Project Structure

```
├── run_tests.py              # Unified test entry point (pytest-first, unittest fallback)
├── README.md                 # This file
├── src/
│   ├── __init__.py
│   └── report_generator.py   # Core report generation logic
├── scripts/
│   ├── run_report.py         # CLI tool to run reports
│   ├── ci_placeholder.py     # CI wrapper (calls run_tests.py)
│   └── quick_check.py        # Legacy: ad-hoc manual checks (deprecated)
└── tests/
    ├── __init__.py
    ├── test_report_generator.py  # Unit tests for core logic
    ├── test_integration.py       # Integration/end-to-end tests
    ├── test_by_hand.py           # Legacy: manual test script (deprecated)
    └── smoke_test.sh             # Legacy: Unix-only smoke test (deprecated)
```

## Legacy Scripts

The following scripts are **deprecated** and kept only for reference:

- `scripts/quick_check.py`: Ad-hoc manual checks. The checks it performs are now covered by the proper test suite.
- `tests/test_by_hand.py`: Hand-written test script. Its checks are now in `tests/test_integration.py`.
- `tests/smoke_test.sh`: Unix-only smoke test. Its checks are now covered by cross-platform Python tests in `tests/test_integration.py`.

**Do not use these legacy scripts for CI or automated testing.** Use `python run_tests.py` instead.

## Development

### Adding New Tests

1. Create test files under `tests/` with names matching `test_*.py`
2. Write tests as either:
   - pytest functions: `def test_something():`
   - unittest classes: `class TestSomething(unittest.TestCase):`
3. Tests will be automatically discovered by `run_tests.py`

### Test Coverage

To run tests with coverage (if `pytest-cov` is installed):

```bash
pytest tests/ --cov=src --cov-report=term-missing
```
