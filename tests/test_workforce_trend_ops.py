"""Monthly trend tests for the workforce group."""

from __future__ import annotations

from harness import group_entities, report_result


def test_forecast_trend_exact(store, seeder):
    record = seeder.seed("forecast")
    result = report_result(store, "forecast_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_staffing_plan_trend_exact(store, seeder):
    record = seeder.seed("staffing_plan")
    result = report_result(store, "staffing_plan_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_adherence_event_trend_exact(store, seeder):
    record = seeder.seed("adherence_event")
    result = report_result(store, "adherence_event_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_aux_code_trend_exact(store, seeder):
    record = seeder.seed("aux_code")
    result = report_result(store, "aux_code_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_break_entry_trend_exact(store, seeder):
    record = seeder.seed("break_entry")
    result = report_result(store, "break_entry_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def test_service_snapshot_trend_exact(store, seeder):
    record = seeder.seed("service_snapshot")
    result = report_result(store, "service_snapshot_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]
