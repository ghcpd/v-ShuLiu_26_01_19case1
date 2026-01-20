# Report Generator

Small utility that converts JSON input into a CSV report with `id` and `value` columns. JSON can be an array of objects or an object containing an `items` array.

## Usage

```bash
python -m scripts.run_report path/to/input.json
```

Example input:

```json
{"items": [{"id": 1, "value": 10}, {"id": 2, "value": 20}]}
```

Example output:

```csv
id,value
1,10
2,20
```

## Tests

Run the full test suite from the project root:

```bash
python run_tests.py
```

`run_tests.py` prefers pytest when available and falls back to unittest discovery. Exit code indicates pass/fail for CI or local automation.

## CI entry

Use `python run_tests.py` as the single test entry in CI. The `scripts/ci_placeholder.py` wrapper simply delegates to this command. Legacy helper scripts (`scripts/quick_check.py`, `tests/test_by_hand.py`, `tests/smoke_test.sh`) remain for reference but are not part of the supported test flow.
