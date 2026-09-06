"""Assurance variant3 literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "forecast",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "FOR-0001", "FOR-0005", 1, 4),
            ("published", 4, 4, 0, "FOR-0006", "FOR-0009", 2, 2),
        ),
    ),
    (
        "forecast",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5, 5), ("published", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "forecast",
        "ref_integrity_assurance",
        (("draft", 5, 1, 5, 0, 5), ("published", 4, 1, 4, 0, 4)),
    ),
    (
        "forecast",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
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
        "staffing_plan",
        "code_integrity_assurance",
        (
            ("approved", 4, 4, 0, "STF-0006", "STF-0009", 2, 2),
            ("draft", 5, 5, 0, "STF-0001", "STF-0005", 1, 4),
        ),
    ),
    (
        "staffing_plan",
        "field_coverage_assurance",
        (("approved", 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "staffing_plan",
        "ref_integrity_assurance",
        (("approved", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5)),
    ),
    (
        "staffing_plan",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "approved",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "adherence_event",
        "code_integrity_assurance",
        (
            ("excused", 4, 4, 0, "ADH-0006", "ADH-0009", 2, 2),
            ("recorded", 5, 5, 0, "ADH-0001", "ADH-0005", 1, 4),
        ),
    ),
    (
        "adherence_event",
        "field_coverage_assurance",
        (("excused", 4, 4, 0, 4, 4, 4), ("recorded", 5, 5, 0, 5, 5, 5)),
    ),
    (
        "adherence_event",
        "ref_integrity_assurance",
        (("excused", 4, 2, 4, 0, 4, 0, 4, 0), ("recorded", 5, 2, 5, 0, 5, 0, 5, 0)),
    ),
    (
        "adherence_event",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("excused", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "recorded",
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
        "aux_code",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "AUX-0001", "AUX-0005", 1, 4),
            ("retired", 4, 4, 0, "AUX-0006", "AUX-0009", 2, 2),
        ),
    ),
    (
        "aux_code",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 5), ("retired", 4, 4, 4, 4, 4)),
    ),
    ("aux_code", "ref_integrity_assurance", (("active", 5, 0), ("retired", 4, 0))),
    (
        "aux_code",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "break_entry",
        "code_integrity_assurance",
        (
            ("closed", 4, 4, 0, "BRK-0006", "BRK-0009", 2, 2),
            ("open", 5, 5, 0, "BRK-0001", "BRK-0005", 1, 4),
        ),
    ),
    (
        "break_entry",
        "field_coverage_assurance",
        (("closed", 4, 4, 4, 4, 0, 4), ("open", 5, 5, 5, 5, 0, 5)),
    ),
    (
        "break_entry",
        "ref_integrity_assurance",
        (("closed", 4, 2, 4, 0, 4, 4, 0, 4), ("open", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "break_entry",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("closed", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "service_snapshot",
        "code_integrity_assurance",
        (
            ("captured", 5, 5, 0, "SNP-0001", "SNP-0005", 1, 4),
            ("reviewed", 4, 4, 0, "SNP-0006", "SNP-0009", 2, 2),
        ),
    ),
    (
        "service_snapshot",
        "field_coverage_assurance",
        (("captured", 5, 5, 5, 5, 5, 5, 5), ("reviewed", 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "service_snapshot",
        "ref_integrity_assurance",
        (("captured", 5, 1, 5, 0, 5), ("reviewed", 4, 1, 4, 0, 4)),
    ),
    (
        "service_snapshot",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "captured",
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
