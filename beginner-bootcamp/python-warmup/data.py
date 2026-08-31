"""Helpers for finding the CSV files.

The data lives in the Spark module, not next to these exercises:

    intermediate-bootcamp/materials/3-spark-fundamentals/data/

Rather than making you type that path ten times, `path_to()` builds it for
you. You do not need to understand this file to do the exercises, but it is
worth reading once: figuring out where a file lives relative to your script
is something you will do constantly as a data engineer.
"""

import csv
from pathlib import Path

DATA_DIR = (
    Path(__file__).resolve().parent.parent.parent
    / "intermediate-bootcamp"
    / "materials"
    / "3-spark-fundamentals"
    / "data"
)


def path_to(filename):
    """Return the full path to a CSV file in the data directory."""
    full_path = DATA_DIR / filename
    if not full_path.exists():
        raise FileNotFoundError(
            f"Could not find {filename} at {full_path}.\n"
            "Are you running this from inside the data-engineer-handbook repo?"
        )
    return full_path


def read_rows(filename):
    """Read a CSV and return a list of dicts, one per row.

    Each dict maps a column name to a string value. Note *string* -- CSV has
    no types, so numbers arrive as text like "6" and you must convert them
    yourself with int() or float(). Forgetting this is the single most common
    bug in these exercises.
    """
    with open(path_to(filename), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
