"""Assurance variant3 literal scenario tables for the people group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "agent",
        "code_integrity_assurance",
        (
            ("applicant", 5, 5, 0, "AGT-0001", "AGT-0005", 1, 4),
            ("training", 4, 4, 0, "AGT-0006", "AGT-0009", 2, 2),
        ),
    ),
    (
        "agent",
        "field_coverage_assurance",
        (("applicant", 5, 5, 5, 5, 5, 0, 5, 5), ("training", 4, 4, 4, 4, 4, 0, 4, 4)),
    ),
    (
        "agent",
        "ref_integrity_assurance",
        (("applicant", 5, 1, 0, 5, 0), ("training", 4, 1, 0, 4, 0)),
    ),
    (
        "agent",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            (
                "applicant",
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
                "training",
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
        "team",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "TEA-0006", "TEA-0009", 2, 2),
            ("forming", 5, 5, 0, "TEA-0001", "TEA-0005", 1, 4),
        ),
    ),
    ("team", "field_coverage_assurance", (("active", 4, 4, 0, 4, 0), ("forming", 5, 5, 0, 5, 0))),
    ("team", "ref_integrity_assurance", (("active", 4, 1, 0, 4, 0), ("forming", 5, 1, 0, 5, 0))),
    (
        "team",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("forming", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "team_member",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "TMB-0001", "TMB-0005", 1, 4),
            ("left", 4, 4, 0, "TMB-0006", "TMB-0009", 2, 2),
        ),
    ),
    (
        "team_member",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 5), ("left", 4, 4, 4, 4, 4)),
    ),
    (
        "team_member",
        "ref_integrity_assurance",
        (("active", 5, 2, 5, 0, 5, 5, 0, 5), ("left", 4, 2, 4, 0, 4, 4, 0, 4)),
    ),
    (
        "team_member",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("left", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "agent_skill",
        "code_integrity_assurance",
        (
            ("active", 5, 5, 0, "ASK-0001", "ASK-0005", 1, 4),
            ("expired", 4, 4, 0, "ASK-0006", "ASK-0009", 2, 2),
        ),
    ),
    (
        "agent_skill",
        "field_coverage_assurance",
        (("active", 5, 5, 5, 5, 0, 0), ("expired", 4, 4, 4, 4, 0, 0)),
    ),
    (
        "agent_skill",
        "ref_integrity_assurance",
        (("active", 5, 2, 5, 0, 5, 5, 0, 5), ("expired", 4, 2, 4, 0, 4, 4, 0, 4)),
    ),
    (
        "agent_skill",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("expired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "shift_pattern",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "SHP-0006", "SHP-0009", 2, 2),
            ("draft", 5, 5, 0, "SHP-0001", "SHP-0005", 1, 4),
        ),
    ),
    (
        "shift_pattern",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5)),
    ),
    ("shift_pattern", "ref_integrity_assurance", (("active", 4, 0), ("draft", 5, 0))),
    (
        "shift_pattern",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "roster_entry",
        "code_integrity_assurance",
        (
            ("planned", 5, 5, 0, "ROS-0001", "ROS-0005", 1, 4),
            ("published", 4, 4, 0, "ROS-0006", "ROS-0009", 2, 2),
        ),
    ),
    (
        "roster_entry",
        "field_coverage_assurance",
        (("planned", 5, 5, 5, 5, 0), ("published", 4, 4, 4, 4, 0)),
    ),
    (
        "roster_entry",
        "ref_integrity_assurance",
        (
            ("planned", 5, 3, 5, 0, 5, 5, 0, 5, 0, 5, 0),
            ("published", 4, 3, 4, 0, 4, 4, 0, 4, 0, 4, 0),
        ),
    ),
    (
        "roster_entry",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("planned", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
