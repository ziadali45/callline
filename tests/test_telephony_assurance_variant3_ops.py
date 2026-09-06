"""Assurance variant3 literal scenario tables for the telephony group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "trunk",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "TRK-0006", "TRK-0009", 2, 2),
            ("provisioning", 5, 5, 0, "TRK-0001", "TRK-0005", 1, 4),
        ),
    ),
    (
        "trunk",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 0), ("provisioning", 5, 5, 5, 5, 5, 0)),
    ),
    (
        "trunk",
        "ref_integrity_assurance",
        (("active", 4, 1, 0, 4, 0), ("provisioning", 5, 1, 0, 5, 0)),
    ),
    (
        "trunk",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "provisioning",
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
        "extension",
        "code_integrity_assurance",
        (
            ("assigned", 4, 4, 0, "EXT-0006", "EXT-0009", 2, 2),
            ("available", 5, 5, 0, "EXT-0001", "EXT-0005", 1, 4),
        ),
    ),
    (
        "extension",
        "field_coverage_assurance",
        (("assigned", 4, 4, 4, 0, 0), ("available", 5, 5, 5, 0, 0)),
    ),
    (
        "extension",
        "ref_integrity_assurance",
        (
            ("assigned", 4, 3, 4, 0, 4, 0, 4, 0, 0, 4, 0),
            ("available", 5, 3, 5, 0, 5, 0, 5, 0, 0, 5, 0),
        ),
    ),
    (
        "extension",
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
            (
                "available",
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
        "ivr_flow",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "IVR-0001", "IVR-0005", 1, 4),
            ("testing", 4, 4, 0, "IVR-0006", "IVR-0009", 2, 2),
        ),
    ),
    (
        "ivr_flow",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5), ("testing", 4, 4, 4, 4, 4)),
    ),
    ("ivr_flow", "ref_integrity_assurance", (("draft", 5, 1, 5, 0, 5), ("testing", 4, 1, 4, 0, 4))),
    (
        "ivr_flow",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("testing", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "ivr_node",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "IVN-0001", "IVN-0005", 1, 4),
            ("retired", 4, 4, 0, "IVN-0006", "IVN-0009", 2, 2),
        ),
    ),
    (
        "ivr_node",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 0), ("retired", 4, 4, 4, 4, 0)),
    ),
    (
        "ivr_node",
        "ref_integrity_assurance",
        (("active", 5, 1, 5, 0, 5), ("retired", 4, 1, 4, 0, 4)),
    ),
    (
        "ivr_node",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "recording",
        "code_integrity_assurance",
        (
            ("reviewed", 4, 4, 0, "REC-0006", "REC-0009", 2, 2),
            ("stored", 5, 5, 0, "REC-0001", "REC-0005", 1, 4),
        ),
    ),
    (
        "recording",
        "field_coverage_assurance",
        (("reviewed", 4, 4, 4, 4, 4, 4, 4), ("stored", 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "recording",
        "ref_integrity_assurance",
        (("reviewed", 4, 1, 4, 0, 4), ("stored", 5, 1, 5, 0, 5)),
    ),
    (
        "recording",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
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
            ("stored", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "retention_policy",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "RTP-0006", "RTP-0009", 2, 2),
            ("draft", 5, 5, 0, "RTP-0001", "RTP-0005", 1, 4),
        ),
    ),
    (
        "retention_policy",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5)),
    ),
    ("retention_policy", "ref_integrity_assurance", (("active", 4, 0), ("draft", 5, 0))),
    (
        "retention_policy",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
