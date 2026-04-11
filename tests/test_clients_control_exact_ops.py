"""Control exact literal scenario tables for the clients group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "client",
        "client_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "client",
        "client_numeric_span_control",
        {},
        (
            "status records total_credit_limit span_credit_limit zero_credit_limit "
            "missing_credit_limit"
        ),
        (("active", 1, 10000, 0, 0, 0), ("prospect", 2, 20000, 0, 0, 0)),
        0,
    ),
    (
        "client",
        "client_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "client",
        "client_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("prospect", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "client",
        "client_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("prospect", 2, 0)),
        0,
    ),
    (
        "client",
        "client_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("prospect", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "contract",
        "contract_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "contract",
        "contract_numeric_span_control",
        {},
        (
            "status records total_monthly_fee span_monthly_fee zero_monthly_fee "
            "missing_monthly_fee total_seat_commitment span_seat_commitment "
            "zero_seat_commitment missing_seat_commitment total_service_hours "
            "span_service_hours zero_service_hours missing_service_hours"
        ),
        (
            ("active", 1, 10000, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0),
            ("draft", 2, 20000, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0),
        ),
        0,
    ),
    (
        "contract",
        "contract_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 1, 1, 0, 0, 0, 0, "2026-01-01", "2026-01-01"),
            ("draft", 2, 2, 0, 0, 0, 0, "2026-01-01", "2026-01-01"),
        ),
        0,
    ),
    (
        "contract",
        "contract_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "contract",
        "contract_ref_status_mix_control",
        {},
        "status client_status records targets",
        (("active", "prospect", 1, 1), ("draft", "prospect", 2, 2)),
        0,
    ),
    (
        "contract",
        "contract_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "rate_card",
        "rate_card_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "rate_card",
        "rate_card_numeric_span_control",
        {},
        (
            "status records total_per_minute span_per_minute zero_per_minute "
            "missing_per_minute total_per_ticket span_per_ticket zero_per_ticket "
            "missing_per_ticket total_after_hours_uplift span_after_hours_uplift "
            "zero_after_hours_uplift missing_after_hours_uplift"
        ),
        (
            ("active", 1, 10000, 0, 0, 0, 10000, 0, 0, 0, 1, 0, 0, 0),
            ("draft", 2, 20000, 0, 0, 0, 20000, 0, 0, 0, 2, 0, 0, 0),
        ),
        0,
    ),
    (
        "rate_card",
        "rate_card_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 1, 0, 0, 0, 1, 0, "2026-06-01", "2026-06-01"),
            ("draft", 2, 0, 0, 0, 2, 0, "2026-06-01", "2026-06-01"),
        ),
        0,
    ),
    (
        "rate_card",
        "rate_card_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "rate_card",
        "rate_card_ref_status_mix_control",
        {},
        "status contract_status records targets",
        (("active", "draft", 1, 1), ("draft", "draft", 2, 2)),
        0,
    ),
    (
        "rate_card",
        "rate_card_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("issued", 1, 0)),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_numeric_span_control",
        {},
        (
            "status records total_subtotal span_subtotal zero_subtotal "
            "missing_subtotal total_tax span_tax zero_tax missing_tax total_total "
            "span_total zero_total missing_total"
        ),
        (
            ("draft", 2, 20000, 0, 0, 0, 4000, 0, 0, 0, 24000, 0, 0, 0),
            ("issued", 1, 10000, 0, 0, 0, 2000, 0, 0, 0, 12000, 0, 0, 0),
        ),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 1, 1, 0), ("issued", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_ref_status_mix_control",
        {},
        "status contract_status records targets",
        (("draft", "draft", 2, 2), ("issued", "draft", 1, 1)),
        0,
    ),
    (
        "client_invoice",
        "client_invoice_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("issued", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_choice_mix_control",
        {},
        "status records choices_declared",
        (("open", 2, 0), ("void", 1, 0)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_numeric_span_control",
        {},
        (
            "status records total_quantity span_quantity zero_quantity "
            "missing_quantity total_unit_price span_unit_price zero_unit_price "
            "missing_unit_price total_amount span_amount zero_amount missing_amount"
        ),
        (
            ("open", 2, 4, 0, 0, 0, 10000, 0, 0, 0, 20000, 0, 0, 0),
            ("void", 1, 2, 0, 0, 0, 5000, 0, 0, 0, 10000, 0, 0, 0),
        ),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_date_window_control",
        {},
        "status records dated_fields",
        (("open", 2, 0), ("void", 1, 0)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("open", 2, 2, 0, 1, 1, 0), ("void", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_ref_status_mix_control",
        {},
        "status invoice_status records targets",
        (("open", "draft", 2, 2), ("void", "draft", 1, 1)),
        0,
    ),
    (
        "invoice_line",
        "invoice_line_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("open", 2, 2, 0, 0, 0, 0), ("void", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "credit_note",
        "credit_note_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("issued", 1, 0)),
        0,
    ),
    (
        "credit_note",
        "credit_note_numeric_span_control",
        {},
        "status records total_amount span_amount zero_amount missing_amount",
        (("draft", 2, 2000, 0, 0, 0), ("issued", 1, 1000, 0, 0, 0)),
        0,
    ),
    (
        "credit_note",
        "credit_note_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("issued", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "credit_note",
        "credit_note_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 1, 1, 0), ("issued", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "credit_note",
        "credit_note_ref_status_mix_control",
        {},
        "status invoice_status records targets",
        (("draft", "draft", 2, 2), ("issued", "draft", 1, 1)),
        0,
    ),
    (
        "credit_note",
        "credit_note_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("issued", 1, 1, 0, 0, 0, 0)),
        0,
    ),
]


def seed_control_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_control_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_control_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
