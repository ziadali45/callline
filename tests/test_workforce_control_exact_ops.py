"""Control exact literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "forecast",
        "forecast_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("published", 1, 0)),
        0,
    ),
    (
        "forecast",
        "forecast_numeric_span_control",
        {},
        (
            "status records total_expected_contacts span_expected_contacts "
            "zero_expected_contacts missing_expected_contacts "
            "total_expected_aht_seconds span_expected_aht_seconds "
            "zero_expected_aht_seconds missing_expected_aht_seconds"
        ),
        (("draft", 2, 2, 0, 0, 0, 2, 0, 0, 0), ("published", 1, 1, 0, 0, 0, 1, 0, 0, 0)),
        0,
    ),
    (
        "forecast",
        "forecast_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "forecast",
        "forecast_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 1, 1, 0), ("published", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "forecast",
        "forecast_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("draft", "planned", 2, 2), ("published", "planned", 1, 1)),
        0,
    ),
    (
        "forecast",
        "forecast_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("published", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_numeric_span_control",
        {},
        (
            "status records total_required_agents span_required_agents "
            "zero_required_agents missing_required_agents total_planned_agents "
            "span_planned_agents zero_planned_agents missing_planned_agents "
            "total_shrinkage_pct span_shrinkage_pct zero_shrinkage_pct "
            "missing_shrinkage_pct"
        ),
        (
            ("approved", 1, 5, 0, 0, 0, 10, 0, 0, 0, 10, 0, 0, 0),
            ("draft", 2, 10, 0, 0, 0, 20, 0, 0, 0, 20, 0, 0, 0),
        ),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("draft", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("approved", "planned", 1, 1), ("draft", "planned", 2, 2)),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_choice_mix_control",
        {},
        "kind status records share_bp",
        (("late_login", "excused", 1, 3333), ("late_login", "recorded", 2, 6666)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_numeric_span_control",
        {},
        "status records total_minutes span_minutes zero_minutes missing_minutes",
        (("excused", 1, 1, 0, 0, 0), ("recorded", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("excused", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("recorded", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("excused", 1, 1, 0, 1, 1, 0), ("recorded", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("excused", "applicant", 1, 1), ("recorded", "applicant", 2, 2)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("excused", 1, 1, 0, 0, 0, 0), ("recorded", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_numeric_span_control",
        {},
        "status records total_max_minutes span_max_minutes zero_max_minutes missing_max_minutes",
        (("active", 2, 2, 0, 0, 0), ("retired", 1, 1, 0, 0, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_date_window_control",
        {},
        "status records dated_fields",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 6, 6, 0), ("retired", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("retired", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "break_entry",
        "break_entry_choice_mix_control",
        {},
        "status records choices_declared",
        (("closed", 1, 0), ("open", 2, 0)),
        0,
    ),
    (
        "break_entry",
        "break_entry_numeric_span_control",
        {},
        "status records total_minutes span_minutes zero_minutes missing_minutes",
        (("closed", 1, 1, 0, 0, 0), ("open", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "break_entry",
        "break_entry_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("closed", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "break_entry",
        "break_entry_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("closed", 1, 1, 0, 1, 1, 0), ("open", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "break_entry",
        "break_entry_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("closed", "applicant", 1, 1), ("open", "applicant", 2, 2)),
        0,
    ),
    (
        "break_entry",
        "break_entry_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("closed", 1, 1, 0, 0, 0, 0), ("open", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_choice_mix_control",
        {},
        "status records choices_declared",
        (("captured", 2, 0), ("reviewed", 1, 0)),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_numeric_span_control",
        {},
        (
            "status records total_offered span_offered zero_offered missing_offered "
            "total_answered span_answered zero_answered missing_answered "
            "total_abandoned span_abandoned zero_abandoned missing_abandoned "
            "total_avg_wait_seconds span_avg_wait_seconds zero_avg_wait_seconds "
            "missing_avg_wait_seconds"
        ),
        (
            ("captured", 2, 200, 0, 0, 0, 180, 0, 0, 0, 20, 0, 0, 0, 2, 0, 0, 0),
            ("reviewed", 1, 100, 0, 0, 0, 90, 0, 0, 0, 10, 0, 0, 0, 1, 0, 0, 0),
        ),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("captured", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reviewed", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("captured", 2, 2, 0, 1, 1, 0), ("reviewed", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("captured", "planned", 2, 2), ("reviewed", "planned", 1, 1)),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("captured", 2, 2, 0, 0, 0, 0), ("reviewed", 1, 1, 0, 0, 0, 0)),
        0,
    ),
]


def seed_control_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_control_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_control_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
