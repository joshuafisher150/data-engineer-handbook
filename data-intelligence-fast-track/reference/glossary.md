# Glossary

Terms you'll hear at PDS or in the interview. Being able to use these naturally is a
surprising amount of what "sounds experienced" means.

## Warehouse and modeling

**Grain** — what one row of a fact table means. The first thing you decide and the last
thing you should have to change.

**Fact** — a measurable business event. Numeric, additive, many rows.

**Dimension** — the descriptive context of a fact. Textual, fewer rows.

**Degenerate dimension** — a business key stored on the fact with no dimension table of its
own (an invoice or appointment number).

**Surrogate key** — a meaningless integer PK on a dimension, separate from the source's
business key. Enables history and source independence.

**Natural / business key** — the source system's identifier (`pat_id`).

**SCD (Slowly Changing Dimension)** — how a dimension handles change. Type 1 overwrites,
Type 2 versions with new rows, Type 3 keeps a prior-value column.

**Conformed dimension** — a dimension shared across fact tables with identical keys and
meaning. The mechanism behind "single source of truth."

**Star schema** — facts joined directly to denormalized dimensions.
**Snowflake** — dimensions normalized into sub-dimensions.

**Additive / semi-additive / non-additive** — can a measure be summed across all dimensions,
some, or none. A balance is semi-additive (not across time); a rate is non-additive.

**Fan-out / fan trap** — joining tables at different grains, multiplying rows and inflating
sums. The most common real-world data bug.

**Unknown member** — the `-1` row every dimension has, so unmatched facts stay countable
instead of vanishing.

**Late-arriving dimension** — a fact whose dimension row doesn't exist yet. Point it at `-1`
and reprocess, or create a placeholder row.

**OLTP / OLAP** — transaction processing (writes, normalized) vs analytical processing
(reads, dimensional).

## Pipelines

**ETL / ELT** — transform before loading vs load raw then transform. ELT won because storage
got cheap and warehouses got powerful. Bronze/silver/gold is ELT.

**Idempotent** — running it twice gives the same result as running it once. The single most
important property of a pipeline.

**Watermark** — the high-water mark of what you've processed, so the next run knows where to
start. (Different from a *streaming* watermark, which is a lateness allowance.)

**Backfill** — re-running historical periods.

**CDC (Change Data Capture)** — reading a database's transaction log to capture every change
including deletes.

**Upsert / MERGE** — update if the key exists, insert if not.

**Slowly changing vs rapidly changing** — if a dimension attribute changes constantly, it
often belongs on the fact instead (a "mini-dimension").

**Data contract** — an agreement about schema and semantics between producer and consumer,
validated automatically.

**Medallion architecture** — bronze (raw) → silver (cleaned) → gold (modeled).

**Small files problem** — thousands of tiny files where per-file overhead dominates. Usually
caused by over-partitioning or streaming micro-batches.

## Spark

**Transformation / Action** — lazy plan-building vs the thing that actually triggers
execution.

**Narrow / wide** — no data movement vs a shuffle.

**Shuffle** — redistributing data across the network. The main cost in most Spark jobs.

**Skew** — one key holding disproportionate data, so one task does all the work.

**Salting** — adding a random suffix to a hot key to spread it across partitions.

**Broadcast join** — sending a small table to every executor to avoid a shuffle.

**Predicate pushdown** — pushing filters into the file scan so less data is read.

**Partition pruning** — skipping whole directories based on partition columns in the filter.

**AQE (Adaptive Query Execution)** — Spark re-optimizing at runtime with real statistics.

**Catalyst / Tungsten** — Spark's query optimizer and its execution engine.

## Lakehouse and Fabric

**Delta Lake** — Parquet plus a transaction log, giving ACID, MERGE, and time travel.

**Parquet** — columnar, compressed, typed file format. The default for analytics.

**Time travel** — querying a Delta table as of an earlier version.

**OneLake** — Fabric's single tenant-wide data lake. Everything stored as Delta.

**Lakehouse / Warehouse (Fabric)** — Spark-first with a read-only SQL endpoint vs T-SQL-first
with full DML.

**Shortcut** — a virtual reference to external storage, without copying the data.

**Mirroring** — continuous replication of an operational database into OneLake as Delta.

**Direct Lake** — Power BI reading Delta files directly. Import speed, DirectQuery freshness,
with a fallback mode to watch for.

**Capacity unit / F SKU** — Fabric's shared billing and throughput currency. Overuse
throttles everyone in the tenant.

**Dataflow Gen2** — low-code Power Query transformations in Fabric.

## Orchestration and quality

**DAG** — directed acyclic graph. The pipeline's task dependency structure.

**Logical / execution date** — the period a run represents, not when it ran. The key to
correct backfills.

**Sensor** — a task that waits for a condition.

**Trigger rule** — when a task runs relative to its upstreams' states (`all_success`,
`one_failed`, `all_done`).

**XCom** — small values passed between Airflow tasks. Small.

**Data observability** — monitoring freshness, volume, schema, distribution, and lineage.

**Lineage** — where data came from and what depends on it.

**Drift** — a change in data distribution (data drift) or in the modeled relationship
(concept drift).

**PSI (Population Stability Index)** — a standard metric for how much a distribution has
shifted.

## Streaming

**Topic / partition / offset** — the log, its parallel shards, and a position within one.

**Consumer group** — consumers dividing partitions among themselves.

**At-least-once / at-most-once / exactly-once** — delivery guarantees. At-least-once plus an
idempotent consumer is usually the right trade.

**Checkpoint** — the stored progress that makes a streaming job restartable.

**Streaming watermark** — how long to wait for late events before closing a window.

**Backpressure** — a consumer falling behind its producer.

## Healthcare and dental

**Epic** — the EHR. **Chronicles** = operational DB, **Clarity** = normalized SQL Server
reporting DB, **Caboodle** = dimensional warehouse. **Wisdom** = Epic's dental module.

**DurableKey** — Caboodle's entity identifier across SCD2 versions (vs `_Key`, which
identifies one version).

**CDT code** — Current Dental Terminology procedure code (`D1110` = adult prophylaxis).

**CPT / HCPCS / ICD** — medical procedure and diagnosis code sets.

**NPI** — National Provider Identifier.

**Production** — the value of dental work performed.
**Collections** — cash actually received. Different grain, different date, endlessly confused.

**Contractual adjustment / write-off** — the difference between billed and the plan's allowed
amount.

**Allowed amount** — what the insurance contract says the procedure is worth.

**Coinsurance** — the share of the allowed amount the plan pays.

**Case acceptance** — the proportion of treatment-planned procedures that get completed.

**Recall / reappointment** — the periodic hygiene visit cycle that drives dental retention.

**Operatory** — a treatment room. Utilization by operatory is a core capacity metric.

**DSO** — Dental Support Organization. What PDS is.

**PHI** — Protected Health Information. The reason none of it goes in this repo.
