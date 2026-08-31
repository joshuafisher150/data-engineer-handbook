"""Exercise 7 -- Join two datasets. This is a broadcast join by hand.

Spark equivalent: matches.join(broadcast(maps), "mapid")
SQL equivalent:   SELECT ... FROM matches JOIN maps ON matches.mapid = maps.mapid

matches.csv has a mapid column but no map name. maps.csv has both. Return
how many matches were played on the map whose name is passed in.

The technique: build a dict from the small table first --

    lookup = {}
    for row in read_rows("maps.csv"):
        lookup[row["mapid"]] = row["name"]

-- then walk the big table and look each mapid up. Building a dict of the
small side and scanning the big side once is *exactly* what Spark's
broadcast join does. When the Spark homework tells you to broadcast maps
and medals, this is the thing it is doing for you.

Use lookup.get(mapid) rather than lookup[mapid]: .get() returns None for a
missing key instead of raising KeyError.

Check your work:  python3 check.py 7
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def matches_on_map(map_name):
    """Return the number of matches played on the map called map_name."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    print(matches_on_map("Breakout Arena"))
