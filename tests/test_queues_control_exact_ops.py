"""Control exact literal scenario tables for the queues group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "queue",
        "queue_choice_mix_control",
        {},
        "channel status records share_bp",
        (("voice", "active", 1, 3333), ("voice", "planned", 2, 6666)),
        0,
    ),
    (
        "queue",
        "queue_numeric_span_control",
        {},
        (
            "status records total_priority span_priority zero_priority "
            "missing_priority total_target_answer_seconds "
            "span_target_answer_seconds zero_target_answer_seconds "
            "missing_target_answer_seconds"
        ),
        (("active", 1, 2, 0, 0, 0, 1, 0, 0, 0), ("planned", 2, 4, 0, 0, 0, 2, 0, 0, 0)),
        0,
    ),
    (
        "queue",
        "queue_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("planned", 2, 0)),
        0,
    ),
    (
        "queue",
        "queue_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("planned", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "queue",
        "queue_ref_status_mix_control",
        {},
        "status client_status records targets",
        (("active", "prospect", 1, 1), ("planned", "prospect", 2, 2)),
        0,
    ),
    (
        "queue",
        "queue_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("planned", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "skill",
        "skill_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    ("skill", "skill_numeric_span_control", {}, "status records", (("active", 1), ("draft", 2)), 0),
    (
        "skill",
        "skill_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "skill",
        "skill_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "skill",
        "skill_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "skill",
        "skill_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_numeric_span_control",
        {},
        (
            "status records total_minimum_level span_minimum_level "
            "zero_minimum_level missing_minimum_level total_weight span_weight "
            "zero_weight missing_weight"
        ),
        (("active", 2, 4, 0, 0, 0, 2, 0, 0, 0), ("retired", 1, 2, 0, 0, 0, 1, 0, 0, 0)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_date_window_control",
        {},
        "status records dated_fields",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 1, 1, 0), ("retired", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("active", "planned", 2, 2), ("retired", "planned", 1, 1)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("retired", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_numeric_span_control",
        {},
        (
            "status records total_answer_within_seconds span_answer_within_seconds "
            "zero_answer_within_seconds missing_answer_within_seconds "
            "total_answer_pct span_answer_pct zero_answer_pct missing_answer_pct "
            "total_resolution_hours span_resolution_hours zero_resolution_hours "
            "missing_resolution_hours total_penalty_per_point "
            "span_penalty_per_point zero_penalty_per_point "
            "missing_penalty_per_point"
        ),
        (
            ("active", 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 10000, 0, 0, 0),
            ("draft", 2, 2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 20000, 0, 0, 0),
        ),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("active", "planned", 1, 1), ("draft", "planned", 2, 2)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "disposition",
        "disposition_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "disposition",
        "disposition_numeric_span_control",
        {},
        "status records",
        (("active", 2), ("retired", 1)),
        0,
    ),
    (
        "disposition",
        "disposition_date_window_control",
        {},
        "status records dated_fields",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "disposition",
        "disposition_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 6, 6, 0), ("retired", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "disposition",
        "disposition_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "disposition",
        "disposition_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("retired", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_numeric_span_control",
        {},
        "status records total_max_seconds span_max_seconds zero_max_seconds missing_max_seconds",
        (("active", 2, 2, 0, 0, 0), ("retired", 1, 1, 0, 0, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_date_window_control",
        {},
        "status records dated_fields",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 6, 6, 0), ("retired", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("retired", 1, 1, 0, 0, 0, 0)),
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
