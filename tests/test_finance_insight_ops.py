"""Exact-figure scenarios for finance insight reports and actions."""

import callline.actions_finance_insight
import callline.reports_finance_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    named_agent,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "budget_owner_period_matrix",
    "expense_category_month_profile",
    "payroll_headcount_bands",
    "timesheet_agent_period_load",
    "bonus_reason_month_profile",
    "referral_referrer_funnel",
    "budget_period_length_bands",
    "finance_agent_obligations",
]
ACTION_NAMES = [
    "activate_budget_guard",
    "reject_expense_guard",
    "approve_timesheet_guard",
    "screen_referral_guard",
]


def scenario(store, seeder):
    maya = named_agent(seeder, "Maya")
    omar = named_agent(seeder, "Omar")
    budgets = []
    for name, owner, start, end, amount, status in [
        ("Ops Jan", "Maya", "2026-01-01", "2026-01-31", 100000, "active"),
        ("Ops Feb", "Maya", "2026-02-01", "2026-02-28", 120000, "approved"),
        ("Travel", "Omar", "2026-02-01", "2026-04-30", 50000, "draft"),
    ]:
        budget = seeder.seed(
            "budget",
            name=name,
            owner=owner,
            period_start=start,
            period_end=end,
            amount=amount,
        )
        if status == "approved":
            walk_record(store, "budget", budget, "approved")
        elif status == "active":
            walk_record(store, "budget", budget, "approved", "active")
        budgets.append(budget)
    claims = []
    for agent, category, amount, incurred, status in [
        (maya, "travel", 20000, "2026-01-10", "submitted"),
        (maya, "travel", 10000, "2026-02-05", "approved"),
        (omar, "meals", 5000, "2026-02-06", "paid"),
    ]:
        claim = seeder.seed(
            "expense_claim",
            agent=agent["id"],
            category=category,
            amount=amount,
            incurred_on=incurred,
        )
        if status == "approved":
            walk_record(store, "expense_claim", claim, "approved")
        elif status == "paid":
            walk_record(store, "expense_claim", claim, "approved", "rejected", "paid")
        claims.append(claim)
    for start, end, gross, headcount, status in [
        ("2026-01-01", "2026-01-31", 400000, 8, "paid"),
        ("2026-02-01", "2026-02-28", 900000, 20, "approved"),
    ]:
        run = seeder.seed(
            "payroll_run",
            period_start=start,
            period_end=end,
            gross_total=gross,
            headcount=headcount,
        )
        walk_record(store, "payroll_run", run, "calculated", "approved")
        if status == "paid":
            walk_record(store, "payroll_run", run, "paid")
    sheets = []
    for agent, regular, overtime, status in [
        (maya, 40, 5, "submitted"),
        (omar, 38, 0, "approved"),
    ]:
        sheet = seeder.seed(
            "timesheet",
            agent=agent["id"],
            period_start="2026-02-01",
            period_end="2026-02-07",
            regular_hours=regular,
            overtime_hours=overtime,
        )
        if status != "open":
            walk_record(store, "timesheet", sheet, "submitted")
            if status == "approved":
                walk_record(store, "timesheet", sheet, "approved")
        sheets.append(sheet)
    for agent, reason, amount, awarded, status in [
        (maya, "quality", 30000, "2026-02-10", "approved"),
        (omar, "quality", 20000, "2026-02-11", "nominated"),
        (maya, "sales", 40000, "2026-01-15", "paid"),
    ]:
        award = seeder.seed(
            "bonus_award",
            agent=agent["id"],
            reason=reason,
            amount=amount,
            awarded_on=awarded,
        )
        if status == "approved":
            walk_record(store, "bonus_award", award, "approved")
        elif status == "paid":
            walk_record(store, "bonus_award", award, "approved", "paid")
    referrals = []
    for referrer, candidate, email, bonus, status in [
        (maya, "Ana", "ana@example.test", 50000, "submitted"),
        (maya, "Ben", "ben@example.test", 50000, "hired"),
        (omar, "Cid", "cid@example.test", 30000, "rejected"),
    ]:
        referral = seeder.seed(
            "referral",
            referrer=referrer["id"],
            candidate_name=candidate,
            candidate_email=email,
            bonus=bonus,
        )
        if status == "hired":
            walk_record(store, "referral", referral, "screening", "hired")
        elif status == "rejected":
            walk_record(store, "referral", referral, "rejected")
        referrals.append(referral)
    return {
        "maya": maya,
        "omar": omar,
        "budgets": budgets,
        "claims": claims,
        "sheets": sheets,
        "referrals": referrals,
    }


def test_finance_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "finance")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_finance_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    matrix = report_result(store, "budget_owner_period_matrix")
    keys = (
        "owner period_month budgets amount_cents draft_budgets approved_budgets "
        "active_budgets closed_budgets avg_amount_cents earliest_start latest_end"
    )
    assert row_tuples(matrix, keys) == [
        ("Maya", "2026-01", 1, 100000, 0, 0, 1, 0, 100000, "2026-01-01", "2026-01-31"),
        ("Maya", "2026-02", 1, 120000, 0, 1, 0, 0, 120000, "2026-02-01", "2026-02-28"),
        ("Omar", "2026-02", 1, 50000, 1, 0, 0, 0, 50000, "2026-02-01", "2026-04-30"),
    ]
    expenses = report_result(store, "expense_category_month_profile")
    keys = (
        "category incurred_month claims amount_cents submitted approved rejected "
        "paid avg_amount_cents claimants"
    )
    assert row_tuples(expenses, keys) == [
        ("travel", "2026-01", 1, 20000, 1, 0, 0, 0, 20000, 1),
        ("meals", "2026-02", 1, 5000, 0, 0, 0, 1, 5000, 1),
        ("travel", "2026-02", 1, 10000, 0, 1, 0, 0, 10000, 1),
    ]
    bands = report_result(store, "payroll_headcount_bands")
    keys = "headcount_band runs gross_cents headcount paid_runs approved_runs gross_per_head_cents"
    assert row_tuples(bands, keys) == [
        ("under_10", 1, 400000, 8, 1, 0, 50000),
        ("10_49", 1, 900000, 20, 0, 1, 45000),
    ]
    load = report_result(store, "timesheet_agent_period_load")
    keys = (
        "agent period_month timesheets regular_hours overtime_hours total_hours "
        "overtime_bp pending approved paid"
    )
    assert row_tuples(load, keys) == [
        ("Maya", "2026-02", 1, 40, 5, 45, 1111, 1, 0, 0),
        ("Omar", "2026-02", 1, 38, 0, 38, 0, 0, 1, 0),
    ]
    bonuses = report_result(store, "bonus_reason_month_profile")
    keys = (
        "reason awarded_month awards amount_cents nominated approved paid rejected "
        "avg_amount_cents recipients"
    )
    assert row_tuples(bonuses, keys) == [
        ("sales", "2026-01", 1, 40000, 0, 0, 1, 0, 40000, 1),
        ("quality", "2026-02", 2, 50000, 1, 1, 0, 0, 25000, 2),
    ]
    funnel = report_result(store, "referral_referrer_funnel")
    keys = (
        "referrer referrals submitted screening hired bonus_paid rejected bonus_cents "
        "unpaid_bonus_cents hire_bp"
    )
    assert row_tuples(funnel, keys) == [
        ("Maya", 2, 1, 0, 1, 0, 0, 100000, 50000, 5000),
        ("Omar", 1, 0, 0, 0, 0, 1, 30000, 0, 0),
    ]
    lengths = report_result(store, "budget_period_length_bands")
    keys = "length_band budgets amount_cents active_budgets closed_budgets avg_amount_cents owners"
    assert row_tuples(lengths, keys) == [
        ("under_month", 2, 220000, 1, 0, 110000, 1),
        ("quarter", 1, 50000, 0, 0, 50000, 1),
    ]
    obligations = report_result(store, "finance_agent_obligations")
    keys = (
        "agent open_expenses open_expense_cents unpaid_bonuses unpaid_bonus_cents "
        "unpaid_referral_cents unpaid_overtime_hours"
    )
    assert row_tuples(obligations, keys) == [
        ("Maya", 2, 30000, 1, 30000, 50000, 5),
        ("Omar", 0, 0, 1, 20000, 0, 0),
    ]


def test_finance_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    budget = seeded["budgets"][1]
    result = act(
        store,
        "activate_budget_guard",
        budget=budget["code"],
        as_of=AS_OF,
        reason="period started",
    )
    exact(
        result,
        budget=budget["code"],
        name="Ops Feb",
        owner="Maya",
        status="active",
        amount_cents=120000,
        days_remaining=13,
    )
    refusals(
        store,
        "activate_budget_guard",
        (
            "budget_not_approved",
            {"budget": budget["code"], "as_of": AS_OF, "reason": "period started"},
        ),
        (
            "budget_not_approved",
            {"budget": seeded["budgets"][2]["code"], "as_of": AS_OF, "reason": "period started"},
        ),
    )
    claim = seeded["claims"][0]
    result = act(
        store,
        "reject_expense_guard",
        claim=claim["code"],
        decided_on=AS_OF,
        reason="missing receipt",
    )
    exact(
        result,
        claim=claim["code"],
        category="travel",
        status="rejected",
        agent="Maya",
        amount_cents=20000,
        age_days=36,
    )
    refusals(
        store,
        "reject_expense_guard",
        (
            "expense_not_open",
            {"claim": claim["code"], "decided_on": AS_OF, "reason": "missing receipt"},
        ),
        (
            "expense_decided_before_incurred",
            {
                "claim": seeded["claims"][1]["code"],
                "decided_on": "2026-01-01",
                "reason": "missing receipt",
            },
        ),
    )
    sheet = seeded["sheets"][0]
    result = act(
        store,
        "approve_timesheet_guard",
        timesheet=sheet["code"],
        as_of=AS_OF,
        reason="hours verified",
    )
    exact(
        result,
        timesheet=sheet["code"],
        status="approved",
        agent="Maya",
        regular_hours=40,
        overtime_hours=5,
        total_hours=45,
    )
    refusals(
        store,
        "approve_timesheet_guard",
        (
            "timesheet_not_submitted",
            {"timesheet": sheet["code"], "as_of": AS_OF, "reason": "hours verified"},
        ),
    )
    referral = seeded["referrals"][0]
    result = act(
        store, "screen_referral_guard", referral=referral["code"], reason="candidate matched"
    )
    exact(
        result,
        referral=referral["code"],
        candidate_name="Ana",
        status="screening",
        referrer="Maya",
        bonus_cents=50000,
    )
    refusals(
        store,
        "screen_referral_guard",
        ("referral_not_submitted", {"referral": referral["code"], "reason": "candidate matched"}),
    )
    assert status_of(store, "referral", referral["code"]) == "screening"
