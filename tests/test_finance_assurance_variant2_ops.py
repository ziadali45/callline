"""Assurance variant2 literal scenario tables for the finance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "budget",
        "budget_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 3, 3, 0, "BUD-0005", "BUD-0007", 1, 2),
            ("draft", 4, 4, 0, "BUD-0001", "BUD-0004", 1, 3),
        ),
    ),
    (
        "budget",
        "budget_field_coverage_assurance",
        (
            "status records filled_name filled_period_start "
            "filled_period_end filled_amount filled_owner"
        ),
        (("approved", 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "budget",
        "budget_ref_integrity_assurance",
        "status records refs_declared",
        (("approved", 3, 0), ("draft", 4, 0)),
    ),
    (
        "budget",
        "budget_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "approved",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "expense_claim",
        "expense_claim_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 3, 3, 0, "EXP-0005", "EXP-0007", 1, 2),
            ("submitted", 4, 4, 0, "EXP-0001", "EXP-0004", 1, 3),
        ),
    ),
    (
        "expense_claim",
        "expense_claim_field_coverage_assurance",
        (
            "status records filled_agent filled_category filled_amount "
            "filled_incurred_on filled_description"
        ),
        (("approved", 3, 3, 3, 3, 3, 3), ("submitted", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "expense_claim",
        "expense_claim_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 3, 1, 3, 0, 3), ("submitted", 4, 1, 4, 0, 4)),
    ),
    (
        "expense_claim",
        "expense_claim_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "approved",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "submitted",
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
        "payroll_run",
        "payroll_run_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("calculated", 3, 3, 0, "PAY-0005", "PAY-0007", 1, 2),
            ("draft", 4, 4, 0, "PAY-0001", "PAY-0004", 1, 3),
        ),
    ),
    (
        "payroll_run",
        "payroll_run_field_coverage_assurance",
        (
            "status records filled_period_start filled_period_end "
            "filled_gross_total filled_headcount"
        ),
        (("calculated", 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4)),
    ),
    (
        "payroll_run",
        "payroll_run_ref_integrity_assurance",
        "status records refs_declared",
        (("calculated", 3, 0), ("draft", 4, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "calculated",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "timesheet",
        "timesheet_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("open", 4, 4, 0, "TIM-0001", "TIM-0004", 1, 3),
            ("submitted", 3, 3, 0, "TIM-0005", "TIM-0007", 1, 2),
        ),
    ),
    (
        "timesheet",
        "timesheet_field_coverage_assurance",
        (
            "status records filled_agent filled_period_start "
            "filled_period_end filled_regular_hours filled_overtime_hours"
        ),
        (("open", 4, 4, 4, 4, 4, 4), ("submitted", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "timesheet",
        "timesheet_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("open", 4, 1, 4, 0, 4), ("submitted", 3, 1, 3, 0, 3)),
    ),
    (
        "timesheet",
        "timesheet_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "submitted",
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
    ),
    (
        "bonus_award",
        "bonus_award_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 3, 3, 0, "BON-0005", "BON-0007", 1, 2),
            ("nominated", 4, 4, 0, "BON-0001", "BON-0004", 1, 3),
        ),
    ),
    (
        "bonus_award",
        "bonus_award_field_coverage_assurance",
        ("status records filled_agent filled_reason filled_amount filled_awarded_on"),
        (("approved", 3, 3, 3, 3, 3), ("nominated", 4, 4, 4, 4, 4)),
    ),
    (
        "bonus_award",
        "bonus_award_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 3, 1, 3, 0, 3), ("nominated", 4, 1, 4, 0, 4)),
    ),
    (
        "bonus_award",
        "bonus_award_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "approved",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "nominated",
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
        "referral",
        "referral_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("screening", 3, 3, 0, "REF-0005", "REF-0007", 1, 2),
            ("submitted", 4, 4, 0, "REF-0001", "REF-0004", 1, 3),
        ),
    ),
    (
        "referral",
        "referral_field_coverage_assurance",
        (
            "status records filled_referrer filled_candidate_name "
            "filled_candidate_email filled_bonus"
        ),
        (("screening", 3, 3, 3, 3, 3), ("submitted", 4, 4, 4, 4, 4)),
    ),
    (
        "referral",
        "referral_ref_integrity_assurance",
        ("status records refs_declared linked_referrer unlinked_referrer targets_referrer"),
        (("screening", 3, 1, 3, 0, 3), ("submitted", 4, 1, 4, 0, 4)),
    ),
    (
        "referral",
        "referral_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "screening",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "submitted",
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
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
