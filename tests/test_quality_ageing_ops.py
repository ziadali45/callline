"""Ageing audit tests for the quality group."""

from __future__ import annotations

from harness import report_result

ENTITIES = [
    "qa_criterion",
    "qa_evaluation",
    "coaching_session",
    "training_course",
    "training_enrollment",
    "performance_review",
]


def test_ageing_empty_quiet(store):
    for entity in ENTITIES:
        result = report_result(store, f"{entity}_ageing_audit", as_of="2026-01-15")
        assert result["rows"] == [] and result["alerts"] == 0, entity


def test_ageing_seeded_bands(store, seeder):
    for entity in ENTITIES:
        record = seeder.seed(entity)
        result = report_result(store, f"{entity}_ageing_audit", as_of="2026-01-15")
        row = next(r for r in result["rows"] if r["status"] == record["status"])
        bands = row["within_week"] + row["within_month"] + row["within_quarter"] + row["older"]
        assert bands == row["records"] >= 1, entity
        assert row["dwell_hours_total"] >= 0 and row["dwell_hours_max"] >= 0, entity


def test_ageing_future_as_of_counts_older(store, seeder):
    for entity in ENTITIES:
        seeder.seed(entity)
        result = report_result(store, f"{entity}_ageing_audit", as_of="2027-06-01")
        assert sum(r["older"] for r in result["rows"]) >= 1, entity
        assert result["alerts"] >= 1, entity
