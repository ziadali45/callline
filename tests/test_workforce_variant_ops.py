"""Variant scenario exact tests for the workforce group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_workforce_review_ops import seed_workforce_review


def seed_workforce_variant(seeder, store):
    seed_workforce_review(seeder, store)

    queue = seeder.seed("queue", name="Evening Support", channel="voice")
    move_record(store, "queue", queue, "active")
    cara = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    dan = seeder.seed("agent", name="Dan", email="dan@example.test", employee_no="E-DAN")
    for agent in (cara, dan):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    forecast = seeder.seed(
        "forecast",
        queue=queue["id"],
        forecast_date="2026-01-19",
        interval_start="14:00",
        expected_contacts=80,
        expected_aht_seconds=280,
    )
    forecast2 = seeder.seed(
        "forecast",
        queue=queue["id"],
        forecast_date="2026-01-19",
        interval_start="15:00",
        expected_contacts=60,
        expected_aht_seconds=320,
    )
    move_record(store, "forecast", forecast, "published")
    move_record(store, "forecast", forecast2, "published")
    plan = seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-01-19",
        required_agents=10,
        planned_agents=14,
        shrinkage_pct=25,
    )
    move_record(store, "staffing_plan", plan, "approved")
    seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-01-20",
        required_agents=8,
        planned_agents=9,
        shrinkage_pct=10,
    )
    shift = seeder.seed(
        "shift",
        agent=cara["id"],
        queue=queue["id"],
        starts_at="2026-01-19T14:00:00+00:00",
        ends_at="2026-01-19T22:00:00+00:00",
        planned_break_minutes=45,
    )
    event = seeder.seed(
        "adherence_event",
        agent=cara["id"],
        shift=shift["id"],
        kind="late_login",
        minutes=8,
        occurred_at="2026-01-19T14:08:00+00:00",
    )
    move_record(store, "adherence_event", event, "excused")
    move_record(store, "adherence_event", event, "confirmed")
    seeder.seed(
        "adherence_event",
        agent=dan["id"],
        shift=shift["id"],
        kind="long_break",
        minutes=15,
        occurred_at="2026-01-19T18:15:00+00:00",
    )
    aux = seeder.seed("aux_code", name="Coaching", category="work", paid=True, max_minutes=45)
    aux2 = seeder.seed("aux_code", name="Personal", category="break", paid=False, max_minutes=15)
    entry = seeder.seed(
        "break_entry",
        agent=cara["id"],
        aux_code=aux["id"],
        started_at="2026-01-19T16:00:00+00:00",
        ended_at="2026-01-19T16:30:00+00:00",
        minutes=30,
    )
    move_record(store, "break_entry", entry, "closed")
    entry2 = seeder.seed(
        "break_entry",
        agent=dan["id"],
        aux_code=aux2["id"],
        started_at="2026-01-19T17:00:00+00:00",
        ended_at="2026-01-19T17:15:00+00:00",
        minutes=15,
    )
    move_record(store, "break_entry", entry2, "closed")
    move_record(store, "break_entry", entry2, "flagged")
    seeder.seed(
        "service_snapshot",
        queue=queue["id"],
        captured_at="2026-01-19T14:00:00+00:00",
        offered=80,
        answered=72,
        abandoned=8,
        avg_wait_seconds=25,
    )
    seeder.seed(
        "service_snapshot",
        queue=queue["id"],
        captured_at="2026-01-19T15:00:00+00:00",
        offered=60,
        answered=57,
        abandoned=3,
        avg_wait_seconds=12,
    )


def test_forecast_workload_review_variant_exact(store, seeder):
    seed_workforce_variant(seeder, store)
    expect_rows(
        report_result(store, "forecast_workload_review"),
        "queue forecast_date intervals expected_contacts workload_seconds published ",
        ("QUE-0001", "2026-01-16", 2, 150, 42000, 2),
        ("QUE-0002", "2026-01-16", 1, 20, 12000, 0),
        ("QUE-0003", "2026-01-19", 2, 140, 41600, 2),
    )


def test_staffing_shrinkage_band_review_variant_exact(store, seeder):
    seed_workforce_variant(seeder, store)
    expect_rows(
        report_result(store, "staffing_shrinkage_band_review"),
        "band plans required_agents planned_agents ",
        ("15-29", 3, 25, 33),
        ("below_15", 2, 107, 108),
    )


def test_adherence_kind_minutes_review_variant_exact(store, seeder):
    seed_workforce_variant(seeder, store)
    expect_rows(
        report_result(store, "adherence_kind_minutes_review"),
        "kind events minutes confirmed excused agents ",
        ("late_login", 3, 25, 2, 0, 3),
        ("long_break", 2, 35, 0, 1, 2),
    )


def test_aux_code_category_review_variant_exact(store, seeder):
    seed_workforce_variant(seeder, store)
    expect_rows(
        report_result(store, "aux_code_category_review"),
        "category codes paid_codes total_max_minutes largest_max ",
        ("break", 2, 0, 75, 60),
        ("work", 2, 2, 105, 60),
    )


def test_break_agent_minutes_review_variant_exact(store, seeder):
    seed_workforce_variant(seeder, store)
    expect_rows(
        report_result(store, "break_agent_minutes_review"),
        "agent breaks minutes flagged longest_break ",
        ("AGT-0001", 2, 45, 1, 45),
        ("AGT-0003", 1, 30, 0, 30),
        ("AGT-0002", 1, 20, 0, 20),
        ("AGT-0004", 1, 15, 1, 15),
    )


def test_service_snapshot_queue_review_variant_exact(store, seeder):
    seed_workforce_variant(seeder, store)
    expect_rows(
        report_result(store, "service_snapshot_queue_review"),
        "queue snapshots offered answered abandoned answered_bp ",
        ("QUE-0001", 2, 150, 130, 20, 8666),
        ("QUE-0002", 1, 20, 20, 0, 10000),
        ("QUE-0003", 2, 140, 129, 11, 9214),
    )
