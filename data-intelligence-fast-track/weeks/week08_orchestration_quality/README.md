# Week 8 — Orchestration, Data Quality, and Observability

**Goal:** schedule a pipeline properly, and make it tell you when it's wrong before a
stakeholder does. **Time: ~11 hours.**

This week covers three responsibility bullets at once:

> *"Diagnose and fix data pipelines, data quality, and data accessibility issues."*
> *"Develop and implement data validation rules, monitor systems, and data lineage tracking…"*
> *"Implement automation to streamline data workflows and reduce manual effort."*

Plus two preferred items: Airflow/Dagster, and data observability / anomaly detection.
**Hour for hour, this is the highest-return week after Python itself** — because most
Engineer I candidates have nothing to say about data quality, and everyone who has run a
warehouse has scar tissue about it.

## Part 1 — Orchestration (5h)

### What an orchestrator is for

Cron runs a script at a time. An orchestrator handles **dependencies, retries, backfills,
alerting, and the question "did last night's load actually work?"**

That last one is the real value. Cron gives you a log file. Airflow gives you a grid of every
run of every task for the last month, colored by status.

### Airflow concepts

| Concept | What it is |
|---|---|
| **DAG** | the pipeline: tasks plus their dependency edges. Acyclic — no loops. |
| **Task / Operator** | one unit of work. `PythonOperator`, `BashOperator`, `SQLExecuteQueryOperator` |
| **TaskFlow API** | the modern style: `@dag` / `@task` decorators on plain Python functions |
| **Schedule** | cron expression, `@daily`, or a dataset-driven trigger |
| **Logical date** | the *period the run represents*, not when it ran. The most-misunderstood concept in Airflow. |
| **Backfill** | re-running historical periods |
| **Sensor** | waits for something (a file, a partition, another DAG) |
| **XCom** | small values passed between tasks. Small. Not DataFrames. |
| **Pool / concurrency** | limits so you don't open 400 connections to the warehouse |

### The rules that actually matter

**1. Tasks must be idempotent.** Airflow retries. You will backfill. A task that appends
without deduplicating corrupts your table on the second run. Everything from Week 2 applies.

**2. Parameterize on the logical date, never `today()`.**

```python
# Wrong -- a backfill of March re-processes today's data, three hundred times
df = extract(date.today())

# Right -- each run processes its own period, so backfill works
@task
def extract(logical_date=None):
    return load_for_date(logical_date)
```

This single distinction is what makes backfills possible, and it's a favorite interview
question because it separates people who've read about Airflow from people who've used it.

**3. Don't move data through the orchestrator.** Airflow tells things to happen; it isn't a
data processing engine. Pulling 10M rows into the scheduler's memory is the classic
anti-pattern. Trigger the Spark job or the warehouse SQL; let *that* move the data.

**4. Fail loudly.** A task that catches every exception and returns success is worse than no
pipeline at all, because now you trust wrong data.

**5. Keep DAG files light.** The scheduler parses every DAG file frequently — sometimes every
30 seconds. Top-level code that queries a database will bring the scheduler to its knees.

### Airflow vs Dagster

The req names both. Have a one-line take:

> *"Airflow is task-centric and the industry default — enormous ecosystem, and most teams
> already run it. Dagster is asset-centric: you declare the tables you're producing and it
> derives the dependencies, which gives you lineage and data-awareness for free. Dagster's
> model is nicer for a data platform; Airflow's ubiquity usually wins."*

That's a complete answer, and it shows you can evaluate tools rather than just use one.

### Do

`dags/dental_daily_dag.py` in this folder is a complete, annotated example. Read it, then
build your own for the capstone. Run Airflow via `docker compose up airflow`, or:

```bash
pip install "apache-airflow==2.9.3"
export AIRFLOW_HOME=~/airflow
airflow standalone      # UI at localhost:8080, credentials printed to the console
```

Then deliberately break a task and watch the retry, the alert, and the grid view. Fix it and
clear the task to re-run it. **Breaking it on purpose is the exercise** — that's the loop
you'll live in on the job.

## Part 2 — Data quality (4h)

### The categories

| Dimension | Question | Example check |
|---|---|---|
| **Completeness** | is anything missing? | row count vs source; null rate on required columns |
| **Uniqueness** | duplicates? | primary key is unique; no fully duplicated rows |
| **Validity** | conforms to rules? | status code exists in the lookup; amount ≥ 0; date not in the future |
| **Consistency** | agrees across tables? | every fact's dimension key resolves; totals tie |
| **Timeliness** | is it fresh? | max(load_date) is within the SLA |
| **Accuracy** | matches reality? | reconciles to the source system of record |

Accuracy is the hard one — everything else you can check mechanically, but accuracy needs a
trusted comparison. Say that; it shows you understand the limits of automated checks.

### Severity is the design decision

`src/dentalpipe/quality.py` implements a small rule engine. The key idea to be able to
defend:

- **ERROR** stops the pipeline. A duplicate primary key means the load is broken; publishing
  it makes things worse.
- **WARN** records and alerts but lets the load finish. Row count 8% below yesterday might be
  a holiday.

Teams that make everything an ERROR get woken up constantly and start ignoring alerts. Teams
that make everything a WARN publish bad data. **Alert fatigue is a design failure, not a
people problem** — that framing lands well.

### Anomaly detection, honestly

The req asks for "anomaly detection frameworks" and separately for "probability and
statistical inference." They connect here.

The naive version: flag today's row count if it's more than 3 standard deviations from the
trailing mean. `quality.anomaly_check()` implements exactly that.

Know why it's not enough — this is where you sound like you've thought about it:

- Daily data is **seasonal**. Mondays aren't Sundays; a dental office is closed Sunday. Compare
  like to like: this Monday against prior Mondays.
- Mean and standard deviation are **not robust** — one bad week poisons the baseline. Median
  and MAD hold up better.
- **Multiple comparisons.** z > 3 is a rare event for *one* series. Run it over 400 tables
  and you get false alarms daily, and people mute the channel. Either correct for it or
  accept a higher threshold.
- **Trend and level shifts.** A new office opening is a permanent step change, not an anomaly.
  Your baseline needs to adapt or someone has to acknowledge it.

Tools worth naming: **Great Expectations** (declarative expectation suites, data docs),
**dbt tests** (`unique`, `not_null`, `accepted_values`, `relationships` — four lines of YAML
covering most of what matters), **Soda**, **Monte Carlo** / **Bigeye** (commercial
observability). In Fabric: notebook checks plus **Data Activator** for alerting.

### Lineage

"Which report breaks if this table is late?" — that's lineage, and it's the difference
between a 20-minute impact assessment and a two-day one.

- Column-level: which source columns feed this metric
- Table-level: upstream and downstream dependencies
- Tools: Purview, Fabric's built-in workspace lineage view, dbt's DAG, OpenLineage

Minimum viable version for the capstone: a lineage table mapping `source → target → transform
→ owner`, and a diagram in `ARCHITECTURE.md`. That's more than most candidates bring.

## Part 3 — Weekend (2h)

Wire quality checks into the DAG:

1. After the bronze load: row count vs source, freshness, no duplicates
2. After silver: nulls in required columns, status codes valid, amounts in range,
   referential integrity to the dimensions
3. After gold: exactly one current row per SCD2 key; no orphan `-1` keys beyond a threshold;
   production totals reconcile back to bronze
4. Anomaly check on daily row counts and daily production, against a trailing baseline
5. **Write results to a `dq_results` table** so you have history — a check that only prints
   to a log tells you nothing about whether quality is improving
6. Fail the DAG on ERROR; alert on WARN

Then run it against the deliberately dirty generated data (`data/raw/`) and see how many of
the injected defects your rules catch. **Write your rules before reading
`data/raw/_INJECTED_DEFECTS.md`.** Finding problems nobody told you about is the actual job.

## Checkpoint

1. Why must Airflow tasks be idempotent?
2. What's the logical date, and why not `date.today()`?
3. Why shouldn't data flow *through* Airflow?
4. Name the six data quality dimensions and a check for each.
5. When is a failed check an ERROR vs a WARN?
6. What's wrong with a naive z-score anomaly detector on daily row counts?
7. A stakeholder says yesterday's numbers are wrong. Walk through your process.

Question 7 is the one you will actually be asked. Rehearse it.
