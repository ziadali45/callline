"""Second variant scenario exact tests for the workforce group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_workforce_variant_ops import seed_workforce_variant


def seed_workforce_variant2(seeder, store):
    seed_workforce_variant(seeder, store)

    queue = seeder.seed("queue", name="Night Support", channel="voice")
    move_record(store, "queue", queue, "active")
    fay = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    gil = seeder.seed("agent", name="Gil", email="gil@example.test", employee_no="E-GIL")
    for agent in (fay, gil):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    for interval, contacts, aht in (("22:00", 40, 360), ("23:00", 25, 420)):
        forecast = seeder.seed(
            "forecast",
            queue=queue["id"],
            forecast_date="2026-01-19",
            interval_start=interval,
            expected_contacts=contacts,
            expected_aht_seconds=aht,
        )
        move_record(store, "forecast", forecast, "published")
    plan = seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-01-19",
        required_agents=6,
        planned_agents=9,
        shrinkage_pct=30,
    )
    for status in ("approved", "executed"):
        move_record(store, "staffing_plan", plan, status)
    seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-01-20",
        required_agents=5,
        planned_agents=6,
        shrinkage_pct=15,
    )
    shift = seeder.seed(
        "shift",
        agent=fay["id"],
        queue=queue["id"],
        starts_at="2026-01-19T22:00:00+00:00",
        ends_at="2026-01-20T06:00:00+00:00",
        planned_break_minutes=60,
    )
    for agent, kind, minutes, statuses in (
        (fay, "late_login", 6, ("excused", "confirmed")),
        (gil, "long_break", 12, ()),
    ):
        event = seeder.seed(
            "adherence_event",
            agent=agent["id"],
            shift=shift["id"],
            kind=kind,
            minutes=minutes,
            occurred_at="2026-01-19T22:06:00+00:00",
        )
        for status in statuses:
            move_record(store, "adherence_event", event, status)
    aux = seeder.seed("aux_code", name="Night Break", category="break", paid=False, max_minutes=60)
    aux2 = seeder.seed(
        "aux_code", name="Night Training", category="work", paid=True, max_minutes=30
    )
    for agent, code, minutes, statuses in (
        (fay, aux, 55, ("closed",)),
        (gil, aux2, 30, ("closed", "flagged")),
    ):
        entry = seeder.seed(
            "break_entry",
            agent=agent["id"],
            aux_code=code["id"],
            started_at="2026-01-20T02:00:00+00:00",
            ended_at="2026-01-20T02:55:00+00:00",
            minutes=minutes,
        )
        for status in statuses:
            move_record(store, "break_entry", entry, status)
    for captured, offered, answered, abandoned, wait in (
        ("2026-01-19T22:00:00+00:00", 40, 36, 4, 30),
        ("2026-01-19T23:00:00+00:00", 25, 24, 1, 15),
    ):
        seeder.seed(
            "service_snapshot",
            queue=queue["id"],
            captured_at=captured,
            offered=offered,
            answered=answered,
            abandoned=abandoned,
            avg_wait_seconds=wait,
        )


def test_forecast_workload_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "forecast_workload_review"),
        "queue forecast_date intervals expected_contacts workload_seconds published ",
        ("QUE-0001", "2026-01-16", 2, 150, 42000, 2),
        ("QUE-0002", "2026-01-16", 1, 20, 12000, 0),
        ("QUE-0003", "2026-01-19", 2, 140, 41600, 2),
        ("QUE-0004", "2026-01-19", 2, 65, 24900, 2),
    )


def test_staffing_shrinkage_band_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "staffing_shrinkage_band_review"),
        "band plans required_agents planned_agents ",
        ("15-29", 4, 30, 39),
        ("30+", 1, 6, 9),
        ("below_15", 2, 107, 108),
    )


def test_adherence_kind_minutes_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "adherence_kind_minutes_review"),
        "kind events minutes confirmed excused agents ",
        ("late_login", 4, 31, 3, 0, 4),
        ("long_break", 3, 47, 0, 1, 3),
    )


def test_aux_code_category_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "aux_code_category_review"),
        "category codes paid_codes total_max_minutes largest_max ",
        ("break", 3, 0, 135, 60),
        ("work", 3, 3, 135, 60),
    )


def test_break_agent_minutes_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "break_agent_minutes_review"),
        "agent breaks minutes flagged longest_break ",
        ("AGT-0005", 1, 55, 0, 55),
        ("AGT-0001", 2, 45, 1, 45),
        ("AGT-0003", 1, 30, 0, 30),
        ("AGT-0006", 1, 30, 1, 30),
        ("AGT-0002", 1, 20, 0, 20),
        ("AGT-0004", 1, 15, 1, 15),
    )


def test_service_snapshot_queue_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "service_snapshot_queue_review"),
        "queue snapshots offered answered abandoned answered_bp ",
        ("QUE-0001", 2, 150, 130, 20, 8666),
        ("QUE-0002", 1, 20, 20, 0, 10000),
        ("QUE-0003", 2, 140, 129, 11, 9214),
        ("QUE-0004", 2, 65, 60, 5, 9230),
    )


def test_forecast_cover_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "forecast_cover_review"),
        "queue published_forecasts expected_contacts workload_seconds "
        "required_agents planned_agents agent_gap ",
        ("QUE-0001", 2, 150, 42000, 12, 15, 3),
        ("QUE-0002", 0, 0, 0, 3, 4, 1),
        ("QUE-0003", 2, 140, 41600, 10, 14, 4),
        ("QUE-0004", 2, 65, 24900, 6, 9, 3),
    )


def test_staffing_shrinkage_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "staffing_shrinkage_review"),
        "plan queue status required_agents planned_agents shrinkage_pct "
        "effective_agents effective_gap ",
        ("STF-0001", "QUE-0001", "executed", 12, 15, 20, 12, 0),
        ("STF-0002", "QUE-0002", "approved", 3, 4, 25, 3, 0),
        ("STF-0003", "QUE-0002", "draft", 99, 99, 0, 99, 0),
        ("STF-0004", "QUE-0003", "approved", 10, 14, 25, 10, 0),
        ("STF-0005", "QUE-0003", "draft", 8, 9, 10, 8, 0),
        ("STF-0006", "QUE-0004", "executed", 6, 9, 30, 6, 0),
        ("STF-0007", "QUE-0004", "draft", 5, 6, 15, 5, 0),
    )


def test_adherence_kind_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "adherence_kind_review"),
        "kind events minutes agents confirmed excused longest_event ",
        ("late_login", 4, 31, 4, 3, 0, 12),
        ("long_break", 3, 47, 3, 0, 1, 20),
    )


def test_agent_adherence_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_adherence_review"),
        "agent events minutes confirmed_minutes excused_minutes ",
        ("AGT-0001", 2, 32, 12, 20),
        ("AGT-0004", 1, 15, 0, 0),
        ("AGT-0006", 1, 12, 0, 0),
        ("AGT-0003", 1, 8, 8, 0),
        ("AGT-0005", 1, 6, 6, 0),
        ("AGT-0002", 1, 5, 0, 0),
    )


def test_aux_code_use_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "aux_code_use_review"),
        "aux_code name category paid max_minutes entries minutes overruns ",
        ("AUX-0001", "Lunch", "break", 0, 60, 2, 65, 0),
        ("AUX-0002", "Training", "work", 1, 60, 1, 0, 0),
        ("AUX-0003", "Coaching", "work", 1, 45, 1, 30, 0),
        ("AUX-0004", "Personal", "break", 0, 15, 1, 15, 0),
        ("AUX-0005", "Night Break", "break", 0, 60, 1, 55, 0),
        ("AUX-0006", "Night Training", "work", 1, 30, 1, 30, 0),
    )


def test_break_entry_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "break_entry_review"),
        "status entries minutes agents longest_break still_open ",
        ("closed", 3, 105, 3, 55, 0),
        ("flagged", 3, 90, 3, 45, 0),
        ("open", 1, 0, 1, 0, 1),
    )


def test_service_level_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "service_level_review"),
        "queue snapshots offered answered abandoned answered_bp abandoned_bp worst_avg_wait ",
        ("QUE-0001", 2, 150, 130, 20, 8666, 1333, 45),
        ("QUE-0002", 1, 20, 20, 0, 10000, 0, 5),
        ("QUE-0003", 2, 140, 129, 11, 9214, 785, 25),
        ("QUE-0004", 2, 65, 60, 5, 9230, 769, 30),
    )


def test_forecast_interval_review_variant2_exact(store, seeder):
    seed_workforce_variant2(seeder, store)
    expect_rows(
        report_result(store, "forecast_interval_review"),
        "forecast_date intervals queues expected_contacts workload_seconds longest_aht ",
        ("2026-01-16", 2, 1, 150, 42000, 300),
        ("2026-01-19", 4, 2, 205, 66500, 420),
    )
