"""Assurance variant3 literal scenario tables for the finance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "budget",
        "budget_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 4, 4, 0, "BUD-0006", "BUD-0009", 2, 2),
            ("draft", 5, 5, 0, "BUD-0001", "BUD-0005", 1, 4),
        ),
    ),
    (
        "budget",
        "budget_field_coverage_assurance",
        (
            "status records filled_name filled_period_start "
            "filled_period_end filled_amount filled_owner"
        ),
        (("approved", 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "budget",
        "budget_ref_integrity_assurance",
        "status records refs_declared",
        (("approved", 4, 0), ("draft", 5, 0)),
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
        "expense_claim",
        "expense_claim_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 4, 4, 0, "EXP-0006", "EXP-0009", 2, 2),
            ("submitted", 5, 5, 0, "EXP-0001", "EXP-0005", 1, 4),
        ),
    ),
    (
        "expense_claim",
        "expense_claim_field_coverage_assurance",
        (
            "status records filled_agent filled_category filled_amount "
            "filled_incurred_on filled_description"
        ),
        (("approved", 4, 4, 4, 4, 4, 4), ("submitted", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "expense_claim",
        "expense_claim_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 4, 1, 4, 0, 4), ("submitted", 5, 1, 5, 0, 5)),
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
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "submitted",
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
        "payroll_run",
        "payroll_run_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("calculated", 4, 4, 0, "PAY-0006", "PAY-0009", 2, 2),
            ("draft", 5, 5, 0, "PAY-0001", "PAY-0005", 1, 4),
        ),
    ),
    (
        "payroll_run",
        "payroll_run_field_coverage_assurance",
        (
            "status records filled_period_start filled_period_end "
            "filled_gross_total filled_headcount"
        ),
        (("calculated", 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5)),
    ),
    (
        "payroll_run",
        "payroll_run_ref_integrity_assurance",
        "status records refs_declared",
        (("calculated", 4, 0), ("draft", 5, 0)),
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
