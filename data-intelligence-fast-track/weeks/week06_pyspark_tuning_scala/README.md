# Week 6 — Spark Tuning and Enough Scala

**Goal:** diagnose a slow Spark job, and be able to read Scala without pretending to be a
Scala developer. **Time: ~11 hours.**

Split: **8 hours tuning, 3 hours Scala.** That ratio is deliberate — see
[`../../ROLE_ANALYSIS.md`](../../ROLE_ANALYSIS.md) on why Scala is the lowest-priority line
on the req.

## Part 1 — Tuning (8h)

The req's *"Manage and optimize data warehouse, data lake, and other data infrastructure
components"* and *"Diagnose and fix data pipelines"* both cash out here. The interview
question is some version of **"this job used to take 20 minutes and now takes 3 hours."**

### Read the plan

```python
df.explain(True)          # parsed -> analyzed -> optimized -> physical
df.explain("formatted")   # more readable
```

What to look for:

- `Exchange` = a shuffle. Count them. Each one is expensive.
- `BroadcastHashJoin` vs `SortMergeJoin` — broadcast is much cheaper, and only happens when
  Spark believes one side is small.
- `PartitionFilters` and `PushedFilters` — if your `WHERE` isn't showing up there, it isn't
  being pushed to the scan and you're reading everything.
- `FileScan` — check how many files and bytes it says it's reading.

The Spark UI (localhost:4040 while a job runs) is the other half: the stage timeline shows
you which stage is slow, and the task distribution within a stage shows you skew instantly —
one task taking 40 minutes while 199 finish in 10 seconds is the picture of skew.

### The big five problems

**1. Shuffle.** Wide operations move data across the network.
- Filter *before* joining, not after. Project only the columns you need.
- Repartition on the join key when you'll join repeatedly on it.
- `spark.sql.shuffle.partitions` defaults to 200 — far too many for small data, far too few
  for big. Adaptive Query Execution (on by default since Spark 3.2) coalesces these
  automatically, which is one of the best free wins in modern Spark.

**2. Skew.** One key has vastly more rows than others, so one task does all the work.
- Symptom: 199 of 200 tasks finish fast, one runs forever.
- Real-world cause: a default/unknown key. Every unmatched row got `office_id = -1`, and now
  that single key is 30% of the data.
- Fixes: enable AQE skew join handling (`spark.sql.adaptive.skewJoin.enabled`);
  **salt** the hot key (append a random suffix, join, then aggregate away the salt); or
  filter the hot key out and handle it separately.

**3. Small files.** Thousands of tiny files: per-file overhead swamps the actual work.
- Cause: over-partitioning, or streaming micro-batches writing continuously.
- Fixes: `coalesce()` before writing; Delta `OPTIMIZE` to compact; partition less finely.

**4. Broadcast joins.** When one side is small (a dimension), send it to every executor and
skip the shuffle entirely.
```python
from pyspark.sql.functions import broadcast
fact.join(broadcast(dim_office), "office_id")
```
`spark.sql.autoBroadcastJoinThreshold` defaults to 10 MB. Star-schema joins — a huge fact
against small dimensions — are the ideal broadcast case, which is a nice thing to connect
back to Week 3.

**5. Caching, used correctly.** `df.cache()` helps only when a DataFrame is reused across
multiple actions. Caching something used once wastes memory and can push out data you
needed. `unpersist()` when done. Over-caching is a more common problem than under-caching.

### UDFs — avoid them

A Python UDF serializes every row from the JVM to a Python process and back. It's often
10–100× slower than the equivalent built-in, and Catalyst can't optimize through it.

Order of preference:
1. Built-in functions (`pyspark.sql.functions`) — almost always sufficient
2. Pandas UDFs / vectorized UDFs — Arrow-based, much faster than row-at-a-time
3. Plain Python UDFs — last resort

"I'd look for a native function before writing a UDF" is a strong answer.

### Drills

Using the NYC TLC data (`../../reference/datasets.md`), several months' worth:

1. Time a join before and after `broadcast()`. Record the numbers.
2. Deliberately create skew (set 40% of rows to one key), observe it in the Spark UI, then
   fix it by salting. **Do this one** — seeing skew in the UI makes it permanent knowledge.
3. Write the same data partitioned by day vs. by month. Compare file counts and query times.
4. Write the same transformation as a Python UDF and as native functions. Time both.
5. Take a query with a filter after a join, move the filter before it, and compare plans.

Write the numbers down. "I measured a 6× improvement by broadcasting the dimension" beats
"broadcast joins are faster."

## Part 2 — Scala (3h)

### Why it's on the req

Spark is written in Scala and runs on the JVM. Data engineering job descriptions inherit
"Scala" from that lineage. Nothing else on this posting — Fabric, SSIS, Epic, Airflow,
Python — suggests a Scala codebase. Your goal is **literacy, not fluency**.

### The 20% you need

```scala
// val is immutable, var is mutable. Prefer val -- Scala is functional by default.
val spark = SparkSession.builder.appName("dental").getOrCreate()
import spark.implicits._

// Types come after the name, and are often inferred.
val n: Int = 42
def double(x: Int): Int = x * 2        // last expression is the return value; no `return`

// The DataFrame API is IDENTICAL to PySpark. This is the whole point.
val df = spark.read.option("header", "true").csv("appointments.csv")

val result = df
  .filter($"appt_status_c" === 2)              // $"col" is Scala's F.col("col")
  .groupBy($"office_id")                       // === is equality; == is object identity
  .agg(sum($"production_amt").as("production"))
  .orderBy(desc("production"))

result.show()
```

The mapping is almost mechanical:

| PySpark | Scala Spark |
|---|---|
| `F.col("x")` | `$"x"` or `col("x")` |
| `==` | `===` |
| `.alias("y")` | `.as("y")` |
| `df.filter(...)` | `df.filter(...)` — identical |
| `def f(x: int) -> int:` | `def f(x: Int): Int =` |

Also worth recognizing: `case class` (a data class, used for typed Datasets), `Option`/
`Some`/`None` (Scala's explicit null handling), `map`/`flatMap`/`filter` on collections, and
pattern matching with `match`/`case`.

### What to actually do

1. Read the Spark documentation with the Scala tab selected for an hour. You'll find you
   can already read most of it, because you know the API.
2. Translate one PySpark job you wrote in Week 5 into Scala. Don't worry about idiomatic
   style; get it to run in `spark-shell`.
3. Be able to say the honest sentence:

> *"I work primarily in PySpark. The DataFrame API is identical across both, so the concepts
> transfer directly — I've translated jobs into Scala and can read a Scala codebase. If the
> team's codebase were Scala, ramping up would be syntax and JVM tooling rather than
> re-learning Spark."*

That is a complete, credible answer, and it's true. Do not spend a fourth hour here.

## Checkpoint

1. A job that took 20 minutes now takes 3 hours. Walk through your diagnosis.
2. What is skew, how do you spot it, and what are two fixes?
3. When is a broadcast join used, and how do you force one?
4. Why avoid Python UDFs, and what would you use instead?
5. What's the small files problem and what causes it?
6. Read a Scala Spark snippet and explain what it does.
