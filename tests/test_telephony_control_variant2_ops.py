"""Control variant2 literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "trunk_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("provisioning", 4, 0)),
    ),
    (
        "trunk",
        "trunk_numeric_span_control",
        (
            "status records total_channels span_channels zero_channels "
            "missing_channels total_monthly_cost span_monthly_cost "
            "zero_monthly_cost missing_monthly_cost"
        ),
        (
            ("active", 3, 3, 0, 0, 0, 30000, 0, 0, 0),
            ("provisioning", 4, 4, 0, 0, 0, 40000, 0, 0, 0),
        ),
    ),
    (
        "trunk",
        "trunk_date_window_control",
        "status records dated_fields",
        (("active", 3, 0), ("provisioning", 4, 0)),
    ),
    (
        "trunk",
        "trunk_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 6, 6, 0), ("provisioning", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "trunk",
        "trunk_ref_status_mix_control",
        "status site_status records targets",
        (("active", None, 3, 0), ("provisioning", None, 4, 0)),
    ),
    (
        "trunk",
        "trunk_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("provisioning", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "extension",
        "extension_choice_mix_control",
        "status records choices_declared",
        (("assigned", 3, 0), ("available", 4, 0)),
    ),
    (
        "extension",
        "extension_numeric_span_control",
        "status records",
        (("assigned", 3), ("available", 4)),
    ),
    (
        "extension",
        "extension_date_window_control",
        "status records dated_fields",
        (("assigned", 3, 0), ("available", 4, 0)),
    ),
    (
        "extension",
        "extension_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 3, 3, 0, 8, 9, 0), ("available", 4, 4, 0, 8, 8, 0)),
    ),
    (
        "extension",
        "extension_ref_status_mix_control",
        "status agent_status records targets",
        (("assigned", "applicant", 3, 3), ("available", "applicant", 4, 4)),
    ),
    (
        "extension",
        "extension_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 3, 3, 0, 0, 0, 0), ("available", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_choice_mix_control",
        "status records choices_declared",
        (("draft", 4, 0), ("testing", 3, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_numeric_span_control",
        "status records total_version span_version zero_version missing_version",
        (("draft", 4, 4, 0, 0, 0), ("testing", 3, 3, 0, 0, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_date_window_control",
        "status records dated_fields",
        (("draft", 4, 0), ("testing", 3, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 4, 4, 0, 6, 7, 0), ("testing", 3, 3, 0, 7, 7, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_status_mix_control",
        "status queue_status records targets",
        (("draft", "planned", 4, 4), ("testing", "planned", 3, 3)),
    ),
    (
        "ivr_flow",
        "ivr_flow_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 4, 4, 0, 0, 0, 0), ("testing", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
