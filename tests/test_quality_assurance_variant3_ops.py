"""Assurance variant3 literal scenario tables for the quality group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "qa_criterion",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "QAC-0006", "QAC-0009", 2, 2),
            ("draft", 5, 5, 0, "QAC-0001", "QAC-0005", 1, 4),
        ),
    ),
    (
        "qa_criterion",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 0), ("draft", 5, 5, 5, 5, 5, 0)),
    ),
    ("qa_criterion", "ref_integrity_assurance", (("active", 4, 0), ("draft", 5, 0))),
    (
        "qa_criterion",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "qa_evaluation",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "QAE-0001", "QAE-0005", 1, 4),
            ("submitted", 4, 4, 0, "QAE-0006", "QAE-0009", 2, 2),
        ),
    ),
    (
        "qa_evaluation",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 0, 5, 5, 0), ("submitted", 4, 4, 4, 0, 4, 4, 0)),
    ),
    (
        "qa_evaluation",
        "ref_integrity_assurance",
        (
            ("draft", 5, 3, 5, 0, 5, 5, 0, 5, 0, 5, 0),
            ("submitted", 4, 3, 4, 0, 4, 4, 0, 4, 0, 4, 0),
        ),
    ),
    (
        "qa_evaluation",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
        "coaching_session",
        "code_integrity_assurance",
        (
            ("completed", 4, 4, 0, "COA-0006", "COA-0009", 2, 2),
            ("scheduled", 5, 5, 0, "COA-0001", "COA-0005", 1, 4),
        ),
    ),
    (
        "coaching_session",
        "field_coverage_assurance",
        (("completed", 4, 4, 4, 4, 4, 0, 0), ("scheduled", 5, 5, 5, 5, 5, 0, 0)),
    ),
    (
        "coaching_session",
        "ref_integrity_assurance",
        (("completed", 4, 2, 4, 0, 4, 4, 0, 4), ("scheduled", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "coaching_session",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "completed",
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
        "training_course",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "TRC-0001", "TRC-0005", 1, 4),
            ("open", 4, 4, 0, "TRC-0006", "TRC-0009", 2, 2),
        ),
    ),
    (
        "training_course",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5, 0), ("open", 4, 4, 4, 4, 4, 0)),
    ),
    (
        "training_course",
        "ref_integrity_assurance",
        (("draft", 5, 1, 0, 5, 0), ("open", 4, 1, 0, 4, 0)),
    ),
    (
        "training_course",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "training_enrollment",
        "code_integrity_assurance",
        (
            ("attending", 4, 4, 0, "TRE-0006", "TRE-0009", 2, 2),
            ("enrolled", 5, 5, 0, "TRE-0001", "TRE-0005", 1, 4),
        ),
    ),
    (
        "training_enrollment",
        "field_coverage_assurance",
        (("attending", 4, 4, 4, 4, 0), ("enrolled", 5, 5, 5, 5, 0)),
    ),
    (
        "training_enrollment",
        "ref_integrity_assurance",
        (("attending", 4, 2, 4, 0, 4, 4, 0, 4), ("enrolled", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "training_enrollment",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "attending",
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
                "enrolled",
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
        "performance_review",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "PRV-0001", "PRV-0005", 1, 4),
            ("shared", 4, 4, 0, "PRV-0006", "PRV-0009", 2, 2),
        ),
    ),
    (
        "performance_review",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5, 5), ("shared", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "performance_review",
        "ref_integrity_assurance",
        (("draft", 5, 2, 5, 0, 5, 5, 0, 5), ("shared", 4, 2, 4, 0, 4, 4, 0, 4)),
    ),
    (
        "performance_review",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("shared", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
