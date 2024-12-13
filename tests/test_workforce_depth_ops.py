"""Exact-figure scenarios for workforce depth reports."""

import callline.reports_workforce_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "forecast_interval_load",
    "staffing_shrinkage_load",
    "adherence_kind_load",
    "aux_category_load",
    "break_agent_load",
    "snapshot_queue_load",
    "queue_workforce_depth",
    "agent_adherence_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    queue = seeder.seed("queue", name="Wf Q")
    maya = named_agent(seeder, "Maya")
    forecast = seeder.seed(
        "forecast",
        queue=queue["id"],
        forecast_date="2026-04-06",
        interval_start="09:00",
        expected_contacts=120,
        expected_aht_seconds=300,
    )
    walk_record(store, "forecast", forecast, "published")
    plan = seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-04-06",
        required_agents=10,
        planned_agents=15,
        shrinkage_pct=30,
    )
    walk_record(store, "staffing_plan", plan, "approved")
    shift = seeder.seed("shift", agent=maya["id"], queue=queue["id"])
    event = seeder.seed(
        "adherence_event", agent=maya["id"], shift=shift["id"], kind="late_login", minutes=15
    )
    walk_record(store, "adherence_event", event, "excused", "confirmed")
    aux = seeder.seed("aux_code", name="Break", category="break", paid=True, max_minutes=45)
    seeder.seed("break_entry", agent=maya["id"], aux_code=aux["id"], minutes=30)
    seeder.seed(
        "service_snapshot",
        queue=queue["id"],
        offered=100,
        answered=90,
        abandoned=10,
        avg_wait_seconds=12,
    )
    assert report_result(store, "forecast_interval_load")["rows"][0]["contacts"] == 120
    assert report_result(store, "staffing_shrinkage_load")["rows"][0]["planned_agents"] == 15
    assert report_result(store, "adherence_kind_load")["rows"][0]["minutes"] == 15
    assert report_result(store, "aux_category_load")["rows"][0]["codes"] == 1
    assert report_result(store, "break_agent_load")["rows"][0]["minutes"] == 30
    assert report_result(store, "snapshot_queue_load")["rows"][0]["answered_bp"] == 9000
    assert row_tuples(
        report_result(store, "queue_workforce_depth"), "queue forecasts plans snapshots"
    ) == [("Wf Q", 1, 1, 1)]
    assert row_tuples(
        report_result(store, "agent_adherence_depth"),
        "agent events adherence_minutes break_minutes",
    ) == [("Maya", 1, 15, 30)]
