"""Solution 04."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from data import read_rows


def medal_names_and_classifications():
    rows = read_rows("medals.csv")
    out = []
    for row in rows:
        if row["name"]:
            out.append((row["name"], row["classification"]))
    return out


if __name__ == "__main__":
    for pair in medal_names_and_classifications()[:10]:
        print(pair)
