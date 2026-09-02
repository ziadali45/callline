"""Assurance variant3 literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "code_integrity_assurance",
        (
            ("in_progress", 4, 4, 0, "CCK-0006", "CCK-0009", 2, 2),
            ("scheduled", 5, 5, 0, "CCK-0001", "CCK-0005", 1, 4),
        ),
    ),
    (
        "compliance_check",
        "field_coverage_assurance",
        (("in_progress", 4, 4, 4, 4, 4, 0), ("scheduled", 5, 5, 5, 5, 5, 0)),
    ),
    ("compliance_check", "ref_integrity_assurance", (("in_progress", 4, 0), ("scheduled", 5, 0))),
    (
        "compliance_check",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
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
        "code_integrity_assurance",
        (
            ("in_progress", 4, 4, 0, "AUF-0006", "AUF-0009", 2, 2),
            ("open", 5, 5, 0, "AUF-0001", "AUF-0005", 1, 4),
        ),
    ),
    (
        "audit_finding",
        "field_coverage_assurance",
        (("in_progress", 4, 4, 4, 4, 4, 4), ("open", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "audit_finding",
        "ref_integrity_assurance",
        (("in_progress", 4, 1, 4, 0, 4), ("open", 5, 1, 5, 0, 5)),
    ),
    (
        "audit_finding",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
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
        "code_integrity_assurance",
        (
            ("in_progress", 4, 4, 0, "DAR-0006", "DAR-0009", 2, 2),
            ("received", 5, 5, 0, "DAR-0001", "DAR-0005", 1, 4),
        ),
    ),
    (
        "data_request",
        "field_coverage_assurance",
        (("in_progress", 4, 4, 4, 4, 4), ("received", 5, 5, 5, 5, 5)),
    ),
    ("data_request", "ref_integrity_assurance", (("in_progress", 4, 0), ("received", 5, 0))),
    (
        "data_request",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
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
    (
        "breach_incident",
        "code_integrity_assurance",
        (
            ("contained", 4, 4, 0, "BRI-0006", "BRI-0009", 2, 2),
            ("reported", 5, 5, 0, "BRI-0001", "BRI-0005", 1, 4),
        ),
    ),
    (
        "breach_incident",
        "field_coverage_assurance",
        (("contained", 4, 4, 4, 4, 4, 4), ("reported", 5, 5, 5, 5, 5, 5)),
    ),
    ("breach_incident", "ref_integrity_assurance", (("contained", 4, 0), ("reported", 5, 0))),
    (
        "breach_incident",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "contained",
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
                "reported",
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
        "consent_record",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "CNS-0001", "CNS-0005", 1, 4),
            ("withdrawn", 4, 4, 0, "CNS-0006", "CNS-0009", 2, 2),
        ),
    ),
    (
        "consent_record",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 5, 5), ("withdrawn", 4, 4, 4, 4, 4, 4)),
    ),
    ("consent_record", "ref_integrity_assurance", (("active", 5, 0), ("withdrawn", 4, 0))),
    (
        "consent_record",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "withdrawn",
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
        "complaint",
        "code_integrity_assurance",
        (
            ("investigating", 4, 4, 0, "CPL-0006", "CPL-0009", 2, 2),
            ("received", 5, 5, 0, "CPL-0001", "CPL-0005", 1, 4),
        ),
    ),
    (
        "complaint",
        "field_coverage_assurance",
        (("investigating", 4, 0, 4, 4, 4, 4), ("received", 5, 0, 5, 5, 5, 5)),
    ),
    (
        "complaint",
        "ref_integrity_assurance",
        (("investigating", 4, 1, 0, 4, 0), ("received", 5, 1, 0, 5, 0)),
    ),
    (
        "complaint",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "investigating",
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
