"""Assurance variant3 literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "client",
        "client_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "CLI-0006", "CLI-0009", 2, 2),
            ("prospect", 5, 5, 0, "CLI-0001", "CLI-0005", 1, 4),
        ),
    ),
    (
        "client",
        "client_field_coverage_assurance",
        (
            "status records filled_name filled_industry filled_contact_name "
            "filled_contact_email filled_country filled_credit_limit "
            "filled_account_manager"
        ),
        (("active", 4, 4, 4, 0, 0, 4, 4, 0), ("prospect", 5, 5, 5, 0, 0, 5, 5, 0)),
    ),
    (
        "client",
        "client_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("prospect", 5, 0)),
    ),
    (
        "client",
        "client_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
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
        "contract_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "CON-0006", "CON-0009", 2, 2),
            ("draft", 5, 5, 0, "CON-0001", "CON-0005", 1, 4),
        ),
    ),
    (
        "contract",
        "contract_field_coverage_assurance",
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_monthly_fee filled_seat_commitment "
            "filled_service_hours"
        ),
        (("active", 4, 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "contract",
        "contract_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5)),
    ),
    (
        "contract",
        "contract_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "rate_card",
        "rate_card_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "RAT-0006", "RAT-0009", 2, 2),
            ("draft", 5, 5, 0, "RAT-0001", "RAT-0005", 1, 4),
        ),
    ),
    (
        "rate_card",
        "rate_card_field_coverage_assurance",
        (
            "status records filled_contract filled_name filled_per_minute "
            "filled_per_ticket filled_after_hours_uplift "
            "filled_effective_from"
        ),
        (("active", 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "rate_card",
        "rate_card_ref_integrity_assurance",
        ("status records refs_declared linked_contract unlinked_contract targets_contract"),
        (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5)),
    ),
    (
        "rate_card",
        "rate_card_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "INV-0001", "INV-0005", 1, 4),
            ("issued", 4, 4, 0, "INV-0006", "INV-0009", 2, 2),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_field_coverage_assurance",
        (
            "status records filled_contract filled_period_start "
            "filled_period_end filled_subtotal filled_tax filled_total "
            "filled_due_on"
        ),
        (("draft", 5, 5, 5, 5, 5, 5, 5, 5), ("issued", 4, 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "client_invoice",
        "client_invoice_ref_integrity_assurance",
        ("status records refs_declared linked_contract unlinked_contract targets_contract"),
        (("draft", 5, 1, 5, 0, 5), ("issued", 4, 1, 4, 0, 4)),
    ),
    (
        "client_invoice",
        "client_invoice_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 5, 5, 0, "INL-0001", "INL-0005", 1, 4),
            ("void", 4, 4, 0, "INL-0006", "INL-0009", 2, 2),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_field_coverage_assurance",
        (
            "status records filled_invoice filled_description "
            "filled_quantity filled_unit_price filled_amount"
        ),
        (("open", 5, 5, 5, 5, 5, 5), ("void", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "invoice_line",
        "invoice_line_ref_integrity_assurance",
        ("status records refs_declared linked_invoice unlinked_invoice targets_invoice"),
        (("open", 5, 1, 5, 0, 5), ("void", 4, 1, 4, 0, 4)),
    ),
    (
        "invoice_line",
        "invoice_line_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("open", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("void", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "credit_note",
        "credit_note_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "CRN-0001", "CRN-0005", 1, 4),
            ("issued", 4, 4, 0, "CRN-0006", "CRN-0009", 2, 2),
        ),
    ),
    (
        "credit_note",
        "credit_note_field_coverage_assurance",
        ("status records filled_invoice filled_reason filled_amount filled_issued_on"),
        (("draft", 5, 5, 5, 5, 5), ("issued", 4, 4, 4, 4, 4)),
    ),
    (
        "credit_note",
        "credit_note_ref_integrity_assurance",
        ("status records refs_declared linked_invoice unlinked_invoice targets_invoice"),
        (("draft", 5, 1, 5, 0, 5), ("issued", 4, 1, 4, 0, 4)),
    ),
    (
        "credit_note",
        "credit_note_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
