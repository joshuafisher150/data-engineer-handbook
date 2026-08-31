# Component map: local stack → Fabric → Azure → AWS

Keep this next to your architecture diagram. The point isn't the trivia — it's that when
someone at PDS says "Dataflow Gen2" you know what it does, and when you describe your
capstone you can describe it in *their* vocabulary instead of making them translate.

| What you build locally | Microsoft Fabric | Azure (non-Fabric) | AWS |
|---|---|---|---|
| Local Delta/Parquet files | **OneLake** | ADLS Gen2 | S3 |
| PySpark script | **Fabric Notebook** (Spark) | Azure Databricks / Synapse Spark | EMR / Glue Spark |
| Delta Lake tables | **Lakehouse tables** (Delta) | Delta on Databricks | Delta / Iceberg on S3 |
| Postgres `gold` schema | **Warehouse** (T-SQL) | Azure Synapse SQL / Azure SQL | Redshift |
| Airflow DAG | **Data Factory pipeline** | Azure Data Factory / Airflow on AKS | MWAA / Step Functions |
| Python cleaning script | **Dataflow Gen2** (low-code) or a notebook | Mapping Data Flows | Glue Studio |
| SSIS package | **pipeline + notebook** (the migration target) | ADF + SSIS IR (lift-and-shift) | Glue |
| Kafka topic | **Eventstream** (Real-Time Intelligence) | **Event Hubs** (Kafka-compatible endpoint) | Kinesis / MSK |
| Spark Structured Streaming | **Eventstream → Eventhouse**, or a streaming notebook | Databricks Structured Streaming | Kinesis Analytics |
| MLflow tracking | **Fabric ML experiments** (MLflow built in) | Azure ML | SageMaker |
| Great Expectations checks | notebook checks, **Data Activator** alerts | Azure ML / custom | Deequ / Glue Data Quality |
| `etl_run_log` table | **Monitoring hub** + your own log table | Log Analytics | CloudWatch |
| Data lineage doc | **workspace lineage view** + **Purview** | Purview | Glue Data Catalog |
| Power BI / a report | **Power BI with Direct Lake** | Power BI import/DirectQuery | QuickSight |
| `git push` | **workspace Git integration** + deployment pipelines | ADF Git integration | CodeCommit |
| Postgres source DB | **Mirroring** (near-real-time replica in OneLake) | ADF copy / Data Sync | DMS |
| Docker Compose | (n/a — Fabric is SaaS) | AKS / Container Apps | ECS / EKS |

## The four sentences that do the most work in an interview

> **"My bronze/silver/gold Delta layers map directly onto a Fabric Lakehouse, because
> OneLake stores Delta natively — the medallion structure is the same, only the storage
> path changes."**

> **"I orchestrated with Airflow locally; in Fabric that's a Data Factory pipeline, and the
> concepts carry over — dependencies, parameters, schedules, retries, and backfills."**

> **"For gold I'd consider a Fabric Warehouse rather than a Lakehouse, because the team's
> existing skill set is T-SQL and Warehouse gives you full DML and multi-table transactions
> — the Lakehouse SQL endpoint is read-only."**

> **"Since the gold layer is a star schema, it's well suited to Direct Lake — Power BI reads
> the Delta files in OneLake directly, so there's no import refresh, though I'd watch for
> fallback to DirectQuery."**

## Epic in this picture

If PDS runs Epic with Clarity on SQL Server, the likely modern shape is:

```
Chronicles (Epic operational DB)
      | Epic's own nightly Clarity ETL
      v
Clarity  (SQL Server, normalized)  --and/or--  Caboodle (SQL Server, dimensional)
      |
      |  Fabric MIRRORING, or a Data Factory copy activity
      |  via an on-premises data gateway
      v
OneLake bronze  (Delta)
      |
      v  Spark notebooks: clean, conform, apply PDS's business rules
   silver
      |
      v  the PDS-specific star schemas -- Epic data conformed with payroll,
   gold     scheduling, finance, and vendor feeds
      |
      v
Power BI (Direct Lake)
```

**Ask internally which parts of this are real.** It's a specific, informed question, it
signals you've thought about their actual architecture, and the answer tells you exactly what
to emphasize in the interview. See `INTERNAL_PLAYBOOK.md` §6.
