# Week 2 — pandas and Data Integration

**Goal:** ingest from files, APIs and databases; clean real defects; join at the right
grain; and write a load that you can run twice without corrupting anything.
**Time: ~11 hours.**

This is the week that most directly maps to the req's central bullet:

> *"Build data pipeline flow to load data from various data sources and apply complex
> business logic to populate normalized and denormalized data structure."*

## Concepts

### The DataFrame is a table with an index

Everything from Week 1 transfers — the difference is that pandas does it in one vectorized
operation instead of a Python loop, and it's 10–100× faster for it.

The one genuinely new thing is the **index**. SQL has no equivalent. It causes surprises on
`concat` and after `groupby`. Habit to build now: `.reset_index()` after any `groupby`, and
`ignore_index=True` on any `concat`.

Keep [`../../reference/sql_to_python_pandas_pyspark.md`](../../reference/sql_to_python_pandas_pyspark.md)
open all week.

### Read with explicit types, always

```python
df = pd.read_csv(
    "appointments.csv",
    dtype={"appointment_id": "Int64", "office_id": "Int64", "visit_type": "string"},
    parse_dates=["appointment_date"],
)
```

Letting pandas infer types is how a column silently becomes `object` in March and `float64`
in April because one file happened to have a blank. **Declaring types is a pipeline
stability decision**, not a style preference — and saying that out loud in an interview
lands well.

Note `Int64` (capital I) — the *nullable* integer type. Plain `int64` cannot hold a null, so
one missing value silently converts your whole ID column to float, and `12345` renders as
`12345.0`. This bites everyone once.

### Grain, and the fan-out bug

This is the most important idea in the week, and the most common real-world data bug.

One appointment has many procedures. If you join `appointments` to `encounter_procedures`
and then `SUM(scheduled_minutes)`, you have multiplied every appointment's minutes by its
procedure count. Your report is wrong, it looks plausible, and nobody notices for a month.

**The rule: aggregate to a common grain *before* joining, not after.**

```python
# Wrong: join first, then aggregate
bad = appts.merge(procs, on="appointment_id").groupby("office_id").agg(...)

# Right: collapse procedures to one row per appointment first
proc_totals = procs.groupby("appointment_id", as_index=False)["production_amt"].sum()
good = appts.merge(proc_totals, on="appointment_id", how="left", validate="one_to_one")
```

And use `validate=`. Always. `validate="many_to_one"` raises immediately if the right side
isn't unique, instead of silently inflating your row count. It is a one-word assertion that
prevents the single most expensive class of data bug.

### Idempotency

**If running your pipeline twice produces a different result than running it once, it isn't
a pipeline.** Jobs get retried. Jobs get backfilled. Someone reruns yesterday.

Three patterns, in increasing order of sophistication:

1. **Full refresh** — truncate and reload. Trivially idempotent, doesn't scale.
2. **Delete-insert by partition** — delete the target's rows for the date range you're
   loading, then insert. Simple, robust, and what most warehouses actually do.
3. **Upsert / MERGE** — match on a business key; update matches, insert the rest. What
   `MERGE` does in T-SQL and `DeltaTable.merge()` does in a lakehouse.

Be able to describe all three and say when you'd pick each. This is a near-certain
interview question.

### Watermarks

An incremental load needs to know where it left off. Store a high-water mark (the max
`updated_at` you successfully processed), and next run take everything greater than it.

The subtleties are what make it an interesting answer:

- **Use `>=` and dedupe**, not `>`. Two records with the identical timestamp will otherwise
  straddle the boundary and one gets lost.
- **Late-arriving data** breaks watermarks. A record inserted today with yesterday's
  timestamp is never picked up. Mitigation: watermark on an ingestion/load timestamp rather
  than a business timestamp, or re-scan a lookback window.
- **Only advance the watermark after the load succeeds.** Advancing it first means a failed
  run silently skips data forever.

### Sources beyond CSV

```python
# Database -- parameterized, never string-concatenated
from sqlalchemy import create_engine, text
engine = create_engine("postgresql://user:pass@host/db")
df = pd.read_sql(text("SELECT * FROM appointments WHERE updated_at >= :since"),
                 engine, params={"since": watermark})

# REST API -- with a timeout, because a hung request hangs the DAG
import requests
resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=30)
resp.raise_for_status()
df = pd.json_normalize(resp.json()["data"])

# Excel -- yes, really; there is always an Excel source
df = pd.read_excel("plans.xlsx", sheet_name="Contracts", header=2)
```

`pd.json_normalize` flattens nested JSON into columns, which is most of the work of
consuming an API.

## Drills

Fill in `exercises.py`, get `pytest weeks/week02_pandas_integration -v` green.

| # | Function | The lesson |
|---|---|---|
| 1 | `load_csv` | explicit dtypes and date parsing |
| 2 | `normalize_text` | whitespace and casing defects |
| 3 | `coerce_numeric` | bad values become null, not crashes |
| 4 | `drop_exact_duplicates` | re-sent source batches |
| 5 | `safe_merge` | joins that refuse to inflate row counts |
| 6 | `collapse_to_appointment_grain` | fixing fan-out *before* the join |
| 7 | `no_show_rate_by_provider` | groupby with a derived metric |
| 8 | `incremental_slice` | watermark semantics, including the `>=` subtlety |
| 9 | `upsert` | idempotent load |
| 10 | `flatten_api_payload` | nested JSON → table |

## Weekend project (4 hours)

Write `ingest.py` that:

1. Reads a source (the Kaggle no-show set, or `data/raw/appointments.csv`)
2. Cleans it — types, whitespace, duplicates, out-of-range values
3. Loads it to Parquet or Postgres **idempotently**
4. Records a watermark in a small state file
5. Prints a run summary: rows read, rows rejected, rows written, watermark advanced to

Then **run it twice** and prove the row count doesn't change. That last step is the whole
exercise, and "I wrote a load, ran it twice, and proved it was idempotent" is a genuinely
good thing to be able to say.

## Checkpoint

1. What's the fan-out bug, and how do you prevent it?
2. What does `validate="many_to_one"` do and why would you bother?
3. Describe three ways to make a load idempotent, and when you'd pick each.
4. Why `>=` on a watermark instead of `>`?
5. Why declare dtypes rather than let pandas infer them?
6. When does pandas stop being the right tool? (Answer: when the data stops fitting in
   memory — which is Week 5.)
