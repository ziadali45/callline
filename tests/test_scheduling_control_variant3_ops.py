"""Control variant3 literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "shift",
        "shift_choice_mix_control",
        "status records choices_declared",
        (("in_progress", 4, 0), ("scheduled", 5, 0)),
    ),
    (
        "shift",
        "shift_numeric_span_control",
        (
            "status records total_planned_break_minutes "
            "span_planned_break_minutes zero_planned_break_minutes "
            "missing_planned_break_minutes"
        ),
        (("in_progress", 4, 4, 0, 0, 0), ("scheduled", 5, 5, 0, 0, 0)),
    ),
    (
        "shift",
        "shift_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "shift",
        "shift_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 4, 4, 0, 1, 1, 0), ("scheduled", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "shift",
        "shift_ref_status_mix_control",
        "status agent_status records targets",
        (("in_progress", "applicant", 4, 4), ("scheduled", "applicant", 5, 5)),
    ),
    (
        "shift",
        "shift_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 4, 4, 0, 0, 0, 0), ("scheduled", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_choice_mix_control",
        "status records choices_declared",
        (("approved", 4, 0), ("requested", 5, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_numeric_span_control",
        "status records",
        (("approved", 4), ("requested", 5)),
    ),
    (
        "shift_swap",
        "shift_swap_date_window_control",
        "status records dated_fields",
        (("approved", 4, 0), ("requested", 5, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 4, 4, 0, 1, 1, 0), ("requested", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_ref_status_mix_control",
        "status shift_status records targets",
        (("approved", "scheduled", 4, 4), ("requested", "scheduled", 5, 5)),
    ),
    (
        "shift_swap",
        "shift_swap_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 4, 4, 0, 0, 0, 0), ("requested", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "absence",
        "absence_choice_mix_control",
        "kind status records share_bp",
        (("sick", "reported", 5, 5555), ("sick", "verified", 4, 4444)),
    ),
    (
        "absence",
        "absence_numeric_span_control",
        "status records",
        (("reported", 5), ("verified", 4)),
    ),
    (
        "absence",
        "absence_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("reported", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "absence",
        "absence_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("reported", 5, 5, 0, 1, 1, 0), ("verified", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "absence",
        "absence_ref_status_mix_control",
        "status agent_status records targets",
        (("reported", "applicant", 5, 5), ("verified", "applicant", 4, 4)),
    ),
    (
        "absence",
        "absence_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("reported", 5, 5, 0, 0, 0, 0), ("verified", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
