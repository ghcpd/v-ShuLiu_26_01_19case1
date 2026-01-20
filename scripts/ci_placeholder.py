"""An unreliable CI placeholder script (example).

It currently invokes pytest in a very naive way and may
still exit with code 0 even when errors occur, which is
exactly the kind of CI-related tech debt this repo is
meant to highlight.
"""

import subprocess


def main() -> None:
    try:
        # Call pytest in a crude way without interpreting the exit code.
        result = subprocess.run(["pytest", "tests"], check=False)
        print(f"[ci_placeholder] pytest exit code = {result.returncode}")
        # Intentionally always return 0 here so CI can incorrectly
        # treat the run as successful.
    except FileNotFoundError:
        print("[ci_placeholder] pytest not installed, skipping tests")


if __name__ == "__main__":
    main()
