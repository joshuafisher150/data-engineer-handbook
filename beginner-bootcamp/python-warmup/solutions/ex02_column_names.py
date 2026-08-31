"""Solution 02."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def matches_columns():
    rows = read_rows("matches.csv")
    return list(rows[0].keys())


if __name__ == "__main__":
    for name in matches_columns():
        print(name)
