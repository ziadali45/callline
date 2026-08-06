"""Control variant3 literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "trunk_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("provisioning", 5, 0)),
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
            ("active", 4, 4, 0, 0, 0, 40000, 0, 0, 0),
            ("provisioning", 5, 5, 0, 0, 0, 50000, 0, 0, 0),
        ),
    ),
    (
        "trunk",
        "trunk_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("provisioning", 5, 0)),
    ),
    (
        "trunk",
        "trunk_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 6, 6, 0), ("provisioning", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "trunk",
        "trunk_ref_status_mix_control",
        "status site_status records targets",
        (("active", None, 4, 0), ("provisioning", None, 5, 0)),
    ),
    (
        "trunk",
        "trunk_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("provisioning", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "extension",
        "extension_choice_mix_control",
        "status records choices_declared",
        (("assigned", 4, 0), ("available", 5, 0)),
    ),
    (
        "extension",
        "extension_numeric_span_control",
        "status records",
        (("assigned", 4), ("available", 5)),
    ),
    (
        "extension",
        "extension_date_window_control",
        "status records dated_fields",
        (("assigned", 4, 0), ("available", 5, 0)),
    ),
    (
        "extension",
        "extension_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 4, 4, 0, 9, 9, 0), ("available", 5, 5, 0, 8, 8, 0)),
    ),
    (
        "extension",
        "extension_ref_status_mix_control",
        "status agent_status records targets",
        (("assigned", "applicant", 4, 4), ("available", "applicant", 5, 5)),
    ),
    (
        "extension",
        "extension_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 4, 4, 0, 0, 0, 0), ("available", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("testing", 4, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_numeric_span_control",
        "status records total_version span_version zero_version missing_version",
        (("draft", 5, 5, 0, 0, 0), ("testing", 4, 4, 0, 0, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_date_window_control",
        "status records dated_fields",
        (("draft", 5, 0), ("testing", 4, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 6, 7, 0), ("testing", 4, 4, 0, 7, 7, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_status_mix_control",
        "status queue_status records targets",
        (("draft", "planned", 5, 5), ("testing", "planned", 4, 4)),
    ),
    (
        "ivr_flow",
        "ivr_flow_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("testing", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_choice_mix_control",
        "kind status records share_bp",
        (("menu", "active", 5, 5555), ("menu", "retired", 4, 4444)),
    ),
    (
        "ivr_node",
        "ivr_node_numeric_span_control",
        "status records",
        (("active", 5), ("retired", 4)),
    ),
    (
        "ivr_node",
        "ivr_node_date_window_control",
        "status records dated_fields",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 5, 5, 0, 6, 7, 0), ("retired", 4, 4, 0, 7, 7, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_ref_status_mix_control",
        "status flow_status records targets",
        (("active", "draft", 5, 5), ("retired", "draft", 4, 4)),
    ),
    (
        "ivr_node",
        "ivr_node_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 5, 5, 0, 0, 0, 0), ("retired", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "recording",
        "recording_choice_mix_control",
        "status records choices_declared",
        (("reviewed", 4, 0), ("stored", 5, 0)),
    ),
    (
        "recording",
        "recording_numeric_span_control",
        (
            "status records total_duration_seconds span_duration_seconds "
            "zero_duration_seconds missing_duration_seconds"
        ),
        (("reviewed", 4, 4, 0, 0, 0), ("stored", 5, 5, 0, 0, 0)),
    ),
    (
        "recording",
        "recording_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("reviewed", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("stored", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "recording",
        "recording_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("reviewed", 4, 4, 0, 1, 1, 0), ("stored", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "recording",
        "recording_ref_status_mix_control",
        "status call_status records targets",
        (("reviewed", "queued", 4, 4), ("stored", "queued", 5, 5)),
    ),
    (
        "recording",
        "recording_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("reviewed", 4, 4, 0, 0, 0, 0), ("stored", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_numeric_span_control",
        ("status records total_retain_days span_retain_days zero_retain_days missing_retain_days"),
        (("active", 4, 4, 0, 0, 0), ("draft", 5, 5, 0, 0, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 6, 6, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_ref_status_mix_control",
        "status records refs_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
