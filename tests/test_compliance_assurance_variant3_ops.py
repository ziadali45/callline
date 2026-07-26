"""Assurance variant3 literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "compliance_check_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 4, 4, 0, "CCK-0006", "CCK-0009", 2, 2),
            ("scheduled", 5, 5, 0, "CCK-0001", "CCK-0005", 1, 4),
        ),
    ),
    (
        "compliance_check",
        "compliance_check_field_coverage_assurance",
        ("status records filled_name filled_area filled_due_on filled_owner filled_evidence_ref"),
        (("in_progress", 4, 4, 4, 4, 4, 0), ("scheduled", 5, 5, 5, 5, 5, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_ref_integrity_assurance",
        "status records refs_declared",
        (("in_progress", 4, 0), ("scheduled", 5, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "in_progress",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "scheduled",
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 4, 4, 0, "AUF-0006", "AUF-0009", 2, 2),
            ("open", 5, 5, 0, "AUF-0001", "AUF-0005", 1, 4),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_field_coverage_assurance",
        (
            "status records filled_compliance_check filled_title "
            "filled_severity filled_found_on filled_due_on"
        ),
        (("in_progress", 4, 4, 4, 4, 4, 4), ("open", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "audit_finding",
        "audit_finding_ref_integrity_assurance",
        (
            "status records refs_declared linked_compliance_check "
            "unlinked_compliance_check targets_compliance_check"
        ),
        (("in_progress", 4, 1, 4, 0, 4), ("open", 5, 1, 5, 0, 5)),
    ),
    (
        "audit_finding",
        "audit_finding_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "in_progress",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "data_request",
        "data_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 4, 4, 0, "DAR-0006", "DAR-0009", 2, 2),
            ("received", 5, 5, 0, "DAR-0001", "DAR-0005", 1, 4),
        ),
    ),
    (
        "data_request",
        "data_request_field_coverage_assurance",
        ("status records filled_requester_ref filled_kind filled_received_on filled_due_on"),
        (("in_progress", 4, 4, 4, 4, 4), ("received", 5, 5, 5, 5, 5)),
    ),
    (
        "data_request",
        "data_request_ref_integrity_assurance",
        "status records refs_declared",
        (("in_progress", 4, 0), ("received", 5, 0)),
    ),
    (
        "data_request",
        "data_request_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "in_progress",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "received",
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
