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
    (
        "aux_code",
        "aux_code_choice_mix_control",
        "status records choices_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "aux_code",
        "aux_code_numeric_span_control",
        ("status records total_max_minutes span_max_minutes zero_max_minutes missing_max_minutes"),
        (("active", 5, 5, 0, 0, 0), ("retired", 4, 4, 0, 0, 0)),
    ),
    (
        "aux_code",
        "aux_code_date_window_control",
        "status records dated_fields",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "aux_code",
        "aux_code_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 5, 5, 0, 6, 6, 0), ("retired", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "aux_code",
        "aux_code_ref_status_mix_control",
        "status records refs_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "aux_code",
        "aux_code_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 5, 5, 0, 0, 0, 0), ("retired", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "break_entry",
        "break_entry_choice_mix_control",
        "status records choices_declared",
        (("closed", 4, 0), ("open", 5, 0)),
    ),
    (
        "break_entry",
        "break_entry_numeric_span_control",
        "status records total_minutes span_minutes zero_minutes missing_minutes",
        (("closed", 4, 4, 0, 0, 0), ("open", 5, 5, 0, 0, 0)),
    ),
    (
        "break_entry",
        "break_entry_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("closed", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "break_entry",
        "break_entry_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("closed", 4, 4, 0, 1, 1, 0), ("open", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "break_entry",
        "break_entry_ref_status_mix_control",
        "status agent_status records targets",
        (("closed", "applicant", 4, 4), ("open", "applicant", 5, 5)),
    ),
    (
        "break_entry",
        "break_entry_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("closed", 4, 4, 0, 0, 0, 0), ("open", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "service_snapshot",
        "service_snapshot_choice_mix_control",
        "status records choices_declared",
        (("captured", 5, 0), ("reviewed", 4, 0)),
    ),
    (
        "service_snapshot",
        "service_snapshot_numeric_span_control",
        (
            "status records total_offered span_offered zero_offered "
            "missing_offered total_answered span_answered zero_answered "
            "missing_answered total_abandoned span_abandoned zero_abandoned "
            "missing_abandoned total_avg_wait_seconds span_avg_wait_seconds "
            "zero_avg_wait_seconds missing_avg_wait_seconds"
        ),
        (
            ("captured", 5, 500, 0, 0, 0, 450, 0, 0, 0, 50, 0, 0, 0, 5, 0, 0, 0),
            ("reviewed", 4, 400, 0, 0, 0, 360, 0, 0, 0, 40, 0, 0, 0, 4, 0, 0, 0),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("captured", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reviewed", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("captured", 5, 5, 0, 1, 1, 0), ("reviewed", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "service_snapshot",
        "service_snapshot_ref_status_mix_control",
        "status queue_status records targets",
        (("captured", "planned", 5, 5), ("reviewed", "planned", 4, 4)),
    ),
    (
        "service_snapshot",
        "service_snapshot_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("captured", 5, 5, 0, 0, 0, 0), ("reviewed", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
