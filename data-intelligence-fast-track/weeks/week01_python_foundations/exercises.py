"""Week 1 exercises: rebuild SQL in plain Python.

Fill in each function. Run the tests to check your work:

    pytest weeks/week01_python_foundations -v

They all fail at first. That is your progress bar. Delete the `raise NotImplementedError`
line and write the body.

Rules for this week:
  * No pandas. Standard library only.
  * Every function gets a real implementation, not a one-liner you copied.
  * If you're stuck for more than ~20 minutes, look at solutions/week01.py, understand it,
    then close it and write it yourself.
"""

from __future__ import annotations

from pathlib import Path

Row = dict[str, str]


# ---------------------------------------------------------------------------- 1
def read_rows(path: str | Path) -> list[Row]:
    """Read a CSV file into a list of dicts, one dict per row, keyed by column name.

    This is your table. Every other function in this file operates on this shape.

    >>> rows = read_rows("data/raw/appointments.csv")
    >>> rows[0]["appointment_id"]
    '2763'

    Hint: csv.DictReader. Note that everything comes back as a string -- that is
    deliberate and it is what real file ingestion is like.
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 2
def select_columns(rows: list[Row], columns: list[str]) -> list[Row]:
    """SELECT a, b, c -- return new dicts containing only `columns`.

    Missing columns should simply be absent from the output row, not raise.

    >>> select_columns([{"a": 1, "b": 2, "c": 3}], ["a", "c"])
    [{'a': 1, 'c': 3}]
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 3
def filter_rows(rows: list[Row], **conditions) -> list[Row]:
    """WHERE col = value AND col2 = value2 -- keep rows matching every condition.

    Compare as strings, since read_rows gives you strings.

    >>> filter_rows([{"s": "A"}, {"s": "B"}], s="A")
    [{'s': 'A'}]
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 4
def safe_float(value, default: float = 0.0) -> float:
    """TRY_CAST(value AS FLOAT) -- convert to float, returning `default` on failure.

    Real source files contain "", "N/A", None, and " 12.50 ". None of those should
    crash a pipeline at 3am.

    >>> safe_float("12.5"), safe_float(""), safe_float("N/A", -1)
    (12.5, 0.0, -1)
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 5
def group_and_sum(rows: list[Row], group_key: str, value_key: str) -> dict[str, float]:
    """GROUP BY group_key, SUM(value_key).

    Use safe_float on the values so bad data doesn't blow up the aggregate.

    >>> group_and_sum([{"o": "1", "amt": "10"}, {"o": "1", "amt": "5"}], "o", "amt")
    {'1': 15.0}

    Hint: collections.defaultdict(float) makes this three lines.
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 6
def count_distinct(rows: list[Row], key: str) -> int:
    """COUNT(DISTINCT key). Rows missing the key, or with a blank value, don't count.

    >>> count_distinct([{"p": "1"}, {"p": "1"}, {"p": "2"}, {"p": ""}], "p")
    2
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 7
def inner_join(
    left: list[Row], right: list[Row], left_key: str, right_key: str, prefix: str = ""
) -> list[Row]:
    """INNER JOIN left ON left.left_key = right.right_key.

    Return merged dicts. Right-side columns get `prefix` prepended so they don't
    silently clobber left-side columns of the same name -- a real and very annoying
    class of bug.

    Assume the right side is unique on right_key (a lookup/dimension table).

    >>> inner_join([{"id": "1", "v": "x"}], [{"k": "1", "name": "A"}], "id", "k", "r_")
    [{'id': '1', 'v': 'x', 'r_k': '1', 'r_name': 'A'}]

    Hint: build a dict index over `right` first -- {key_value: row}. Scanning `right`
    once per left row is O(n*m) and it is the reason someone's script takes 40 minutes.
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 8
def left_join(
    left: list[Row], right: list[Row], left_key: str, right_key: str, prefix: str = ""
) -> list[Row]:
    """LEFT JOIN -- every left row survives; unmatched rows get no right-side columns.

    >>> left_join([{"id": "9", "v": "x"}], [{"k": "1"}], "id", "k", "r_")
    [{'id': '9', 'v': 'x'}]
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------- 9
def top_n(rows: list[Row], key: str, n: int, descending: bool = True) -> list[Row]:
    """ORDER BY key [DESC] LIMIT n. Sort numerically, using safe_float.

    >>> top_n([{"a": "1"}, {"a": "9"}, {"a": "5"}], "a", 2)
    [{'a': '9'}, {'a': '5'}]
    """
    raise NotImplementedError


# --------------------------------------------------------------------------- 10
def decode_status(
    appointments: list[Row], status_lookup: list[Row]
) -> list[Row]:
    """The Epic pattern: decode a numeric code against a ZC_ lookup table.

    `appointments` rows have `appt_status_c` (e.g. "2").
    `status_lookup` rows have `appt_status_c` and `appt_status_name` (e.g. "Completed").

    Return the appointment rows with an added `appt_status_name` field. Codes with no
    match in the lookup get the literal string "UNKNOWN" -- never dropped, and never
    left blank. Dropping unmatched rows silently loses data; "UNKNOWN" keeps the row
    and makes the problem visible in a report. That choice is the lesson.

    >>> decode_status([{"appt_status_c": "2"}], [{"appt_status_c": "2",
    ...                                          "appt_status_name": "Completed"}])
    [{'appt_status_c': '2', 'appt_status_name': 'Completed'}]
    """
    raise NotImplementedError
