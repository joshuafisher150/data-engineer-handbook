# Capstone — Dental Practice Data Intelligence Platform

One project that exercises every responsibility bullet on the req. Build it incrementally as
you go through the weeks; don't wait until Week 10.

## The problem statement

> A dental support organization operates 40+ offices. The clinical system stores data in a
> highly normalized, coded structure optimized for the chair, not for reporting. Leadership
> needs production, collections, provider utilization, and no-show analysis across offices —
> and needs to trust the numbers.
>
> Build the pipeline that gets from one to the other.

That's the req's job description, restated as an engineering problem. Which is the point.

## Architecture

```
   SOURCE  (Postgres — normalized, Clarity-shaped)
   patients · providers · offices · appointments · encounter_procedures
   claims · claim_lines · payments · zc_appt_status · patient_updates
        |
        |  watermarked incremental extract, idempotent, run-logged
        v
   BRONZE  (Delta) — raw, append-only, never edited
        |            + _ingested_at, _source_file, _load_run_id
        |
        v  PySpark: explicit schemas, decode ZC_ codes, trim, dedupe, conform keys
   SILVER  (Delta) — one row per real-world entity, typed and clean
        |
        v  PySpark: Kimball star, SCD2 via Delta MERGE
    GOLD   dim_date · dim_patient(SCD2) · dim_provider(SCD2) · dim_office
           dim_procedure · dim_insurance_plan
           fact_appointment · fact_procedure · fact_payment
        |
        +-- DATA QUALITY   rules per layer, severities, dq_results history, anomaly checks
        +-- ORCHESTRATION  Airflow DAG: scheduled, backfillable, restartable, alerting
        +-- STREAMING      Kafka check-in events -> Structured Streaming -> bronze
        +-- ML SUPPORT     feature pipeline -> MLflow -> daily batch scoring -> drift monitor
        +-- LINEAGE        source->target map, ownership, downstream impact
```

Every box maps to a Fabric component — see
[`../weeks/week07_fabric_azure_lakehouse/fabric_map.md`](../weeks/week07_fabric_azure_lakehouse/fabric_map.md).

## Data

Either:

- **`python -m dentalpipe.generate`** — synthetic, Clarity-shaped, deliberately dirty, offline
- **Synthea** — public synthetic healthcare records, if you want a reproducible portfolio piece
- **Olist + the Kaggle no-show set** — if you'd rather use well-known public data

See [`../reference/datasets.md`](../reference/datasets.md). Whichever you pick, the
architecture is identical.

**Never real PDS data.** Not a sample, not "anonymized," not "just to test."

## Build order

| After week | Deliverable |
|---|---|
| 2 | `ingest.py` — incremental, idempotent load into bronze, with a run log |
| 3 | `star_schema.sql` — your own design, plus the SCD2 loader |
| 4 | the same load in SQL: staging → dedupe → MERGE → facts |
| 5 | bronze → silver → gold in PySpark and Delta |
| 6 | one job deliberately tuned, with before/after numbers written down |
| 7 | `ARCHITECTURE.md` with the Fabric mapping; the pipeline running in a Fabric trial |
| 8 | the Airflow DAG with quality gates; `dq_results` history |
| 9 | Kafka → streaming bronze; no-show model with MLflow and a scoring DAG |
| 10 | polished README, diagram, tests green, story rehearsed |

## Definition of done

Not "it runs." These:

- [ ] **Idempotent.** Run the whole pipeline twice; gold is byte-identical. *Show this.*
- [ ] **Backfillable.** Re-run a single historical day and only that day changes.
- [ ] **Validated.** Quality rules run at each layer; ERROR stops the pipeline; results are
      stored with history.
- [ ] **Observable.** `etl_run_log` answers "did it run, how long, how many rows, was that
      normal?" without opening a log file.
- [ ] **Restartable.** Kill it mid-run. Restart. No duplicates, no gaps.
- [ ] **Tested.** `pytest` green. Transformations have unit tests with fixture data.
- [ ] **Documented.** A stranger can run it, and can find out *why* you built it that way.
- [ ] **Versioned.** Meaningful commit history. No data, no credentials, ever.
- [ ] **Explained.** You can whiteboard it from memory and defend every decision.

The last one is the only one that gets you hired.

## The questions you must be able to answer about it

Assume every one of these gets asked:

1. What's the grain of each fact table, and why that grain?
2. Why SCD2 on patient, and what breaks if you use Type 1?
3. What happens if a source file arrives twice?
4. What happens if the load fails halfway through?
5. How do you know the data is right?
6. How would you find out that yesterday's production number is wrong?
7. What would you change at 100× the volume?
8. What did you get wrong the first time, and how did you find out?

**Question 8 is the one people flub.** Have a real answer — a genuine bug you shipped and
caught. "My first SCD2 loader wasn't idempotent; a second run opened duplicate current rows
because I was comparing a string to an integer. I caught it by adding a unique index on
`(business_key) WHERE is_current`, which now fails loudly instead of silently corrupting the
dimension." That answer is worth more than a perfect project, because it's what the work
actually feels like.

## Stretch goals

Only after the definition of done is met:

- **dbt** for the gold layer — extremely common in modern shops, and its tests are free data
  quality
- **Great Expectations** suites instead of the hand-rolled rule engine
- **Terraform** for the infrastructure
- **CI** that runs tests and lint on every push (`.github/workflows/ci.yml` is started for you)
- **Data contracts** — a schema the source commits to, validated on ingest
- **Power BI** on the gold star schema in Direct Lake mode
