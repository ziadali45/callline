"""Assurance variant3 literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "client",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "CLI-0006", "CLI-0009", 2, 2),
            ("prospect", 5, 5, 0, "CLI-0001", "CLI-0005", 1, 4),
        ),
    ),
    (
        "client",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 0, 0, 4, 4, 0), ("prospect", 5, 5, 5, 0, 0, 5, 5, 0)),
    ),
    ("client", "ref_integrity_assurance", (("active", 4, 0), ("prospect", 5, 0))),
    (
        "client",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "prospect",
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
        "contract",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "CON-0006", "CON-0009", 2, 2),
            ("draft", 5, 5, 0, "CON-0001", "CON-0005", 1, 4),
        ),
    ),
    (
        "contract",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5, 5)),
    ),
    ("contract", "ref_integrity_assurance", (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5))),
    (
        "contract",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "rate_card",
        "code_integrity_assurance",
        (
            ("active", 4, 4, 0, "RAT-0006", "RAT-0009", 2, 2),
            ("draft", 5, 5, 0, "RAT-0001", "RAT-0005", 1, 4),
        ),
    ),
    (
        "rate_card",
        "field_coverage_assurance",
        (("active", 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5)),
    ),
    ("rate_card", "ref_integrity_assurance", (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5))),
    (
        "rate_card",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "client_invoice",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "INV-0001", "INV-0005", 1, 4),
            ("issued", 4, 4, 0, "INV-0006", "INV-0009", 2, 2),
        ),
    ),
    (
        "client_invoice",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5, 5, 5, 5), ("issued", 4, 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "client_invoice",
        "ref_integrity_assurance",
        (("draft", 5, 1, 5, 0, 5), ("issued", 4, 1, 4, 0, 4)),
    ),
    (
        "client_invoice",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "invoice_line",
        "code_integrity_assurance",
        (
            ("open", 5, 5, 0, "INL-0001", "INL-0005", 1, 4),
            ("void", 4, 4, 0, "INL-0006", "INL-0009", 2, 2),
        ),
    ),
    (
        "invoice_line",
        "field_coverage_assurance",
        (("open", 5, 5, 5, 5, 5, 5), ("void", 4, 4, 4, 4, 4, 4)),
    ),
    ("invoice_line", "ref_integrity_assurance", (("open", 5, 1, 5, 0, 5), ("void", 4, 1, 4, 0, 4))),
    (
        "invoice_line",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("void", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "credit_note",
        "code_integrity_assurance",
        (
            ("draft", 5, 5, 0, "CRN-0001", "CRN-0005", 1, 4),
            ("issued", 4, 4, 0, "CRN-0006", "CRN-0009", 2, 2),
        ),
    ),
    (
        "credit_note",
        "field_coverage_assurance",
        (("draft", 5, 5, 5, 5, 5), ("issued", 4, 4, 4, 4, 4)),
    ),
    (
        "credit_note",
        "ref_integrity_assurance",
        (("draft", 5, 1, 5, 0, 5), ("issued", 4, 1, 4, 0, 4)),
    ),
    (
        "credit_note",
        "timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
