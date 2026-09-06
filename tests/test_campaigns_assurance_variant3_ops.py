"""Assurance variant3 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "CMP-0006", "CMP-0009", 2, 2),
            ("draft", 5, 5, 0, "CMP-0001", "CMP-0005", 1, 4),
        ),
    ),
    (
        "campaign",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5)),
    ),
    ("campaign", "ref_integrity_assurance", (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5))),
    (
        "campaign",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "campaign_list",
        "code_integrity_assurance",
        (
            ("loading", 5, 5, 0, "CML-0001", "CML-0005", 1, 4),
            ("ready", 4, 4, 0, "CML-0006", "CML-0009", 2, 2),
        ),
    ),
    (
        "campaign_list",
        "field_coverage_assurance",
        (("loading", 5, 5, 5, 5, 5, 5), ("ready", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "campaign_list",
        "ref_integrity_assurance",
        (("loading", 5, 1, 5, 0, 5), ("ready", 4, 1, 4, 0, 4)),
    ),
    (
        "campaign_list",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("loading", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead",
        "code_integrity_assurance",
        (
            ("new", 5, 5, 0, "LED-0001", "LED-0005", 1, 4),
            ("queued", 4, 4, 0, "LED-0006", "LED-0009", 2, 2),
        ),
    ),
    (
        "lead",
        "field_coverage_assurance",
        (("new", 5, 5, 5, 5, 5, 5, 0), ("queued", 4, 4, 4, 4, 4, 4, 0)),
    ),
    ("lead", "ref_integrity_assurance", (("new", 5, 1, 5, 0, 5), ("queued", 4, 1, 4, 0, 4))),
    (
        "lead",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("new", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead_attempt",
        "code_integrity_assurance",
        (
            ("recorded", 5, 5, 0, "LAT-0001", "LAT-0005", 1, 4),
            ("verified", 4, 4, 0, "LAT-0006", "LAT-0009", 2, 2),
        ),
    ),
    (
        "lead_attempt",
        "field_coverage_assurance",
        (("recorded", 5, 5, 5, 5, 5), ("verified", 4, 4, 4, 4, 4)),
    ),
    (
        "lead_attempt",
        "ref_integrity_assurance",
        (("recorded", 5, 2, 5, 0, 5, 5, 0, 5), ("verified", 4, 2, 4, 0, 4, 4, 0, 4)),
    ),
    (
        "lead_attempt",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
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
        "script",
        "code_integrity_assurance",
        (
            ("approved", 4, 4, 0, "SCR-0006", "SCR-0009", 2, 2),
            ("draft", 5, 5, 0, "SCR-0001", "SCR-0005", 1, 4),
        ),
    ),
    (
        "script",
        "field_coverage_assurance",
        (("approved", 4, 4, 0, 4, 4, 0), ("draft", 5, 5, 0, 5, 5, 0)),
    ),
    ("script", "ref_integrity_assurance", (("approved", 4, 1, 0, 4, 0), ("draft", 5, 1, 0, 5, 0))),
    (
        "script",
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
        "knowledge_article",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "KBA-0001", "KBA-0005", 1, 4),
            ("published", 4, 4, 0, "KBA-0006", "KBA-0009", 2, 2),
        ),
    ),
    (
        "knowledge_article",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5, 5), ("published", 4, 4, 4, 4, 4, 4)),
    ),
    ("knowledge_article", "ref_integrity_assurance", (("draft", 5, 0), ("published", 4, 0))),
    (
        "knowledge_article",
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
