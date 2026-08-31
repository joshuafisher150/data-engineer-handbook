"""Solution 08."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def most_played_maps(n):
    lookup = {row["mapid"]: row["name"] for row in read_rows("maps.csv")}

    counts = {}
    for row in read_rows("matches.csv"):
        name = lookup.get(row["mapid"])
        if name:
            counts[name] = counts.get(name, 0) + 1

    ranked = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[:n]


if __name__ == "__main__":
    for name, count in most_played_maps(5):
        print(f"{count:>6}  {name}")
