"""Solution 01."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def count_maps():
    rows = read_rows("maps.csv")
    return len(rows)


if __name__ == "__main__":
    print(count_maps())
