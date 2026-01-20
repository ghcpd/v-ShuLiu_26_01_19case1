# Report Generator

A small Python tool that reads JSON input files and produces CSV reports.

## Overview

This tool converts JSON data (either arrays or objects with an `items` key) into CSV format with `id` and `value` columns.

## Requirements

- Windows 10+ or Unix-like OS
- Python 3.8+
- Optional: `pytest` for enhanced test output (falls back to `unittest` if not installed)

## Installation

No installation required. Simply clone the repository and ensure Python 3.8+ is available.

```bash
# Optional: Install pytest for better test output
pip install pytest
```

## Usage

### Running the Report Generator

```bash
# From the project root directory
python scripts/run_report.py <input.json>

# Or using module syntax
python -m scripts.run_report <input.json>
```

### Input Format

The tool accepts two JSON formats:

1. **Direct array:**
   ```json
   [
     {"id": 1, "value": 10},
     {"id": 2, "value": 20}
   ]
   ```

2. **Object with `items` key:**
   ```json
   {
     "items": [
       {"id": 1, "value": 10},
       {"id": 2, "value": 20}
     ]
   }
   ```

### Output Format

CSV output with `id` and `value` columns:

```csv
id,value
1,10
2,20
```

## Running Tests

### Recommended Method

Run all tests using the unified test entry point:

```bash
python run_tests.py
```

This script:
- Discovers and runs all tests under `tests/`
- Uses `pytest` if available, otherwise falls back to `unittest`
- Returns exit code 0 on success, non-zero on failure

### CI Integration

For CI systems, use one of these methods:

```bash
# Option 1: Direct test runner (recommended)
python run_tests.py

# Option 2: CI wrapper script
python scripts/ci_placeholder.py
```

Both methods properly propagate exit codes:
- **Exit code 0** = All tests passed
- **Non-zero exit code** = At least one test failed or an error occurred

## Project Structure

```
.
├── README.md                 # This file
├── run_tests.py              # Unified test entry point
├── src/
│   ├── __init__.py
│   └── report_generator.py   # Core report generation logic
├── scripts/
│   ├── run_report.py         # Manual report runner
│   ├── ci_placeholder.py     # CI entry point (wraps run_tests.py)
│   └── quick_check.py        # Legacy: ad-hoc checks (deprecated)
└── tests/
    ├── __init__.py
    ├── test_report_generator.py  # Unit tests for core logic
    ├── test_integration.py       # Integration and end-to-end tests
    ├── test_by_hand.py           # Legacy: hand-written script (deprecated)
    └── smoke_test.sh             # Legacy: Unix-only smoke test (deprecated)
```

## Legacy Scripts

The following scripts are kept for reference but are **deprecated**:

| Script | Description | Status |
|--------|-------------|--------|
| `scripts/quick_check.py` | Ad-hoc manual checks | Replaced by `tests/test_report_generator.py` |
| `tests/test_by_hand.py` | Hand-written test script | Replaced by proper test files |
| `tests/smoke_test.sh` | Unix-only smoke test | Replaced by `tests/test_integration.py` |

These scripts are not integrated into the test suite and should not be relied upon for automated testing. Their functionality has been migrated to proper test files that are discovered and run by `run_tests.py`.

## Test Coverage

The test suite covers:

- **Unit tests:** Individual functions in `report_generator.py`
  - JSON loading (arrays, objects with `items` wrapper, empty input)
  - Row generation (typical input, missing fields, extra fields)
  - CSV rendering (headers, data rows, None values)
  
- **Integration tests:** End-to-end workflows
  - Full report generation pipeline
  - Script invocation via subprocess
  - Edge cases (Unicode, mixed formats, large datasets)

## License

This project is provided as-is for demonstration purposes.
