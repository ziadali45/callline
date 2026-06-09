"""Control variant literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "shift",
        "shift_choice_mix_control",
        "status records choices_declared",
        (("in_progress", 2, 0), ("scheduled", 3, 0)),
    ),
    (
        "shift",
        "shift_numeric_span_control",
        (
            "status records total_planned_break_minutes "
            "span_planned_break_minutes zero_planned_break_minutes "
            "missing_planned_break_minutes"
        ),
        (("in_progress", 2, 2, 0, 0, 0), ("scheduled", 3, 3, 0, 0, 0)),
    ),
    (
        "shift",
        "shift_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "shift",
        "shift_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 2, 2, 0, 1, 1, 0), ("scheduled", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "shift",
        "shift_ref_status_mix_control",
        "status agent_status records targets",
        (("in_progress", "applicant", 2, 2), ("scheduled", "applicant", 3, 3)),
    ),
    (
        "shift",
        "shift_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 2, 2, 0, 0, 0, 0), ("scheduled", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("requested", 3, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_numeric_span_control",
        "status records",
        (("approved", 2), ("requested", 3)),
    ),
    (
        "shift_swap",
        "shift_swap_date_window_control",
        "status records dated_fields",
        (("approved", 2, 0), ("requested", 3, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 1, 1, 0), ("requested", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_ref_status_mix_control",
        "status shift_status records targets",
        (("approved", "scheduled", 2, 2), ("requested", "scheduled", 3, 3)),
    ),
    (
        "shift_swap",
        "shift_swap_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("requested", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "absence",
        "absence_choice_mix_control",
        "kind status records share_bp",
        (("sick", "reported", 3, 6000), ("sick", "verified", 2, 4000)),
    ),
    (
        "absence",
        "absence_numeric_span_control",
        "status records",
        (("reported", 3), ("verified", 2)),
    ),
    (
        "absence",
        "absence_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("reported", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "absence",
        "absence_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("reported", 3, 3, 0, 1, 1, 0), ("verified", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "absence",
        "absence_ref_status_mix_control",
        "status agent_status records targets",
        (("reported", "applicant", 3, 3), ("verified", "applicant", 2, 2)),
    ),
    (
        "absence",
        "absence_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("reported", 3, 3, 0, 0, 0, 0), ("verified", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "leave_request",
        "leave_request_choice_mix_control",
        "kind status records share_bp",
        (("annual", "approved", 2, 4000), ("annual", "requested", 3, 6000)),
    ),
    (
        "leave_request",
        "leave_request_numeric_span_control",
        "status records total_days span_days zero_days missing_days",
        (("approved", 2, 10, 0, 0, 0), ("requested", 3, 15, 0, 0, 0)),
    ),
    (
        "leave_request",
        "leave_request_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 2, 0, 2, 0, 0, 0, "2026-02-01", "2026-02-01"),
            ("requested", 3, 0, 3, 0, 0, 0, "2026-02-01", "2026-02-01"),
        ),
    ),
    (
        "leave_request",
        "leave_request_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 1, 1, 0), ("requested", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "leave_request",
        "leave_request_ref_status_mix_control",
        "status agent_status records targets",
        (("approved", "applicant", 2, 2), ("requested", "applicant", 3, 3)),
    ),
    (
        "leave_request",
        "leave_request_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("requested", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "overtime_request",
        "overtime_request_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("requested", 3, 0)),
    ),
    (
        "overtime_request",
        "overtime_request_numeric_span_control",
        (
            "status records total_hours span_hours zero_hours missing_hours "
            "total_rate_multiplier_pct span_rate_multiplier_pct "
            "zero_rate_multiplier_pct missing_rate_multiplier_pct"
        ),
        (("approved", 2, 4, 0, 0, 0, 2, 0, 0, 0), ("requested", 3, 6, 0, 0, 0, 3, 0, 0, 0)),
    ),
    (
        "overtime_request",
        "overtime_request_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("requested", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "overtime_request",
        "overtime_request_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 1, 1, 0), ("requested", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "overtime_request",
        "overtime_request_ref_status_mix_control",
        "status agent_status records targets",
        (("approved", "applicant", 2, 2), ("requested", "applicant", 3, 3)),
    ),
    (
        "overtime_request",
        "overtime_request_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("requested", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "holiday",
        "holiday_choice_mix_control",
        "status records choices_declared",
        (("declared", 3, 0), ("observed", 2, 0)),
    ),
    (
        "holiday",
        "holiday_numeric_span_control",
        "status records",
        (("declared", 3), ("observed", 2)),
    ),
    (
        "holiday",
        "holiday_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("declared", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("observed", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "holiday",
        "holiday_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("declared", 3, 3, 0, 6, 6, 0), ("observed", 2, 2, 0, 6, 6, 0)),
    ),
    (
        "holiday",
        "holiday_ref_status_mix_control",
        "status site_status records targets",
        (("declared", None, 3, 0), ("observed", None, 2, 0)),
    ),
    (
        "holiday",
        "holiday_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("declared", 3, 3, 0, 0, 0, 0), ("observed", 2, 2, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
