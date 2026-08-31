"""Exercise 10 -- Turn the patterns into reusable functions.

By now you have written "build a lookup dict", "group and total", and "sort
and take the top n" several times each. Copy-pasting that logic is how a
pipeline becomes unmaintainable. Package it instead.

Write three small helpers:

    build_lookup(filename, key_column, value_column)
        -> a dict mapping key_column to value_column   (exercise 7)

    group_and_sum(rows, key_column, value_column)
        -> {key: total}, summing int(value_column)     (exercises 5, 9)

    top_n(totals, n)
        -> [(key, total), ...] descending              (exercise 8)

Then use them to write most_decorated_players(n), which returns the n
players with the most medals overall as (gamertag, total_medals) tuples,
descending. Sum the `count` column of medals_matches_players.csv grouped by
player_gamertag.

If the helpers are right, most_decorated_players should be about three
lines. That is the point of the exercise: the same three verbs -- look up,
group, rank -- answer most questions you will be asked.

Only most_decorated_players is checked, but write all three.

Check your work:  python3 check.py 10
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def build_lookup(filename, key_column, value_column):
    """Return {key_column value: value_column value} for every row."""
    # TODO
    raise NotImplementedError


def group_and_sum(rows, key_column, value_column):
    """Return {key: sum of int(value_column)} grouped by key_column."""
    # TODO
    raise NotImplementedError


def top_n(totals, n):
    """Return the n highest (key, total) pairs, descending."""
    # TODO
    raise NotImplementedError


def most_decorated_players(n):
    """Return the n players with the most medals as [(gamertag, total), ...]."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    for player, total in most_decorated_players(5):
        print(f"{total:>7}  {player}")
