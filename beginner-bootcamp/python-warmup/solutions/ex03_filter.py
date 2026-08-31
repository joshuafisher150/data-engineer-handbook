"""Solution 03."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def count_hard_medals():
    rows = read_rows("medals.csv")
    hard = []
    for row in rows:
        if row["difficulty"] and int(row["difficulty"]) >= 100:
            hard.append(row)
    return len(hard)


if __name__ == "__main__":
    print(count_hard_medals())
