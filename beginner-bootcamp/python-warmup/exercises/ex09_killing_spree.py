"""Exercise 9 -- The real thing.

This is one of the actual questions from the Spark homework:

    "Which map do players get the most Killing Spree medals on?"
    -- intermediate-bootcamp/materials/3-spark-fundamentals/homework/homework.md

You are going to answer it in plain Python now. In a few weeks you will
answer the same question in Spark, and the only new thing will be the
Spark API -- not the reasoning.

Return a single (map_name, total_killing_spree_medals) tuple for the map
with the highest total.

Four files have to come together:

    medals.csv                -- find the medal_id where name == "Killing Spree"
    medals_matches_players.csv -- rows of (match_id, player, medal_id, count)
    matches.csv               -- match_id -> mapid
    maps.csv                  -- mapid -> name

Suggested order:
  1. Find the medal_id(s) for "Killing Spree".
  2. Walk medals_matches_players.csv, keep only those medal_ids, and total
     the `count` column per match_id. (Note: sum the count column, do not
     just count rows -- one row can be worth 7 medals.)
  3. Build match_id -> mapid and mapid -> name lookups.
  4. Total per map name, sort descending, return the first.

medals_matches_players.csv has about 755,000 rows, so this takes a few
seconds. Do not worry about speed, only about getting the right answer.

Check your work:  python3 check.py 9
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def map_with_most_killing_spree_medals():
    """Return (map_name, total) for the map with the most Killing Sprees."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    name, total = map_with_most_killing_spree_medals()
    print(f"{name}: {total} Killing Spree medals")
