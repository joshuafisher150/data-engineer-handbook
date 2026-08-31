"""Tests for Week 2. These are the spec."""

from __future__ import annotations

import pandas as pd
import pytest
from exercises import (
    coerce_numeric,
    collapse_to_appointment_grain,
    drop_exact_duplicates,
    flatten_api_payload,
    incremental_slice,
    load_csv,
    no_show_rate_by_provider,
    normalize_text,
    safe_merge,
    upsert,
)
from pandas.testing import assert_frame_equal


# ------------------------------------------------------------------ 1. load_csv
def test_load_csv_applies_dtypes_and_parses_dates(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("id,amt,d\n1,10.5,2026-01-15\n2,,2026-02-01\n", encoding="utf-8")
    df = load_csv(p, dtypes={"id": "Int64"}, date_columns=["d"])
    assert str(df["id"].dtype) == "Int64"
    assert pd.api.types.is_datetime64_any_dtype(df["d"])
    assert df.loc[0, "d"] == pd.Timestamp("2026-01-15")


def test_load_csv_without_optional_args(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("x\n1\n", encoding="utf-8")
    assert len(load_csv(p)) == 1


# ------------------------------------------------------------- 2. normalize_text
def test_normalize_text_strips_and_titlecases():
    df = pd.DataFrame({"v": ["  HYGIENE ", "Hygiene", "exam"]})
    out = normalize_text(df, "v")
    assert list(out["v"]) == ["Hygiene", "Hygiene", "Exam"]


def test_normalize_text_preserves_nulls():
    df = pd.DataFrame({"v": ["  a ", None]})
    out = normalize_text(df, "v")
    assert out["v"].iloc[0] == "A"
    assert pd.isna(out["v"].iloc[1])


def test_normalize_text_does_not_mutate_input():
    df = pd.DataFrame({"v": ["  HYGIENE "]})
    normalize_text(df, "v")
    assert df.loc[0, "v"] == "  HYGIENE "


# ------------------------------------------------------------- 3. coerce_numeric
def test_coerce_numeric_bad_values_become_nan():
    df = pd.DataFrame({"a": ["1.5", "oops", ""]})
    out = coerce_numeric(df, "a")
    assert out["a"].iloc[0] == 1.5
    assert pd.isna(out["a"].iloc[1])
    assert pd.isna(out["a"].iloc[2])


def test_coerce_numeric_with_fill():
    df = pd.DataFrame({"a": ["1.5", "oops"]})
    out = coerce_numeric(df, "a", fill=0.0)
    assert list(out["a"]) == [1.5, 0.0]


# ------------------------------------------------------ 4. drop_exact_duplicates
def test_drop_exact_duplicates_counts_removed():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    out, removed = drop_exact_duplicates(df)
    assert removed == 1
    assert len(out) == 2
    assert list(out.index) == [0, 1]


def test_drop_exact_duplicates_none_to_remove():
    df = pd.DataFrame({"a": [1, 2]})
    out, removed = drop_exact_duplicates(df)
    assert removed == 0
    assert len(out) == 2


# ---------------------------------------------------------------- 5. safe_merge
def test_safe_merge_left_join_preserves_row_count():
    left = pd.DataFrame({"k": [1, 2, 3], "v": ["a", "b", "c"]})
    right = pd.DataFrame({"k": [1, 2], "name": ["A", "B"]})
    out = safe_merge(left, right, on="k", how="left")
    assert len(out) == 3
    assert out["name"].isna().sum() == 1


def test_safe_merge_raises_when_right_key_not_unique():
    left = pd.DataFrame({"k": [1], "v": ["a"]})
    right = pd.DataFrame({"k": [1, 1], "name": ["A", "B"]})
    with pytest.raises((ValueError, pd.errors.MergeError)):
        safe_merge(left, right, on="k", how="left", validate="many_to_one")


# ------------------------------------------- 6. collapse_to_appointment_grain
def test_collapse_to_appointment_grain():
    procs = pd.DataFrame({
        "appointment_id": [1, 1, 2],
        "line": [1, 2, 1],
        "production_amt": [100.0, 50.0, 75.0],
    })
    out = collapse_to_appointment_grain(procs)
    assert list(out.columns) == ["appointment_id", "procedure_count", "total_production"]
    assert len(out) == 2
    row = out[out["appointment_id"] == 1].iloc[0]
    assert row["procedure_count"] == 2
    assert row["total_production"] == 150.0


def test_collapse_result_is_unique_on_appointment():
    procs = pd.DataFrame({"appointment_id": [1, 1, 1], "production_amt": [1.0, 2.0, 3.0]})
    out = collapse_to_appointment_grain(procs)
    assert not out["appointment_id"].duplicated().any()


# ----------------------------------------------------- 7. no_show_rate_by_provider
def test_no_show_rate_by_provider():
    appts = pd.DataFrame({
        "provider_id": [1, 1, 1, 1, 2, 2],
        "appt_status_name": ["Completed", "No Show", "Completed", "Completed",
                             "No Show", "No Show"],
    })
    out = no_show_rate_by_provider(appts)
    assert list(out.columns) == [
        "provider_id", "total_appointments", "no_shows", "no_show_rate"
    ]
    # provider 2 has the higher rate, so it sorts first
    assert out.iloc[0]["provider_id"] == 2
    assert out.iloc[0]["no_show_rate"] == 1.0
    assert out.iloc[1]["no_show_rate"] == 0.25


def test_no_show_rate_provider_with_no_no_shows():
    appts = pd.DataFrame({"provider_id": [7, 7], "appt_status_name": ["Completed"] * 2})
    out = no_show_rate_by_provider(appts)
    assert out.iloc[0]["no_shows"] == 0
    assert out.iloc[0]["no_show_rate"] == 0.0


# --------------------------------------------------------- 8. incremental_slice
def test_incremental_slice_is_inclusive_of_the_watermark():
    df = pd.DataFrame({"updated_at": pd.to_datetime(
        ["2026-01-01", "2026-01-02", "2026-01-02", "2026-01-03"])})
    out = incremental_slice(df, "updated_at", pd.Timestamp("2026-01-02"))
    assert len(out) == 3, "boundary rows must be included, not skipped"


def test_incremental_slice_none_means_full_load():
    df = pd.DataFrame({"updated_at": pd.to_datetime(["2026-01-01", "2026-01-02"])})
    assert len(incremental_slice(df, "updated_at", None)) == 2


# --------------------------------------------------------------------- 9. upsert
def test_upsert_updates_and_inserts():
    target = pd.DataFrame({"id": [1, 2], "v": ["old1", "old2"]})
    source = pd.DataFrame({"id": [2, 3], "v": ["new2", "new3"]})
    out = upsert(target, source, key="id")
    assert list(out["id"]) == [1, 2, 3]
    assert list(out["v"]) == ["old1", "new2", "new3"]


def test_upsert_is_idempotent():
    target = pd.DataFrame({"id": [1, 2], "v": ["old1", "old2"]})
    source = pd.DataFrame({"id": [2, 3], "v": ["new2", "new3"]})
    once = upsert(target, source, key="id")
    twice = upsert(once, source, key="id")
    assert_frame_equal(once, twice)


def test_upsert_into_empty_target():
    target = pd.DataFrame({"id": [], "v": []})
    source = pd.DataFrame({"id": [1], "v": ["a"]})
    out = upsert(target, source, key="id")
    assert len(out) == 1


# --------------------------------------------------------- 10. flatten_api_payload
def test_flatten_api_payload_creates_dotted_columns():
    payload = {"data": [
        {"id": 1, "patient": {"id": 100, "name": "A"}, "amount": 50.0},
        {"id": 2, "patient": {"id": 101, "name": "B"}, "amount": 75.0},
    ]}
    out = flatten_api_payload(payload)
    assert "patient.id" in out.columns
    assert "patient.name" in out.columns
    assert len(out) == 2
    assert out.loc[0, "patient.name"] == "A"


def test_flatten_api_payload_empty():
    assert len(flatten_api_payload({"data": []})) == 0
    assert len(flatten_api_payload({})) == 0
