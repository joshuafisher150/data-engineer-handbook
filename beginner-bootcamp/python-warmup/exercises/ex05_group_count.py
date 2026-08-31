"""Exercise 5 -- Group by a column and count. The most important one here.

Spark equivalent: df.groupBy("playlist_id").count()
SQL equivalent:   SELECT playlist_id, COUNT(*) FROM matches GROUP BY playlist_id

Return a dict mapping each playlist_id in matches.csv to the number of
matches played on it, like {"f72e0ef0-...": 1234, ...}.

The pattern -- learn this one by heart, you will write it a thousand times:

    counts = {}
    for row in rows:
        key = row["some_column"]
        counts[key] = counts.get(key, 0) + 1

`counts.get(key, 0)` means "the current count for this key, or 0 if we have
not seen it before." That default is what makes the first occurrence work.

Check your work:  python3 check.py 5
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def matches_per_playlist():
    """Return {playlist_id: number_of_matches}."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    counts = matches_per_playlist()
    print(f"{len(counts)} playlists")
