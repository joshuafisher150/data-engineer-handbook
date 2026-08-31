"""Solution 06."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def average_kills():
    rows = read_rows("match_details.csv")
    total = 0
    count = 0
    for row in rows:
        total += int(row["player_total_kills"])
        count += 1
    return round(total / count, 2)


if __name__ == "__main__":
    print(average_kills())
