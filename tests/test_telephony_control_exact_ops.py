"""Control exact literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "trunk",
        "trunk_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("provisioning", 2, 0)),
        0,
    ),
    (
        "trunk",
        "trunk_numeric_span_control",
        {},
        (
            "status records total_channels span_channels zero_channels "
            "missing_channels total_monthly_cost span_monthly_cost "
            "zero_monthly_cost missing_monthly_cost"
        ),
        (
            ("active", 1, 1, 0, 0, 0, 10000, 0, 0, 0),
            ("provisioning", 2, 2, 0, 0, 0, 20000, 0, 0, 0),
        ),
        0,
    ),
    (
        "trunk",
        "trunk_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("provisioning", 2, 0)),
        0,
    ),
    (
        "trunk",
        "trunk_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("provisioning", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "trunk",
        "trunk_ref_status_mix_control",
        {},
        "status site_status records targets",
        (("active", None, 1, 0), ("provisioning", None, 2, 0)),
        0,
    ),
    (
        "trunk",
        "trunk_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("provisioning", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "extension",
        "extension_choice_mix_control",
        {},
        "status records choices_declared",
        (("assigned", 1, 0), ("available", 2, 0)),
        0,
    ),
    (
        "extension",
        "extension_numeric_span_control",
        {},
        "status records",
        (("assigned", 1), ("available", 2)),
        0,
    ),
    (
        "extension",
        "extension_date_window_control",
        {},
        "status records dated_fields",
        (("assigned", 1, 0), ("available", 2, 0)),
        0,
    ),
    (
        "extension",
        "extension_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("assigned", 1, 1, 0, 8, 8, 0), ("available", 2, 2, 0, 8, 8, 0)),
        0,
    ),
    (
        "extension",
        "extension_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("assigned", "applicant", 1, 1), ("available", "applicant", 2, 2)),
        0,
    ),
    (
        "extension",
        "extension_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("assigned", 1, 1, 0, 0, 0, 0), ("available", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("testing", 1, 0)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_numeric_span_control",
        {},
        "status records total_version span_version zero_version missing_version",
        (("draft", 2, 2, 0, 0, 0), ("testing", 1, 1, 0, 0, 0)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_date_window_control",
        {},
        "status records dated_fields",
        (("draft", 2, 0), ("testing", 1, 0)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 6, 6, 0), ("testing", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("draft", "planned", 2, 2), ("testing", "planned", 1, 1)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("testing", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_choice_mix_control",
        {},
        "kind status records share_bp",
        (("menu", "active", 2, 6666), ("menu", "retired", 1, 3333)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_numeric_span_control",
        {},
        "status records",
        (("active", 2), ("retired", 1)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_date_window_control",
        {},
        "status records dated_fields",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 6, 6, 0), ("retired", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_ref_status_mix_control",
        {},
        "status flow_status records targets",
        (("active", "draft", 2, 2), ("retired", "draft", 1, 1)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("retired", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "recording",
        "recording_choice_mix_control",
        {},
        "status records choices_declared",
        (("reviewed", 1, 0), ("stored", 2, 0)),
        0,
    ),
    (
        "recording",
        "recording_numeric_span_control",
        {},
        (
            "status records total_duration_seconds span_duration_seconds "
            "zero_duration_seconds missing_duration_seconds"
        ),
        (("reviewed", 1, 1, 0, 0, 0), ("stored", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "recording",
        "recording_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("reviewed", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("stored", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "recording",
        "recording_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("reviewed", 1, 1, 0, 1, 1, 0), ("stored", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "recording",
        "recording_ref_status_mix_control",
        {},
        "status call_status records targets",
        (("reviewed", "queued", 1, 1), ("stored", "queued", 2, 2)),
        0,
    ),
    (
        "recording",
        "recording_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("reviewed", 1, 1, 0, 0, 0, 0), ("stored", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_numeric_span_control",
        {},
        "status records total_retain_days span_retain_days zero_retain_days missing_retain_days",
        (("active", 1, 1, 0, 0, 0), ("draft", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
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
