"""Assurance variant4 literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "client",
        "client_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "CLI-0007", "CLI-0011", 3, 2),
            ("prospect", 6, 6, 0, "CLI-0001", "CLI-0006", 1, 5),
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
        (("active", 5, 5, 5, 0, 0, 5, 5, 0), ("prospect", 6, 6, 6, 0, 0, 6, 6, 0)),
    ),
    (
        "client",
        "client_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 5, 0), ("prospect", 6, 0)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "prospect",
                6,
                0,
                0,
                6,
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
            ("active", 5, 5, 0, "CON-0007", "CON-0011", 3, 2),
            ("draft", 6, 6, 0, "CON-0001", "CON-0006", 1, 5),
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
        (("active", 5, 5, 5, 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6, 6, 6, 6)),
    ),
    (
        "contract",
        "contract_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 5, 1, 5, 0, 5), ("draft", 6, 1, 6, 0, 6)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "rate_card",
        "rate_card_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "RAT-0007", "RAT-0011", 3, 2),
            ("draft", 6, 6, 0, "RAT-0001", "RAT-0006", 1, 5),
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
        (("active", 5, 5, 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6, 6, 6)),
    ),
    (
        "rate_card",
        "rate_card_ref_integrity_assurance",
        ("status records refs_declared linked_contract unlinked_contract targets_contract"),
        (("active", 5, 1, 5, 0, 5), ("draft", 6, 1, 6, 0, 6)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "client_invoice",
        "client_invoice_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "INV-0001", "INV-0006", 1, 5),
            ("issued", 5, 5, 0, "INV-0007", "INV-0011", 3, 2),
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
        (("draft", 6, 6, 6, 6, 6, 6, 6, 6), ("issued", 5, 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "client_invoice",
        "client_invoice_ref_integrity_assurance",
        ("status records refs_declared linked_contract unlinked_contract targets_contract"),
        (("draft", 6, 1, 6, 0, 6), ("issued", 5, 1, 5, 0, 5)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 6, 6, 0, "INL-0001", "INL-0006", 1, 5),
            ("void", 5, 5, 0, "INL-0007", "INL-0011", 3, 2),
        ),
    ),
    (
        "invoice_line",
        "invoice_line_field_coverage_assurance",
        (
            "status records filled_invoice filled_description "
            "filled_quantity filled_unit_price filled_amount"
        ),
        (("open", 6, 6, 6, 6, 6, 6), ("void", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "invoice_line",
        "invoice_line_ref_integrity_assurance",
        ("status records refs_declared linked_invoice unlinked_invoice targets_invoice"),
        (("open", 6, 1, 6, 0, 6), ("void", 5, 1, 5, 0, 5)),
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
            ("open", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("void", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "credit_note",
        "credit_note_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "CRN-0001", "CRN-0006", 1, 5),
            ("issued", 5, 5, 0, "CRN-0007", "CRN-0011", 3, 2),
        ),
    ),
    (
        "credit_note",
        "credit_note_field_coverage_assurance",
        ("status records filled_invoice filled_reason filled_amount filled_issued_on"),
        (("draft", 6, 6, 6, 6, 6), ("issued", 5, 5, 5, 5, 5)),
    ),
    (
        "credit_note",
        "credit_note_ref_integrity_assurance",
        ("status records refs_declared linked_invoice unlinked_invoice targets_invoice"),
        (("draft", 6, 1, 6, 0, 6), ("issued", 5, 1, 5, 0, 5)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
