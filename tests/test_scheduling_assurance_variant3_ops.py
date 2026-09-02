"""Assurance variant3 literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "shift",
        "code_integrity_assurance",
        (
            ("in_progress", 4, 4, 0, "SHF-0006", "SHF-0009", 2, 2),
            ("scheduled", 5, 5, 0, "SHF-0001", "SHF-0005", 1, 4),
        ),
    ),
    (
        "shift",
        "field_coverage_assurance",
        (("in_progress", 4, 4, 4, 4, 4, 4), ("scheduled", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "shift",
        "ref_integrity_assurance",
        (("in_progress", 4, 2, 4, 0, 4, 4, 0, 4), ("scheduled", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "shift",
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
        "shift_swap",
        "code_integrity_assurance",
        (
            ("approved", 4, 4, 0, "SWP-0006", "SWP-0009", 2, 2),
            ("requested", 5, 5, 0, "SWP-0001", "SWP-0005", 1, 4),
        ),
    ),
    (
        "shift_swap",
        "field_coverage_assurance",
        (("approved", 4, 4, 4, 4, 0), ("requested", 5, 5, 5, 5, 0)),
    ),
    (
        "shift_swap",
        "ref_integrity_assurance",
        (
            ("approved", 4, 3, 4, 0, 4, 4, 0, 4, 4, 0, 4),
            ("requested", 5, 3, 5, 0, 5, 5, 0, 5, 5, 0, 5),
        ),
    ),
    (
        "shift_swap",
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
            (
                "requested",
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
        "absence",
        "code_integrity_assurance",
        (
            ("reported", 5, 5, 0, "ABS-0001", "ABS-0005", 1, 4),
            ("verified", 4, 4, 0, "ABS-0006", "ABS-0009", 2, 2),
        ),
    ),
    (
        "absence",
        "field_coverage_assurance",
        (("reported", 5, 5, 5, 5, 0), ("verified", 4, 4, 4, 4, 0)),
    ),
    (
        "absence",
        "ref_integrity_assurance",
        (("reported", 5, 1, 5, 0, 5), ("verified", 4, 1, 4, 0, 4)),
    ),
    (
        "absence",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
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
            (
                "verified",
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
        "leave_request",
        "code_integrity_assurance",
        (
            ("approved", 4, 4, 0, "LEV-0006", "LEV-0009", 2, 2),
            ("requested", 5, 5, 0, "LEV-0001", "LEV-0005", 1, 4),
        ),
    ),
    (
        "leave_request",
        "field_coverage_assurance",
        (("approved", 4, 4, 4, 4, 4, 4), ("requested", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "leave_request",
        "ref_integrity_assurance",
        (("approved", 4, 1, 4, 0, 4), ("requested", 5, 1, 5, 0, 5)),
    ),
    (
        "leave_request",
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
            (
                "requested",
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
        "overtime_request",
        "code_integrity_assurance",
        (
            ("approved", 4, 4, 0, "OVT-0006", "OVT-0009", 2, 2),
            ("requested", 5, 5, 0, "OVT-0001", "OVT-0005", 1, 4),
        ),
    ),
    (
        "overtime_request",
        "field_coverage_assurance",
        (("approved", 4, 4, 4, 4, 4, 4), ("requested", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "overtime_request",
        "ref_integrity_assurance",
        (("approved", 4, 1, 4, 0, 4), ("requested", 5, 1, 5, 0, 5)),
    ),
    (
        "overtime_request",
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
            (
                "requested",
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
        "holiday",
        "code_integrity_assurance",
        (
            ("declared", 5, 5, 0, "HOL-0001", "HOL-0005", 1, 4),
            ("observed", 4, 4, 0, "HOL-0006", "HOL-0009", 2, 2),
        ),
    ),
    (
        "holiday",
        "field_coverage_assurance",
        (("declared", 5, 5, 5, 0, 5), ("observed", 4, 4, 4, 0, 4)),
    ),
    (
        "holiday",
        "ref_integrity_assurance",
        (("declared", 5, 1, 0, 5, 0), ("observed", 4, 1, 0, 4, 0)),
    ),
    (
        "holiday",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "declared",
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
                "observed",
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
