# Week 4 — SQL Engineering, SQL Server, and SSIS

**Goal:** move from writing SQL that answers questions to writing SQL that *loads and
maintains* a warehouse — and be able to read the SSIS estate you'd inherit.
**Time: ~11 hours.**

You're already good at SQL. This week is the delta between analyst SQL and engineer SQL.

## Part 1 — The engineer's SQL toolkit (4h)

### MERGE

The upsert you wrote in pandas, in the database:

```sql
MERGE INTO dim_patient AS tgt
USING stg_patient AS src
    ON tgt.pat_id = src.pat_id AND tgt.is_current = 1
WHEN MATCHED AND (tgt.city <> src.city OR tgt.insurance_plan_id <> src.insurance_plan_id)
    THEN UPDATE SET tgt.end_date = DATEADD(day, -1, src.effective_date), tgt.is_current = 0
WHEN NOT MATCHED BY TARGET
    THEN INSERT (pat_id, city, insurance_plan_id, effective_date, end_date, is_current)
         VALUES (src.pat_id, src.city, src.insurance_plan_id, src.effective_date,
                 '9999-12-31', 1);
```

Know the caveats, because they're the interesting half of the answer:

- `MERGE` in SQL Server has a long history of edge-case bugs, and many shops ban it in
  favor of an explicit `UPDATE` + `INSERT` in a transaction. Have an opinion.
- `NULL <> NULL` is NULL, not true — so a naive change-detection comparison **misses
  changes involving nulls**. Use `IS DISTINCT FROM` where supported, or
  `EXISTS (SELECT src.* EXCEPT SELECT tgt.*)`, or wrap every column in `COALESCE`. This is a
  real bug that ships to production constantly.
- A `MERGE` whose source has duplicate keys errors at runtime. Dedupe the staging table
  first.

### Change detection and CDC

How do you know what changed in the source?

| Approach | How | Trade-off |
|---|---|---|
| Full compare | hash every row, compare to target | always correct, expensive |
| Watermark | `WHERE updated_at >= @last_run` | cheap; misses late-arriving and hard deletes |
| **Change Data Capture** | SQL Server CDC reads the transaction log | catches everything including deletes; needs enabling and maintenance |
| Change Tracking | lighter SQL Server feature; tells you *what* changed, not the old values | cheap, less detail |
| Triggers | write changes to an audit table | invasive, slows the OLTP system |

**Hard deletes are the classic gap.** A watermark load never sees a row that was deleted —
it just stops appearing, and your warehouse keeps it forever. Solutions: CDC, or a periodic
full key reconciliation, or insist the source soft-deletes. Bringing this up unprompted is a
strong signal.

A row hash (`HASHBYTES('SHA2_256', CONCAT_WS('|', col1, col2, ...))`) is the standard trick
for cheap change detection across many columns. Watch for nulls collapsing in `CONCAT_WS`
and for type/format changes silently altering the hash.

### Window functions for engineering

You know these analytically. Engineering uses:

```sql
-- Deduplicate a staging table: keep the latest version of each key
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY pat_id ORDER BY updated_at DESC) AS rn
    FROM stg_patient
)
SELECT * FROM ranked WHERE rn = 1;

-- Build SCD2 date ranges from a change log
SELECT pat_id, city, effective_date,
       COALESCE(DATEADD(day, -1,
           LEAD(effective_date) OVER (PARTITION BY pat_id ORDER BY effective_date)),
           '9999-12-31') AS end_date
FROM patient_changes;
```

That second one is genuinely elegant — `LEAD` turns a change log into validity ranges in one
pass. Learn it; it comes up.

### Performance

Enough to answer "this got slow, where do you look?":

- **Read an execution plan.** In SSMS: Ctrl+M. Look for table scans where you expected
  seeks, and for a wildly wrong estimated-vs-actual row count (which means stale statistics).
- **Clustered vs nonclustered index.** One clustered (the physical order); many
  nonclustered. `INCLUDE` columns make an index *covering* so the query never touches the
  base table.
- **SARGability.** `WHERE YEAR(appointment_date) = 2026` can't use an index;
  `WHERE appointment_date >= '2026-01-01' AND appointment_date < '2027-01-01'` can. Wrapping
  an indexed column in a function kills the index. This is the single most common
  slow-query cause.
- **Parameter sniffing** — a plan cached for one parameter value is terrible for another.
- **Columnstore indexes** for fact tables — SQL Server's analytical storage, and the
  ancestor of what Parquet/Delta do in a lakehouse.
- **Partitioning** large fact tables by date, so you can switch partitions in and out
  instead of deleting millions of rows.

Practice on `AdventureWorks` or `WideWorldImporters` (see `reference/datasets.md`).

## Part 2 — SSIS (3h)

The req lists SSIS under preferred. Realistically: **PDS has an SSIS estate, and part of
this job is maintaining it while migrating off it.** You don't need to become an SSIS
developer. You need to read a package, explain what it does, and describe the migration path.

### What SSIS is

SQL Server Integration Services — Microsoft's on-premises ETL tool. Packages (`.dtsx`, which
are XML) are built visually in Visual Studio / SSDT.

The two surfaces:

- **Control Flow** — the orchestration: tasks, precedence constraints, containers, loops.
  Conceptually, an Airflow DAG.
- **Data Flow** — the actual row pipeline: Source → Transformations → Destination.
  Conceptually, a Spark job.

Vocabulary worth knowing on sight: **Lookup** (join to a reference set — has a "no match"
output that's a common bug source), **Derived Column** (computed columns), **Conditional
Split** (routes rows, like a WHERE that keeps both sides), **Merge Join** (requires sorted
inputs — a classic gotcha), **Slowly Changing Dimension wizard** (generates SCD1/SCD2 logic,
famously slow at volume), **Script Component** (embedded C#/VB — where the undocumented
business logic hides), **Package Configurations / Project Parameters** (environment
config), **Error Output** (where rejected rows go, and where they get silently ignored).

### What to actually do

1. Install SQL Server Developer Edition (free) or run `mcr.microsoft.com/mssql/server` in
   Docker. On an ARM Chromebook, use Azure SQL Edge instead, or just read packages without
   running them.
2. Find sample `.dtsx` packages online, open one in a text editor, and read the XML. You'll
   see the sources, the transforms, and the destinations. **This is the skill** — you're
   going to be handed a package and asked what it does.
3. Write a one-page memo: "How I would migrate this SSIS package to Fabric Data Factory."

That memo is the deliverable. Being able to say "I've read SSIS packages and I've thought
about the migration path" is worth far more here than being able to build one from scratch.

### The migration story

| SSIS concept | Fabric / modern equivalent |
|---|---|
| Control Flow | Fabric Data Factory **pipeline** (or an Airflow DAG) |
| Data Flow | Fabric **Dataflow Gen2**, or a Spark **notebook** |
| Lookup transform | a join in SQL or Spark |
| SCD wizard | a `MERGE` into a Delta table |
| Script Component (C#) | a Python function in a notebook |
| SQL Agent schedule | pipeline schedule / Airflow schedule |
| Package configurations | pipeline parameters + variable libraries |
| On-prem SQL Server source | Fabric **Mirroring**, or a copy activity via a gateway |

Say why anyone bothers: SSIS is single-machine, hard to version-control meaningfully (the
XML diffs are unreadable), hard to test, and doesn't scale horizontally. Fabric/Spark is
distributed, git-integrated, and testable. The counterpoint, which shows judgment: SSIS
packages that work are cheap to leave alone, migration is risky, and "we rewrote everything"
is how you spend a year delivering nothing. **Migrate what you're already touching.**

## Part 3 — Weekend (4h)

Build an incremental load, in SQL, end to end:

1. A staging table loaded with a watermarked extract
2. Dedupe staging with `ROW_NUMBER()`
3. `MERGE` (or explicit UPDATE+INSERT) into a dimension with SCD2 logic
4. Load a fact table, resolving dimension keys, sending unmatched to `-1`
5. A run-log table recording rows read/inserted/updated/rejected and the watermark
6. Run it twice. Prove nothing changes.

## Checkpoint

1. Write a `MERGE` that implements SCD2, and name two of its traps.
2. Why does `NULL <> NULL` break change detection, and what do you do about it?
3. How do you detect a hard delete in the source?
4. What is SARGability and give an example of breaking it.
5. Read an SSIS package and explain what it does in three sentences.
6. Sketch the migration path from an SSIS package to Fabric.
