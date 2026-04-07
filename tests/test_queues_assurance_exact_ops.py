"""Assurance exact literal scenario tables for the queues group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "queue",
        "queue_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "QUE-0003", "QUE-0003", 1, 0),
            ("planned", 2, 2, 0, "QUE-0001", "QUE-0002", 0, 2),
        ),
        0,
    ),
    (
        "queue",
        "queue_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_client filled_channel "
            "filled_priority filled_target_answer_seconds filled_overflow_queue"
        ),
        (("active", 1, 1, 1, 1, 1, 1, 0), ("planned", 2, 2, 2, 2, 2, 2, 0)),
        0,
    ),
    (
        "queue",
        "queue_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_client unlinked_client "
            "targets_client linked_overflow_queue unlinked_overflow_queue "
            "targets_overflow_queue"
        ),
        (("active", 1, 2, 1, 0, 1, 0, 1, 0), ("planned", 2, 2, 2, 0, 2, 0, 2, 0)),
        0,
    ),
    (
        "queue",
        "queue_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "skill",
        "skill_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "SKL-0003", "SKL-0003", 1, 0),
            ("draft", 2, 2, 0, "SKL-0001", "SKL-0002", 0, 2),
        ),
        0,
    ),
    (
        "skill",
        "skill_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_category filled_description "
            "filled_certification_required"
        ),
        (("active", 1, 1, 1, 0, 1), ("draft", 2, 2, 2, 0, 2)),
        0,
    ),
    (
        "skill",
        "skill_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "skill",
        "skill_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "QSK-0001", "QSK-0002", 0, 2),
            ("retired", 1, 1, 0, "QSK-0003", "QSK-0003", 1, 0),
        ),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_field_coverage_assurance",
        {},
        "status records filled_queue filled_skill filled_minimum_level filled_weight",
        (("active", 2, 2, 2, 2, 2), ("retired", 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_queue unlinked_queue targets_queue "
            "linked_skill unlinked_skill targets_skill"
        ),
        (("active", 2, 2, 2, 0, 2, 2, 0, 2), ("retired", 1, 2, 1, 0, 1, 1, 0, 1)),
        0,
    ),
    (
        "queue_skill",
        "queue_skill_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "SLA-0003", "SLA-0003", 1, 0),
            ("draft", 2, 2, 0, "SLA-0001", "SLA-0002", 0, 2),
        ),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_name filled_answer_within_seconds "
            "filled_answer_pct filled_resolution_hours filled_penalty_per_point"
        ),
        (("active", 1, 1, 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("active", 1, 1, 1, 0, 1), ("draft", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "sla_policy",
        "sla_policy_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "disposition",
        "disposition_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "DSP-0001", "DSP-0002", 0, 2),
            ("retired", 1, 1, 0, "DSP-0003", "DSP-0003", 1, 0),
        ),
        0,
    ),
    (
        "disposition",
        "disposition_field_coverage_assurance",
        {},
        "status records filled_name filled_category filled_requires_callback filled_counts_as_sale",
        (("active", 2, 2, 2, 2, 2), ("retired", 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "disposition",
        "disposition_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "disposition",
        "disposition_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "WRP-0001", "WRP-0002", 0, 2),
            ("retired", 1, 1, 0, "WRP-0003", "WRP-0003", 1, 0),
        ),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_field_coverage_assurance",
        {},
        "status records filled_name filled_category filled_max_seconds",
        (("active", 2, 2, 2, 2), ("retired", 1, 1, 1, 1)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "wrapup_code",
        "wrapup_code_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
]


def seed_assurance_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
