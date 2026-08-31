"""Week 2 reference solutions, annotated with the reasoning."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_csv(
    path: str | Path,
    dtypes: dict[str, str] | None = None,
    date_columns: list[str] | None = None,
) -> pd.DataFrame:
    # Build kwargs conditionally rather than passing dtype=None explicitly -- it reads
    # better and keeps read_csv's own defaults intact.
    kwargs: dict = {}
    if dtypes:
        kwargs["dtype"] = dtypes
    if date_columns:
        kwargs["parse_dates"] = date_columns
    return pd.read_csv(path, **kwargs)


def normalize_text(df: pd.DataFrame, column: str) -> pd.DataFrame:
    # .copy() first: a function that mutates its argument is a bug waiting to be found by
    # whoever reuses that DataFrame two steps later.
    out = df.copy()
    # The .str accessor propagates nulls automatically, so nulls stay null for free.
    out[column] = out[column].str.strip().str.title()
    return out


def coerce_numeric(df: pd.DataFrame, column: str, fill: float | None = None) -> pd.DataFrame:
    out = df.copy()
    # errors="coerce" is the whole idea: unparseable values become NaN instead of raising.
    # This is TRY_CAST, vectorized.
    out[column] = pd.to_numeric(out[column], errors="coerce")
    if fill is not None:
        out[column] = out[column].fillna(fill)
    return out


def drop_exact_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    out = df.drop_duplicates().reset_index(drop=True)
    # Return the count so the caller can log it. "Dropped 4,012 duplicate rows" in a run
    # summary is how you notice a source system started re-sending batches.
    return out, len(df) - len(out)


def safe_merge(
    left: pd.DataFrame,
    right: pd.DataFrame,
    on: str,
    how: str = "left",
    validate: str = "many_to_one",
) -> pd.DataFrame:
    out = left.merge(right, on=on, how=how, validate=validate)
    if how in ("left", "inner") and len(out) > len(left):
        raise ValueError(
            f"Join on '{on}' inflated the row count: {len(left):,} -> {len(out):,}. "
            f"The right side is not unique on '{on}'. Aggregate it to the correct grain "
            f"before joining."
        )
    return out


def collapse_to_appointment_grain(procedures: pd.DataFrame) -> pd.DataFrame:
    # Named aggregation gives you exact output column names in one expression, and
    # as_index=False keeps appointment_id as a normal column instead of an index.
    return (
        procedures.groupby("appointment_id", as_index=False)
        .agg(
            procedure_count=("production_amt", "size"),
            total_production=("production_amt", "sum"),
        )
    )


def no_show_rate_by_provider(appointments: pd.DataFrame) -> pd.DataFrame:
    out = (
        appointments.assign(
            _is_no_show=(appointments["appt_status_name"] == "No Show").astype(int)
        )
        .groupby("provider_id", as_index=False)
        .agg(
            total_appointments=("_is_no_show", "size"),
            no_shows=("_is_no_show", "sum"),
        )
    )
    out["no_show_rate"] = (out["no_shows"] / out["total_appointments"]).round(4)
    return out.sort_values("no_show_rate", ascending=False).reset_index(drop=True)


def incremental_slice(
    df: pd.DataFrame, watermark_column: str, since: pd.Timestamp | None
) -> pd.DataFrame:
    if since is None:
        return df.reset_index(drop=True)
    # >= not >. Re-processing a boundary row is harmless when the load is idempotent;
    # skipping one is silent, permanent data loss.
    return df[df[watermark_column] >= since].reset_index(drop=True)


def upsert(target: pd.DataFrame, source: pd.DataFrame, key: str) -> pd.DataFrame:
    # Anti-join: keep the target rows the source is NOT replacing, then append the
    # source wholesale. Same shape as Spark's left_anti + union, and as SQL's
    # DELETE-then-INSERT. Idempotent by construction: re-running replaces the same
    # keys with the same values.
    survivors = target[~target[key].isin(source[key])]
    return (
        pd.concat([survivors, source], ignore_index=True)
        .sort_values(key)
        .reset_index(drop=True)
    )


def flatten_api_payload(payload: dict) -> pd.DataFrame:
    records = payload.get("data") or []
    if not records:
        return pd.DataFrame()
    # json_normalize turns {"patient": {"id": 1}} into a "patient.id" column. It handles
    # most of the work of consuming a REST API.
    return pd.json_normalize(records)
