# Report Generation Tool

A simple Python tool for converting JSON data to CSV reports. This tool reads JSON files (either as arrays or objects with an `items` key) and generates CSV output with `id` and `value` columns.

## Requirements

- **Python 3.8+**
- **Windows 10+** (primary target platform)
- Optional: `pytest` for running tests (will fall back to `unittest` if not available)

## Installation

No external dependencies are required for the core functionality. To install optional test dependencies:

```powershell
pip install pytest coverage
```

## Usage

### Running Reports

To generate a CSV report from a JSON file:

```powershell
python scripts/run_report.py sample.json
```

The tool accepts two JSON formats:

**Array format:**
```json
[
  {"id": 1, "value": 10},
  {"id": 2, "value": 20}
]
```

**Wrapped format:**
```json
{
  "items": [
    {"id": 1, "value": 10},
    {"id": 2, "value": 20}
  ]
}
```

The CSV output will contain `id` and `value` columns. Any extra fields in the JSON are ignored.

## Testing

### Running All Tests

The unified test entry point automatically discovers and runs all tests:

```powershell
python run_tests.py
```

This script:
- Discovers all tests under the `tests/` directory
- Prefers `pytest` if available, falls back to `unittest` otherwise
- Returns exit code 0 if all tests pass, non-zero if any fail
- **This is the only command needed to run the entire test suite**

### Test Structure

The test suite is organized as follows:

- **`tests/test_report_generator.py`** - Unit tests for core report generation logic
  - Tests for `generate_report_rows()`, `render_csv()`, `_load_json_items()`
  - Edge cases: empty input, missing fields, malformed records
  - Captures checks previously in `scripts/quick_check.py` and `tests/test_by_hand.py`

- **`tests/test_integration_basic.py`** - End-to-end integration tests
  - Full file-to-CSV workflows
  - Various JSON formats (array, wrapped)
  - Large datasets, Unicode handling, numeric edge cases
  - Replaces checks from the legacy `smoke_test.sh` script

### Coverage (Optional)

To run tests with coverage analysis:

```powershell
coverage run -m pytest tests/
coverage report
coverage html
```

## CI/CD Integration

### Recommended CI Entry Point

For continuous integration systems, use:

```powershell
python run_tests.py
```

The exit code will be 0 if all tests pass, non-zero otherwise. This is the standard convention for CI/CD tools to determine build success or failure.

### Legacy Scripts

The following scripts are retained for reference but should not be used as primary test entry points:

- **`scripts/ci_placeholder.py`** - Now a thin wrapper around `run_tests.py` that properly propagates exit codes. Can be used in CI, but `run_tests.py` is preferred.

- **`scripts/quick_check.py`** - Ad-hoc manual check script. The checks it performed have been migrated to proper unit tests in `test_report_generator.py`.

- **`tests/test_by_hand.py`** - Legacy hand-written test script. Its checks are now in `test_report_generator.py` and `test_integration_basic.py`.

- **`tests/smoke_test.sh`** - Unix-only smoke test. Does not run on Windows. Its validation logic has been ported to Python-based integration tests that work cross-platform.

## Project Structure

```
.
├── run_tests.py                  # Unified test entry point
├── README.md                     # This file
├── src/
│   ├── __init__.py
│   └── report_generator.py       # Core report generation logic
├── scripts/
│   ├── run_report.py             # Manual report runner
│   ├── quick_check.py            # Legacy manual checks (retained for reference)
│   └── ci_placeholder.py         # CI wrapper (calls run_tests.py)
└── tests/
    ├── test_report_generator.py  # Unit tests for core logic
    ├── test_integration_basic.py # End-to-end integration tests
    ├── test_by_hand.py           # Legacy script (retained for reference)
    └── smoke_test.sh             # Legacy Unix-only script (retained for reference)
```

## Development Notes

### Testing Philosophy

This project follows a **pytest/unittest convention** for all automated tests:

- All test files use standard test discovery patterns (`test_*.py`)
- Test functions/methods follow naming conventions (`test_*`)
- Tests are organized by scope (unit tests vs integration tests)
- All tests can be discovered and run through a single command

### What Changed (Tech Debt Cleanup)

This codebase underwent technical debt remediation to address scattered tests and unreliable CI:

**Before:**
- Tests were scattered across `quick_check.py`, `test_by_hand.py`, and `smoke_test.sh`
- No unified test entry point
- CI script (`ci_placeholder.py`) didn't properly propagate test failures
- Windows-incompatible shell scripts

**After:**
- All tests consolidated into proper test files under `tests/`
- Single test entry point (`run_tests.py`) with proper exit codes
- CI script fixed to propagate failures correctly
- Cross-platform Python-based tests replace Unix shell scripts

The core business logic (JSON → CSV conversion) remains unchanged; only the testing infrastructure was improved.

## License

This is an example project for demonstrating test infrastructure improvements.
