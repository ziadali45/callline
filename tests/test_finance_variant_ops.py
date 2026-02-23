"""Variant scenario exact tests for the finance group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_finance_review_ops import seed_finance_review


def seed_finance_variant(seeder, store):
    seed_finance_review(seeder, store)

    cara = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    move_record(store, "agent", cara, "training")
    move_record(store, "agent", cara, "active")
    budget = seeder.seed(
        "budget",
        name="Support Q2",
        period_start="2026-04-01",
        period_end="2026-06-30",
        amount=150000,
        owner="cara",
    )
    move_record(store, "budget", budget, "approved")
    move_record(store, "budget", budget, "active")
    claim = seeder.seed(
        "expense_claim",
        agent=cara["id"],
        category="travel",
        amount=22000,
        incurred_on="2026-01-09",
        description="rail pass",
    )
    move_record(store, "expense_claim", claim, "approved")
    move_record(store, "expense_claim", claim, "rejected")
    move_record(store, "expense_claim", claim, "paid")
    claim2 = seeder.seed(
        "expense_claim",
        agent=cara["id"],
        category="training",
        amount=35000,
        incurred_on="2026-01-12",
        description="course fee",
    )
    move_record(store, "expense_claim", claim2, "approved")
    payroll = seeder.seed(
        "payroll_run",
        period_start="2026-02-01",
        period_end="2026-02-28",
        gross_total=520000,
        headcount=10,
    )
    for status in ("calculated", "approved"):
        move_record(store, "payroll_run", payroll, status)
    sheet = seeder.seed(
        "timesheet",
        agent=cara["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        regular_hours=155,
        overtime_hours=12,
    )
    move_record(store, "timesheet", sheet, "submitted")
    move_record(store, "timesheet", sheet, "approved")
    award = seeder.seed(
        "bonus_award", agent=cara["id"], reason="quality", amount=30000, awarded_on="2026-01-18"
    )
    move_record(store, "bonus_award", award, "approved")
    move_record(store, "bonus_award", award, "paid")
    seeder.seed(
        "bonus_award", agent=cara["id"], reason="sales", amount=20000, awarded_on="2026-01-19"
    )
    referral = seeder.seed(
        "referral",
        referrer=cara["id"],
        candidate_name="Fay",
        candidate_email="fay@example.test",
        bonus=25000,
    )
    for status in ("screening", "hired", "bonus_paid"):
        move_record(store, "referral", referral, status)
    seeder.seed(
        "referral",
        referrer=cara["id"],
        candidate_name="Gil",
        candidate_email="gil@example.test",
        bonus=15000,
    )


def test_budget_period_value_review_variant_exact(store, seeder):
    seed_finance_variant(seeder, store)
    expect_rows(
        report_result(store, "budget_period_value_review"),
        "period_start budgets amount active owners ",
        ("2026-01-01", 2, 120000, 1, 2),
        ("2026-04-01", 1, 150000, 1, 1),
    )


def test_expense_agent_category_review_variant_exact(store, seeder):
    seed_finance_variant(seeder, store)
    expect_rows(
        report_result(store, "expense_agent_category_review"),
        "agent category claims amount paid ",
        ("AGT-0003", "training", 1, 35000, 0),
        ("AGT-0001", "travel", 1, 30000, 1),
        ("AGT-0003", "travel", 1, 22000, 1),
        ("AGT-0002", "travel", 1, 10000, 0),
        ("AGT-0002", "meals", 1, 7000, 1),
        ("AGT-0001", "meals", 1, 5000, 0),
    )


def test_payroll_status_value_review_variant_exact(store, seeder):
    seed_finance_variant(seeder, store)
    expect_rows(
        report_result(store, "payroll_status_value_review"),
        "status runs gross_total headcount gross_per_head ",
        ("approved", 2, 1020000, 20, 51000),
        ("paid", 1, 480000, 8, 60000),
    )


def test_timesheet_overtime_share_review_variant_exact(store, seeder):
    seed_finance_variant(seeder, store)
    expect_rows(
        report_result(store, "timesheet_overtime_share_review"),
        "agent timesheets regular_hours overtime_hours overtime_bp ",
        ("AGT-0003", 1, 155, 12, 718),
        ("AGT-0001", 2, 310, 15, 461),
        ("AGT-0002", 1, 120, 0, 0),
    )


def test_bonus_reason_value_review_variant_exact(store, seeder):
    seed_finance_variant(seeder, store)
    expect_rows(
        report_result(store, "bonus_reason_value_review"),
        "reason awards amount paid agents ",
        ("quality", 2, 55000, 2, 2),
        ("sales", 2, 35000, 0, 2),
        ("referral", 1, 10000, 0, 1),
    )


def test_referral_referrer_value_review_variant_exact(store, seeder):
    seed_finance_variant(seeder, store)
    expect_rows(
        report_result(store, "referral_referrer_value_review"),
        "referrer referrals bonus_total bonuses_paid hired ",
        ("AGT-0003", 2, 40000, 1, 0),
        ("AGT-0001", 2, 35000, 1, 0),
        ("AGT-0002", 1, 20000, 0, 1),
    )
