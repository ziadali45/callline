"""Second review depth tests for the finance group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_finance_review_ops import seed_finance_review

REPORTS = [
    "budget_period_value_review",
    "expense_agent_category_review",
    "payroll_status_value_review",
    "timesheet_overtime_share_review",
    "bonus_reason_value_review",
    "referral_referrer_value_review",
]


def test_finance_review2_registered(store):
    assert_desk_registered(REPORTS, [], "finance")


def test_finance_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("budget_period_value_review", ()),
            ("expense_agent_category_review", ()),
            ("payroll_status_value_review", ()),
            ("timesheet_overtime_share_review", ()),
            ("bonus_reason_value_review", ()),
            ("referral_referrer_value_review", ()),
        ],
    )


def test_budget_period_value_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "budget_period_value_review"),
        "period_start budgets amount active owners",
        ("2026-01-01", 2, 120000, 1, 2),
    )


def test_expense_agent_category_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "expense_agent_category_review"),
        "agent category claims amount paid",
        ("AGT-0001", "travel", 1, 30000, 1),
        ("AGT-0002", "travel", 1, 10000, 0),
        ("AGT-0002", "meals", 1, 7000, 1),
        ("AGT-0001", "meals", 1, 5000, 0),
    )


def test_payroll_status_value_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "payroll_status_value_review"),
        "status runs gross_total headcount gross_per_head",
        ("approved", 1, 500000, 10, 50000),
        ("paid", 1, 480000, 8, 60000),
    )


def test_timesheet_overtime_share_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "timesheet_overtime_share_review"),
        "agent timesheets regular_hours overtime_hours overtime_bp",
        ("AGT-0001", 2, 310, 15, 461),
        ("AGT-0002", 1, 120, 0, 0),
    )


def test_bonus_reason_value_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "bonus_reason_value_review"),
        "reason awards amount paid agents",
        ("quality", 1, 25000, 1, 1),
        ("sales", 1, 15000, 0, 1),
        ("referral", 1, 10000, 0, 1),
    )


def test_referral_referrer_value_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "referral_referrer_value_review"),
        "referrer referrals bonus_total bonuses_paid hired",
        ("AGT-0001", 2, 35000, 1, 0),
        ("AGT-0002", 1, 20000, 0, 1),
    )
