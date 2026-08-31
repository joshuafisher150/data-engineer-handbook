"""A complete, annotated Airflow DAG for the dental medallion pipeline.

Read this, then write your own. The comments are the lesson -- the mechanics of Airflow
are easy, and the judgment calls are what get asked about.

Run it:
    export AIRFLOW_HOME=~/airflow
    airflow standalone
    cp this file to $AIRFLOW_HOME/dags/
"""

from __future__ import annotations

import logging
from datetime import timedelta

import pendulum
from airflow.decorators import dag, task
from airflow.exceptions import AirflowFailException
from airflow.operators.empty import EmptyOperator

log = logging.getLogger(__name__)

DEFAULT_ARGS = {
    "owner": "data-engineering",
    "retries": 2,
    # Exponential backoff: a transient network blip resolves in seconds; a source system
    # that is down for maintenance does not. Backing off avoids hammering it.
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "max_retry_delay": timedelta(minutes=30),
    "email_on_failure": False,  # wire to your real alerting instead
}


@dag(
    dag_id="dental_daily_medallion",
    description="Bronze -> Silver -> Gold for the dental warehouse, with quality gates",
    default_args=DEFAULT_ARGS,
    # 2am local, after the source system's own nightly ETL has finished. Know what you
    # are waiting for -- scheduling before your upstream finishes is a classic own goal.
    schedule="0 2 * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Los_Angeles"),
    # catchup=False means turning the DAG on does not immediately queue every run since
    # start_date. Set it True deliberately when you actually want a backfill.
    catchup=False,
    # One run at a time. Concurrent runs writing the same partitions corrupt each other.
    max_active_runs=1,
    # A run that hangs forever is worse than one that fails -- it never alerts.
    dagrun_timeout=timedelta(hours=3),
    tags=["dental", "medallion", "daily"],
)
def dental_daily_medallion():
    start = EmptyOperator(task_id="start")

    # ---------------------------------------------------------------- BRONZE
    @task
    def extract_to_bronze(data_interval_start=None, data_interval_end=None) -> dict:
        """Extract the source slice for THIS RUN'S period and land it raw.

        Note the parameters: Airflow injects the run's own interval. We never call
        date.today(). That is what makes a backfill of March actually process March
        instead of re-processing today three hundred times over.
        """
        log.info("Extracting %s to %s", data_interval_start, data_interval_end)

        # rows = source.read(where=f"updated_at >= {data_interval_start} "
        #                          f"AND updated_at < {data_interval_end}")
        # write_delta(rows, BRONZE / "appointments", mode="overwrite",
        #             partition=data_interval_start.date())
        #
        # Idempotency strategy here is delete-insert by partition: overwriting THIS
        # partition means a retry or a backfill produces the same result as a first run.
        # Plain append would duplicate on every retry.

        rows_read = 12_345  # replace with the real count
        return {"rows_read": rows_read, "partition": str(data_interval_start.date())}

    @task
    def validate_bronze(meta: dict) -> dict:
        """Gate 1: is the raw landing plausible at all?

        Cheap checks, early. Catching an empty source file here saves an hour of
        downstream compute and stops you publishing an empty gold table.
        """
        # from dentalpipe.quality import Rule, run_rules, has_blocking_failures
        if meta["rows_read"] == 0:
            # AirflowFailException fails the task WITHOUT retrying -- retrying an empty
            # source just wastes 30 minutes. Reserve retries for transient failures.
            raise AirflowFailException(
                f"Bronze extract for {meta['partition']} returned 0 rows. "
                f"Check whether the source ETL finished."
            )
        return meta

    # ---------------------------------------------------------------- SILVER
    @task
    def transform_to_silver(meta: dict) -> dict:
        """Type, clean, decode, deduplicate, conform.

        In reality this triggers a Spark job rather than doing the work in-process.
        Airflow orchestrates; it does not process. Pulling 10M rows into the scheduler
        is the single most common Airflow anti-pattern.
        """
        log.info("Silver transform for partition %s", meta["partition"])
        return {**meta, "rows_silver": meta["rows_read"] - 12}

    @task
    def validate_silver(meta: dict) -> dict:
        """Gate 2: the real quality rules.

        Referential integrity, valid code sets, ranges, no duplicate business keys.
        ERROR-severity failures stop the pipeline here rather than corrupting gold.
        """
        return meta

    # ------------------------------------------------------------------ GOLD
    @task
    def load_dimensions(meta: dict) -> dict:
        """SCD2 MERGE into the dimensions.

        Dimensions BEFORE facts, always -- a fact needs its dimension keys to exist, or
        every row lands on the -1 unknown member and the load looks fine while being
        useless.
        """
        return meta

    @task
    def load_facts(meta: dict) -> dict:
        """Load facts, resolving dimension keys. Unmatched -> -1, never dropped."""
        return meta

    @task
    def validate_gold(meta: dict) -> dict:
        """Gate 3: the checks that protect the numbers people actually look at.

        - exactly one is_current row per SCD2 business key
        - no overlapping SCD2 validity windows
        - unresolved (-1) dimension keys below threshold, and not RISING
        - production totals reconcile from gold back to bronze
        """
        return meta

    @task
    def detect_anomalies(meta: dict) -> dict:
        """Statistical checks against the trailing baseline.

        WARN, not ERROR: an unusual row count is a reason to look, not a reason to
        withhold the data. Compare like-for-like -- this Monday against prior Mondays,
        not against a flat 30-day mean, because a dental office is closed on Sunday and
        the weekly seasonality would swamp any real signal.
        """
        # from dentalpipe.quality import anomaly_check
        # is_anom, z = anomaly_check(today_count, same_weekday_history, z_threshold=3.0)
        return meta

    @task
    def publish_run_log(meta: dict) -> None:
        """Write the run summary to etl_run_log.

        This is what makes "did last night's load work, and was it normal?" answerable
        without reading logs -- and it is the history that feeds detect_anomalies.
        """
        log.info("Run complete: %s", meta)

    @task(trigger_rule="one_failed", retries=0)
    def alert_on_failure() -> None:
        """Runs only if something upstream failed.

        trigger_rule is the mechanism worth knowing: "all_success" is the default,
        "one_failed" makes a notification task, "all_done" makes a cleanup task that
        runs either way.
        """
        log.error("dental_daily_medallion failed -- notifying #data-engineering")

    end = EmptyOperator(task_id="end", trigger_rule="none_failed_min_one_success")

    # ------------------------------------------------------- dependency graph
    bronze = extract_to_bronze()
    bronze_ok = validate_bronze(bronze)
    silver = transform_to_silver(bronze_ok)
    silver_ok = validate_silver(silver)
    dims = load_dimensions(silver_ok)
    facts = load_facts(dims)          # facts depend on dims: order is not optional
    gold_ok = validate_gold(facts)
    anomalies = detect_anomalies(gold_ok)
    logged = publish_run_log(anomalies)

    start >> bronze
    logged >> end
    [bronze_ok, silver_ok, gold_ok] >> alert_on_failure()


dental_daily_medallion()
