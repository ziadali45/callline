"""Assurance variant2 literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "client",
        "client_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "CLI-0005", "CLI-0007", 1, 2),
            ("prospect", 4, 4, 0, "CLI-0001", "CLI-0004", 1, 3),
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
        (("active", 3, 3, 3, 0, 0, 3, 3, 0), ("prospect", 4, 4, 4, 0, 0, 4, 4, 0)),
    ),
    (
        "client",
        "client_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 3, 0), ("prospect", 4, 0)),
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
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "prospect",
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
        "contract",
        "contract_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "CON-0005", "CON-0007", 1, 2),
            ("draft", 4, 4, 0, "CON-0001", "CON-0004", 1, 3),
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
        (("active", 3, 3, 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "contract",
        "contract_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 3, 1, 3, 0, 3), ("draft", 4, 1, 4, 0, 4)),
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
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "rate_card",
        "rate_card_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "RAT-0005", "RAT-0007", 1, 2),
            ("draft", 4, 4, 0, "RAT-0001", "RAT-0004", 1, 3),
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
        (("active", 3, 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "rate_card",
        "rate_card_ref_integrity_assurance",
        ("status records refs_declared linked_contract unlinked_contract targets_contract"),
        (("active", 3, 1, 3, 0, 3), ("draft", 4, 1, 4, 0, 4)),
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
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "INV-0001", "INV-0004", 1, 3),
            ("issued", 3, 3, 0, "INV-0005", "INV-0007", 1, 2),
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
        (("draft", 4, 4, 4, 4, 4, 4, 4, 4), ("issued", 3, 3, 3, 3, 3, 3, 3, 3)),
    ),
    (
        "client_invoice",
        "client_invoice_ref_integrity_assurance",
        ("status records refs_declared linked_contract unlinked_contract targets_contract"),
        (("draft", 4, 1, 4, 0, 4), ("issued", 3, 1, 3, 0, 3)),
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
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 4, 4, 0, "INL-0001", "INL-0004", 1, 3),
            ("void", 3, 3, 0, "INL-0005", "INL-0007", 1, 2),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_field_coverage_assurance",
        (
            "status records filled_invoice filled_description "
            "filled_quantity filled_unit_price filled_amount"
        ),
        (("open", 4, 4, 4, 4, 4, 4), ("void", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "invoice_line",
        "invoice_line_ref_integrity_assurance",
        ("status records refs_declared linked_invoice unlinked_invoice targets_invoice"),
        (("open", 4, 1, 4, 0, 4), ("void", 3, 1, 3, 0, 3)),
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
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("void", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "credit_note",
        "credit_note_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "CRN-0001", "CRN-0004", 1, 3),
            ("issued", 3, 3, 0, "CRN-0005", "CRN-0007", 1, 2),
        ),
    ),
    (
        "credit_note",
        "credit_note_field_coverage_assurance",
        ("status records filled_invoice filled_reason filled_amount filled_issued_on"),
        (("draft", 4, 4, 4, 4, 4), ("issued", 3, 3, 3, 3, 3)),
    ),
    (
        "credit_note",
        "credit_note_ref_integrity_assurance",
        ("status records refs_declared linked_invoice unlinked_invoice targets_invoice"),
        (("draft", 4, 1, 4, 0, 4), ("issued", 3, 1, 3, 0, 3)),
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
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
