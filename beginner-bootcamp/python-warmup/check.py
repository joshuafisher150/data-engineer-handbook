"""Check your answers.

    python3 check.py        # check every exercise
    python3 check.py 3      # check just exercise 3

An exercise you have not started yet shows as "not started", not as a
failure. Work them in order.
"""

import importlib.util
import json
import pathlib
import sys
import traceback

HERE = pathlib.Path(__file__).resolve().parent
EXERCISES = HERE / "exercises"
EXPECTED_FILE = HERE / "expected.json"

# (number, module filename, function to call, arguments to call it with)
MANIFEST = [
    (1, "ex01_count_rows.py", "count_maps", []),
    (2, "ex02_column_names.py", "matches_columns", []),
    (3, "ex03_filter.py", "count_hard_medals", []),
    (4, "ex04_select.py", "medal_names_and_classifications", []),
    (5, "ex05_group_count.py", "matches_per_playlist", []),
    (6, "ex06_average.py", "average_kills", []),
    (7, "ex07_join.py", "matches_on_map", ["Breakout Arena"]),
    (8, "ex08_top_n.py", "most_played_maps", [5]),
    (9, "ex09_killing_spree.py", "map_with_most_killing_spree_medals", []),
    (10, "ex10_refactor.py", "most_decorated_players", [5]),
]


def load_function(filename, func_name):
    path = EXERCISES / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, func_name)


def normalize(value):
    """JSON turns tuples into lists, so compare everything as lists."""
    if isinstance(value, tuple):
        return [normalize(v) for v in value]
    if isinstance(value, list):
        return [normalize(v) for v in value]
    if isinstance(value, dict):
        return {k: normalize(v) for k, v in value.items()}
    return value


def summarize(value, limit=180):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def main():
    expected = json.loads(EXPECTED_FILE.read_text())
    wanted = None
    if len(sys.argv) > 1:
        wanted = int(sys.argv[1])

    passed = failed = skipped = 0

    for number, filename, func_name, args in MANIFEST:
        if wanted is not None and number != wanted:
            continue

        label = f"{number:>2}. {filename}"
        try:
            func = load_function(filename, func_name)
            actual = normalize(func(*args))
        except NotImplementedError:
            print(f"{label}  -- not started")
            skipped += 1
            continue
        except Exception:
            print(f"{label}  FAILED with an error:")
            print("      " + traceback.format_exc().strip().replace("\n", "\n      "))
            failed += 1
            continue

        want = normalize(expected[str(number)])
        if actual == want:
            print(f"{label}  PASS")
            passed += 1
        else:
            print(f"{label}  FAIL")
            print(f"      expected: {summarize(want)}")
            print(f"      you gave: {summarize(actual)}")
            failed += 1

    print()
    print(f"{passed} passed, {failed} failed, {skipped} not started")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
