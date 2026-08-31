"""Exercise 2 -- Look at the shape of a dataset.

Spark equivalent: df.columns

Every row from read_rows() is a dict whose keys are the column names. Return
the column names of matches.csv as a list of strings, in file order.

Hint: rows[0] is the first row. A dict has a .keys() method. Wrap it in
list() to turn it into a real list.

Check your work:  python3 check.py 2
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def matches_columns():
    """Return the column names of matches.csv as a list of strings."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    for name in matches_columns():
        print(name)
