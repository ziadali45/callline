"""Review depth tests for the finance group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "budget_burn_review",
    "expense_category_review",
    "payroll_run_review",
    "timesheet_agent_review",
    "bonus_award_review",
    "referral_funnel_review",
    "agent_earnings_review",
    "budget_owner_review",
]


def test_finance_review_registered(store):
    assert_desk_registered(REPORTS, [], "finance")


def test_finance_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("budget_burn_review", ()),
            ("expense_category_review", ()),
            ("payroll_run_review", ()),
            ("timesheet_agent_review", ()),
            ("bonus_award_review", ()),
            ("referral_funnel_review", ()),
            ("agent_earnings_review", ()),
            ("budget_owner_review", ()),
        ],
    )


def seed_finance_review(seeder, store):

    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    for agent in (ann, bob):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    b1 = seeder.seed(
        "budget",
        name="Operations Q1",
        period_start="2026-01-01",
        period_end="2026-03-31",
        amount=100000,
        owner="ann",
    )
    b2 = seeder.seed(
        "budget",
        name="Travel Q1",
        period_start="2026-01-01",
        period_end="2026-03-31",
        amount=20000,
        owner="bob",
    )
    move_record(store, "budget", b1, "approved")
    move_record(store, "budget", b1, "active")
    move_record(store, "budget", b2, "approved")
    e1 = seeder.seed(
        "expense_claim",
        agent=ann["id"],
        category="travel",
        amount=30000,
        incurred_on="2026-01-10",
        description="train",
    )
    e2 = seeder.seed(
        "expense_claim",
        agent=bob["id"],
        category="travel",
        amount=10000,
        incurred_on="2026-02-10",
        description="hotel",
    )
    seeder.seed(
        "expense_claim",
        agent=ann["id"],
        category="meals",
        amount=5000,
        incurred_on="2026-01-12",
        description="lunch",
    )
    e4 = seeder.seed(
        "expense_claim",
        agent=bob["id"],
        category="meals",
        amount=7000,
        incurred_on="2025-12-15",
        description="dinner",
    )
    for claim in (e1, e2, e4):
        move_record(store, "expense_claim", claim, "approved")
    move_record(store, "expense_claim", e1, "rejected")
    move_record(store, "expense_claim", e1, "paid")
    move_record(store, "expense_claim", e4, "rejected")
    move_record(store, "expense_claim", e4, "paid")
    pay1 = seeder.seed(
        "payroll_run",
        period_start="2026-01-01",
        period_end="2026-01-31",
        gross_total=500000,
        headcount=10,
    )
    pay2 = seeder.seed(
        "payroll_run",
        period_start="2025-12-01",
        period_end="2025-12-31",
        gross_total=480000,
        headcount=8,
    )
    move_record(store, "payroll_run", pay1, "calculated")
    move_record(store, "payroll_run", pay1, "approved")
    for status in ("calculated", "approved", "paid"):
        move_record(store, "payroll_run", pay2, status)
    t1 = seeder.seed(
        "timesheet",
        agent=ann["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        regular_hours=160,
        overtime_hours=10,
    )
    t2 = seeder.seed(
        "timesheet",
        agent=bob["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        regular_hours=120,
        overtime_hours=0,
    )
    t3 = seeder.seed(
        "timesheet",
        agent=ann["id"],
        period_start="2025-12-01",
        period_end="2025-12-31",
        regular_hours=150,
        overtime_hours=5,
    )
    for sheet in (t1, t3):
        move_record(store, "timesheet", sheet, "submitted")
        move_record(store, "timesheet", sheet, "approved")
    move_record(store, "timesheet", t3, "paid")
    move_record(store, "timesheet", t2, "submitted")
    a1 = seeder.seed(
        "bonus_award", agent=ann["id"], reason="quality", amount=25000, awarded_on="2026-01-15"
    )
    a2 = seeder.seed(
        "bonus_award", agent=bob["id"], reason="sales", amount=15000, awarded_on="2026-01-16"
    )
    seeder.seed(
        "bonus_award", agent=ann["id"], reason="referral", amount=10000, awarded_on="2026-01-17"
    )
    for award in (a1, a2):
        move_record(store, "bonus_award", award, "approved")
    move_record(store, "bonus_award", a1, "paid")
    r1 = seeder.seed(
        "referral",
        referrer=ann["id"],
        candidate_name="Cara",
        candidate_email="cara@example.test",
        bonus=20000,
    )
    r2 = seeder.seed(
        "referral",
        referrer=bob["id"],
        candidate_name="Dan",
        candidate_email="dan@example.test",
        bonus=20000,
    )
    seeder.seed(
        "referral",
        referrer=ann["id"],
        candidate_name="Eve",
        candidate_email="eve@example.test",
        bonus=15000,
    )
    for referral in (r1, r2):
        move_record(store, "referral", referral, "screening")
        move_record(store, "referral", referral, "hired")
    move_record(store, "referral", r1, "bonus_paid")


def test_budget_burn_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "budget_burn_review"),
        "budget name status amount owner approved_spend burn_bp remaining ",
        ("BUD-0001", "Operations Q1", "active", 100000, "ann", 40000, 4000, 60000),
        ("BUD-0002", "Travel Q1", "approved", 20000, "bob", 40000, 20000, -20000),
    )


def test_expense_category_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "expense_category_review"),
        "category status claims amount agents largest_claim ",
        ("meals", "paid", 1, 7000, 1, 7000),
        ("meals", "submitted", 1, 5000, 1, 5000),
        ("travel", "approved", 1, 10000, 1, 10000),
        ("travel", "paid", 1, 30000, 1, 30000),
    )


def test_payroll_run_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "payroll_run_review"),
        "code status period_start period_end gross_total headcount gross_per_head ",
        ("PAY-0002", "paid", "2025-12-01", "2025-12-31", 480000, 8, 60000),
        ("PAY-0001", "approved", "2026-01-01", "2026-01-31", 500000, 10, 50000),
    )


def test_timesheet_agent_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "timesheet_agent_review"),
        "agent timesheets regular_hours overtime_hours total_hours paid_sheets ",
        ("AGT-0001", 2, 310, 15, 325, 1),
        ("AGT-0002", 1, 120, 0, 120, 0),
    )


def test_bonus_award_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "bonus_award_review"),
        "status awards amount agents largest_award first_awarded ",
        ("approved", 1, 15000, 1, 15000, "2026-01-16"),
        ("nominated", 1, 10000, 1, 10000, "2026-01-17"),
        ("paid", 1, 25000, 1, 25000, "2026-01-15"),
    )


def test_referral_funnel_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "referral_funnel_review"),
        "status referrals bonus_total referrers bonuses_paid ",
        ("bonus_paid", 1, 20000, 1, 1),
        ("hired", 1, 20000, 1, 0),
        ("submitted", 1, 15000, 1, 0),
    )


def test_agent_earnings_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "agent_earnings_review"),
        "agent name expenses_paid bonuses_paid referral_bonuses total_paid ",
        ("AGT-0001", "Ann", 30000, 25000, 20000, 75000),
        ("AGT-0002", "Bob", 7000, 0, 0, 7000),
    )


def test_budget_owner_review_exact(store, seeder):
    seed_finance_review(seeder, store)
    expect_rows(
        report_result(store, "budget_owner_review"),
        "owner budgets active_budgets amount first_period last_period ",
        ("ann", 1, 1, 100000, "2026-01-01", "2026-03-31"),
        ("bob", 1, 0, 20000, "2026-01-01", "2026-03-31"),
    )
