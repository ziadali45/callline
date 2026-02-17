"""Second variant scenario exact tests for the finance group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_finance_variant_ops import seed_finance_variant


def seed_finance_variant2(seeder, store):
    seed_finance_variant(seeder, store)

    fay = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    for status in ("training", "active"):
        move_record(store, "agent", fay, status)
    budget = seeder.seed(
        "budget",
        name="Night Q2",
        period_start="2026-04-01",
        period_end="2026-06-30",
        amount=180000,
        owner="fay",
    )
    for status in ("approved", "active"):
        move_record(store, "budget", budget, status)
    for category, amount, statuses in (
        ("travel", 28000, ("approved", "rejected", "paid")),
        ("meals", 9000, ("approved",)),
        ("training", 45000, ()),
    ):
        claim = seeder.seed(
            "expense_claim",
            agent=fay["id"],
            category=category,
            amount=amount,
            incurred_on="2026-01-10",
            description=category,
        )
        for status in statuses:
            move_record(store, "expense_claim", claim, status)
    payroll = seeder.seed(
        "payroll_run",
        period_start="2026-03-01",
        period_end="2026-03-31",
        gross_total=540000,
        headcount=11,
    )
    for status in ("calculated", "approved", "paid"):
        move_record(store, "payroll_run", payroll, status)
    sheet = seeder.seed(
        "timesheet",
        agent=fay["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        regular_hours=150,
        overtime_hours=18,
    )
    for status in ("submitted", "approved", "paid"):
        move_record(store, "timesheet", sheet, status)
    for reason, amount, statuses in (
        ("quality", 35000, ("approved", "paid")),
        ("sales", 25000, ("approved",)),
        ("referral", 15000, ()),
    ):
        award = seeder.seed(
            "bonus_award", agent=fay["id"], reason=reason, amount=amount, awarded_on="2026-01-18"
        )
        for status in statuses:
            move_record(store, "bonus_award", award, status)
    for name, email, bonus, statuses in (
        ("Hal", "hal@example.test", 30000, ("screening", "hired", "bonus_paid")),
        ("Ida", "ida@example.test", 20000, ("screening",)),
    ):
        referral = seeder.seed(
            "referral", referrer=fay["id"], candidate_name=name, candidate_email=email, bonus=bonus
        )
        for status in statuses:
            move_record(store, "referral", referral, status)


def test_budget_period_value_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "budget_period_value_review"),
        "period_start budgets amount active owners ",
        ("2026-01-01", 2, 120000, 1, 2),
        ("2026-04-01", 2, 330000, 2, 2),
    )


def test_expense_agent_category_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "expense_agent_category_review"),
        "agent category claims amount paid ",
        ("AGT-0004", "training", 1, 45000, 0),
        ("AGT-0003", "training", 1, 35000, 0),
        ("AGT-0001", "travel", 1, 30000, 1),
        ("AGT-0004", "travel", 1, 28000, 1),
        ("AGT-0003", "travel", 1, 22000, 1),
        ("AGT-0002", "travel", 1, 10000, 0),
        ("AGT-0004", "meals", 1, 9000, 0),
        ("AGT-0002", "meals", 1, 7000, 1),
        ("AGT-0001", "meals", 1, 5000, 0),
    )


def test_payroll_status_value_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "payroll_status_value_review"),
        "status runs gross_total headcount gross_per_head ",
        ("approved", 2, 1020000, 20, 51000),
        ("paid", 2, 1020000, 19, 53684),
    )


def test_timesheet_overtime_share_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "timesheet_overtime_share_review"),
        "agent timesheets regular_hours overtime_hours overtime_bp ",
        ("AGT-0004", 1, 150, 18, 1071),
        ("AGT-0003", 1, 155, 12, 718),
        ("AGT-0001", 2, 310, 15, 461),
        ("AGT-0002", 1, 120, 0, 0),
    )


def test_bonus_reason_value_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "bonus_reason_value_review"),
        "reason awards amount paid agents ",
        ("quality", 3, 90000, 3, 3),
        ("sales", 3, 60000, 0, 3),
        ("referral", 2, 25000, 0, 2),
    )


def test_referral_referrer_value_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "referral_referrer_value_review"),
        "referrer referrals bonus_total bonuses_paid hired ",
        ("AGT-0004", 2, 50000, 1, 0),
        ("AGT-0003", 2, 40000, 1, 0),
        ("AGT-0001", 2, 35000, 1, 0),
        ("AGT-0002", 1, 20000, 0, 1),
    )


def test_budget_burn_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "budget_burn_review"),
        "budget name status amount owner approved_spend burn_bp remaining ",
        ("BUD-0001", "Operations Q1", "active", 100000, "ann", 134000, 13400, -34000),
        ("BUD-0002", "Travel Q1", "approved", 20000, "bob", 134000, 67000, -114000),
        ("BUD-0003", "Support Q2", "active", 150000, "cara", 0, 0, 150000),
        ("BUD-0004", "Night Q2", "active", 180000, "fay", 0, 0, 180000),
    )


def test_expense_category_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "expense_category_review"),
        "category status claims amount agents largest_claim ",
        ("meals", "approved", 1, 9000, 1, 9000),
        ("meals", "paid", 1, 7000, 1, 7000),
        ("meals", "submitted", 1, 5000, 1, 5000),
        ("training", "approved", 1, 35000, 1, 35000),
        ("training", "submitted", 1, 45000, 1, 45000),
        ("travel", "approved", 1, 10000, 1, 10000),
        ("travel", "paid", 3, 80000, 3, 30000),
    )


def test_payroll_run_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "payroll_run_review"),
        "code status period_start period_end gross_total headcount gross_per_head ",
        ("PAY-0002", "paid", "2025-12-01", "2025-12-31", 480000, 8, 60000),
        ("PAY-0001", "approved", "2026-01-01", "2026-01-31", 500000, 10, 50000),
        ("PAY-0003", "approved", "2026-02-01", "2026-02-28", 520000, 10, 52000),
        ("PAY-0004", "paid", "2026-03-01", "2026-03-31", 540000, 11, 49090),
    )


def test_timesheet_agent_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "timesheet_agent_review"),
        "agent timesheets regular_hours overtime_hours total_hours paid_sheets ",
        ("AGT-0001", 2, 310, 15, 325, 1),
        ("AGT-0002", 1, 120, 0, 120, 0),
        ("AGT-0003", 1, 155, 12, 167, 0),
        ("AGT-0004", 1, 150, 18, 168, 1),
    )


def test_bonus_award_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "bonus_award_review"),
        "status awards amount agents largest_award first_awarded ",
        ("approved", 2, 40000, 2, 25000, "2026-01-16"),
        ("nominated", 3, 45000, 3, 20000, "2026-01-17"),
        ("paid", 3, 90000, 3, 35000, "2026-01-15"),
    )


def test_referral_funnel_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "referral_funnel_review"),
        "status referrals bonus_total referrers bonuses_paid ",
        ("bonus_paid", 3, 75000, 3, 3),
        ("hired", 1, 20000, 1, 0),
        ("screening", 1, 20000, 1, 0),
        ("submitted", 2, 30000, 2, 0),
    )


def test_agent_earnings_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_earnings_review"),
        "agent name expenses_paid bonuses_paid referral_bonuses total_paid ",
        ("AGT-0004", "Fay", 28000, 35000, 30000, 93000),
        ("AGT-0003", "Cara", 22000, 30000, 25000, 77000),
        ("AGT-0001", "Ann", 30000, 25000, 20000, 75000),
        ("AGT-0002", "Bob", 7000, 0, 0, 7000),
    )


def test_budget_owner_review_variant2_exact(store, seeder):
    seed_finance_variant2(seeder, store)
    expect_rows(
        report_result(store, "budget_owner_review"),
        "owner budgets active_budgets amount first_period last_period ",
        ("ann", 1, 1, 100000, "2026-01-01", "2026-03-31"),
        ("bob", 1, 0, 20000, "2026-01-01", "2026-03-31"),
        ("cara", 1, 1, 150000, "2026-04-01", "2026-06-30"),
        ("fay", 1, 1, 180000, "2026-04-01", "2026-06-30"),
    )
