"""Control variant literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "trunk_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("provisioning", 3, 0)),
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
            ("active", 2, 2, 0, 0, 0, 20000, 0, 0, 0),
            ("provisioning", 3, 3, 0, 0, 0, 30000, 0, 0, 0),
        ),
    ),
    (
        "trunk",
        "trunk_date_window_control",
        "status records dated_fields",
        (("active", 2, 0), ("provisioning", 3, 0)),
    ),
    (
        "trunk",
        "trunk_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("provisioning", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "trunk",
        "trunk_ref_status_mix_control",
        "status site_status records targets",
        (("active", None, 2, 0), ("provisioning", None, 3, 0)),
    ),
    (
        "trunk",
        "trunk_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("provisioning", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "extension",
        "extension_choice_mix_control",
        "status records choices_declared",
        (("assigned", 2, 0), ("available", 3, 0)),
    ),
    (
        "extension",
        "extension_numeric_span_control",
        "status records",
        (("assigned", 2), ("available", 3)),
    ),
    (
        "extension",
        "extension_date_window_control",
        "status records dated_fields",
        (("assigned", 2, 0), ("available", 3, 0)),
    ),
    (
        "extension",
        "extension_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 2, 2, 0, 8, 8, 0), ("available", 3, 3, 0, 8, 8, 0)),
    ),
    (
        "extension",
        "extension_ref_status_mix_control",
        "status agent_status records targets",
        (("assigned", "applicant", 2, 2), ("available", "applicant", 3, 3)),
    ),
    (
        "extension",
        "extension_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 2, 2, 0, 0, 0, 0), ("available", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_choice_mix_control",
        "status records choices_declared",
        (("draft", 3, 0), ("testing", 2, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_numeric_span_control",
        "status records total_version span_version zero_version missing_version",
        (("draft", 3, 3, 0, 0, 0), ("testing", 2, 2, 0, 0, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_date_window_control",
        "status records dated_fields",
        (("draft", 3, 0), ("testing", 2, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 3, 3, 0, 6, 6, 0), ("testing", 2, 2, 0, 7, 7, 0)),
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_status_mix_control",
        "status queue_status records targets",
        (("draft", "planned", 3, 3), ("testing", "planned", 2, 2)),
    ),
    (
        "ivr_flow",
        "ivr_flow_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 3, 3, 0, 0, 0, 0), ("testing", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_choice_mix_control",
        "kind status records share_bp",
        (("menu", "active", 3, 6000), ("menu", "retired", 2, 4000)),
    ),
    (
        "ivr_node",
        "ivr_node_numeric_span_control",
        "status records",
        (("active", 3), ("retired", 2)),
    ),
    (
        "ivr_node",
        "ivr_node_date_window_control",
        "status records dated_fields",
        (("active", 3, 0), ("retired", 2, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 6, 6, 0), ("retired", 2, 2, 0, 7, 7, 0)),
    ),
    (
        "ivr_node",
        "ivr_node_ref_status_mix_control",
        "status flow_status records targets",
        (("active", "draft", 3, 3), ("retired", "draft", 2, 2)),
    ),
    (
        "ivr_node",
        "ivr_node_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("retired", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "recording",
        "recording_choice_mix_control",
        "status records choices_declared",
        (("reviewed", 2, 0), ("stored", 3, 0)),
    ),
    (
        "recording",
        "recording_numeric_span_control",
        (
            "status records total_duration_seconds span_duration_seconds "
            "zero_duration_seconds missing_duration_seconds"
        ),
        (("reviewed", 2, 2, 0, 0, 0), ("stored", 3, 3, 0, 0, 0)),
    ),
    (
        "recording",
        "recording_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("reviewed", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("stored", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "recording",
        "recording_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("reviewed", 2, 2, 0, 1, 1, 0), ("stored", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "recording",
        "recording_ref_status_mix_control",
        "status call_status records targets",
        (("reviewed", "queued", 2, 2), ("stored", "queued", 3, 3)),
    ),
    (
        "recording",
        "recording_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("reviewed", 2, 2, 0, 0, 0, 0), ("stored", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("draft", 3, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_numeric_span_control",
        ("status records total_retain_days span_retain_days zero_retain_days missing_retain_days"),
        (("active", 2, 2, 0, 0, 0), ("draft", 3, 3, 0, 0, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_date_window_control",
        "status records dated_fields",
        (("active", 2, 0), ("draft", 3, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_ref_status_mix_control",
        "status records refs_declared",
        (("active", 2, 0), ("draft", 3, 0)),
    ),
    (
        "retention_policy",
        "retention_policy_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
