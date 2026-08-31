"""Exercise 6 -- Aggregate across a big file.

Spark equivalent: df.agg(avg("player_total_kills"))

Return the average of player_total_kills across every row of
match_details.csv, rounded to 2 decimal places with round(x, 2).

match_details.csv has about 150,000 rows and takes a moment to read. That is
worth noticing: this is roughly the size where doing it in plain Python
starts to feel slow, and it is exactly why Spark exists.

Remember to convert with int() -- the values arrive as strings.

Check your work:  python3 check.py 6
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def average_kills():
    """Return the mean of player_total_kills, rounded to 2 decimals."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    print(average_kills())
