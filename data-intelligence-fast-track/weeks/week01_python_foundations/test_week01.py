"""Tests for Week 1. These are the spec -- read them when a docstring is ambiguous.

    pytest weeks/week01_python_foundations -v
"""

from __future__ import annotations

import pytest
from exercises import (  # noqa: E402  (conftest puts this dir on sys.path)
    count_distinct,
    decode_status,
    filter_rows,
    group_and_sum,
    inner_join,
    left_join,
    read_rows,
    safe_float,
    select_columns,
    top_n,
)

APPTS = [
    {"appointment_id": "1", "office_id": "10", "pat_id": "100",
     "appt_status_c": "2", "amt": "150.00"},
    {"appointment_id": "2", "office_id": "10", "pat_id": "101",
     "appt_status_c": "4", "amt": "0"},
    {"appointment_id": "3", "office_id": "20", "pat_id": "100",
     "appt_status_c": "2", "amt": "75.50"},
    {"appointment_id": "4", "office_id": "20", "pat_id": "102",
     "appt_status_c": "99", "amt": ""},
]

STATUS = [
    {"appt_status_c": "1", "appt_status_name": "Scheduled"},
    {"appt_status_c": "2", "appt_status_name": "Completed"},
    {"appt_status_c": "4", "appt_status_name": "No Show"},
]


# ---------------------------------------------------------------- 1. read_rows
def test_read_rows_returns_list_of_dicts(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("a,b\n1,x\n2,y\n", encoding="utf-8")
    rows = read_rows(p)
    assert rows == [{"a": "1", "b": "x"}, {"a": "2", "b": "y"}]


def test_read_rows_empty_file_has_header_only(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("a,b\n", encoding="utf-8")
    assert read_rows(p) == []


# ----------------------------------------------------------- 2. select_columns
def test_select_columns_keeps_only_requested():
    out = select_columns(APPTS, ["appointment_id", "amt"])
    assert out[0] == {"appointment_id": "1", "amt": "150.00"}
    assert len(out) == 4


def test_select_columns_ignores_missing_columns():
    assert select_columns([{"a": "1"}], ["a", "nope"]) == [{"a": "1"}]


def test_select_columns_does_not_mutate_input():
    original = [{"a": "1", "b": "2"}]
    select_columns(original, ["a"])
    assert original == [{"a": "1", "b": "2"}]


# -------------------------------------------------------------- 3. filter_rows
def test_filter_rows_single_condition():
    assert len(filter_rows(APPTS, office_id="10")) == 2


def test_filter_rows_multiple_conditions_are_anded():
    out = filter_rows(APPTS, office_id="20", appt_status_c="2")
    assert len(out) == 1 and out[0]["appointment_id"] == "3"


def test_filter_rows_no_conditions_returns_everything():
    assert len(filter_rows(APPTS)) == 4


def test_filter_rows_no_match_returns_empty():
    assert filter_rows(APPTS, office_id="999") == []


# ---------------------------------------------------------------- 4. safe_float
@pytest.mark.parametrize(
    "value,expected",
    [("12.5", 12.5), ("0", 0.0), ("-3.25", -3.25), (" 7 ", 7.0), (10, 10.0)],
)
def test_safe_float_converts_valid(value, expected):
    assert safe_float(value) == expected


@pytest.mark.parametrize("value", ["", "N/A", None, "abc", "  "])
def test_safe_float_returns_default_on_junk(value):
    assert safe_float(value) == 0.0
    assert safe_float(value, -1.0) == -1.0


# ------------------------------------------------------------- 5. group_and_sum
def test_group_and_sum_totals_by_key():
    assert group_and_sum(APPTS, "office_id", "amt") == {"10": 150.0, "20": 75.5}


def test_group_and_sum_tolerates_bad_values():
    rows = [{"g": "a", "v": "10"}, {"g": "a", "v": "oops"}, {"g": "a", "v": ""}]
    assert group_and_sum(rows, "g", "v") == {"a": 10.0}


def test_group_and_sum_empty_input():
    assert group_and_sum([], "g", "v") == {}


# ------------------------------------------------------------ 6. count_distinct
def test_count_distinct_counts_unique_values():
    assert count_distinct(APPTS, "pat_id") == 3


def test_count_distinct_ignores_blanks_and_missing():
    rows = [{"p": "1"}, {"p": "1"}, {"p": ""}, {"q": "2"}]
    assert count_distinct(rows, "p") == 1


# ---------------------------------------------------------------- 7. inner_join
def test_inner_join_merges_matching_rows():
    out = inner_join(APPTS, STATUS, "appt_status_c", "appt_status_c", prefix="s_")
    assert len(out) == 3  # the code-99 row has no match
    assert out[0]["s_appt_status_name"] == "Completed"


def test_inner_join_prefix_prevents_collision():
    left = [{"id": "1", "name": "left"}]
    right = [{"id": "1", "name": "right"}]
    out = inner_join(left, right, "id", "id", prefix="r_")
    assert out[0]["name"] == "left"
    assert out[0]["r_name"] == "right"


def test_inner_join_no_matches_returns_empty():
    assert inner_join([{"a": "1"}], [{"b": "2"}], "a", "b") == []


# ----------------------------------------------------------------- 8. left_join
def test_left_join_keeps_all_left_rows():
    out = left_join(APPTS, STATUS, "appt_status_c", "appt_status_c", prefix="s_")
    assert len(out) == 4


def test_left_join_unmatched_row_has_no_right_columns():
    out = left_join(APPTS, STATUS, "appt_status_c", "appt_status_c", prefix="s_")
    unmatched = [r for r in out if r["appt_status_c"] == "99"][0]
    assert "s_appt_status_name" not in unmatched


# -------------------------------------------------------------------- 9. top_n
def test_top_n_descending_by_default():
    out = top_n(APPTS, "amt", 2)
    assert [r["appointment_id"] for r in out] == ["1", "3"]


def test_top_n_ascending():
    out = top_n([{"a": "3"}, {"a": "1"}, {"a": "2"}], "a", 2, descending=False)
    assert [r["a"] for r in out] == ["1", "2"]


def test_top_n_larger_than_input():
    assert len(top_n([{"a": "1"}], "a", 10)) == 1


# ------------------------------------------------------------- 10. decode_status
def test_decode_status_adds_name():
    out = decode_status(APPTS, STATUS)
    assert out[0]["appt_status_name"] == "Completed"
    assert out[1]["appt_status_name"] == "No Show"


def test_decode_status_keeps_unmatched_rows_as_unknown():
    out = decode_status(APPTS, STATUS)
    assert len(out) == 4, "unmatched codes must not be dropped"
    assert out[3]["appt_status_name"] == "UNKNOWN"


def test_decode_status_does_not_mutate_input():
    before = [dict(r) for r in APPTS]
    decode_status(APPTS, STATUS)
    assert APPTS == before
