"""Control variant literal scenario tables for the finance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "budget",
        "budget_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("draft", 3, 0)),
    ),
    (
        "budget",
        "budget_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 2, 20000, 0, 0, 0), ("draft", 3, 30000, 0, 0, 0)),
    ),
    (
        "budget",
        "budget_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "budget",
        "budget_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 6, 6, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "budget",
        "budget_ref_status_mix_control",
        "status records refs_declared",
        (("approved", 2, 0), ("draft", 3, 0)),
    ),
    (
        "budget",
        "budget_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("submitted", 3, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 2, 20000, 0, 0, 0), ("submitted", 3, 30000, 0, 0, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "expense_claim",
        "expense_claim_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 1, 1, 0), ("submitted", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "expense_claim",
        "expense_claim_ref_status_mix_control",
        "status agent_status records targets",
        (("approved", "applicant", 2, 2), ("submitted", "applicant", 3, 3)),
    ),
    (
        "expense_claim",
        "expense_claim_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("submitted", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_choice_mix_control",
        "status records choices_declared",
        (("calculated", 2, 0), ("draft", 3, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_numeric_span_control",
        (
            "status records total_gross_total span_gross_total "
            "zero_gross_total missing_gross_total total_headcount "
            "span_headcount zero_headcount missing_headcount"
        ),
        (("calculated", 2, 20000, 0, 0, 0, 2, 0, 0, 0), ("draft", 3, 30000, 0, 0, 0, 3, 0, 0, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("calculated", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("draft", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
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
        (("calculated", 2, 1, 1, 10, 10, 0), ("draft", 3, 1, 2, 10, 10, 0)),
        2,
    ),
    (
        "payroll_run",
        "payroll_run_ref_status_mix_control",
        "status records refs_declared",
        (("calculated", 2, 0), ("draft", 3, 0)),
    ),
    (
        "payroll_run",
        "payroll_run_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("calculated", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "timesheet",
        "timesheet_choice_mix_control",
        "status records choices_declared",
        (("open", 3, 0), ("submitted", 2, 0)),
    ),
    (
        "timesheet",
        "timesheet_numeric_span_control",
        (
            "status records total_regular_hours span_regular_hours "
            "zero_regular_hours missing_regular_hours total_overtime_hours "
            "span_overtime_hours zero_overtime_hours missing_overtime_hours"
        ),
        (("open", 3, 3, 0, 0, 0, 3, 0, 0, 0), ("submitted", 2, 2, 0, 0, 0, 2, 0, 0, 0)),
    ),
    (
        "timesheet",
        "timesheet_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("open", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("submitted", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "timesheet",
        "timesheet_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("open", 3, 3, 0, 1, 1, 0), ("submitted", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "timesheet",
        "timesheet_ref_status_mix_control",
        "status agent_status records targets",
        (("open", "applicant", 3, 3), ("submitted", "applicant", 2, 2)),
    ),
    (
        "timesheet",
        "timesheet_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("open", 3, 3, 0, 0, 0, 0), ("submitted", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("nominated", 3, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_numeric_span_control",
        "status records total_amount span_amount zero_amount missing_amount",
        (("approved", 2, 20000, 0, 0, 0), ("nominated", 3, 30000, 0, 0, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("approved", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("nominated", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "bonus_award",
        "bonus_award_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 1, 1, 0), ("nominated", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "bonus_award",
        "bonus_award_ref_status_mix_control",
        "status agent_status records targets",
        (("approved", "applicant", 2, 2), ("nominated", "applicant", 3, 3)),
    ),
    (
        "bonus_award",
        "bonus_award_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("nominated", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "referral",
        "referral_choice_mix_control",
        "status records choices_declared",
        (("screening", 2, 0), ("submitted", 3, 0)),
    ),
    (
        "referral",
        "referral_numeric_span_control",
        "status records total_bonus span_bonus zero_bonus missing_bonus",
        (("screening", 2, 20000, 0, 0, 0), ("submitted", 3, 30000, 0, 0, 0)),
    ),
    (
        "referral",
        "referral_date_window_control",
        "status records dated_fields",
        (("screening", 2, 0), ("submitted", 3, 0)),
    ),
    (
        "referral",
        "referral_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("screening", 2, 2, 0, 1, 1, 0), ("submitted", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "referral",
        "referral_ref_status_mix_control",
        "status referrer_status records targets",
        (("screening", "applicant", 2, 2), ("submitted", "applicant", 3, 3)),
    ),
    (
        "referral",
        "referral_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("screening", 2, 2, 0, 0, 0, 0), ("submitted", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
