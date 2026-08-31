"""A small, real data-quality rule engine.

The req asks for:

    "Develop and implement data validation rules, monitor systems, and data lineage
     tracking to ensure data accuracy, consistency, and reliability."

...and lists "data observability tools and anomaly detection frameworks" as preferred.
Most Engineer I candidates have nothing to say here. Having built even a small rule
engine -- and being able to explain *why* it is shaped this way -- is disproportionate
signal.

Design decisions worth being able to defend out loud:

1. **Rules are data, not code.** A rule is a declarative object, so a non-engineer can
   read the catalog and rules can be stored/configured rather than buried in scripts.
   This is what Great Expectations, dbt tests, and Soda all do underneath.
2. **Severity, not pass/fail.** ``ERROR`` should stop a pipeline; ``WARN`` should be
   visible but not block the business at 6am. Conflating the two is why teams start
   ignoring alerts.
3. **Every result carries a count and a sample.** "Failed" is useless at 3am. "412 rows
   failed, here are 5 of them" is actionable.
4. **Thresholds can be relative.** A hard row-count minimum breaks every holiday. A
   deviation from a rolling baseline is what anomaly detection actually means -- and it
   is where the req's "probability and statistical inference" line pays off.

Usage
-----
    import pandas as pd
    from dentalpipe.quality import Rule, Severity, run_rules, format_report

    df = pd.read_csv("data/raw/appointments.csv")
    rules = [
        Rule.not_null("appointment_id"),
        Rule.unique("appointment_id"),
        Rule.in_set("appt_status_c", {1, 2, 3, 4, 5, 6}),
    ]
    results = run_rules(df, rules, dataset="appointments")
    print(format_report(results))
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

try:  # pandas is optional so this module can be imported before Week 2's install
    import pandas as pd
except ImportError:  # pragma: no cover
    pd = None  # type: ignore[assignment]


class Severity(str, Enum):
    ERROR = "ERROR"  # fail the pipeline run
    WARN = "WARN"  # record and alert, but let the load complete


@dataclass
class Rule:
    """A single declarative check against one dataset."""

    name: str
    column: str | None
    severity: Severity
    description: str
    # Returns a boolean Series that is True for rows that VIOLATE the rule.
    predicate: Callable[[Any], Any]
    params: dict = field(default_factory=dict)

    # ---- constructors for the common checks --------------------------------------

    @classmethod
    def not_null(cls, column: str, severity: Severity = Severity.ERROR) -> Rule:
        return cls(
            name=f"not_null::{column}",
            column=column,
            severity=severity,
            description=f"{column} must not be null or blank",
            predicate=lambda df: (
                df[column].isna() | (df[column].astype("string").str.strip() == "")
            ),
        )

    @classmethod
    def unique(cls, column: str, severity: Severity = Severity.ERROR) -> Rule:
        return cls(
            name=f"unique::{column}",
            column=column,
            severity=severity,
            description=f"{column} must be unique",
            predicate=lambda df: df[column].duplicated(keep=False),
        )

    @classmethod
    def in_set(cls, column: str, allowed: set, severity: Severity = Severity.ERROR) -> Rule:
        return cls(
            name=f"in_set::{column}",
            column=column,
            severity=severity,
            description=f"{column} must be one of {sorted(allowed)}",
            predicate=lambda df: ~df[column].isin(allowed) & df[column].notna(),
            params={"allowed": sorted(allowed)},
        )

    @classmethod
    def between(
        cls,
        column: str,
        low: float,
        high: float,
        severity: Severity = Severity.ERROR,
    ) -> Rule:
        return cls(
            name=f"between::{column}",
            column=column,
            severity=severity,
            description=f"{column} must be between {low} and {high}",
            predicate=lambda df: (
                (pd.to_numeric(df[column], errors="coerce") < low)
                | (pd.to_numeric(df[column], errors="coerce") > high)
            ),
            params={"low": low, "high": high},
        )

    @classmethod
    def date_not_future(cls, column: str, severity: Severity = Severity.ERROR) -> Rule:
        return cls(
            name=f"date_not_future::{column}",
            column=column,
            severity=severity,
            description=f"{column} must not be in the future",
            predicate=lambda df: (
                pd.to_datetime(df[column], errors="coerce") > pd.Timestamp.today().normalize()
            ),
        )

    @classmethod
    def foreign_key(
        cls,
        column: str,
        parent_keys: set,
        severity: Severity = Severity.ERROR,
    ) -> Rule:
        """Referential integrity. Nulls are excluded -- use not_null separately if
        a missing key is itself a violation. Conflating the two hides one of them."""
        return cls(
            name=f"foreign_key::{column}",
            column=column,
            severity=severity,
            description=f"{column} must exist in the parent key set",
            predicate=lambda df: ~df[column].isin(parent_keys) & df[column].notna(),
        )

    @classmethod
    def no_duplicate_rows(cls, severity: Severity = Severity.ERROR) -> Rule:
        return cls(
            name="no_duplicate_rows",
            column=None,
            severity=severity,
            description="no fully duplicated rows",
            predicate=lambda df: df.duplicated(keep=False),
        )

    @classmethod
    def custom(
        cls,
        name: str,
        description: str,
        predicate: Callable[[Any], Any],
        severity: Severity = Severity.ERROR,
        column: str | None = None,
    ) -> Rule:
        return cls(name=name, column=column, severity=severity,
                   description=description, predicate=predicate)


@dataclass
class RuleResult:
    rule: Rule
    dataset: str
    rows_checked: int
    rows_failed: int
    sample: list

    @property
    def passed(self) -> bool:
        return self.rows_failed == 0

    @property
    def fail_rate(self) -> float:
        return self.rows_failed / self.rows_checked if self.rows_checked else 0.0


def run_rules(df, rules: list[Rule], dataset: str, sample_size: int = 5) -> list[RuleResult]:
    """Evaluate every rule and return one result each.

    Note that a rule raising an exception is itself reported as a failure rather than
    crashing the run. A broken check must never silently stop checking -- that is how
    a pipeline reports green for six months while the rule was throwing.
    """
    results: list[RuleResult] = []
    for rule in rules:
        try:
            mask = rule.predicate(df)
            failed = df[mask]
            sample = failed.head(sample_size).to_dict("records")
            results.append(RuleResult(rule, dataset, len(df), int(mask.sum()), sample))
        except Exception as exc:  # noqa: BLE001 - deliberate: surface, don't crash
            results.append(
                RuleResult(
                    Rule(
                        name=rule.name,
                        column=rule.column,
                        severity=Severity.ERROR,
                        description=f"{rule.description} (RULE ERRORED: {exc})",
                        predicate=rule.predicate,
                    ),
                    dataset,
                    len(df),
                    -1,
                    [],
                )
            )
    return results


def anomaly_check(
    current: float,
    history: list[float],
    z_threshold: float = 3.0,
) -> tuple[bool, float]:
    """Flag a value as anomalous if it is more than ``z_threshold`` standard deviations
    from the mean of its own history.

    This is the simplest useful form of the req's "anomaly detection frameworks", and it
    is where "probability and statistical inference" from the KSA list actually shows up.

    Be able to state the caveats, because they are the interesting part of the answer:

    * A z-score assumes roughly normal, stationary data. Daily row counts usually are
      not -- they have weekly seasonality (Mondays differ from Sundays) and trend.
      Compare like-for-like: this Monday against prior Mondays.
    * The mean and standard deviation are themselves dragged around by outliers, so a
      bad week poisons the baseline. Median and MAD are more robust.
    * z=3 on daily data means a false alarm roughly every 1-2 years per series if the
      assumptions hold -- but you are running hundreds of series, so you will get
      alerts constantly. Multiple comparisons is the reason naive monitoring gets muted.

    Returns (is_anomalous, z_score).
    """
    if len(history) < 2:
        return False, 0.0
    mean = sum(history) / len(history)
    variance = sum((x - mean) ** 2 for x in history) / (len(history) - 1)
    std = variance ** 0.5
    if std == 0:
        return current != mean, 0.0
    z = (current - mean) / std
    return abs(z) > z_threshold, z


def format_report(results: list[RuleResult]) -> str:
    """Human-readable report. Sorted worst-first, because nobody reads past line 10."""
    lines: list[str] = []
    ordered = sorted(results, key=lambda r: (r.passed, -r.rows_failed))

    errors = [r for r in ordered if not r.passed and r.rule.severity is Severity.ERROR]
    warns = [r for r in ordered if not r.passed and r.rule.severity is Severity.WARN]
    passes = [r for r in ordered if r.passed]

    dataset = results[0].dataset if results else "?"
    lines.append(f"Data quality report: {dataset}")
    lines.append(f"  {len(passes)} passed, {len(warns)} warned, {len(errors)} failed")
    lines.append("")

    for r in errors + warns:
        marker = "FAIL" if r.rule.severity is Severity.ERROR else "WARN"
        if r.rows_failed < 0:
            lines.append(f"  [{marker}] {r.rule.name}: {r.rule.description}")
            continue
        lines.append(
            f"  [{marker}] {r.rule.name}: {r.rows_failed:,} of {r.rows_checked:,} rows "
            f"({r.fail_rate:.2%}) -- {r.rule.description}"
        )
        for row in r.sample[:3]:
            preview = {k: row[k] for k in list(row)[:5]}
            lines.append(f"           e.g. {preview}")

    if passes:
        lines.append("")
        lines.append("  Passed: " + ", ".join(r.rule.name for r in passes))

    return "\n".join(lines)


def has_blocking_failures(results: list[RuleResult]) -> bool:
    """The gate a pipeline task actually calls to decide whether to fail the run."""
    return any(
        (not r.passed) and r.rule.severity is Severity.ERROR for r in results
    )
