"""Solution 10."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def build_lookup(filename, key_column, value_column):
    return {row[key_column]: row[value_column] for row in read_rows(filename)}


def group_and_sum(rows, key_column, value_column):
    totals = {}
    for row in rows:
        key = row[key_column]
        totals[key] = totals.get(key, 0) + int(row[value_column])
    return totals


def top_n(totals, n):
    ranked = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[:n]


def most_decorated_players(n):
    totals = group_and_sum(
        read_rows("medals_matches_players.csv"), "player_gamertag", "count"
    )
    return top_n(totals, n)


if __name__ == "__main__":
    for player, total in most_decorated_players(5):
        print(f"{total:>7}  {player}")
