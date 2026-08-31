# Week 5 — PySpark Foundations

**Goal:** write Spark jobs that read, transform, and write a medallion lakehouse — and know
when Spark is the wrong tool. **Time: ~11 hours.**

Fabric notebooks run Spark. Databricks is Spark. Every "Cloud Lakehouse" on the req's
preferred list is Spark underneath. This is the engine.

## Setup

```bash
pip install pyspark delta-spark
java -version    # need a JDK; 17 is the safe choice for Spark 3.5
```

If your Chromebook struggles, use Google Colab or a Fabric trial notebook instead (see
`../../SETUP.md` §6). Learning the DataFrame API matters far more than where it runs.

```python
from pyspark.sql import SparkSession

spark = (SparkSession.builder
    .appName("dental")
    .master("local[*]")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .config("spark.driver.memory", "2g")
    .getOrCreate())
```

## Concepts

### When Spark, and when not

Be honest about this in an interview — over-reaching for Spark is a junior tell.

| Data size | Tool |
|---|---|
| < 1 GB | pandas, or SQL in the warehouse |
| 1–50 GB | DuckDB or Polars on one machine; still probably not Spark |
| > 50 GB, or already in a lakehouse | Spark |
| Streaming | Spark Structured Streaming, or Flink |

Spark's advantage is horizontal scale and fault tolerance across a cluster. On a single
machine with 5 GB of data, Spark is *slower* than pandas because you pay JVM startup,
serialization, and shuffle costs for parallelism you don't need.

The real reason you'd use Spark at PDS isn't row count — it's that **Fabric and Databricks
notebooks are Spark**, and that's where the lakehouse lives.

### Lazy evaluation

Transformations build a plan. Nothing runs until an **action**.

```python
df = spark.read.parquet("...")     # nothing
df2 = df.filter(...)               # nothing
df3 = df2.groupBy(...).count()     # still nothing
df3.show()                         # NOW the whole thing runs
```

Actions: `show`, `count`, `collect`, `take`, `write`, `toPandas`.

Consequences that matter in practice:

- Errors surface at the action, not at the line that caused them. Read stack traces from
  the bottom.
- Catalyst optimizes the *whole* chain — it pushes filters down to the scan and prunes
  columns you never use. This is why you write the transformation you mean and let it
  optimize, rather than hand-tuning the order.
- `df.count()` is not free. It's a full job. Calling it for logging in a loop is a classic
  way to make a job 5× slower.

### Narrow vs. wide, and the shuffle

- **Narrow** (`filter`, `select`, `withColumn`) — each output partition depends on one
  input partition. No data movement. Cheap.
- **Wide** (`groupBy`, `join`, `distinct`, `orderBy`) — output partitions depend on many
  input partitions, so data moves across the network. This is a **shuffle**, and it is
  almost always what makes a Spark job slow.

If you learn one thing about performance: **shuffles are the cost**. Everything in Week 6 is
about avoiding, shrinking, or balancing them.

### The DataFrame API

You already know this — it's SQL. See
[`../../reference/sql_to_python_pandas_pyspark.md`](../../reference/sql_to_python_pandas_pyspark.md).

You can also just write SQL, and it compiles to the identical plan:

```python
df.createOrReplaceTempView("appointments")
spark.sql("SELECT office_id, COUNT(*) FROM appointments GROUP BY office_id")
```

Use whichever reads better. A 40-line SQL query is often clearer than 40 chained method
calls, and there is no performance difference — same Catalyst plan.

### Schemas — declare them

```python
from pyspark.sql.types import (StructType, StructField, IntegerType,
                               StringType, DateType, DecimalType)

schema = StructType([
    StructField("appointment_id", IntegerType(), nullable=False),
    StructField("pat_id",         IntegerType(), nullable=False),
    StructField("appointment_date", DateType(),  nullable=True),
    StructField("production_amt", DecimalType(12, 2), nullable=True),
])

df = spark.read.schema(schema).option("header", True).csv(path)
```

`inferSchema=True` costs an extra full pass over the data *and* silently changes types when
the data changes. An explicit schema is faster and it fails loudly when the source changes
shape — which is what you want. Saying this unprompted is a good signal.

Use `DecimalType` for money, never `FloatType`. Floating point can't represent `0.1`
exactly, and a report that's off by pennies destroys trust faster than one that's off by
thousands (which at least gets noticed and fixed).

### File formats

| Format | Use |
|---|---|
| CSV | ingestion only. No types, no compression, no column pruning. |
| JSON | APIs. Verbose, slow to parse. |
| **Parquet** | the default. Columnar, compressed, typed, supports predicate pushdown. |
| **Delta** | Parquet + a transaction log. What Fabric OneLake and Databricks use. |

**Columnar matters.** `SELECT production_amt FROM fact` reads one column's worth of bytes in
Parquet and the entire file in CSV. On wide tables that's a 10–50× difference, for free.

### Delta Lake — why it exists

Delta = Parquet files + a JSON transaction log. That log buys you:

- **ACID transactions** — a failed write doesn't leave half a table behind
- **`MERGE`/upsert** — the thing plain Parquet cannot do
- **Time travel** — `VERSION AS OF 5`, which has saved many people from a bad load
- **Schema enforcement and evolution**
- **Concurrent readers during a write**

This is the technology that makes a "lakehouse" a warehouse rather than a pile of files, and
it's what Fabric's Lakehouse tables actually are. Know the one-sentence version:
*Delta adds a transaction log over Parquet, which gives you ACID and MERGE on object storage.*

```python
from delta.tables import DeltaTable

(DeltaTable.forPath(spark, "/lakehouse/silver/patients").alias("t")
    .merge(updates.alias("s"), "t.pat_id = s.pat_id")
    .whenMatchedUpdateAll()
    .whenNotMatchedInsertAll()
    .execute())
```

### The medallion architecture

The pattern every lakehouse uses, and the one to draw on the whiteboard:

| Layer | Contains | Rules |
|---|---|---|
| **Bronze** | raw source data, as landed | append-only, never edited, schema-on-read. Keep it so you can always rebuild. |
| **Silver** | cleaned, typed, deduplicated, conformed | one row per real-world entity; business keys resolved; quality rules applied |
| **Gold** | dimensional models and aggregates | star schemas, marts, what analysts and Power BI query |

**Why bronze is immutable:** when you find a transformation bug in month six, you replay
from bronze rather than re-extracting from a source system that may no longer have the data.
Bronze is your insurance policy. That's the answer to "why not just transform on ingest?"

Map it to the req: bronze/silver ≈ *"normalized data structure"*, gold ≈ *"denormalized"*.

### Partitioning

```python
df.write.partitionBy("year", "month").format("delta").save(path)
```

Creates `year=2026/month=03/` directories, so a query filtered on those reads only the
relevant files (**partition pruning**).

The trap — and it's the most common Spark mistake: **do not over-partition.** Partitioning
by day when each day is 2 MB gives you thousands of tiny files, and Spark's per-file
overhead then dominates everything. Aim for partitions of roughly 128 MB–1 GB. Partition by
month, not by day, unless the volume genuinely justifies it. "Small files problem" is worth
knowing by name.

## Build it

Turn `data/raw/` into a medallion lakehouse:

1. **Bronze** — read every CSV, add `_ingested_at` and `_source_file`, write to Delta with
   no other changes.
2. **Silver** — explicit schemas, typed columns, decoded status codes, trimmed text,
   deduplicated (`row_number` over the business key), quality rules applied.
3. **Gold** — build `dim_patient` (SCD2 via `MERGE`), `dim_date`, `dim_office`,
   `dim_provider`, `fact_appointment`, `fact_procedure`.

Then re-run the whole thing and prove the gold tables are unchanged.

## Daily plan

| Day | Time | Do |
|---|---|---|
| 1 | 90m | Install, session config, read/write, `explain()` on something |
| 2 | 90m | DataFrame API drills with the Rosetta stone open |
| 3 | 90m | Explicit schemas, Parquet vs Delta, time travel |
| 4 | 90m | Bronze and silver layers |
| 5 | 4h | Gold layer: the star schema, with a Delta `MERGE` for SCD2 |

## Checkpoint

1. What's the difference between a transformation and an action? Name three actions.
2. What's a shuffle and which operations cause one?
3. Why declare a schema instead of inferring it? Give two reasons.
4. What does Delta add over Parquet, and why does it matter?
5. Explain the medallion layers, and specifically why bronze is immutable.
6. When would you *not* use Spark?
