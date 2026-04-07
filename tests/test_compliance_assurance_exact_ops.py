"""Assurance exact literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "compliance_check",
        "compliance_check_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("in_progress", 1, 1, 0, "CCK-0003", "CCK-0003", 1, 0),
            ("scheduled", 2, 2, 0, "CCK-0001", "CCK-0002", 0, 2),
        ),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_field_coverage_assurance",
        {},
        "status records filled_name filled_area filled_due_on filled_owner filled_evidence_ref",
        (("in_progress", 1, 1, 1, 1, 1, 0), ("scheduled", 2, 2, 2, 2, 2, 0)),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("in_progress", 1, 0), ("scheduled", 2, 0)),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "in_progress",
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
                "scheduled",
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
        "audit_finding",
        "audit_finding_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("in_progress", 1, 1, 0, "AUF-0003", "AUF-0003", 1, 0),
            ("open", 2, 2, 0, "AUF-0001", "AUF-0002", 0, 2),
        ),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_field_coverage_assurance",
        {},
        (
            "status records filled_compliance_check filled_title filled_severity "
            "filled_found_on filled_due_on"
        ),
        (("in_progress", 1, 1, 1, 1, 1, 1), ("open", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_compliance_check "
            "unlinked_compliance_check targets_compliance_check"
        ),
        (("in_progress", 1, 1, 1, 0, 1), ("open", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "in_progress",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("open", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "data_request",
        "data_request_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("in_progress", 1, 1, 0, "DAR-0003", "DAR-0003", 1, 0),
            ("received", 2, 2, 0, "DAR-0001", "DAR-0002", 0, 2),
        ),
        0,
    ),
    (
        "data_request",
        "data_request_field_coverage_assurance",
        {},
        "status records filled_requester_ref filled_kind filled_received_on filled_due_on",
        (("in_progress", 1, 1, 1, 1, 1), ("received", 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "data_request",
        "data_request_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("in_progress", 1, 0), ("received", 2, 0)),
        0,
    ),
    (
        "data_request",
        "data_request_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "in_progress",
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
                "received",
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
        "breach_incident",
        "breach_incident_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("contained", 1, 1, 0, "BRI-0003", "BRI-0003", 1, 0),
            ("reported", 2, 2, 0, "BRI-0001", "BRI-0002", 0, 2),
        ),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_field_coverage_assurance",
        {},
        (
            "status records filled_title filled_severity filled_discovered_at "
            "filled_records_affected filled_notified"
        ),
        (("contained", 1, 1, 1, 1, 1, 1), ("reported", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("contained", 1, 0), ("reported", 2, 0)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "contained",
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
                "reported",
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
        "consent_record",
        "consent_record_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "CNS-0001", "CNS-0002", 0, 2),
            ("withdrawn", 1, 1, 0, "CNS-0003", "CNS-0003", 1, 0),
        ),
        0,
    ),
    (
        "consent_record",
        "consent_record_field_coverage_assurance",
        {},
        (
            "status records filled_customer_ref filled_purpose filled_granted "
            "filled_captured_at filled_source"
        ),
        (("active", 2, 2, 2, 2, 2, 2), ("withdrawn", 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "consent_record",
        "consent_record_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("withdrawn", 1, 0)),
        0,
    ),
    (
        "consent_record",
        "consent_record_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "withdrawn",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "complaint",
        "complaint_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("investigating", 1, 1, 0, "CPL-0003", "CPL-0003", 1, 0),
            ("received", 2, 2, 0, "CPL-0001", "CPL-0002", 0, 2),
        ),
        0,
    ),
    (
        "complaint",
        "complaint_field_coverage_assurance",
        {},
        (
            "status records filled_client filled_customer_ref filled_category "
            "filled_received_at filled_severity"
        ),
        (("investigating", 1, 0, 1, 1, 1, 1), ("received", 2, 0, 2, 2, 2, 2)),
        0,
    ),
    (
        "complaint",
        "complaint_ref_integrity_assurance",
        {},
        "status records refs_declared linked_client unlinked_client targets_client",
        (("investigating", 1, 1, 0, 1, 0), ("received", 2, 1, 0, 2, 0)),
        0,
    ),
    (
        "complaint",
        "complaint_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "investigating",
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
                "received",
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
