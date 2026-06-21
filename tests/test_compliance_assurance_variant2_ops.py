"""Assurance variant2 literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "compliance_check_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 3, 3, 0, "CCK-0005", "CCK-0007", 1, 2),
            ("scheduled", 4, 4, 0, "CCK-0001", "CCK-0004", 1, 3),
        ),
    ),
    (
        "compliance_check",
        "compliance_check_field_coverage_assurance",
        ("status records filled_name filled_area filled_due_on filled_owner filled_evidence_ref"),
        (("in_progress", 3, 3, 3, 3, 3, 0), ("scheduled", 4, 4, 4, 4, 4, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_ref_integrity_assurance",
        "status records refs_declared",
        (("in_progress", 3, 0), ("scheduled", 4, 0)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "scheduled",
                4,
                0,
                0,
                4,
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
            ("in_progress", 3, 3, 0, "AUF-0005", "AUF-0007", 1, 2),
            ("open", 4, 4, 0, "AUF-0001", "AUF-0004", 1, 3),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_field_coverage_assurance",
        (
            "status records filled_compliance_check filled_title "
            "filled_severity filled_found_on filled_due_on"
        ),
        (("in_progress", 3, 3, 3, 3, 3, 3), ("open", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "audit_finding",
        "audit_finding_ref_integrity_assurance",
        (
            "status records refs_declared linked_compliance_check "
            "unlinked_compliance_check targets_compliance_check"
        ),
        (("in_progress", 3, 1, 3, 0, 3), ("open", 4, 1, 4, 0, 4)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "data_request",
        "data_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 3, 3, 0, "DAR-0005", "DAR-0007", 1, 2),
            ("received", 4, 4, 0, "DAR-0001", "DAR-0004", 1, 3),
        ),
    ),
    (
        "data_request",
        "data_request_field_coverage_assurance",
        ("status records filled_requester_ref filled_kind filled_received_on filled_due_on"),
        (("in_progress", 3, 3, 3, 3, 3), ("received", 4, 4, 4, 4, 4)),
    ),
    (
        "data_request",
        "data_request_ref_integrity_assurance",
        "status records refs_declared",
        (("in_progress", 3, 0), ("received", 4, 0)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "received",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "breach_incident",
        "breach_incident_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("contained", 3, 3, 0, "BRI-0005", "BRI-0007", 1, 2),
            ("reported", 4, 4, 0, "BRI-0001", "BRI-0004", 1, 3),
        ),
    ),
    (
        "breach_incident",
        "breach_incident_field_coverage_assurance",
        (
            "status records filled_title filled_severity "
            "filled_discovered_at filled_records_affected filled_notified"
        ),
        (("contained", 3, 3, 3, 3, 3, 3), ("reported", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "breach_incident",
        "breach_incident_ref_integrity_assurance",
        "status records refs_declared",
        (("contained", 3, 0), ("reported", 4, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "contained",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "reported",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "consent_record",
        "consent_record_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "CNS-0001", "CNS-0004", 1, 3),
            ("withdrawn", 3, 3, 0, "CNS-0005", "CNS-0007", 1, 2),
        ),
    ),
    (
        "consent_record",
        "consent_record_field_coverage_assurance",
        (
            "status records filled_customer_ref filled_purpose "
            "filled_granted filled_captured_at filled_source"
        ),
        (("active", 4, 4, 4, 4, 4, 4), ("withdrawn", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "consent_record",
        "consent_record_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("withdrawn", 3, 0)),
    ),
    (
        "consent_record",
        "consent_record_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "withdrawn",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "complaint",
        "complaint_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("investigating", 3, 3, 0, "CPL-0005", "CPL-0007", 1, 2),
            ("received", 4, 4, 0, "CPL-0001", "CPL-0004", 1, 3),
        ),
    ),
    (
        "complaint",
        "complaint_field_coverage_assurance",
        (
            "status records filled_client filled_customer_ref "
            "filled_category filled_received_at filled_severity"
        ),
        (("investigating", 3, 0, 3, 3, 3, 3), ("received", 4, 0, 4, 4, 4, 4)),
    ),
    (
        "complaint",
        "complaint_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("investigating", 3, 1, 0, 3, 0), ("received", 4, 1, 0, 4, 0)),
    ),
    (
        "complaint",
        "complaint_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "investigating",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "received",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
