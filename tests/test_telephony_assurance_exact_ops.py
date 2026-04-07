"""Assurance exact literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "trunk",
        "trunk_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "TRK-0003", "TRK-0003", 1, 0),
            ("provisioning", 2, 2, 0, "TRK-0001", "TRK-0002", 0, 2),
        ),
        0,
    ),
    (
        "trunk",
        "trunk_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_provider filled_channels "
            "filled_monthly_cost filled_site"
        ),
        (("active", 1, 1, 1, 1, 1, 0), ("provisioning", 2, 2, 2, 2, 2, 0)),
        0,
    ),
    (
        "trunk",
        "trunk_ref_integrity_assurance",
        {},
        "status records refs_declared linked_site unlinked_site targets_site",
        (("active", 1, 1, 0, 1, 0), ("provisioning", 2, 1, 0, 2, 0)),
        0,
    ),
    (
        "trunk",
        "trunk_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "provisioning",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "extension",
        "extension_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("assigned", 1, 1, 0, "EXT-0003", "EXT-0003", 1, 0),
            ("available", 2, 2, 0, "EXT-0001", "EXT-0002", 0, 2),
        ),
        0,
    ),
    (
        "extension",
        "extension_field_coverage_assurance",
        {},
        "status records filled_number filled_agent filled_queue filled_site",
        (("assigned", 1, 1, 1, 0, 0), ("available", 2, 2, 2, 0, 0)),
        0,
    ),
    (
        "extension",
        "extension_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_queue unlinked_queue targets_queue linked_site unlinked_site "
            "targets_site"
        ),
        (
            ("assigned", 1, 3, 1, 0, 1, 0, 1, 0, 0, 1, 0),
            ("available", 2, 3, 2, 0, 2, 0, 2, 0, 0, 2, 0),
        ),
        0,
    ),
    (
        "extension",
        "extension_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "assigned",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "available",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 2, 2, 0, "IVR-0001", "IVR-0002", 0, 2),
            ("testing", 1, 1, 0, "IVR-0003", "IVR-0003", 1, 0),
        ),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_field_coverage_assurance",
        {},
        "status records filled_name filled_queue filled_version filled_entry_number",
        (("draft", 2, 2, 2, 2, 2), ("testing", 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 2, 1, 2, 0, 2), ("testing", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "ivr_flow",
        "ivr_flow_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("testing", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "IVN-0001", "IVN-0002", 0, 2),
            ("retired", 1, 1, 0, "IVN-0003", "IVN-0003", 1, 0),
        ),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_field_coverage_assurance",
        {},
        "status records filled_flow filled_name filled_kind filled_digit",
        (("active", 2, 2, 2, 2, 0), ("retired", 1, 1, 1, 1, 0)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_ref_integrity_assurance",
        {},
        "status records refs_declared linked_flow unlinked_flow targets_flow",
        (("active", 2, 1, 2, 0, 2), ("retired", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "ivr_node",
        "ivr_node_timestamp_integrity_assurance",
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
        "recording",
        "recording_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("reviewed", 1, 1, 0, "REC-0003", "REC-0003", 1, 0),
            ("stored", 2, 2, 0, "REC-0001", "REC-0002", 0, 2),
        ),
        0,
    ),
    (
        "recording",
        "recording_field_coverage_assurance",
        {},
        (
            "status records filled_call filled_storage_ref filled_duration_seconds "
            "filled_recorded_at filled_retention_until filled_consent"
        ),
        (("reviewed", 1, 1, 1, 1, 1, 1, 1), ("stored", 2, 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "recording",
        "recording_ref_integrity_assurance",
        {},
        "status records refs_declared linked_call unlinked_call targets_call",
        (("reviewed", 1, 1, 1, 0, 1), ("stored", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "recording",
        "recording_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "reviewed",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("stored", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "RTP-0003", "RTP-0003", 1, 0),
            ("draft", 2, 2, 0, "RTP-0001", "RTP-0002", 0, 2),
        ),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_field_coverage_assurance",
        {},
        "status records filled_name filled_category filled_retain_days filled_legal_basis",
        (("active", 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "retention_policy",
        "retention_policy_timestamp_integrity_assurance",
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
