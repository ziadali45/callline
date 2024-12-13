"""Exact-figure scenarios for finance depth reports."""

import callline.reports_finance_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "budget_owner_load",
    "expense_category_load",
    "payroll_period_load",
    "timesheet_agent_load",
    "bonus_reason_load",
    "referral_stage_load",
    "agent_finance_depth",
    "budget_period_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    maya = named_agent(seeder, "Maya")
    budget = seeder.seed(
        "budget",
        name="Ops",
        owner="ops.lead",
        amount=1000000,
        period_start="2026-01-01",
        period_end="2026-12-31",
    )
    walk_record(store, "budget", budget, "approved", "active")
    claim = seeder.seed("expense_claim", agent=maya["id"], category="travel", amount=15000)
    walk_record(store, "expense_claim", claim, "approved")
    seeder.seed(
        "payroll_run",
        period_start="2026-01-01",
        period_end="2026-01-31",
        gross_total=5000000,
        headcount=50,
    )
    sheet = seeder.seed("timesheet", agent=maya["id"], regular_hours=40, overtime_hours=5)
    walk_record(store, "timesheet", sheet, "submitted", "approved")
    award = seeder.seed("bonus_award", agent=maya["id"], reason="quality", amount=20000)
    walk_record(store, "bonus_award", award, "approved", "paid")
    seeder.seed("referral", referrer=maya["id"], candidate_name="Ben", bonus=30000)
    assert row_tuples(
        report_result(store, "budget_owner_load"),
        "owner budgets amount_cents active approved max_amount_cents",
    ) == [("ops.lead", 1, 1000000, 1, 0, 1000000)]
    assert report_result(store, "expense_category_load")["rows"][0]["amount_cents"] == 15000
    assert report_result(store, "payroll_period_load")["rows"][0]["gross_per_head_x100"] == 10000000
    assert report_result(store, "timesheet_agent_load")["rows"][0]["overtime_hours"] == 5
    assert report_result(store, "bonus_reason_load")["rows"][0]["paid"] == 1
    assert report_result(store, "referral_stage_load")["rows"][0]["bonus_cents"] == 30000
    assert row_tuples(
        report_result(store, "agent_finance_depth"), "agent expenses_cents bonuses_cents hours"
    ) == [("Maya", 15000, 20000, 45)]
    assert report_result(store, "budget_period_depth")["rows"][0]["budgets"] == 1
