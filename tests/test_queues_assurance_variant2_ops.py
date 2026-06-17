"""Assurance variant2 literal scenario tables for the queues group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "queue",
        "queue_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "QUE-0005", "QUE-0007", 1, 2),
            ("planned", 4, 4, 0, "QUE-0001", "QUE-0004", 1, 3),
        ),
    ),
    (
        "queue",
        "queue_field_coverage_assurance",
        (
            "status records filled_name filled_client filled_channel "
            "filled_priority filled_target_answer_seconds "
            "filled_overflow_queue"
        ),
        (("active", 3, 3, 3, 3, 3, 3, 0), ("planned", 4, 4, 4, 4, 4, 4, 0)),
    ),
    (
        "queue",
        "queue_ref_integrity_assurance",
        (
            "status records refs_declared linked_client unlinked_client "
            "targets_client linked_overflow_queue unlinked_overflow_queue "
            "targets_overflow_queue"
        ),
        (("active", 3, 2, 3, 0, 3, 0, 3, 0), ("planned", 4, 2, 4, 0, 4, 0, 4, 0)),
    ),
    (
        "queue",
        "queue_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "skill",
        "skill_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "SKL-0005", "SKL-0007", 1, 2),
            ("draft", 4, 4, 0, "SKL-0001", "SKL-0004", 1, 3),
        ),
    ),
    (
        "skill",
        "skill_field_coverage_assurance",
        (
            "status records filled_name filled_category filled_description "
            "filled_certification_required"
        ),
        (("active", 3, 3, 3, 0, 3), ("draft", 4, 4, 4, 0, 4)),
    ),
    (
        "skill",
        "skill_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 3, 0), ("draft", 4, 0)),
    ),
    (
        "skill",
        "skill_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "queue_skill",
        "queue_skill_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "QSK-0001", "QSK-0004", 1, 3),
            ("retired", 3, 3, 0, "QSK-0005", "QSK-0007", 1, 2),
        ),
    ),
    (
        "queue_skill",
        "queue_skill_field_coverage_assurance",
        ("status records filled_queue filled_skill filled_minimum_level filled_weight"),
        (("active", 4, 4, 4, 4, 4), ("retired", 3, 3, 3, 3, 3)),
    ),
    (
        "queue_skill",
        "queue_skill_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_skill unlinked_skill targets_skill"
        ),
        (("active", 4, 2, 4, 0, 4, 4, 0, 4), ("retired", 3, 2, 3, 0, 3, 3, 0, 3)),
    ),
    (
        "queue_skill",
        "queue_skill_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "sla_policy",
        "sla_policy_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "SLA-0005", "SLA-0007", 1, 2),
            ("draft", 4, 4, 0, "SLA-0001", "SLA-0004", 1, 3),
        ),
    ),
    (
        "sla_policy",
        "sla_policy_field_coverage_assurance",
        (
            "status records filled_queue filled_name "
            "filled_answer_within_seconds filled_answer_pct "
            "filled_resolution_hours filled_penalty_per_point"
        ),
        (("active", 3, 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "sla_policy",
        "sla_policy_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("active", 3, 1, 3, 0, 3), ("draft", 4, 1, 4, 0, 4)),
    ),
    (
        "sla_policy",
        "sla_policy_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "disposition",
        "disposition_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "DSP-0001", "DSP-0004", 1, 3),
            ("retired", 3, 3, 0, "DSP-0005", "DSP-0007", 1, 2),
        ),
    ),
    (
        "disposition",
        "disposition_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_requires_callback filled_counts_as_sale"
        ),
        (("active", 4, 4, 4, 4, 4), ("retired", 3, 3, 3, 3, 3)),
    ),
    (
        "disposition",
        "disposition_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("retired", 3, 0)),
    ),
    (
        "disposition",
        "disposition_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "wrapup_code",
        "wrapup_code_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "WRP-0001", "WRP-0004", 1, 3),
            ("retired", 3, 3, 0, "WRP-0005", "WRP-0007", 1, 2),
        ),
    ),
    (
        "wrapup_code",
        "wrapup_code_field_coverage_assurance",
        "status records filled_name filled_category filled_max_seconds",
        (("active", 4, 4, 4, 4), ("retired", 3, 3, 3, 3)),
    ),
    (
        "wrapup_code",
        "wrapup_code_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("retired", 3, 0)),
    ),
    (
        "wrapup_code",
        "wrapup_code_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
