"""Workforce review action tests: exact results and refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_workforce(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    covered = seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-01-16",
        required_agents=12,
        planned_agents=15,
        shrinkage_pct=20,
    )
    thin = seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-01-17",
        required_agents=12,
        planned_agents=13,
        shrinkage_pct=20,
    )
    move_record(store, "staffing_plan", covered, "approved")
    first = seeder.seed(
        "forecast",
        queue=queue["id"],
        forecast_date="2026-01-16",
        interval_start="08:00",
        expected_contacts=100,
        expected_aht_seconds=300,
    )
    move_record(store, "forecast", first, "published")
    return queue, covered, thin, first


def test_execute_plan_review_guard(store, seeder):
    _queue, covered, thin, _first = seed_workforce(store, seeder)
    refuse_action(
        store,
        "plan_not_approved",
        "execute_plan_review_guard",
        staffing_plan=thin["code"],
        reason="roster published for interval",
    )
    result = act(
        store,
        "execute_plan_review_guard",
        staffing_plan=covered["code"],
        reason="roster published for interval",
    )
    exact(result, staffing_plan=covered["code"], status="executed", effective_agents=12)
    assert status_of(store, "staffing_plan", covered["code"]) == "executed"


def test_supersede_forecast_review_guard(store, seeder):
    queue, _covered, _thin, first = seed_workforce(store, seeder)
    refuse_action(
        store,
        "forecast_no_replacement",
        "supersede_forecast_review_guard",
        forecast=first["code"],
        reason="revised volume outlook",
    )
    second = seeder.seed(
        "forecast",
        queue=queue["id"],
        forecast_date="2026-01-16",
        interval_start="09:00",
        expected_contacts=120,
        expected_aht_seconds=300,
    )
    move_record(store, "forecast", second, "published")
    result = act(
        store,
        "supersede_forecast_review_guard",
        forecast=first["code"],
        reason="revised volume outlook",
    )
    exact(result, forecast=first["code"], status="superseded", replacements=1)
