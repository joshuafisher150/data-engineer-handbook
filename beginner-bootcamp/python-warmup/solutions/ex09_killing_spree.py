"""Solution 09 -- this is the real Spark homework question, in plain Python."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def map_with_most_killing_spree_medals():
    spree_ids = set()
    for row in read_rows("medals.csv"):
        if row["name"] == "Killing Spree":
            spree_ids.add(row["medal_id"])

    spree_by_match = {}
    for row in read_rows("medals_matches_players.csv"):
        if row["medal_id"] in spree_ids:
            match_id = row["match_id"]
            spree_by_match[match_id] = spree_by_match.get(match_id, 0) + int(row["count"])

    map_of_match = {row["match_id"]: row["mapid"] for row in read_rows("matches.csv")}
    name_of_map = {row["mapid"]: row["name"] for row in read_rows("maps.csv")}

    totals = {}
    for match_id, spree_count in spree_by_match.items():
        mapid = map_of_match.get(match_id)
        name = name_of_map.get(mapid)
        if name:
            totals[name] = totals.get(name, 0) + spree_count

    ranked = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[0]


if __name__ == "__main__":
    name, total = map_with_most_killing_spree_medals()
    print(f"{name}: {total} Killing Spree medals")
