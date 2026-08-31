"""Tests for the data quality rule engine."""

from __future__ import annotations

import pandas as pd

from dentalpipe.quality import (
    Rule,
    Severity,
    anomaly_check,
    format_report,
    has_blocking_failures,
    run_rules,
)

DF = pd.DataFrame({
    "id": [1, 2, 2, 4],
    "status": [1, 2, 99, 2],
    "amount": [10.0, -5.0, 20.0, 30.0],
    "name": ["a", "b", "", None],
})


def test_not_null_flags_blanks_and_nulls():
    results = run_rules(DF, [Rule.not_null("name")], "t")
    assert results[0].rows_failed == 2


def test_unique_flags_all_members_of_a_duplicate_group():
    results = run_rules(DF, [Rule.unique("id")], "t")
    assert results[0].rows_failed == 2  # both rows with id=2


def test_in_set_flags_orphan_codes():
    results = run_rules(DF, [Rule.in_set("status", {1, 2, 3})], "t")
    assert results[0].rows_failed == 1


def test_between_flags_out_of_range():
    results = run_rules(DF, [Rule.between("amount", 0, 100)], "t")
    assert results[0].rows_failed == 1


def test_foreign_key_flags_unmatched_but_not_nulls():
    df = pd.DataFrame({"fk": [1, 2, 999, None]})
    results = run_rules(df, [Rule.foreign_key("fk", {1, 2})], "t")
    assert results[0].rows_failed == 1, "nulls are not FK violations; use not_null for those"


def test_passing_rule_reports_zero():
    results = run_rules(DF, [Rule.not_null("id")], "t")
    assert results[0].passed
    assert results[0].fail_rate == 0.0


def test_results_carry_a_sample():
    results = run_rules(DF, [Rule.unique("id")], "t")
    assert len(results[0].sample) > 0
    assert "id" in results[0].sample[0]


def test_a_broken_rule_is_reported_not_raised():
    """A check that errors must not take the whole run down silently or loudly."""
    bad = Rule.not_null("column_that_does_not_exist")
    results = run_rules(DF, [bad], "t")
    assert results[0].rows_failed == -1
    assert "RULE ERRORED" in results[0].rule.description


def test_severity_gates_the_pipeline():
    errors = run_rules(DF, [Rule.unique("id", severity=Severity.ERROR)], "t")
    warns = run_rules(DF, [Rule.unique("id", severity=Severity.WARN)], "t")
    assert has_blocking_failures(errors)
    assert not has_blocking_failures(warns)


def test_format_report_is_readable():
    results = run_rules(DF, [Rule.unique("id"), Rule.not_null("id")], "t")
    report = format_report(results)
    assert "unique::id" in report
    assert "1 passed" in report


def test_anomaly_check_flags_a_spike():
    history = [100, 102, 98, 101, 99, 103, 97]
    is_anom, z = anomaly_check(500, history, z_threshold=3.0)
    assert is_anom
    assert z > 3


def test_anomaly_check_ignores_normal_variation():
    history = [100, 102, 98, 101, 99, 103, 97]
    is_anom, _ = anomaly_check(101, history, z_threshold=3.0)
    assert not is_anom


def test_anomaly_check_handles_too_little_history():
    assert anomaly_check(100, [], 3.0) == (False, 0.0)
    assert anomaly_check(100, [50], 3.0) == (False, 0.0)


def test_anomaly_check_handles_zero_variance():
    """A perfectly flat history has std=0; dividing by it would raise."""
    is_anom, z = anomaly_check(200, [100, 100, 100], 3.0)
    assert is_anom and z == 0.0
