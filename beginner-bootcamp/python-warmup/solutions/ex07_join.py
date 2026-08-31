"""Solution 07."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def matches_on_map(map_name):
    maps = read_rows("maps.csv")
    lookup = {}
    for row in maps:
        lookup[row["mapid"]] = row["name"]

    matches = read_rows("matches.csv")
    count = 0
    for row in matches:
        if lookup.get(row["mapid"]) == map_name:
            count += 1
    return count


if __name__ == "__main__":
    print(matches_on_map("Breakout Arena"))
