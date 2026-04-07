"""Assurance exact literal scenario tables for the finance group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "budget",
        "budget_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "BUD-0003", "BUD-0003", 1, 0),
            ("draft", 2, 2, 0, "BUD-0001", "BUD-0002", 0, 2),
        ),
        0,
    ),
    (
        "budget",
        "budget_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_period_start filled_period_end "
            "filled_amount filled_owner"
        ),
        (("approved", 1, 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "budget",
        "budget_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "budget",
        "budget_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "approved",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "EXP-0003", "EXP-0003", 1, 0),
            ("submitted", 2, 2, 0, "EXP-0001", "EXP-0002", 0, 2),
        ),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_category filled_amount "
            "filled_incurred_on filled_description"
        ),
        (("approved", 1, 1, 1, 1, 1, 1), ("submitted", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 1, 1, 1, 0, 1), ("submitted", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "expense_claim",
        "expense_claim_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "approved",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "submitted",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("calculated", 1, 1, 0, "PAY-0003", "PAY-0003", 1, 0),
            ("draft", 2, 2, 0, "PAY-0001", "PAY-0002", 0, 2),
        ),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_field_coverage_assurance",
        {},
        "status records filled_period_start filled_period_end filled_gross_total filled_headcount",
        (("calculated", 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("calculated", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "payroll_run",
        "payroll_run_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "calculated",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "timesheet",
        "timesheet_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("open", 2, 2, 0, "TIM-0001", "TIM-0002", 0, 2),
            ("submitted", 1, 1, 0, "TIM-0003", "TIM-0003", 1, 0),
        ),
        0,
    ),
    (
        "timesheet",
        "timesheet_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_period_start filled_period_end "
            "filled_regular_hours filled_overtime_hours"
        ),
        (("open", 2, 2, 2, 2, 2, 2), ("submitted", 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "timesheet",
        "timesheet_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("open", 2, 1, 2, 0, 2), ("submitted", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "timesheet",
        "timesheet_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("open", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "BON-0003", "BON-0003", 1, 0),
            ("nominated", 2, 2, 0, "BON-0001", "BON-0002", 0, 2),
        ),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_field_coverage_assurance",
        {},
        "status records filled_agent filled_reason filled_amount filled_awarded_on",
        (("approved", 1, 1, 1, 1, 1), ("nominated", 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 1, 1, 1, 0, 1), ("nominated", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "bonus_award",
        "bonus_award_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "approved",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "nominated",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "referral",
        "referral_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("screening", 1, 1, 0, "REF-0003", "REF-0003", 1, 0),
            ("submitted", 2, 2, 0, "REF-0001", "REF-0002", 0, 2),
        ),
        0,
    ),
    (
        "referral",
        "referral_field_coverage_assurance",
        {},
        "status records filled_referrer filled_candidate_name filled_candidate_email filled_bonus",
        (("screening", 1, 1, 1, 1, 1), ("submitted", 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "referral",
        "referral_ref_integrity_assurance",
        {},
        "status records refs_declared linked_referrer unlinked_referrer targets_referrer",
        (("screening", 1, 1, 1, 0, 1), ("submitted", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "referral",
        "referral_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "screening",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "submitted",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
]


def seed_assurance_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
