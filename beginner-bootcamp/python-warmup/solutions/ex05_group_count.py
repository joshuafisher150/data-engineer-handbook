"""Solution 05."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def matches_per_playlist():
    rows = read_rows("matches.csv")
    counts = {}
    for row in rows:
        playlist = row["playlist_id"]
        counts[playlist] = counts.get(playlist, 0) + 1
    return counts


if __name__ == "__main__":
    counts = matches_per_playlist()
    print(f"{len(counts)} playlists")
