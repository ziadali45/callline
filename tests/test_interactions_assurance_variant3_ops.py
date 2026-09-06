"""Assurance variant3 literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "call",
        "code_integrity_assurance",
        (
            ("queued", 5, 5, 0, "CAL-0001", "CAL-0005", 1, 4),
            ("ringing", 4, 4, 0, "CAL-0006", "CAL-0009", 2, 2),
        ),
    ),
    (
        "call",
        "field_coverage_assurance",
        (("queued", 5, 5, 0, 5, 5, 5, 5, 5, 0), ("ringing", 4, 4, 0, 4, 4, 4, 4, 4, 0)),
    ),
    (
        "call",
        "ref_integrity_assurance",
        (("queued", 5, 3, 5, 0, 5, 0, 5, 0, 0, 5, 0), ("ringing", 4, 3, 4, 0, 4, 0, 4, 0, 0, 4, 0)),
    ),
    (
        "call",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("queued", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ringing", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "interaction",
        "code_integrity_assurance",
        (
            ("open", 5, 5, 0, "INT-0001", "INT-0005", 1, 4),
            ("pending", 4, 4, 0, "INT-0006", "INT-0009", 2, 2),
        ),
    ),
    (
        "interaction",
        "field_coverage_assurance",
        (("open", 5, 5, 0, 5, 5, 5, 0, 5), ("pending", 4, 4, 0, 4, 4, 4, 0, 4)),
    ),
    (
        "interaction",
        "ref_integrity_assurance",
        (("open", 5, 2, 5, 0, 5, 0, 5, 0), ("pending", 4, 2, 4, 0, 4, 0, 4, 0)),
    ),
    (
        "interaction",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("pending", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "callback",
        "code_integrity_assurance",
        (
            ("due", 4, 4, 0, "CBK-0006", "CBK-0009", 2, 2),
            ("scheduled", 5, 5, 0, "CBK-0001", "CBK-0005", 1, 4),
        ),
    ),
    (
        "callback",
        "field_coverage_assurance",
        (("due", 4, 4, 0, 4, 4, 4, 4), ("scheduled", 5, 5, 0, 5, 5, 5, 5)),
    ),
    (
        "callback",
        "ref_integrity_assurance",
        (("due", 4, 2, 4, 0, 4, 0, 4, 0), ("scheduled", 5, 2, 5, 0, 5, 0, 5, 0)),
    ),
    (
        "callback",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("due", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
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
        "ticket",
        "code_integrity_assurance",
        (
            ("assigned", 4, 4, 0, "TCK-0006", "TCK-0009", 2, 2),
            ("open", 5, 5, 0, "TCK-0001", "TCK-0005", 1, 4),
        ),
    ),
    (
        "ticket",
        "field_coverage_assurance",
        (("assigned", 4, 4, 0, 4, 4, 4, 4, 4), ("open", 5, 5, 0, 5, 5, 5, 5, 5)),
    ),
    (
        "ticket",
        "ref_integrity_assurance",
        (("assigned", 4, 2, 4, 0, 4, 0, 4, 0), ("open", 5, 2, 5, 0, 5, 0, 5, 0)),
    ),
    (
        "ticket",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "assigned",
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
        "escalation",
        "code_integrity_assurance",
        (
            ("acknowledged", 4, 4, 0, "ESC-0006", "ESC-0009", 2, 2),
            ("raised", 5, 5, 0, "ESC-0001", "ESC-0005", 1, 4),
        ),
    ),
    (
        "escalation",
        "field_coverage_assurance",
        (("acknowledged", 4, 4, 4, 4, 4, 4), ("raised", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "escalation",
        "ref_integrity_assurance",
        (("acknowledged", 4, 2, 4, 0, 4, 4, 0, 4), ("raised", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "escalation",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "acknowledged",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("raised", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "survey_response",
        "code_integrity_assurance",
        (
            ("received", 5, 5, 0, "SUR-0001", "SUR-0005", 1, 4),
            ("reviewed", 4, 4, 0, "SUR-0006", "SUR-0009", 2, 2),
        ),
    ),
    (
        "survey_response",
        "field_coverage_assurance",
        (("received", 5, 0, 5, 5, 0, 5), ("reviewed", 4, 0, 4, 4, 0, 4)),
    ),
    (
        "survey_response",
        "ref_integrity_assurance",
        (("received", 5, 2, 0, 5, 0, 5, 0, 5), ("reviewed", 4, 2, 0, 4, 0, 4, 0, 4)),
    ),
    (
        "survey_response",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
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
            (
                "reviewed",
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
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
