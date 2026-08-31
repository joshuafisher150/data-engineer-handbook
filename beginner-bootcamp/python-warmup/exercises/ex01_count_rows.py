"""Exercise 1 -- Read a file and count the rows.

Spark equivalent: df.count()

`read_rows("maps.csv")` gives you a list of dicts, one dict per row of the
CSV. Your job is to return how many rows there are.

Hint: len() tells you how many items are in a list.

Check your work:  python3 check.py 1
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def count_maps():
    """Return the number of rows in maps.csv, as an int."""
    # TODO: replace this with your answer
    raise NotImplementedError


if __name__ == "__main__":
    print(count_maps())
