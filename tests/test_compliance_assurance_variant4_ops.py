"""Assurance variant4 literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "compliance_check_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 5, 5, 0, "CCK-0007", "CCK-0011", 3, 2),
            ("scheduled", 6, 6, 0, "CCK-0001", "CCK-0006", 1, 5),
        ),
    ),
    (
        "compliance_check",
        "compliance_check_field_coverage_assurance",
        ("status records filled_name filled_area filled_due_on filled_owner filled_evidence_ref"),
        (("in_progress", 5, 5, 5, 5, 5, 0), ("scheduled", 6, 6, 6, 6, 6, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_ref_integrity_assurance",
        "status records refs_declared",
        (("in_progress", 5, 0), ("scheduled", 6, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "scheduled",
                6,
                0,
                0,
                6,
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
            ("in_progress", 5, 5, 0, "AUF-0007", "AUF-0011", 3, 2),
            ("open", 6, 6, 0, "AUF-0001", "AUF-0006", 1, 5),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_field_coverage_assurance",
        (
            "status records filled_compliance_check filled_title "
            "filled_severity filled_found_on filled_due_on"
        ),
        (("in_progress", 5, 5, 5, 5, 5, 5), ("open", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "audit_finding",
        "audit_finding_ref_integrity_assurance",
        (
            "status records refs_declared linked_compliance_check "
            "unlinked_compliance_check targets_compliance_check"
        ),
        (("in_progress", 5, 1, 5, 0, 5), ("open", 6, 1, 6, 0, 6)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "data_request",
        "data_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 5, 5, 0, "DAR-0007", "DAR-0011", 3, 2),
            ("received", 6, 6, 0, "DAR-0001", "DAR-0006", 1, 5),
        ),
    ),
    (
        "data_request",
        "data_request_field_coverage_assurance",
        ("status records filled_requester_ref filled_kind filled_received_on filled_due_on"),
        (("in_progress", 5, 5, 5, 5, 5), ("received", 6, 6, 6, 6, 6)),
    ),
    (
        "data_request",
        "data_request_ref_integrity_assurance",
        "status records refs_declared",
        (("in_progress", 5, 0), ("received", 6, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "received",
                6,
                0,
                0,
                6,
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
            ("contained", 5, 5, 0, "BRI-0007", "BRI-0011", 3, 2),
            ("reported", 6, 6, 0, "BRI-0001", "BRI-0006", 1, 5),
        ),
    ),
    (
        "breach_incident",
        "breach_incident_field_coverage_assurance",
        (
            "status records filled_title filled_severity "
            "filled_discovered_at filled_records_affected filled_notified"
        ),
        (("contained", 5, 5, 5, 5, 5, 5), ("reported", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "breach_incident",
        "breach_incident_ref_integrity_assurance",
        "status records refs_declared",
        (("contained", 5, 0), ("reported", 6, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "reported",
                6,
                0,
                0,
                6,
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
            ("active", 6, 6, 0, "CNS-0001", "CNS-0006", 1, 5),
            ("withdrawn", 5, 5, 0, "CNS-0007", "CNS-0011", 3, 2),
        ),
    ),
    (
        "consent_record",
        "consent_record_field_coverage_assurance",
        (
            "status records filled_customer_ref filled_purpose "
            "filled_granted filled_captured_at filled_source"
        ),
        (("active", 6, 6, 6, 6, 6, 6), ("withdrawn", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "consent_record",
        "consent_record_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 6, 0), ("withdrawn", 5, 0)),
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
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "withdrawn",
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
        "complaint",
        "complaint_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("investigating", 5, 5, 0, "CPL-0007", "CPL-0011", 3, 2),
            ("received", 6, 6, 0, "CPL-0001", "CPL-0006", 1, 5),
        ),
    ),
    (
        "complaint",
        "complaint_field_coverage_assurance",
        (
            "status records filled_client filled_customer_ref "
            "filled_category filled_received_at filled_severity"
        ),
        (("investigating", 5, 0, 5, 5, 5, 5), ("received", 6, 0, 6, 6, 6, 6)),
    ),
    (
        "complaint",
        "complaint_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("investigating", 5, 1, 0, 5, 0), ("received", 6, 1, 0, 6, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "received",
                6,
                0,
                0,
                6,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
