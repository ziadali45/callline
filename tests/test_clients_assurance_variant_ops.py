"""Assurance variant literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "client",
        "client_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "CLI-0004", "CLI-0005", 1, 1),
            ("prospect", 3, 3, 0, "CLI-0001", "CLI-0003", 0, 3),
        ),
        0,
    ),
    (
        "client",
        "client_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_industry filled_contact_name "
            "filled_contact_email filled_country filled_credit_limit "
            "filled_account_manager"
        ),
        (("active", 2, 2, 2, 0, 0, 2, 2, 0), ("prospect", 3, 3, 3, 0, 0, 3, 3, 0)),
        0,
    ),
    (
        "client",
        "client_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("prospect", 3, 0)),
        0,
    ),
    (
        "client",
        "client_timestamp_integrity_assurance",
        {"as_of": "2026-02-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "prospect",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "contract",
        "contract_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "CON-0004", "CON-0005", 1, 1),
            ("draft", 3, 3, 0, "CON-0001", "CON-0003", 0, 3),
        ),
        0,
    ),
    (
        "contract",
        "contract_field_coverage_assurance",
        {},
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_monthly_fee filled_seat_commitment "
            "filled_service_hours"
        ),
        (("active", 2, 2, 2, 2, 2, 2, 2, 2), ("draft", 3, 3, 3, 3, 3, 3, 3, 3)),
        0,
    ),
    (
        "contract",
        "contract_ref_integrity_assurance",
        {},
        "status records refs_declared linked_client unlinked_client targets_client",
        (("active", 2, 1, 2, 0, 2), ("draft", 3, 1, 3, 0, 3)),
        0,
    ),
    (
        "contract",
        "contract_timestamp_integrity_assurance",
        {"as_of": "2026-02-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "rate_card",
        "rate_card_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "RAT-0004", "RAT-0005", 1, 1),
            ("draft", 3, 3, 0, "RAT-0001", "RAT-0003", 0, 3),
        ),
        0,
    ),
    (
        "rate_card",
        "rate_card_field_coverage_assurance",
        {},
        (
            "status records filled_contract filled_name filled_per_minute "
            "filled_per_ticket filled_after_hours_uplift filled_effective_from"
        ),
        (("active", 2, 2, 2, 2, 2, 2, 2), ("draft", 3, 3, 3, 3, 3, 3, 3)),
        0,
    ),
    (
        "rate_card",
        "rate_card_ref_integrity_assurance",
        {},
        "status records refs_declared linked_contract unlinked_contract targets_contract",
        (("active", 2, 1, 2, 0, 2), ("draft", 3, 1, 3, 0, 3)),
        0,
    ),
    (
        "rate_card",
        "rate_card_timestamp_integrity_assurance",
        {"as_of": "2026-02-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 3, 3, 0, "INV-0001", "INV-0003", 0, 3),
            ("issued", 2, 2, 0, "INV-0004", "INV-0005", 1, 1),
        ),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_field_coverage_assurance",
        {},
        (
            "status records filled_contract filled_period_start filled_period_end "
            "filled_subtotal filled_tax filled_total filled_due_on"
        ),
        (("draft", 3, 3, 3, 3, 3, 3, 3, 3), ("issued", 2, 2, 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_ref_integrity_assurance",
        {},
        "status records refs_declared linked_contract unlinked_contract targets_contract",
        (("draft", 3, 1, 3, 0, 3), ("issued", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_timestamp_integrity_assurance",
        {"as_of": "2026-02-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("open", 3, 3, 0, "INL-0001", "INL-0003", 0, 3),
            ("void", 2, 2, 0, "INL-0004", "INL-0005", 1, 1),
        ),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_field_coverage_assurance",
        {},
        (
            "status records filled_invoice filled_description filled_quantity "
            "filled_unit_price filled_amount"
        ),
        (("open", 3, 3, 3, 3, 3, 3), ("void", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_ref_integrity_assurance",
        {},
        "status records refs_declared linked_invoice unlinked_invoice targets_invoice",
        (("open", 3, 1, 3, 0, 3), ("void", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_timestamp_integrity_assurance",
        {"as_of": "2026-02-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("open", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("void", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "credit_note",
        "credit_note_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 3, 3, 0, "CRN-0001", "CRN-0003", 0, 3),
            ("issued", 2, 2, 0, "CRN-0004", "CRN-0005", 1, 1),
        ),
        0,
    ),
    (
        "credit_note",
        "credit_note_field_coverage_assurance",
        {},
        "status records filled_invoice filled_reason filled_amount filled_issued_on",
        (("draft", 3, 3, 3, 3, 3), ("issued", 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "credit_note",
        "credit_note_ref_integrity_assurance",
        {},
        "status records refs_declared linked_invoice unlinked_invoice targets_invoice",
        (("draft", 3, 1, 3, 0, 3), ("issued", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "credit_note",
        "credit_note_timestamp_integrity_assurance",
        {"as_of": "2026-02-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("issued", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
]


def seed_assurance_variant(store, seeder, entity):
    notes = ("one", "two notes", "three notes here", "", "five")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[3], targets[0])
        move_record(store, entity, records[4], targets[0])
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_variant_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_variant(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
