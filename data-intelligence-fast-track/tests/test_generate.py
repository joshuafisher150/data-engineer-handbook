"""Tests for the synthetic data generator.

These also serve as an example of what testing a data pipeline looks like: you assert
on shape, referential integrity, and invariants rather than on exact values.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from dentalpipe.generate import ZC_APPT_STATUS, generate


@pytest.fixture(scope="module")
def dataset(tmp_path_factory) -> dict[str, list[dict]]:
    out = tmp_path_factory.mktemp("raw")
    generate(out=out, n_patients=200, n_offices=5, n_providers=10, seed=7)
    tables = {}
    for path in Path(out).glob("*.csv"):
        with path.open(newline="", encoding="utf-8") as fh:
            tables[path.stem] = list(csv.DictReader(fh))
    return tables


def test_all_expected_tables_are_written(dataset):
    expected = {
        "offices", "providers", "patients", "patient_updates", "appointments",
        "encounter_procedures", "claims", "claim_lines", "payments",
        "zc_appt_status", "procedure_catalog", "insurance_plans",
    }
    assert expected <= set(dataset)


def test_row_counts_are_plausible(dataset):
    assert len(dataset["patients"]) == 200
    assert len(dataset["offices"]) == 5
    assert len(dataset["providers"]) == 10
    assert len(dataset["appointments"]) > 100


def test_claim_lines_match_encounter_procedures_one_to_one(dataset):
    # Every claim line comes from exactly one procedure line. If this ever fails, the
    # generator has a fan-out bug -- which is the same bug the exercises teach you to
    # catch in real data.
    ids = [r["encounter_procedure_id"] for r in dataset["claim_lines"]]
    assert len(ids) == len(set(ids))


def test_appointment_ids_are_unique_apart_from_injected_duplicates(dataset):
    ids = [r["appointment_id"] for r in dataset["appointments"]]
    # 25 exact duplicates are injected on purpose.
    assert len(ids) - len(set(ids)) == 25


def test_injected_defects_are_present(dataset):
    """The dirty data has to actually be dirty, or Week 8 has nothing to find."""
    statuses = {r["appt_status_c"] for r in dataset["appointments"]}
    valid = {str(c) for c, _ in ZC_APPT_STATUS}
    assert statuses - valid, "expected at least one orphan status code"

    assert any(r["provider_id"] == "" for r in dataset["appointments"])
    assert any(r["birth_date"] == "" for r in dataset["patients"])
    assert any(float(r["production_amt"]) < 0 for r in dataset["encounter_procedures"])


def test_clean_mode_injects_nothing(tmp_path):
    generate(out=tmp_path, n_patients=50, n_offices=2, n_providers=3, seed=1, dirty=False)
    assert not (tmp_path / "_INJECTED_DEFECTS.md").exists()
    with (tmp_path / "patients.csv").open(newline="", encoding="utf-8") as fh:
        patients = list(csv.DictReader(fh))
    assert all(r["birth_date"] for r in patients)


def test_generation_is_deterministic(tmp_path):
    """Same seed, same data. Without this, no test that depends on the data is stable."""
    a, b = tmp_path / "a", tmp_path / "b"
    generate(out=a, n_patients=50, n_offices=2, n_providers=3, seed=99)
    generate(out=b, n_patients=50, n_offices=2, n_providers=3, seed=99)
    assert (a / "appointments.csv").read_text() == (b / "appointments.csv").read_text()
