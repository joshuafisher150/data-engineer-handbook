# Week 3 — Dimensional Modeling

**Goal:** design and build a star schema, pick a grain deliberately, and implement Type 1
and Type 2 slowly changing dimensions. **Time: ~11 hours.**

This week is your fastest win. The req requires *"OLTP and Data Warehouse and Dimensional"*
and you've spent years querying dimensional models — you just haven't built one. Going from
consumer to builder is a much shorter trip than learning Spark.

## Concepts

### OLTP vs. the warehouse

| | OLTP (Chronicles, an app database) | Warehouse (Caboodle, a mart) |
|---|---|---|
| Optimized for | writing one record fast | reading millions of rows |
| Shape | normalized, 3NF, many narrow tables | dimensional, few wide tables |
| Redundancy | minimized | deliberate, for query speed |
| History | current state; the past is overwritten | history preserved on purpose |
| Query | "give me this patient's chart" | "production by office by month" |

Being able to explain *why* they differ — not just that they do — is the answer they want.
The short version: normalization optimizes writes and integrity; denormalization optimizes
reads and comprehensibility. A warehouse is read-heavy and needs to be understandable by
analysts, so it trades storage for both.

### Facts and dimensions

- **Fact** = a measurement of a business event. Numeric, additive, many rows.
  *An appointment happened. A procedure was performed. A payment was received.*
- **Dimension** = the context of that event. Textual, descriptive, fewer rows.
  *Which patient, which provider, which office, which day, which procedure.*

The test: **can you sum it?** If yes it's probably a fact; if you'd group *by* it, it's a
dimension.

### Grain — the most important decision

**Grain is what one row of the fact table means.** Declare it in a sentence before you write
any code, and write that sentence in your documentation.

> "One row per procedure per appointment."

Get this wrong and everything downstream is wrong. Common dental examples:

| Fact table | Grain | Why |
|---|---|---|
| `fact_appointment` | one row per appointment | scheduling, no-show, utilization metrics |
| `fact_procedure` | one row per procedure line per appointment | production, CDT-code analysis |
| `fact_claim_line` | one row per claim line | billed/allowed/adjustment/payer split |
| `fact_payment` | one row per payment transaction | collections, and it's a different *date* than production |

Note that production and collections live in different fact tables at different grains with
different dates. That is exactly why the two get confused, and being able to explain it is a
strong domain answer.

### Fact types

- **Transactional** — one row per event. Most facts.
- **Periodic snapshot** — one row per entity per period. *Patient balance at month end.*
- **Accumulating snapshot** — one row per process instance, updated as it progresses.
  *Treatment plan: created → presented → accepted → completed*, with a date column per
  milestone. Genuinely useful in dental for case acceptance.

Additivity is worth knowing: `production_amt` is fully additive; a *rate* is non-additive
(you can't sum no-show rates — you sum numerator and denominator and divide); a balance is
semi-additive (sums across offices, not across time).

### Surrogate keys

Dimensions get a meaningless integer primary key (`patient_key`), separate from the source's
business key (`pat_id`). Why bother?

1. **History.** The same patient at two points in time needs two rows, and therefore two
   keys. This is the whole basis of SCD2.
2. **Source independence.** If a system migration renumbers patients, or you merge two
   source systems with overlapping IDs, the warehouse doesn't shatter.
3. **Performance.** Integer joins beat compound string joins.
4. **Unknown members.** A fact whose patient can't be resolved points at key `-1` instead of
   being dropped or nulled — the row count still reconciles and the problem stays visible.

This is precisely Caboodle's `_Key` vs `DurableKey` distinction.

### Slowly changing dimensions

A patient moves from Irvine to Austin. What happens to last year's appointments?

| Type | Behavior | Use when |
|---|---|---|
| **Type 0** | never changes | date of birth, original signup date |
| **Type 1** | overwrite; history lost | correcting a typo — the old value was simply wrong |
| **Type 2** | new row, old row closed out | you need point-in-time truth |
| **Type 3** | add a "previous value" column | you only ever need current-vs-prior |
| **Type 6** | 1+2+3 combined | you need both "as was" and "as is" on one row |

**Type 2 is the one to master.** Mechanically:

```
patient_key  pat_id  city     effective_date  end_date     is_current
1            100     Irvine   2023-01-01      2026-03-14   false
2            100     Austin   2026-03-15      9999-12-31   true
```

- Facts join on `patient_key`, so an appointment from 2024 forever points at the Irvine row.
- `is_current = true` gives you the "as is" view.
- `9999-12-31` rather than NULL as the open end date makes `BETWEEN` range queries work
  without special-casing. (Some shops prefer NULL. Have a preference and a reason.)
- The closed row's `end_date` should be the day *before* the new row's `effective_date`, or
  you'll double-count in a `BETWEEN`.

**The question you will be asked:** *"A patient's address changes. Walk me through what
happens in your dimension."* Practice saying this out loud until it's fluent.

### Date dimension

Every warehouse has one, pre-populated for decades. It lets you say "fiscal quarter" or
"is_business_day" or "week of year" without date math in every query, and it gives you a
place to encode *your organization's* calendar — fiscal periods, holidays, which days
offices are open.

Build one. It's an hour, and every warehouse has one, so it's expected knowledge.

### Star vs. snowflake

Star = dimensions joined directly to the fact, denormalized. Snowflake = dimensions
normalized into sub-dimensions.

Prefer star. It's fewer joins, faster, and comprehensible to analysts. Snowflake only when a
dimension is genuinely huge or a sub-hierarchy is shared across many dimensions. Note that
Power BI and Fabric's Direct Lake mode are explicitly optimized for star schemas — relevant
given the target stack.

### Conformed dimensions

`dim_date`, `dim_provider`, and `dim_office` are shared across every fact table, with the
same keys and the same meaning. That's what makes cross-process analysis possible — you can
compare scheduling and revenue because both hang off the same `dim_office`.

When someone says "single source of truth," conformed dimensions are the mechanism.

## Build it

Design and build a dental star schema from the normalized source in `data/raw/` (or from the
Olist dataset — see `reference/datasets.md`).

**Dimensions:** `dim_date`, `dim_patient` (SCD2), `dim_provider` (SCD2),
`dim_office`, `dim_procedure`, `dim_insurance_plan`

**Facts:** `fact_appointment` (one row per appointment),
`fact_procedure` (one row per procedure line), `fact_payment` (one row per payment)

`star_schema.sql` in this folder has the DDL to study and adapt. Load it into Postgres
(`make up`) or DuckDB.

Then implement the SCD2 loader in Python, driven by `data/raw/patient_updates.csv` — which
exists precisely so you have real change history to process.

The algorithm:

1. Read the incoming batch of changed records.
2. Join to the current rows in the dimension (`is_current = true`) on the business key.
3. Compare the tracked attributes. Three outcomes:
   - **New business key** → insert with `effective_date` = change date, `end_date` =
     9999-12-31, `is_current` = true
   - **Tracked attribute changed** → close the existing row (`end_date` = change date − 1
     day, `is_current` = false) and insert a new current row
   - **Nothing changed** → do nothing. This is what makes the load idempotent.
4. Run it twice. The dimension must be identical. If a second run creates new rows, your
   comparison logic is wrong — usually a type mismatch (`"5"` vs `5`) or an unhandled null.

That last check is the exercise. Most people's first SCD2 implementation fails it.

## Daily plan

| Day | Time | Do |
|---|---|---|
| 1 | 90m | Concepts above. Write your grain statements down. |
| 2 | 90m | Design the schema on paper. Draw it. Defend every key. |
| 3 | 90m | Build `dim_date` and the simple Type 1 dimensions. |
| 4 | 90m | Build the fact tables. Watch the grain. |
| 5 | 4h | Implement the SCD2 loader. Prove it's idempotent. |

## Checkpoint

1. Define grain, and give the grain of three different fact tables.
2. Why surrogate keys instead of natural keys? Give three reasons.
3. Walk through what happens to a Type 2 dimension when a patient moves.
4. What's a conformed dimension and why does it matter?
5. Why is a rate non-additive, and how do you aggregate one correctly?
6. Connect it back: how does Caboodle's `DurableKey`/`_Key`/`IsCurrent` implement SCD2?

## Going deeper

- Kimball, *The Data Warehouse Toolkit* — the canonical text. Chapters 1–3 are enough for
  this role; the whole book is worth owning.
- The Kimball Group's published "dimensional modeling techniques" list — a free, compact
  reference to the patterns.
- Study `AdventureWorksDW`'s `DimProduct`: it has a real SCD2 implementation with
  `StartDate` / `EndDate` / `Status` you can read.
