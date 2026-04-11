"""Control exact literal scenario tables for the finance group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "budget",
        "budget_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "budget",
        "budget_numeric_span_control",
        {},
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 1, 10000, 0, 0, 0), ("draft", 2, 20000, 0, 0, 0)),
        0,
    ),
    (
        "budget",
        "budget_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "budget",
        "budget_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "budget",
        "budget_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "budget",
        "budget_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("submitted", 2, 0)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_numeric_span_control",
        {},
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 1, 10000, 0, 0, 0), ("submitted", 2, 20000, 0, 0, 0)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("submitted", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("approved", "applicant", 1, 1), ("submitted", "applicant", 2, 2)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("submitted", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_choice_mix_control",
        {},
        "status records choices_declared",
        (("calculated", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_numeric_span_control",
        {},
        (
            "status records total_gross_total span_gross_total zero_gross_total "
            "missing_gross_total total_headcount span_headcount zero_headcount "
            "missing_headcount"
        ),
        (("calculated", 1, 10000, 0, 0, 0, 1, 0, 0, 0), ("draft", 2, 20000, 0, 0, 0, 2, 0, 0, 0)),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("calculated", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("calculated", 1, 1, 0, 10, 10, 0), ("draft", 2, 1, 1, 10, 10, 0)),
        1,
    ),
    (
        "payroll_run",
        "payroll_run_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("calculated", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("calculated", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "timesheet",
        "timesheet_choice_mix_control",
        {},
        "status records choices_declared",
        (("open", 2, 0), ("submitted", 1, 0)),
        0,
    ),
    (
        "timesheet",
        "timesheet_numeric_span_control",
        {},
        (
            "status records total_regular_hours span_regular_hours "
            "zero_regular_hours missing_regular_hours total_overtime_hours "
            "span_overtime_hours zero_overtime_hours missing_overtime_hours"
        ),
        (("open", 2, 2, 0, 0, 0, 2, 0, 0, 0), ("submitted", 1, 1, 0, 0, 0, 1, 0, 0, 0)),
        0,
    ),
    (
        "timesheet",
        "timesheet_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("open", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "timesheet",
        "timesheet_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("open", 2, 2, 0, 1, 1, 0), ("submitted", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "timesheet",
        "timesheet_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("open", "applicant", 2, 2), ("submitted", "applicant", 1, 1)),
        0,
    ),
    (
        "timesheet",
        "timesheet_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("open", 2, 2, 0, 0, 0, 0), ("submitted", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("nominated", 2, 0)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_numeric_span_control",
        {},
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 1, 10000, 0, 0, 0), ("nominated", 2, 20000, 0, 0, 0)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("approved", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("nominated", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 1, 1, 0), ("nominated", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("approved", "applicant", 1, 1), ("nominated", "applicant", 2, 2)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("nominated", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "referral",
        "referral_choice_mix_control",
        {},
        "status records choices_declared",
        (("screening", 1, 0), ("submitted", 2, 0)),
        0,
    ),
    (
        "referral",
        "referral_numeric_span_control",
        {},
        "status records total_bonus span_bonus zero_bonus missing_bonus",
        (("screening", 1, 10000, 0, 0, 0), ("submitted", 2, 20000, 0, 0, 0)),
        0,
    ),
    (
        "referral",
        "referral_date_window_control",
        {},
        "status records dated_fields",
        (("screening", 1, 0), ("submitted", 2, 0)),
        0,
    ),
    (
        "referral",
        "referral_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("screening", 1, 1, 0, 1, 1, 0), ("submitted", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "referral",
        "referral_ref_status_mix_control",
        {},
        "status referrer_status records targets",
        (("screening", "applicant", 1, 1), ("submitted", "applicant", 2, 2)),
        0,
    ),
    (
        "referral",
        "referral_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("screening", 1, 1, 0, 0, 0, 0), ("submitted", 2, 2, 0, 0, 0, 0)),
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
