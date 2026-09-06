"""Control variant3 literal scenario tables for the queues group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "queue",
        "queue_choice_mix_control",
        "channel status records share_bp",
        (("voice", "active", 4, 4444), ("voice", "planned", 5, 5555)),
    ),
    (
        "queue",
        "queue_numeric_span_control",
        (
            "status records total_priority span_priority zero_priority "
            "missing_priority total_target_answer_seconds "
            "span_target_answer_seconds zero_target_answer_seconds "
            "missing_target_answer_seconds"
        ),
        (("active", 4, 8, 0, 0, 0, 4, 0, 0, 0), ("planned", 5, 10, 0, 0, 0, 5, 0, 0, 0)),
    ),
    (
        "queue",
        "queue_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("planned", 5, 0)),
    ),
    (
        "queue",
        "queue_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 7, 7, 0), ("planned", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "queue",
        "queue_ref_status_mix_control",
        "status client_status records targets",
        (("active", "prospect", 4, 4), ("planned", "prospect", 5, 5)),
    ),
    (
        "queue",
        "queue_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("planned", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "skill",
        "skill_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    ("skill", "skill_numeric_span_control", "status records", (("active", 4), ("draft", 5))),
    (
        "skill",
        "skill_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "skill",
        "skill_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 6, 6, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "skill",
        "skill_ref_status_mix_control",
        "status records refs_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "skill",
        "skill_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "queue_skill",
        "queue_skill_choice_mix_control",
        "status records choices_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "queue_skill",
        "queue_skill_numeric_span_control",
        (
            "status records total_minimum_level span_minimum_level "
            "zero_minimum_level missing_minimum_level total_weight "
            "span_weight zero_weight missing_weight"
        ),
        (("active", 5, 10, 0, 0, 0, 5, 0, 0, 0), ("retired", 4, 8, 0, 0, 0, 4, 0, 0, 0)),
    ),
    (
        "queue_skill",
        "queue_skill_date_window_control",
        "status records dated_fields",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "queue_skill",
        "queue_skill_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 5, 5, 0, 1, 1, 0), ("retired", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "queue_skill",
        "queue_skill_ref_status_mix_control",
        "status queue_status records targets",
        (("active", "planned", 5, 5), ("retired", "planned", 4, 4)),
    ),
    (
        "queue_skill",
        "queue_skill_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 5, 5, 0, 0, 0, 0), ("retired", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "sla_policy",
        "sla_policy_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "sla_policy",
        "sla_policy_numeric_span_control",
        (
            "status records total_answer_within_seconds "
            "span_answer_within_seconds zero_answer_within_seconds "
            "missing_answer_within_seconds total_answer_pct span_answer_pct "
            "zero_answer_pct missing_answer_pct total_resolution_hours "
            "span_resolution_hours zero_resolution_hours "
            "missing_resolution_hours total_penalty_per_point "
            "span_penalty_per_point zero_penalty_per_point "
            "missing_penalty_per_point"
        ),
        (
            ("active", 4, 4, 0, 0, 0, 4, 0, 0, 0, 4, 0, 0, 0, 40000, 0, 0, 0),
            ("draft", 5, 5, 0, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0, 50000, 0, 0, 0),
        ),
    ),
    (
        "sla_policy",
        "sla_policy_date_window_control",
        "status records dated_fields",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "sla_policy",
        "sla_policy_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 7, 7, 0), ("draft", 5, 5, 0, 6, 7, 0)),
    ),
    (
        "sla_policy",
        "sla_policy_ref_status_mix_control",
        "status queue_status records targets",
        (("active", "planned", 4, 4), ("draft", "planned", 5, 5)),
    ),
    (
        "sla_policy",
        "sla_policy_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "disposition",
        "disposition_choice_mix_control",
        "status records choices_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "disposition",
        "disposition_numeric_span_control",
        "status records",
        (("active", 5), ("retired", 4)),
    ),
    (
        "disposition",
        "disposition_date_window_control",
        "status records dated_fields",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "disposition",
        "disposition_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 5, 5, 0, 6, 6, 0), ("retired", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "disposition",
        "disposition_ref_status_mix_control",
        "status records refs_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "disposition",
        "disposition_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 5, 5, 0, 0, 0, 0), ("retired", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_choice_mix_control",
        "status records choices_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_numeric_span_control",
        ("status records total_max_seconds span_max_seconds zero_max_seconds missing_max_seconds"),
        (("active", 5, 5, 0, 0, 0), ("retired", 4, 4, 0, 0, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_date_window_control",
        "status records dated_fields",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 5, 5, 0, 6, 6, 0), ("retired", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_ref_status_mix_control",
        "status records refs_declared",
        (("active", 5, 0), ("retired", 4, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 5, 5, 0, 0, 0, 0), ("retired", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
