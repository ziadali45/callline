"""Control exact literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "shift",
        "shift_choice_mix_control",
        {},
        "status records choices_declared",
        (("in_progress", 1, 0), ("scheduled", 2, 0)),
        0,
    ),
    (
        "shift",
        "shift_numeric_span_control",
        {},
        (
            "status records total_planned_break_minutes span_planned_break_minutes "
            "zero_planned_break_minutes missing_planned_break_minutes"
        ),
        (("in_progress", 1, 1, 0, 0, 0), ("scheduled", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "shift",
        "shift_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("in_progress", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "shift",
        "shift_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("in_progress", 1, 1, 0, 1, 1, 0), ("scheduled", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "shift",
        "shift_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("in_progress", "applicant", 1, 1), ("scheduled", "applicant", 2, 2)),
        0,
    ),
    (
        "shift",
        "shift_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("in_progress", 1, 1, 0, 0, 0, 0), ("scheduled", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("requested", 2, 0)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_numeric_span_control",
        {},
        "status records",
        (("approved", 1), ("requested", 2)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_date_window_control",
        {},
        "status records dated_fields",
        (("approved", 1, 0), ("requested", 2, 0)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("requested", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_ref_status_mix_control",
        {},
        "status shift_status records targets",
        (("approved", "scheduled", 1, 1), ("requested", "scheduled", 2, 2)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("requested", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "absence",
        "absence_choice_mix_control",
        {},
        "kind status records share_bp",
        (("sick", "reported", 2, 6666), ("sick", "verified", 1, 3333)),
        0,
    ),
    (
        "absence",
        "absence_numeric_span_control",
        {},
        "status records",
        (("reported", 2), ("verified", 1)),
        0,
    ),
    (
        "absence",
        "absence_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("reported", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "absence",
        "absence_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("reported", 2, 2, 0, 1, 1, 0), ("verified", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "absence",
        "absence_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("reported", "applicant", 2, 2), ("verified", "applicant", 1, 1)),
        0,
    ),
    (
        "absence",
        "absence_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("reported", 2, 2, 0, 0, 0, 0), ("verified", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "leave_request",
        "leave_request_choice_mix_control",
        {},
        "kind status records share_bp",
        (("annual", "approved", 1, 3333), ("annual", "requested", 2, 6666)),
        0,
    ),
    (
        "leave_request",
        "leave_request_numeric_span_control",
        {},
        "status records total_days span_days zero_days missing_days",
        (("approved", 1, 5, 0, 0, 0), ("requested", 2, 10, 0, 0, 0)),
        0,
    ),
    (
        "leave_request",
        "leave_request_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-02-01", "2026-02-01"),
            ("requested", 2, 0, 2, 0, 0, 0, "2026-02-01", "2026-02-01"),
        ),
        0,
    ),
    (
        "leave_request",
        "leave_request_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("requested", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "leave_request",
        "leave_request_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("approved", "applicant", 1, 1), ("requested", "applicant", 2, 2)),
        0,
    ),
    (
        "leave_request",
        "leave_request_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("requested", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("requested", 2, 0)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_numeric_span_control",
        {},
        (
            "status records total_hours span_hours zero_hours missing_hours "
            "total_rate_multiplier_pct span_rate_multiplier_pct "
            "zero_rate_multiplier_pct missing_rate_multiplier_pct"
        ),
        (("approved", 1, 2, 0, 0, 0, 1, 0, 0, 0), ("requested", 2, 4, 0, 0, 0, 2, 0, 0, 0)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("requested", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("requested", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("approved", "applicant", 1, 1), ("requested", "applicant", 2, 2)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("requested", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "holiday",
        "holiday_choice_mix_control",
        {},
        "status records choices_declared",
        (("declared", 2, 0), ("observed", 1, 0)),
        0,
    ),
    (
        "holiday",
        "holiday_numeric_span_control",
        {},
        "status records",
        (("declared", 2), ("observed", 1)),
        0,
    ),
    (
        "holiday",
        "holiday_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("declared", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("observed", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "holiday",
        "holiday_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("declared", 2, 2, 0, 6, 6, 0), ("observed", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "holiday",
        "holiday_ref_status_mix_control",
        {},
        "status site_status records targets",
        (("declared", None, 2, 0), ("observed", None, 1, 0)),
        0,
    ),
    (
        "holiday",
        "holiday_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("declared", 2, 2, 0, 0, 0, 0), ("observed", 1, 1, 0, 0, 0, 0)),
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
