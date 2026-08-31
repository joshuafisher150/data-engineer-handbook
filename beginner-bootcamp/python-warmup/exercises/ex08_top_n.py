"""Exercise 8 -- Sort and take the top N.

Spark equivalent: df.orderBy(col("count").desc()).limit(n)

Return the n most-played maps as a list of (map_name, match_count) tuples,
most played first. This combines exercise 5 (group and count) with exercise
7 (join to get the name).

Sorting a dict by its values:

    ranked = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)

`counts.items()` gives you (key, value) pairs. The `key=` argument tells
sorted() what to sort on -- `pair[1]` is the count. `reverse=True` makes it
descending. `ranked[:n]` takes the first n.

Some mapids in maps.csv have an empty name. Leave those out.

Check your work:  python3 check.py 8
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def most_played_maps(n):
    """Return the n most-played maps as [(name, count), ...], descending."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    for name, count in most_played_maps(5):
        print(f"{count:>6}  {name}")
