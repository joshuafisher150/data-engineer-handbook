#!/usr/bin/env python3
"""Run each week's test suite against its reference solution.

This is what keeps the curriculum honest: if a solution stops satisfying its spec, CI
says so. It works by copying solutions/weekNN.py in as `exercises.py` in a temp dir
alongside that week's tests, then running pytest there.

    python tests/check_solutions.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# (solution file, week directory, test file)
PAIRS = [
    ("week01.py", "week01_python_foundations", "test_week01.py"),
    ("week02.py", "week02_pandas_integration", "test_week02.py"),
]


def main() -> int:
    failures = []
    for solution, week_dir, test_file in PAIRS:
        sol = ROOT / "solutions" / solution
        week = ROOT / "weeks" / week_dir
        if not sol.exists() or not (week / test_file).exists():
            print(f"SKIP {week_dir} (no solution or no tests yet)")
            continue

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            shutil.copy(sol, tmp_path / "exercises.py")
            shutil.copy(week / test_file, tmp_path / test_file)
            # Deliberately NOT copying the week's conftest: it loads exercises.py from the
            # week folder by absolute path, which would bypass the solution we just staged.

            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", str(tmp_path)],
                capture_output=True,
                text=True,
                cwd=tmp_path,
            )
            status = "PASS" if proc.returncode == 0 else "FAIL"
            print(f"{status} {week_dir}")
            if proc.returncode != 0:
                print(proc.stdout[-3000:])
                failures.append(week_dir)

    if failures:
        print(f"\n{len(failures)} solution suite(s) failing: {', '.join(failures)}")
        return 1
    print("\nAll reference solutions satisfy their specs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
