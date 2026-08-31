# Data Intelligence Fast Track

A 10-week, self-paced plan to take a working **business/data analyst** to a hire-ready
**Engineer I, Business Analytics and Data Intelligence** — built specifically around the
PDS Health req (#110274) and its stack: SQL Server / Epic Clarity & Caboodle, Microsoft
Fabric, Python + PySpark, orchestration, data quality, streaming, and MLOps.

> **Compliance first, before anything else.**
> Everything in this repo runs on **synthetic data generated locally**. Do not copy real
> patient, claim, provider, or production data out of PDS systems into this repo, your
> personal laptop, a personal cloud account, or any AI tool. That is a HIPAA problem and a
> termination problem, and it will end a promotion conversation instantly. The generator in
> `src/dentalpipe/generate.py` produces realistically *shaped* dental data so you never need to.
> When you want to talk about real internal work in an interview, describe the **problem and
> the approach**, not the data.

---

## 1. Read the req honestly

The posting lists a required stack and a preferred stack. They are not weighted equally, and
almost nobody hired into an Engineer I role has all of the preferred list. Here is the actual
shape of the bar:

| Req line | What it really means | Where you stand |
|---|---|---|
| "Proficiency in SQL" | Window functions, set logic, performance, `MERGE`, incremental loads | **Strength.** Your analyst background is the reason you're a credible candidate. |
| "Proficiency in Python" | Read/write files & APIs, pandas, write a testable module, not a notebook blob | **The gap.** This is what the plan spends the most time on. |
| "Proficiency in Scala" | Almost certainly aspirational boilerplate. Spark shops list it; Engineer I's rarely write it. | **Low priority.** Week 6 gets you to "can read it, can explain why Spark is JVM-native." |
| "2+ yrs database dev, OLTP + DW + Dimensional" | Star schemas, grain, SCD, normalized vs denormalized | **Fast win.** You've *consumed* these models; you now need to *build* them. |
| "Build pipeline flow… apply complex business logic" | Incremental, idempotent, restartable ELT | Learnable in ~3 weeks with the right reps. |
| "Diagnose and fix data pipelines / quality / accessibility" | Debugging is the day job | Underrated. Week 8 is built around this. |
| "Data validation rules, monitoring, lineage" | Great Expectations / dbt tests / Fabric lineage | Directly buildable, and a great portfolio piece. |
| Preferred: Epic Clarity/Caboodle | Epic's reporting layer: Clarity = normalized SQL Server, Caboodle = Kimball dimensional | **Highest-leverage preferred item.** See `reference/epic_clarity_caboodle.md`. |
| Preferred: Microsoft Fabric | OneLake, Lakehouse, Data Factory, Notebooks, Direct Lake | Tells you the whole shop is **Azure/Microsoft**, not AWS. Plan accordingly. |
| Preferred: SSIS | Legacy ETL you'll be asked to read, fix, and eventually migrate | Learn to *read* packages and articulate the migration path. |
| Preferred: Kafka, MLOps, Dagster/Airflow, observability, AI copilots | Wish list. One credible demo each is plenty. | Weeks 8–9 give you exactly that. |

**Effort allocation.** If you optimize for the offer rather than for completeness:

```
Python for data integration      ~40%   <- the actual gap, explicitly required
Dimensional modeling + DW/OLTP   ~20%   <- explicitly required, fast for you
Pipelines, orchestration, DQ     ~20%   <- the job's day-to-day responsibilities
Lakehouse / Fabric / PySpark     ~15%   <- preferred, and where PDS is heading
Kafka / MLOps / Scala             ~5%   <- one demo + a good paragraph each
```

Full breakdown in [`ROLE_ANALYSIS.md`](ROLE_ANALYSIS.md).

---

## 2. Your unfair advantage

You already work at PDS. For an Engineer I req, that is worth more than any certificate on
this list. External candidates have to learn dental revenue cycle, PDS's office structure,
what a "production vs collections" argument is about, and who owns which report. You know it.

The plan therefore runs on **two tracks in parallel**:

- **Track A — Technical (this repo).** 10 weeks of Python → pipelines → lakehouse.
- **Track B — Internal (`INTERNAL_PLAYBOOK.md`).** Getting in front of the hiring manager,
  the Data Warehouse Product Owner, and the Sr Engineer *before* you formally apply;
  finding a real internal problem to solve; converting your analyst work into engineering
  evidence.

Track B is not optional and it is not fluff. Run it from week 0. An internal referral plus a
"here's a pipeline I built" conversation beats a perfect resume from outside.

---

## 3. The 10-week schedule

Designed for **10–12 hours/week** alongside a full-time job (~110 hours total). Roughly
2 weekday evenings (1.5–2h each) plus one 4–5 hour weekend block.

| Week | Focus | You can... | Deliverable |
|---|---|---|---|
| **0** | [Setup & recon](weeks/week00_setup_and_recon/) | Run Python, git, Docker; know who to talk to internally | Working env + 3 internal conversations booked |
| **1** | [Python foundations for SQL people](weeks/week01_python_foundations/) | Write functions, comprehensions, handle files/errors, run `pytest` | Green test suite, no notebooks |
| **2** | [pandas & data integration](weeks/week02_pandas_integration/) | Pull from SQL/CSV/Excel/JSON/REST, clean, join, load idempotently | A rerunnable ingest script |
| **3** | [Dimensional modeling](weeks/week03_dimensional_modeling/) | Design a star schema, pick grain, implement SCD1/SCD2 | Dental star schema + SCD2 loader |
| **4** | [SQL engineering & SSIS](weeks/week04_sql_engineering_ssis/) | `MERGE`, CDC, indexes, read execution plans, read an SSIS package | Incremental load + SSIS→Fabric migration memo |
| **5** | [PySpark foundations](weeks/week05_pyspark_foundations/) | DataFrame API, joins, windows, Delta, medallion layers | Bronze→Silver→Gold in Spark |
| **6** | [PySpark tuning + Scala](weeks/week06_pyspark_tuning_scala/) | Diagnose skew, broadcast, partitioning; read Scala Spark | Tuned job + Scala translation |
| **7** | [Fabric & Azure lakehouse](weeks/week07_fabric_azure_lakehouse/) | Map every local component to OneLake/Lakehouse/Data Factory | Architecture doc in Fabric terms |
| **8** | [Orchestration & data quality](weeks/week08_orchestration_quality/) | Airflow DAGs, backfills, idempotency, validation rules, lineage | Orchestrated + validated pipeline |
| **9** | [Streaming & MLOps](weeks/week09_streaming_mlops/) | Kafka producer/consumer, Structured Streaming, MLflow, drift | Streaming ingest + tracked model |
| **10** | [Capstone & interview](weeks/week10_capstone_interview/) | Tell the whole story in 3 minutes | Polished capstone + interview reps |

### If you only have 3 weeks

The req closes when it closes. Minimum viable path, in priority order:

1. **Week 1 + Week 2** in full (Python is non-negotiable — it's a *required* line).
2. **Week 3**, compressed to the reading + the star schema design (skip SCD2 implementation).
3. **Week 8's data quality section only** — validation rules are an explicit responsibility bullet.
4. Skim `reference/sql_to_python_pandas_pyspark.md` until you can translate on sight.
5. Run `INTERNAL_PLAYBOOK.md` hard. In a 3-week window, the internal conversations matter
   more than week 5–9 content.

Everything else becomes "here's what I'm currently working through," which is a perfectly
good answer for an Engineer I.

---

## 4. The capstone

**Dental Practice Data Intelligence Platform** — see [`capstone/README.md`](capstone/README.md).

One project that exercises every responsibility bullet in the req:

```
Synthetic Clarity-shaped OLTP        (normalized: patients, appointments,
  (Postgres)                          encounters, procedures, claims, payments)
        |
        v  incremental extract, watermarked + idempotent
   BRONZE  raw Delta/Parquet landing
        |
        v  PySpark: typing, dedup, conformed keys
   SILVER  cleaned, modeled entities
        |
        v  PySpark: Kimball star (Caboodle-shaped)
    GOLD   fact_appointment, fact_claim_line, dim_patient (SCD2),
           dim_provider, dim_office, dim_date, dim_procedure
        |
        +--> Data quality rules + anomaly detection + lineage
        +--> Airflow DAG: scheduled, backfillable, restartable
        +--> Kafka: live appointment check-in events -> Structured Streaming
        +--> MLflow: no-show risk model, batch scoring DAG, drift monitor
```

Runs entirely locally via `docker compose`. Every component is documented with its
**Microsoft Fabric equivalent** so you can talk about it in PDS's actual vocabulary
(`reference/` and `weeks/week07_fabric_azure_lakehouse/fabric_map.md`).

Why this project: it is not a Kaggle notebook. It mirrors the exact architecture a dental
support organization running Epic actually operates, and it lets you answer "tell me about a
pipeline you built" with a real system instead of a tutorial.

---

## 5. How to use this repo

```bash
# 1. Set up (see SETUP.md for detail)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Get data -- either the built-in generator (offline, Clarity-shaped)...
python -m dentalpipe.generate --out data/raw --patients 5000 --seed 42

#    ...or a public dataset (see reference/datasets.md)
bash scripts/download_data.sh healthcare

# 3. Start the week you're on
cd weeks/week01_python_foundations && cat README.md

# 4. Work the exercises until the tests pass
pytest weeks/week01_python_foundations -v
```

Each week folder contains:

- `README.md` — objectives, the concepts, the drills, and a **checkpoint** you must be able
  to answer out loud before moving on
- `exercises.py` — stubs you fill in
- `test_exercises.py` — the spec, as tests. Red → green is your progress bar.

Track completion in [`PROGRESS.md`](PROGRESS.md).

> **`pytest` at the repo root will show a lot of red, and that is correct.** The week
> exercises are unimplemented stubs until you write them; the 21 tests under `tests/` (the
> shared package) should always be green. CI only runs `tests/`, so your repo doesn't sit
> red on GitHub for nine weeks.

### The single most useful file

[`reference/sql_to_python_pandas_pyspark.md`](reference/sql_to_python_pandas_pyspark.md) —
every SQL operation you already know, side by side with its pandas and PySpark equivalent.
As a SQL-fluent analyst, this converts existing knowledge into new syntax faster than any
tutorial will. Keep it open constantly for weeks 2–6.

---

## 6. Ground rules that actually matter

1. **No notebooks for the core work.** Notebooks are where analysts live and engineers
   debug. Write `.py` modules with functions and tests. The difference between "analyst who
   uses Python" and "engineer" is largely this.
2. **Everything reruns.** If running your script twice produces duplicate rows, it isn't a
   pipeline. Idempotency is the concept the interview will probe.
3. **Commit daily, small.** The req names source control explicitly. Your commit history is
   evidence.
4. **Write the "why" down.** Every capstone decision gets a line in `ARCHITECTURE.md`. The
   KSA list on the req is heavy on communication and simplifying complexity to leadership —
   that is a scored dimension, not filler.
5. **Ship something imperfect over planning something perfect.** Engineer I is hired on
   trajectory and reasoning, not mastery.

---

## Repo map

```
README.md                       This plan
ROLE_ANALYSIS.md                The req, decoded bullet by bullet, with a gap map
INTERNAL_PLAYBOOK.md            Track B: the internal-candidate strategy
INTERVIEW_PREP.md               Behavioral, technical, and the narrative
SETUP.md                        Chromebook/Linux setup, GitHub, VS Code, Docker
PROGRESS.md                     Checklist tracker

weeks/                          Week 0-10 curriculum
  weekNN_*/README.md              concepts, drills, daily plan, checkpoint
  weekNN_*/exercises.py           stubs you fill in
  weekNN_*/test_exercises.py      the spec, as tests
solutions/                      Reference solutions (weeks 1-2) -- try first

src/dentalpipe/
  generate.py                   synthetic Clarity-shaped dental data generator
  quality.py                    data quality rule engine + anomaly detection
  config.py                     paths and constants
tests/                          Tests for the shared package; CI runs these

capstone/README.md              Capstone spec and definition of done
capstone/ARCHITECTURE.md        Template for the doc you'll screen-share

reference/
  sql_to_python_pandas_pyspark.md   the Rosetta stone -- start here
  epic_clarity_caboodle.md          Epic data model primer
  datasets.md                       public datasets, and which to use when
  glossary.md                       vocabulary
  resources.md                      books, courses, certs worth the time

scripts/download_data.sh        Fetch the Kaggle datasets
docker-compose.yml              Postgres, Kafka, MinIO, MLflow (profiled)
Makefile                        make setup / data / test / up / down
make_own_repo.sh                Split this folder into its own git repo
.github/workflows/ci.yml        Tests + lint on every push
```
