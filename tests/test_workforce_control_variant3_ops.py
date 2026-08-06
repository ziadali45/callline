"""Control variant3 literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "forecast",
        "forecast_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("published", 4, 0)),
    ),
    (
        "forecast",
        "forecast_numeric_span_control",
        (
            "status records total_expected_contacts span_expected_contacts "
            "zero_expected_contacts missing_expected_contacts "
            "total_expected_aht_seconds span_expected_aht_seconds "
            "zero_expected_aht_seconds missing_expected_aht_seconds"
        ),
        (("draft", 5, 5, 0, 0, 0, 5, 0, 0, 0), ("published", 4, 4, 0, 0, 0, 4, 0, 0, 0)),
    ),
    (
        "forecast",
        "forecast_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "forecast",
        "forecast_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 1, 1, 0), ("published", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "forecast",
        "forecast_ref_status_mix_control",
        "status queue_status records targets",
        (("draft", "planned", 5, 5), ("published", "planned", 4, 4)),
    ),
    (
        "forecast",
        "forecast_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("published", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "staffing_plan",
        "staffing_plan_choice_mix_control",
        "status records choices_declared",
        (("approved", 4, 0), ("draft", 5, 0)),
    ),
    (
        "staffing_plan",
        "staffing_plan_numeric_span_control",
        (
            "status records total_required_agents span_required_agents "
            "zero_required_agents missing_required_agents "
            "total_planned_agents span_planned_agents zero_planned_agents "
            "missing_planned_agents total_shrinkage_pct span_shrinkage_pct "
            "zero_shrinkage_pct missing_shrinkage_pct"
        ),
        (
            ("approved", 4, 20, 0, 0, 0, 40, 0, 0, 0, 40, 0, 0, 0),
            ("draft", 5, 25, 0, 0, 0, 50, 0, 0, 0, 50, 0, 0, 0),
        ),
    ),
    (
        "staffing_plan",
        "staffing_plan_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "staffing_plan",
        "staffing_plan_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 4, 4, 0, 1, 1, 0), ("draft", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "staffing_plan",
        "staffing_plan_ref_status_mix_control",
        "status queue_status records targets",
        (("approved", "planned", 4, 4), ("draft", "planned", 5, 5)),
    ),
    (
        "staffing_plan",
        "staffing_plan_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "adherence_event",
        "adherence_event_choice_mix_control",
        "kind status records share_bp",
        (("late_login", "excused", 4, 4444), ("late_login", "recorded", 5, 5555)),
    ),
    (
        "adherence_event",
        "adherence_event_numeric_span_control",
        "status records total_minutes span_minutes zero_minutes missing_minutes",
        (("excused", 4, 4, 0, 0, 0), ("recorded", 5, 5, 0, 0, 0)),
    ),
    (
        "adherence_event",
        "adherence_event_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("excused", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("recorded", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("excused", 4, 4, 0, 1, 1, 0), ("recorded", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "adherence_event",
        "adherence_event_ref_status_mix_control",
        "status agent_status records targets",
        (("excused", "applicant", 4, 4), ("recorded", "applicant", 5, 5)),
    ),
    (
        "adherence_event",
        "adherence_event_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("excused", 4, 4, 0, 0, 0, 0), ("recorded", 5, 5, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
