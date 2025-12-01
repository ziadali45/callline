"""Review depth tests for the workforce group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "forecast_cover_review",
    "staffing_shrinkage_review",
    "adherence_kind_review",
    "agent_adherence_review",
    "aux_code_use_review",
    "break_entry_review",
    "service_level_review",
    "forecast_interval_review",
]


def test_workforce_review_registered(store):
    assert_desk_registered(REPORTS, [], "workforce")


def test_workforce_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("forecast_cover_review", ()),
            ("staffing_shrinkage_review", ()),
            ("adherence_kind_review", ()),
            ("agent_adherence_review", ()),
            ("aux_code_use_review", ()),
            ("break_entry_review", ()),
            ("service_level_review", ()),
            ("forecast_interval_review", ()),
        ],
    )


def seed_workforce_review(seeder, store):

    support = seeder.seed("queue", name="Support", channel="voice")
    sales = seeder.seed("queue", name="Sales", channel="voice")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    f1 = seeder.seed(
        "forecast",
        queue=support["id"],
        forecast_date="2026-01-16",
        interval_start="08:00",
        expected_contacts=100,
        expected_aht_seconds=300,
    )
    f2 = seeder.seed(
        "forecast",
        queue=support["id"],
        forecast_date="2026-01-16",
        interval_start="09:00",
        expected_contacts=50,
        expected_aht_seconds=240,
    )
    seeder.seed(
        "forecast",
        queue=sales["id"],
        forecast_date="2026-01-16",
        interval_start="08:00",
        expected_contacts=20,
        expected_aht_seconds=600,
    )
    for forecast in (f1, f2):
        move_record(store, "forecast", forecast, "published")
    p1 = seeder.seed(
        "staffing_plan",
        queue=support["id"],
        plan_date="2026-01-16",
        required_agents=12,
        planned_agents=15,
        shrinkage_pct=20,
    )
    p2 = seeder.seed(
        "staffing_plan",
        queue=sales["id"],
        plan_date="2026-01-16",
        required_agents=3,
        planned_agents=4,
        shrinkage_pct=25,
    )
    seeder.seed(
        "staffing_plan",
        queue=sales["id"],
        plan_date="2026-01-17",
        required_agents=99,
        planned_agents=99,
        shrinkage_pct=0,
    )
    move_record(store, "staffing_plan", p1, "approved")
    move_record(store, "staffing_plan", p1, "executed")
    move_record(store, "staffing_plan", p2, "approved")
    shift = seeder.seed(
        "shift",
        agent=ann["id"],
        queue=support["id"],
        starts_at="2026-01-15T08:00:00+00:00",
        ends_at="2026-01-15T16:00:00+00:00",
        planned_break_minutes=30,
    )
    a1 = seeder.seed(
        "adherence_event",
        agent=ann["id"],
        shift=shift["id"],
        kind="late_login",
        minutes=12,
        occurred_at="2026-01-15T08:12:00+00:00",
    )
    a2 = seeder.seed(
        "adherence_event",
        agent=ann["id"],
        shift=shift["id"],
        kind="long_break",
        minutes=20,
        occurred_at="2026-01-15T12:20:00+00:00",
    )
    seeder.seed(
        "adherence_event",
        agent=bob["id"],
        shift=shift["id"],
        kind="late_login",
        minutes=5,
        occurred_at="2026-01-15T08:05:00+00:00",
    )
    move_record(store, "adherence_event", a1, "excused")
    move_record(store, "adherence_event", a1, "confirmed")
    move_record(store, "adherence_event", a2, "excused")
    lunch = seeder.seed("aux_code", name="Lunch", category="break", paid=False, max_minutes=60)
    training = seeder.seed("aux_code", name="Training", category="work", paid=True, max_minutes=60)
    b1 = seeder.seed(
        "break_entry",
        agent=ann["id"],
        aux_code=lunch["id"],
        started_at="2026-01-15T12:00:00+00:00",
        ended_at="2026-01-15T12:45:00+00:00",
        minutes=45,
    )
    b2 = seeder.seed(
        "break_entry",
        agent=bob["id"],
        aux_code=lunch["id"],
        started_at="2026-01-15T12:00:00+00:00",
        ended_at="2026-01-15T12:20:00+00:00",
        minutes=20,
    )
    seeder.seed(
        "break_entry",
        agent=ann["id"],
        aux_code=training["id"],
        started_at="2026-01-15T14:00:00+00:00",
        minutes=0,
    )
    move_record(store, "break_entry", b1, "closed")
    move_record(store, "break_entry", b1, "flagged")
    move_record(store, "break_entry", b2, "closed")
    seeder.seed(
        "service_snapshot",
        queue=support["id"],
        captured_at="2026-01-15T09:00:00+00:00",
        offered=100,
        answered=90,
        abandoned=10,
        avg_wait_seconds=20,
    )
    seeder.seed(
        "service_snapshot",
        queue=support["id"],
        captured_at="2026-01-15T10:00:00+00:00",
        offered=50,
        answered=40,
        abandoned=10,
        avg_wait_seconds=45,
    )
    seeder.seed(
        "service_snapshot",
        queue=sales["id"],
        captured_at="2026-01-15T09:00:00+00:00",
        offered=20,
        answered=20,
        abandoned=0,
        avg_wait_seconds=5,
    )


def test_forecast_cover_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "forecast_cover_review"),
        "queue published_forecasts expected_contacts workload_seconds "
        "required_agents planned_agents agent_gap ",
        ("QUE-0001", 2, 150, 42000, 12, 15, 3),
        ("QUE-0002", 0, 0, 0, 3, 4, 1),
    )


def test_staffing_shrinkage_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "staffing_shrinkage_review"),
        "plan queue status required_agents planned_agents shrinkage_pct "
        "effective_agents effective_gap ",
        ("STF-0001", "QUE-0001", "executed", 12, 15, 20, 12, 0),
        ("STF-0002", "QUE-0002", "approved", 3, 4, 25, 3, 0),
        ("STF-0003", "QUE-0002", "draft", 99, 99, 0, 99, 0),
    )


def test_adherence_kind_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "adherence_kind_review"),
        "kind events minutes agents confirmed excused longest_event ",
        ("late_login", 2, 17, 2, 1, 0, 12),
        ("long_break", 1, 20, 1, 0, 1, 20),
    )


def test_agent_adherence_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "agent_adherence_review"),
        "agent events minutes confirmed_minutes excused_minutes ",
        ("AGT-0001", 2, 32, 12, 20),
        ("AGT-0002", 1, 5, 0, 0),
    )


def test_aux_code_use_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "aux_code_use_review"),
        "aux_code name category paid max_minutes entries minutes overruns ",
        ("AUX-0001", "Lunch", "break", 0, 60, 2, 65, 0),
        ("AUX-0002", "Training", "work", 1, 60, 1, 0, 0),
    )


def test_break_entry_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "break_entry_review"),
        "status entries minutes agents longest_break still_open ",
        ("closed", 1, 20, 1, 20, 0),
        ("flagged", 1, 45, 1, 45, 0),
        ("open", 1, 0, 1, 0, 1),
    )


def test_service_level_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "service_level_review"),
        "queue snapshots offered answered abandoned answered_bp abandoned_bp worst_avg_wait ",
        ("QUE-0001", 2, 150, 130, 20, 8666, 1333, 45),
        ("QUE-0002", 1, 20, 20, 0, 10000, 0, 5),
    )


def test_forecast_interval_review_exact(store, seeder):
    seed_workforce_review(seeder, store)
    expect_rows(
        report_result(store, "forecast_interval_review"),
        "forecast_date intervals queues expected_contacts workload_seconds longest_aht ",
        ("2026-01-16", 2, 1, 150, 42000, 300),
    )
