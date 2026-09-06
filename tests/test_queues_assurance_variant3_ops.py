"""Assurance variant3 literal scenario tables for the queues group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "queue",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "QUE-0006", "QUE-0009", 2, 2),
            ("planned", 5, 5, 0, "QUE-0001", "QUE-0005", 1, 4),
        ),
    ),
    (
        "queue",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 4, 0), ("planned", 5, 5, 5, 5, 5, 5, 0)),
    ),
    (
        "queue",
        "ref_integrity_assurance",
        (("active", 4, 2, 4, 0, 4, 0, 4, 0), ("planned", 5, 2, 5, 0, 5, 0, 5, 0)),
    ),
    (
        "queue",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("planned", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "skill",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "SKL-0006", "SKL-0009", 2, 2),
            ("draft", 5, 5, 0, "SKL-0001", "SKL-0005", 1, 4),
        ),
    ),
    ("skill", "field_coverage_assurance", (("active", 4, 4, 4, 0, 4), ("draft", 5, 5, 5, 0, 5))),
    ("skill", "ref_integrity_assurance", (("active", 4, 0), ("draft", 5, 0))),
    (
        "skill",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "queue_skill",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "QSK-0001", "QSK-0005", 1, 4),
            ("retired", 4, 4, 0, "QSK-0006", "QSK-0009", 2, 2),
        ),
    ),
    (
        "queue_skill",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 5), ("retired", 4, 4, 4, 4, 4)),
    ),
    (
        "queue_skill",
        "ref_integrity_assurance",
        (("active", 5, 2, 5, 0, 5, 5, 0, 5), ("retired", 4, 2, 4, 0, 4, 4, 0, 4)),
    ),
    (
        "queue_skill",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "sla_policy",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "SLA-0006", "SLA-0009", 2, 2),
            ("draft", 5, 5, 0, "SLA-0001", "SLA-0005", 1, 4),
        ),
    ),
    (
        "sla_policy",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "sla_policy",
        "ref_integrity_assurance",
        (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5)),
    ),
    (
        "sla_policy",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "disposition",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "DSP-0001", "DSP-0005", 1, 4),
            ("retired", 4, 4, 0, "DSP-0006", "DSP-0009", 2, 2),
        ),
    ),
    (
        "disposition",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 5), ("retired", 4, 4, 4, 4, 4)),
    ),
    ("disposition", "ref_integrity_assurance", (("active", 5, 0), ("retired", 4, 0))),
    (
        "disposition",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "wrapup_code",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "WRP-0001", "WRP-0005", 1, 4),
            ("retired", 4, 4, 0, "WRP-0006", "WRP-0009", 2, 2),
        ),
    ),
    ("wrapup_code", "field_coverage_assurance", (("active", 5, 5, 5, 5), ("retired", 4, 4, 4, 4))),
    ("wrapup_code", "ref_integrity_assurance", (("active", 5, 0), ("retired", 4, 0))),
    (
        "wrapup_code",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
