# SQL → pandas → PySpark: The Rosetta Stone

You already think in SQL. This file is the fastest path from that to Python, because it
never asks you to learn a new *concept* — only new *syntax* for concepts you have.

Keep this open for weeks 2–6.

Setup assumed throughout:

```python
import pandas as pd
from pyspark.sql import SparkSession, functions as F, Window

spark = SparkSession.builder.appName("rosetta").getOrCreate()

# pandas DataFrame        -> df
# PySpark DataFrame       -> sdf
```

---

## The one mental shift

| | SQL | pandas | PySpark |
|---|---|---|---|
| Executes | when you run it | **immediately, row-eager, in memory** | **lazily** — nothing runs until an *action* |
| Scale | server's | one machine's RAM | a cluster |
| Order | unordered set | **ordered index** | unordered, distributed |

The two traps for SQL people:

1. **pandas has an index.** SQL has no such thing. It causes surprises on joins and
   concatenation. `reset_index(drop=True)` is your friend.
2. **PySpark is lazy.** `sdf.filter(...)` runs nothing. `.show()`, `.count()`, `.collect()`,
   `.write` are *actions* that trigger the plan. This is a feature — it lets Spark optimize
   the whole chain — but it means errors surface late.

---

## SELECT and column selection

```sql
SELECT patient_id, first_name, birth_date FROM patients;
```

```python
# pandas
df[["patient_id", "first_name", "birth_date"]]

# pyspark
sdf.select("patient_id", "first_name", "birth_date")
```

### Aliasing / computed columns

```sql
SELECT patient_id,
       first_name + ' ' + last_name AS full_name
FROM patients;
```

```python
# pandas
df.assign(full_name=df["first_name"] + " " + df["last_name"])[["patient_id", "full_name"]]

# pyspark
sdf.select(
    "patient_id",
    F.concat_ws(" ", "first_name", "last_name").alias("full_name"),
)
```

> Use `.assign()` in pandas rather than `df["new"] = ...` when chaining — it keeps the
> pipeline readable and avoids `SettingWithCopyWarning`.

---

## WHERE

```sql
SELECT * FROM appointments
WHERE status = 'Completed'
  AND appointment_date >= '2026-01-01';
```

```python
# pandas
df[(df["status"] == "Completed") & (df["appointment_date"] >= "2026-01-01")]

# or, much more readable:
df.query("status == 'Completed' and appointment_date >= '2026-01-01'")

# pyspark
sdf.filter((F.col("status") == "Completed") & (F.col("appointment_date") >= "2026-01-01"))
```

**Gotcha:** in pandas and PySpark you must use `&`, `|`, `~` (not `and`, `or`, `not`) for
element-wise logic, **and every condition needs its own parentheses**. Python's operator
precedence puts `&` above `==`, so omitting them gives a cryptic error.

### IN / NOT IN / BETWEEN / LIKE

```sql
WHERE office_id IN (12, 44, 91)
WHERE birth_date BETWEEN '1980-01-01' AND '1989-12-31'
WHERE last_name LIKE 'Sm%'
```

```python
# pandas
df[df["office_id"].isin([12, 44, 91])]
df[df["birth_date"].between("1980-01-01", "1989-12-31")]
df[df["last_name"].str.startswith("Sm")]          # or .str.contains(r"^Sm", regex=True)

# pyspark
sdf.filter(F.col("office_id").isin(12, 44, 91))
sdf.filter(F.col("birth_date").between("1980-01-01", "1989-12-31"))
sdf.filter(F.col("last_name").like("Sm%"))
```

### NULL handling

```sql
WHERE insurance_id IS NULL
WHERE COALESCE(adjustment_amt, 0) > 0
```

```python
# pandas
df[df["insurance_id"].isna()]
df[df["adjustment_amt"].fillna(0) > 0]

# pyspark
sdf.filter(F.col("insurance_id").isNull())
sdf.filter(F.coalesce(F.col("adjustment_amt"), F.lit(0)) > 0)
```

**Gotcha:** pandas has *two* null-ish values — `None` and `NaN` — and historically `NaN`
forced integer columns to float. Use nullable dtypes (`Int64`, `boolean`, `string`) to avoid
this. PySpark has one `null` and behaves like SQL.

---

## ORDER BY / LIMIT

```sql
SELECT * FROM appointments ORDER BY appointment_date DESC, patient_id ASC LIMIT 100;
```

```python
# pandas
df.sort_values(["appointment_date", "patient_id"], ascending=[False, True]).head(100)

# pyspark
sdf.orderBy(F.col("appointment_date").desc(), F.col("patient_id").asc()).limit(100)
```

---

## GROUP BY and aggregation

```sql
SELECT office_id,
       COUNT(*)                AS appt_count,
       SUM(production_amt)     AS total_production,
       AVG(production_amt)     AS avg_production,
       COUNT(DISTINCT patient_id) AS unique_patients
FROM appointments
GROUP BY office_id;
```

```python
# pandas
(df.groupby("office_id")
   .agg(appt_count=("appointment_id", "size"),
        total_production=("production_amt", "sum"),
        avg_production=("production_amt", "mean"),
        unique_patients=("patient_id", "nunique"))
   .reset_index())

# pyspark
(sdf.groupBy("office_id")
    .agg(F.count("*").alias("appt_count"),
         F.sum("production_amt").alias("total_production"),
         F.avg("production_amt").alias("avg_production"),
         F.countDistinct("patient_id").alias("unique_patients")))
```

> `.reset_index()` in pandas turns the group key back into a normal column — which is what
> SQL would have given you. Get in the habit.

### HAVING

```sql
GROUP BY office_id HAVING SUM(production_amt) > 100000
```

```python
# pandas — filter after aggregating
g = df.groupby("office_id", as_index=False)["production_amt"].sum()
g[g["production_amt"] > 100000]

# pyspark
(sdf.groupBy("office_id")
    .agg(F.sum("production_amt").alias("total"))
    .filter(F.col("total") > 100000))
```

There is no `HAVING` keyword in either — you just filter the aggregated result. Which is
exactly what `HAVING` is.

---

## JOIN

```sql
SELECT a.*, p.first_name, p.last_name
FROM appointments a
INNER JOIN patients p ON a.patient_id = p.patient_id;
```

```python
# pandas
df_appt.merge(df_pat[["patient_id", "first_name", "last_name"]],
              on="patient_id", how="inner")

# pyspark
sdf_appt.join(sdf_pat.select("patient_id", "first_name", "last_name"),
              on="patient_id", how="inner")
```

| SQL | pandas `how=` | PySpark `how=` |
|---|---|---|
| `INNER JOIN` | `"inner"` | `"inner"` |
| `LEFT JOIN` | `"left"` | `"left"` / `"left_outer"` |
| `RIGHT JOIN` | `"right"` | `"right"` |
| `FULL OUTER JOIN` | `"outer"` | `"full"` / `"outer"` |
| `CROSS JOIN` | `how="cross"` | `sdf.crossJoin(other)` |
| `WHERE EXISTS` | — | `"left_semi"` |
| `WHERE NOT EXISTS` | — | `"left_anti"` |

**PySpark's semi/anti joins are worth knowing.** `left_semi` keeps rows from the left that
have a match, without adding right-side columns — it is `EXISTS`. `left_anti` is
`NOT EXISTS`, and it's the cleanest way to find "records in source that aren't in target yet."
You will use `left_anti` constantly in incremental loads.

### Different key names

```sql
JOIN offices o ON a.office_id = o.id
```

```python
# pandas
df_appt.merge(df_off, left_on="office_id", right_on="id", how="left")

# pyspark
sdf_appt.join(sdf_off, sdf_appt.office_id == sdf_off.id, how="left")
```

**Gotcha — the #1 pandas join bug:** `merge` silently produces a many-to-many explosion if
your join key isn't unique on the right. SQL does this too, but pandas gives you a guardrail
SQL doesn't. Use it every time:

```python
df_appt.merge(df_pat, on="patient_id", how="left", validate="many_to_one")
```

`validate=` raises instead of silently multiplying your row count. Row counts that mysteriously
grow after a join is the classic data quality bug — and a likely interview question.

---

## Window functions

This is where SQL analysts have a real head start, because the concept is identical.

```sql
SELECT patient_id,
       appointment_date,
       ROW_NUMBER() OVER (PARTITION BY patient_id ORDER BY appointment_date DESC) AS rn,
       LAG(appointment_date) OVER (PARTITION BY patient_id ORDER BY appointment_date) AS prev_visit,
       SUM(production_amt) OVER (PARTITION BY patient_id) AS patient_lifetime_production
FROM appointments;
```

```python
# pyspark — nearly a transliteration
w_desc = Window.partitionBy("patient_id").orderBy(F.col("appointment_date").desc())
w_asc  = Window.partitionBy("patient_id").orderBy("appointment_date")
w_all  = Window.partitionBy("patient_id")

sdf.select(
    "patient_id",
    "appointment_date",
    F.row_number().over(w_desc).alias("rn"),
    F.lag("appointment_date").over(w_asc).alias("prev_visit"),
    F.sum("production_amt").over(w_all).alias("patient_lifetime_production"),
)
```

```python
# pandas — clunkier, but the same idea
df = df.sort_values(["patient_id", "appointment_date"])
df["rn"] = df.groupby("patient_id").cumcount() + 1          # ascending
df["prev_visit"] = df.groupby("patient_id")["appointment_date"].shift(1)
df["patient_lifetime_production"] = df.groupby("patient_id")["production_amt"].transform("sum")
```

> `transform` is the pandas equivalent of an unbounded `OVER (PARTITION BY ...)`: it returns
> a value per *row*, not per group. `agg` collapses; `transform` broadcasts back. If you
> remember one pandas idiom, make it this one.

### Deduplicate — keep latest row per key

The most common real-world use, and a near-certain interview question:

```sql
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY patient_id ORDER BY updated_at DESC) rn
  FROM patient_updates
)
SELECT * FROM ranked WHERE rn = 1;
```

```python
# pyspark
w = Window.partitionBy("patient_id").orderBy(F.col("updated_at").desc())
sdf.withColumn("rn", F.row_number().over(w)).filter(F.col("rn") == 1).drop("rn")

# pandas
df.sort_values("updated_at").drop_duplicates("patient_id", keep="last")
```

---

## CASE WHEN

```sql
CASE WHEN days_since_visit <= 180 THEN 'Active'
     WHEN days_since_visit <= 545 THEN 'Lapsing'
     ELSE 'Inactive' END AS patient_status
```

```python
# pyspark
F.when(F.col("days_since_visit") <= 180, "Active") \
 .when(F.col("days_since_visit") <= 545, "Lapsing") \
 .otherwise("Inactive").alias("patient_status")

# pandas
import numpy as np
df["patient_status"] = np.select(
    [df["days_since_visit"] <= 180, df["days_since_visit"] <= 545],
    ["Active", "Lapsing"],
    default="Inactive",
)
```

---

## UNION

```sql
SELECT * FROM appts_2025 UNION ALL SELECT * FROM appts_2026;
```

```python
# pandas
pd.concat([df_2025, df_2026], ignore_index=True)          # UNION ALL
pd.concat([df_2025, df_2026], ignore_index=True).drop_duplicates()   # UNION

# pyspark
sdf_2025.unionByName(sdf_2026)                             # UNION ALL, matches on name
sdf_2025.unionByName(sdf_2026).distinct()                  # UNION
```

**Gotcha:** PySpark's plain `.union()` matches by **position**, like SQL's `UNION ALL`.
`unionByName()` matches by column name and is almost always what you actually want. Use it.

---

## CTEs and subqueries

SQL CTEs become **variables**. This is one of the nicer translations:

```sql
WITH completed AS (
    SELECT * FROM appointments WHERE status = 'Completed'
),
by_office AS (
    SELECT office_id, SUM(production_amt) AS prod FROM completed GROUP BY office_id
)
SELECT * FROM by_office WHERE prod > 50000;
```

```python
completed = sdf.filter(F.col("status") == "Completed")
by_office = completed.groupBy("office_id").agg(F.sum("production_amt").alias("prod"))
result    = by_office.filter(F.col("prod") > 50000)
```

Readable, testable, and each step can be inspected independently. When someone says
"pipelines are just SQL with better ergonomics," this is what they mean.

---

## Dates

```sql
DATEDIFF(day, last_visit, GETDATE())
DATEADD(month, 6, last_visit)
YEAR(appointment_date)
```

```python
# pyspark
F.datediff(F.current_date(), F.col("last_visit"))
F.add_months(F.col("last_visit"), 6)
F.year("appointment_date")

# pandas (column must be datetime64 — use pd.to_datetime first)
(pd.Timestamp.today() - df["last_visit"]).dt.days
df["last_visit"] + pd.DateOffset(months=6)
df["appointment_date"].dt.year
```

**Gotcha:** pandas will happily read a date column as `object` (string) from CSV and every
date operation then fails or silently misbehaves. Always `pd.to_datetime()` on ingest, or
pass `parse_dates=[...]` to `read_csv`.

---

## MERGE / UPSERT

No pandas equivalent worth using — this is a database or Delta Lake operation.

```sql
MERGE INTO dim_patient AS tgt
USING staging_patient AS src ON tgt.patient_id = src.patient_id
WHEN MATCHED THEN UPDATE SET ...
WHEN NOT MATCHED THEN INSERT ...;
```

```python
# Delta Lake (what Fabric Lakehouse and Databricks use under the hood)
from delta.tables import DeltaTable

(DeltaTable.forName(spark, "dim_patient").alias("tgt")
   .merge(source=staging_sdf.alias("src"), condition="tgt.patient_id = src.patient_id")
   .whenMatchedUpdateAll()
   .whenNotMatchedInsertAll()
   .execute())
```

This is the operation that makes a lakehouse feel like a warehouse, and it's the mechanism
behind idempotent incremental loads. Week 5 covers it.

---

## Reading and writing

```python
# pandas
df = pd.read_csv("appointments.csv", parse_dates=["appointment_date"])
df = pd.read_parquet("appointments.parquet")
df = pd.read_sql("SELECT * FROM appointments WHERE dt >= %(dt)s", conn, params={"dt": "2026-01-01"})
df.to_parquet("out.parquet", index=False)

# pyspark
sdf = spark.read.option("header", True).option("inferSchema", True).csv("appointments.csv")
sdf = spark.read.parquet("appointments.parquet")
sdf = spark.read.format("delta").load("/lakehouse/silver/appointments")
sdf.write.mode("overwrite").partitionBy("appointment_year").format("delta").save("/lakehouse/gold/fact")
```

**Never** build SQL by string-concatenating user input — always use parameters. It's an
injection hole and it's the kind of thing that shows up in a code review.

**Do not `inferSchema` in production Spark.** It costs an extra full pass over the data and
it silently changes types when the data changes. Declare an explicit `StructType`. Saying
this in an interview is a strong signal.

---

## The quick reference card

| SQL | pandas | PySpark |
|---|---|---|
| `SELECT cols` | `df[["a","b"]]` | `sdf.select("a","b")` |
| `WHERE` | `df[df.a > 1]` / `df.query()` | `sdf.filter(F.col("a") > 1)` |
| `GROUP BY` | `df.groupby().agg()` | `sdf.groupBy().agg()` |
| `HAVING` | filter after agg | filter after agg |
| `ORDER BY` | `df.sort_values()` | `sdf.orderBy()` |
| `LIMIT` | `df.head(n)` | `sdf.limit(n)` |
| `JOIN` | `df.merge()` | `sdf.join()` |
| `UNION ALL` | `pd.concat()` | `sdf.unionByName()` |
| `DISTINCT` | `df.drop_duplicates()` | `sdf.distinct()` |
| `COUNT(DISTINCT x)` | `df.x.nunique()` | `F.countDistinct("x")` |
| `CASE WHEN` | `np.select()` | `F.when().otherwise()` |
| `COALESCE` | `.fillna()` | `F.coalesce()` |
| `IS NULL` | `.isna()` | `.isNull()` |
| `OVER (PARTITION BY)` | `.groupby().transform()` | `.over(Window.partitionBy())` |
| `ROW_NUMBER()` | `.groupby().cumcount()+1` | `F.row_number().over(w)` |
| `CTE` | a variable | a variable |
| `EXISTS` | — | `how="left_semi"` |
| `NOT EXISTS` | — | `how="left_anti"` |
| `MERGE` | — | `DeltaTable.merge()` |
| row count | `len(df)` | `sdf.count()` (this is an action — it's expensive) |
| inspect | `df.head()` | `sdf.show(5, truncate=False)` |
| schema | `df.dtypes` | `sdf.printSchema()` |
| explain plan | — | `sdf.explain(True)` |
