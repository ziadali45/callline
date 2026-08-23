"""Assurance variant4 literal scenario tables for the queues group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "queue",
        "queue_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "QUE-0007", "QUE-0011", 3, 2),
            ("planned", 6, 6, 0, "QUE-0001", "QUE-0006", 1, 5),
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
        (("active", 5, 5, 5, 5, 5, 5, 0), ("planned", 6, 6, 6, 6, 6, 6, 0)),
    ),
    (
        "queue",
        "queue_ref_integrity_assurance",
        (
            "status records refs_declared linked_client unlinked_client "
            "targets_client linked_overflow_queue unlinked_overflow_queue "
            "targets_overflow_queue"
        ),
        (("active", 5, 2, 5, 0, 5, 0, 5, 0), ("planned", 6, 2, 6, 0, 6, 0, 6, 0)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "skill",
        "skill_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "SKL-0007", "SKL-0011", 3, 2),
            ("draft", 6, 6, 0, "SKL-0001", "SKL-0006", 1, 5),
        ),
    ),
    (
        "skill",
        "skill_field_coverage_assurance",
        (
            "status records filled_name filled_category filled_description "
            "filled_certification_required"
        ),
        (("active", 5, 5, 5, 0, 5), ("draft", 6, 6, 6, 0, 6)),
    ),
    (
        "skill",
        "skill_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 5, 0), ("draft", 6, 0)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "queue_skill",
        "queue_skill_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 6, 6, 0, "QSK-0001", "QSK-0006", 1, 5),
            ("retired", 5, 5, 0, "QSK-0007", "QSK-0011", 3, 2),
        ),
    ),
    (
        "queue_skill",
        "queue_skill_field_coverage_assurance",
        ("status records filled_queue filled_skill filled_minimum_level filled_weight"),
        (("active", 6, 6, 6, 6, 6), ("retired", 5, 5, 5, 5, 5)),
    ),
    (
        "queue_skill",
        "queue_skill_ref_integrity_assurance",
        (
            "status records refs_declared linked_queue unlinked_queue "
            "targets_queue linked_skill unlinked_skill targets_skill"
        ),
        (("active", 6, 2, 6, 0, 6, 6, 0, 6), ("retired", 5, 2, 5, 0, 5, 5, 0, 5)),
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
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "sla_policy",
        "sla_policy_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "SLA-0007", "SLA-0011", 3, 2),
            ("draft", 6, 6, 0, "SLA-0001", "SLA-0006", 1, 5),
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
        (("active", 5, 5, 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6, 6, 6)),
    ),
    (
        "sla_policy",
        "sla_policy_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("active", 5, 1, 5, 0, 5), ("draft", 6, 1, 6, 0, 6)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "disposition",
        "disposition_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 6, 6, 0, "DSP-0001", "DSP-0006", 1, 5),
            ("retired", 5, 5, 0, "DSP-0007", "DSP-0011", 3, 2),
        ),
    ),
    (
        "disposition",
        "disposition_field_coverage_assurance",
        (
            "status records filled_name filled_category "
            "filled_requires_callback filled_counts_as_sale"
        ),
        (("active", 6, 6, 6, 6, 6), ("retired", 5, 5, 5, 5, 5)),
    ),
    (
        "disposition",
        "disposition_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 6, 0), ("retired", 5, 0)),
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
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "wrapup_code",
        "wrapup_code_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 6, 6, 0, "WRP-0001", "WRP-0006", 1, 5),
            ("retired", 5, 5, 0, "WRP-0007", "WRP-0011", 3, 2),
        ),
    ),
    (
        "wrapup_code",
        "wrapup_code_field_coverage_assurance",
        "status records filled_name filled_category filled_max_seconds",
        (("active", 6, 6, 6, 6), ("retired", 5, 5, 5, 5)),
    ),
    (
        "wrapup_code",
        "wrapup_code_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 6, 0), ("retired", 5, 0)),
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
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
