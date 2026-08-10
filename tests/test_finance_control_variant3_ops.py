"""Control variant3 literal scenario tables for the finance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "budget",
        "budget_choice_mix_control",
        "status records choices_declared",
        (("approved", 4, 0), ("draft", 5, 0)),
    ),
    (
        "budget",
        "budget_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 4, 40000, 0, 0, 0), ("draft", 5, 50000, 0, 0, 0)),
    ),
    (
        "budget",
        "budget_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "budget",
        "budget_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 4, 4, 0, 6, 6, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "budget",
        "budget_ref_status_mix_control",
        "status records refs_declared",
        (("approved", 4, 0), ("draft", 5, 0)),
    ),
    (
        "budget",
        "budget_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_choice_mix_control",
        "status records choices_declared",
        (("approved", 4, 0), ("submitted", 5, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 4, 40000, 0, 0, 0), ("submitted", 5, 50000, 0, 0, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "expense_claim",
        "expense_claim_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 4, 4, 0, 1, 1, 0), ("submitted", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_ref_status_mix_control",
        "status agent_status records targets",
        (("approved", "applicant", 4, 4), ("submitted", "applicant", 5, 5)),
    ),
    (
        "expense_claim",
        "expense_claim_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 4, 4, 0, 0, 0, 0), ("submitted", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_choice_mix_control",
        "status records choices_declared",
        (("calculated", 4, 0), ("draft", 5, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_numeric_span_control",
        (
            "status records total_gross_total span_gross_total "
            "zero_gross_total missing_gross_total total_headcount "
            "span_headcount zero_headcount missing_headcount"
        ),
        (("calculated", 4, 40000, 0, 0, 0, 4, 0, 0, 0), ("draft", 5, 50000, 0, 0, 0, 5, 0, 0, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("calculated", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "payroll_run",
        "payroll_run_label_duplicates_control",
        {},
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("calculated", 4, 1, 3, 10, 10, 0), ("draft", 5, 1, 4, 10, 10, 0)),
        2,
    ),
    (
        "payroll_run",
        "payroll_run_ref_status_mix_control",
        "status records refs_declared",
        (("calculated", 4, 0), ("draft", 5, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("calculated", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "timesheet",
        "timesheet_choice_mix_control",
        "status records choices_declared",
        (("open", 5, 0), ("submitted", 4, 0)),
    ),
    (
        "timesheet",
        "timesheet_numeric_span_control",
        (
            "status records total_regular_hours span_regular_hours "
            "zero_regular_hours missing_regular_hours total_overtime_hours "
            "span_overtime_hours zero_overtime_hours missing_overtime_hours"
        ),
        (("open", 5, 5, 0, 0, 0, 5, 0, 0, 0), ("submitted", 4, 4, 0, 0, 0, 4, 0, 0, 0)),
    ),
    (
        "timesheet",
        "timesheet_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("open", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "timesheet",
        "timesheet_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("open", 5, 5, 0, 1, 1, 0), ("submitted", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "timesheet",
        "timesheet_ref_status_mix_control",
        "status agent_status records targets",
        (("open", "applicant", 5, 5), ("submitted", "applicant", 4, 4)),
    ),
    (
        "timesheet",
        "timesheet_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("open", 5, 5, 0, 0, 0, 0), ("submitted", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_choice_mix_control",
        "status records choices_declared",
        (("approved", 4, 0), ("nominated", 5, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 4, 40000, 0, 0, 0), ("nominated", 5, 50000, 0, 0, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("nominated", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "bonus_award",
        "bonus_award_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 4, 4, 0, 1, 1, 0), ("nominated", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_ref_status_mix_control",
        "status agent_status records targets",
        (("approved", "applicant", 4, 4), ("nominated", "applicant", 5, 5)),
    ),
    (
        "bonus_award",
        "bonus_award_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 4, 4, 0, 0, 0, 0), ("nominated", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "referral",
        "referral_choice_mix_control",
        "status records choices_declared",
        (("screening", 4, 0), ("submitted", 5, 0)),
    ),
    (
        "referral",
        "referral_numeric_span_control",
        "status records total_bonus span_bonus zero_bonus missing_bonus",
        (("screening", 4, 40000, 0, 0, 0), ("submitted", 5, 50000, 0, 0, 0)),
    ),
    (
        "referral",
        "referral_date_window_control",
        "status records dated_fields",
        (("screening", 4, 0), ("submitted", 5, 0)),
    ),
    (
        "referral",
        "referral_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("screening", 4, 4, 0, 1, 1, 0), ("submitted", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "referral",
        "referral_ref_status_mix_control",
        "status referrer_status records targets",
        (("screening", "applicant", 4, 4), ("submitted", "applicant", 5, 5)),
    ),
    (
        "referral",
        "referral_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("screening", 4, 4, 0, 0, 0, 0), ("submitted", 5, 5, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
