# Week 7 — Microsoft Fabric and the Azure Lakehouse

**Goal:** be able to talk about PDS's actual platform in PDS's actual vocabulary.
**Time: ~11 hours.**

## Why this week matters more than its "preferred" label suggests

The req lists Microsoft Fabric under *preferred*. But read the whole posting together —
Fabric, SSIS, Epic Clarity/Caboodle (SQL Server), Bitbucket, "Cloud Data Platform" — and the
conclusion is unavoidable: **this is a Microsoft shop, and Fabric is where it's heading.**

That's the most actionable inference available from the posting. An external candidate with
five years of AWS Glue is arguably *less* prepared for this specific role than you are after
one focused week in Fabric.

**Do the free trial.** A Fabric trial capacity gives you a real Lakehouse, real Spark
notebooks, real pipelines, and Power BI. A few hours in it is the difference between "I've
read about Fabric" and "I've built a pipeline in Fabric." That sentence is worth the week.

## Concepts

### OneLake

One logical data lake per tenant. Microsoft's analogy is "OneDrive for data," and it's a
fair one — a single hierarchical namespace that every Fabric workload reads and writes.

The critical design decision: **everything is stored as Delta Parquet.** Spark, T-SQL, KQL,
and Power BI all read the *same* physical files. No copies, no format conversions, no
"which system has the real number" arguments.

That's the pitch, and it's genuinely the answer to the sprawl most enterprises have.

- **Shortcuts** virtualize external data — ADLS Gen2, S3, Google Cloud Storage — into
  OneLake without copying it. Think of a symlink for data.
- **Mirroring** continuously replicates an operational database (Azure SQL, SQL Server,
  Cosmos DB, Snowflake, PostgreSQL) into OneLake as Delta, near-real-time, without you
  writing an ETL job.

**Mirroring is the one to notice.** If PDS is landing Epic Clarity from SQL Server, mirroring
is the obvious modern answer to "how does Clarity data reach the lakehouse." Asking about it
internally is a genuinely well-informed question.

### Lakehouse vs. Warehouse

Fabric offers both, and knowing when to reach for which is exactly the kind of judgment an
Engineer I is being trained toward.

| | **Lakehouse** | **Warehouse** |
|---|---|---|
| Primary engine | Spark | T-SQL |
| Write with | Spark notebooks, pipelines, Dataflows | T-SQL (full `INSERT`/`UPDATE`/`DELETE`/`MERGE`) |
| SQL endpoint | read-only SQL analytics endpoint | full read/write |
| Handles | files *and* tables; unstructured welcome | tables only |
| Multi-table transactions | no | yes |
| Suits | data engineering, big data, ML, medallion bronze/silver | dimensional marts, teams whose skill is T-SQL |

Both store Delta in OneLake, and each can query the other. A very common pattern — and a
good one to describe: **bronze and silver in a Lakehouse (Spark), gold in a Warehouse
(T-SQL)**, because the analysts and the existing SSIS-era skill set are T-SQL-native.

### Data Factory in Fabric

- **Pipelines** — the orchestrator. Activities, dependencies, parameters, schedules,
  triggers. This is Azure Data Factory's engine, and conceptually an Airflow DAG.
- **Dataflows Gen2** — Power Query (M) transformations, low-code. The natural landing spot
  for analysts and for simple SSIS data flows.
- **Copy activity** — high-throughput movement, with an on-premises data gateway for
  on-prem sources like a SQL Server hosting Clarity.

### Notebooks

PySpark, Scala, Spark SQL, and R against the Lakehouse. Everything from Weeks 5–6 applies
directly — this is where your PySpark actually runs at PDS.

### Direct Lake

The feature worth understanding properly, because it's genuinely novel and it's the reason
Fabric exists as a product.

Power BI historically had two modes:

- **Import** — copy data into the semantic model. Fast queries, stale data, big refreshes.
- **DirectQuery** — query the source live. Fresh data, slow queries.

**Direct Lake** reads the Delta files in OneLake *directly* into the Power BI engine. Import
speed with DirectQuery freshness, no refresh job.

The catch, and knowing it shows you've actually used it: Direct Lake **falls back** to
DirectQuery when it can't handle something (certain data types, exceeding capacity guardrails,
views with unsupported constructs), and performance drops off a cliff without an obvious
error. It also strongly prefers a **star schema** — which ties straight back to Week 3.

As a current analyst, this is the part of Fabric you can speak to with the most authority.
Use that.

### Capacity and cost

Fabric is billed on **capacity units** (F2, F4, F8 … F2048), shared across every workload in
the tenant. Two ideas to know:

- **Smoothing and bursting** — a short spike borrows future capacity rather than failing.
- **Throttling** — sustained overuse degrades and eventually rejects operations.

Practical consequence: a badly written Spark job doesn't just run slowly, it **degrades the
Power BI reports the executives are looking at**, because they share the capacity. That's a
real operational concern and an unusually mature thing for a junior candidate to raise.

### Git integration and deployment

Fabric workspaces connect to **Azure DevOps or GitHub**, and items serialize to files you can
review in a PR. **Deployment pipelines** promote dev → test → prod.

This is the req's *"source control (Bitbucket/Git/GitHub), and software development life
cycle"* bullet, in Fabric. Connect the two out loud in the interview.

### Governance

**Microsoft Purview** handles cataloging, lineage, sensitivity labels, and data loss
prevention across Fabric. That maps to the req's *"data lineage tracking"* — Fabric shows
item-to-item lineage natively in the workspace, and Purview extends it across the estate.

In healthcare this isn't optional. Sensitivity labels on PHI-adjacent datasets are how you
answer "who can see this."

## Do this week

1. **Sign up for a Fabric trial** (60 days) with a work or personal Microsoft account.
2. Create a workspace and a Lakehouse.
3. Upload `data/raw/` (or your Kaggle dataset) into `Files/`.
4. In a notebook, run your Week 5 medallion pipeline: bronze → silver → gold.
5. Build a Data Factory pipeline that orchestrates the notebook on a schedule.
6. Create a Warehouse, and query the Lakehouse tables from it via the SQL endpoint.
7. Build a small Power BI report on the gold star schema in Direct Lake mode.
8. Connect the workspace to your GitHub repo and commit an item.
9. Write `capstone/ARCHITECTURE.md`: your local stack, with each component's Fabric
   equivalent. See [`fabric_map.md`](fabric_map.md) for the mapping.

Step 9 is the deliverable. It's what you screen-share.

## Checkpoint

1. What is OneLake and why does "everything is Delta" matter?
2. Lakehouse vs Warehouse — when do you pick each?
3. Explain Direct Lake, and name its failure mode.
4. What are shortcuts and mirroring, and when would you use each?
5. How does Fabric handle source control and dev/test/prod promotion?
6. Why does a badly-written Spark job affect someone else's Power BI report?
