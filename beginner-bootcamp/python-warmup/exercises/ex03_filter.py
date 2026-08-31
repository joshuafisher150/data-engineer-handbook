"""Exercise 3 -- Keep only the rows you care about.

Spark equivalent: df.filter(col("difficulty") >= 100)

Return how many medals in medals.csv have a difficulty of 100 or higher.

Two traps, both of which you will hit again in Spark:

  1. CSV values are strings. row["difficulty"] is "45", not 45. Comparing
     "45" >= 100 raises a TypeError. Convert with int() first.
  2. Some rows have an empty difficulty (""), and int("") raises a
     ValueError. Skip those rows. An empty string is falsy in Python, so
     `if row["difficulty"]:` is enough to test for it.

Check your work:  python3 check.py 3
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def count_hard_medals():
    """Return the number of medals with difficulty >= 100, as an int."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    print(count_hard_medals())
