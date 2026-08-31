"""Exercise 4 -- Keep only the columns you care about.

Spark equivalent: df.select("name", "classification")

Return a list of (name, classification) tuples for every medal that has a
non-empty name. Keep them in file order.

A tuple is written with parentheses: ("Buzzer Beater", "Breakout").
Two medals in this file have no name at all -- leave those out. That is a
real data quality problem in a real dataset, and noticing it is the lesson.

Check your work:  python3 check.py 4
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def medal_names_and_classifications():
    """Return a list of (name, classification) tuples for named medals."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    for pair in medal_names_and_classifications()[:10]:
        print(pair)
