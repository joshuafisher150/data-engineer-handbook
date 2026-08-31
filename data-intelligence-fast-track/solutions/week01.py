"""Week 1 reference solutions.

Look at these *after* you've tried. Read one, close it, then write it yourself from
memory -- copying it teaches nothing.

Each solution is annotated with the "why", because the point of Week 1 isn't the answer,
it's the idiom.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

Row = dict[str, str]


def read_rows(path: str | Path) -> list[Row]:
    # `newline=""` is required by the csv module -- without it, quoted fields containing
    # newlines get mangled on some platforms. encoding is always worth being explicit about.
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def select_columns(rows: list[Row], columns: list[str]) -> list[Row]:
    # A nested comprehension: build a NEW dict per row. Mutating the input instead would
    # surprise the caller -- functions that quietly modify their arguments are a common
    # source of bugs that only appear when someone reuses the data downstream.
    return [{c: r[c] for c in columns if c in r} for r in rows]


def filter_rows(rows: list[Row], **conditions) -> list[Row]:
    # all() over an empty dict is True, which conveniently makes "no conditions" mean
    # "return everything" -- same as a WHERE clause you didn't write.
    return [
        r for r in rows
        if all(str(r.get(k)) == str(v) for k, v in conditions.items())
    ]


def safe_float(value, default: float = 0.0) -> float:
    # Catch only the two exceptions that can actually occur here. A bare `except:` would
    # also swallow KeyboardInterrupt and genuine programming errors, turning a crash you
    # need to see into a silent wrong number.
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def group_and_sum(rows: list[Row], group_key: str, value_key: str) -> dict[str, float]:
    # defaultdict(float) means "any key I touch starts at 0.0", so there's no
    # if-key-not-in-dict dance.
    totals: dict[str, float] = defaultdict(float)
    for r in rows:
        totals[r[group_key]] += safe_float(r.get(value_key))
    return dict(totals)  # hand back a plain dict; a defaultdict surprises callers


def count_distinct(rows: list[Row], key: str) -> int:
    values = set()
    for r in rows:
        v = r.get(key)
        if v is None:
            continue
        if isinstance(v, str) and not v.strip():
            continue
        values.add(v)
    return len(values)


def _index_by(rows: list[Row], key: str) -> dict[str, Row]:
    """Build {key_value: row} for O(1) lookups.

    This is the single most important performance idea in the week. Scanning the right
    table once per left row is O(n*m): 10k x 10k is 100 million comparisons. Indexing
    first makes it O(n+m). It is also, conceptually, exactly what a database does when
    it builds a hash join.
    """
    return {r[key]: r for r in rows if key in r}


def inner_join(
    left: list[Row], right: list[Row], left_key: str, right_key: str, prefix: str = ""
) -> list[Row]:
    index = _index_by(right, right_key)
    out: list[Row] = []
    for lrow in left:
        rrow = index.get(lrow.get(left_key))
        if rrow is not None:
            out.append({**lrow, **{f"{prefix}{k}": v for k, v in rrow.items()}})
    return out


def left_join(
    left: list[Row], right: list[Row], left_key: str, right_key: str, prefix: str = ""
) -> list[Row]:
    index = _index_by(right, right_key)
    out: list[Row] = []
    for lrow in left:
        rrow = index.get(lrow.get(left_key))
        if rrow is None:
            out.append(dict(lrow))
        else:
            out.append({**lrow, **{f"{prefix}{k}": v for k, v in rrow.items()}})
    return out


def top_n(rows: list[Row], key: str, n: int, descending: bool = True) -> list[Row]:
    # sorted() returns a new list; .sort() mutates in place. Prefer sorted() in a function
    # that received the list from someone else.
    return sorted(rows, key=lambda r: safe_float(r.get(key)), reverse=descending)[:n]


def decode_status(appointments: list[Row], status_lookup: list[Row]) -> list[Row]:
    names = {r["appt_status_c"]: r["appt_status_name"] for r in status_lookup}
    # .get(code, "UNKNOWN") is the whole lesson: an unmatched code keeps its row and
    # announces itself in the output, instead of silently vanishing from the report.
    return [
        {**a, "appt_status_name": names.get(a.get("appt_status_c"), "UNKNOWN")}
        for a in appointments
    ]
