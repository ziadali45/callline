"""Exact-figure scenarios for the finance-desk reports and actions.

One table-driven scenario seeds three agents plus budgets, expense
claims, payroll runs, timesheets, bonuses, and referrals. Reports
assert whole ordered rows (every column named in the key string) and
alert counts at 2026-02-15; money is integer cents and ratios are
integer basis points. Action refusals assert nothing changed.
"""

import callline.actions_finance_desk
import callline.reports_finance_desk
import callline.reports_finance_pay  # noqa: F401  (registers the desk modules)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    expect_rows,
    named_agent,
    refuse_action,
    report_result,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "budget_expiry_risk",
    "budget_owner_concentration",
    "budget_period_overlap",
    "expense_ageing_bands",
    "expense_decision_rate_by_category",
    "expense_claimant_load",
    "expense_incurred_month_profile",
    "payroll_cost_per_head",
    "payroll_period_growth",
    "payroll_timesheet_coverage",
    "timesheet_overtime_share_by_agent",
    "timesheet_period_load",
    "timesheet_approval_backlog",
    "bonus_decision_rate_by_reason",
    "bonus_nomination_ageing",
    "referral_conversion_by_referrer",
    "referral_bonus_exposure",
    "agent_earnings_mix",
    "finance_open_liabilities",
]
ACTION_NAMES = [
    "approve_expense_guard",
    "pay_bonus_guard",
    "close_budget_guard",
    "pay_payroll_guard",
    "pay_referral_bonus_guard",
]
PATHS = {
    ("budget", "approved"): ("approved",),
    ("budget", "active"): ("approved", "active"),
    ("budget", "closed"): ("approved", "active", "closed"),
    ("expense_claim", "approved"): ("approved",),
    ("expense_claim", "rejected"): ("rejected",),
    ("expense_claim", "paid"): ("rejected", "paid"),
    ("payroll_run", "calculated"): ("calculated",),
    ("payroll_run", "approved"): ("calculated", "approved"),
    ("payroll_run", "paid"): ("calculated", "approved", "paid"),
    ("timesheet", "submitted"): ("submitted",),
    ("timesheet", "approved"): ("submitted", "approved"),
    ("timesheet", "paid"): ("submitted", "approved", "paid"),
    ("bonus_award", "approved"): ("approved",),
    ("bonus_award", "paid"): ("approved", "paid"),
    ("bonus_award", "rejected"): ("rejected",),
    ("referral", "screening"): ("screening",),
    ("referral", "hired"): ("screening", "hired"),
    ("referral", "bonus_paid"): ("screening", "hired", "bonus_paid"),
    ("referral", "rejected"): ("rejected",),
}
# Each row ends with the status to walk the record to.
TABLES = [
    (
        "budget",
        "name period_start period_end amount owner",
        [
            ("Q1 Ops", "2026-01-01", "2026-03-31", 1200000, "Maya", "active"),
            ("Q1 Training", "2026-01-01", "2026-03-31", 300000, "Omar", "approved"),
            ("Feb Overtime", "2026-02-01", "2026-02-28", 200000, "Maya", "active"),
            ("Old Campaign", "2025-10-01", "2025-12-31", 500000, "Lena", "closed"),
            ("Draft Travel", "2026-03-01", "2026-03-31", 150000, "Omar", "draft"),
            ("Jan Support", "2026-01-01", "2026-01-31", 400000, "Lena", "active"),
        ],
    ),
    (
        "expense_claim",
        "agent category amount incurred_on",
        [
            ("Maya", "travel", 45000, "2026-01-10", "submitted"),
            ("Maya", "meals", 12000, "2026-02-01", "approved"),
            ("Omar", "travel", 80000, "2026-01-20", "paid"),
            ("Omar", "meals", 9000, "2026-02-10", "submitted"),
            ("Lena", "travel", 60000, "2025-12-15", "rejected"),
            ("Lena", "equipment", 25000, "2026-01-25", "approved"),
            ("Maya", "equipment", 30000, "2026-02-12", "submitted"),
            ("Omar", "equipment", 15000, "2026-01-05", "rejected"),
            ("Lena", "meals", 8000, "2026-02-14", "submitted"),
        ],
    ),
    (
        "payroll_run",
        "period_start period_end gross_total headcount",
        [
            ("2025-12-01", "2025-12-31", 900000, 10, "paid"),
            ("2026-01-01", "2026-01-31", 990000, 11, "paid"),
            ("2026-02-01", "2026-02-28", 1050000, 12, "approved"),
            ("2026-03-01", "2026-03-31", 1100000, 12, "draft"),
            ("2026-01-15", "2026-02-14", 200000, 2, "calculated"),
        ],
    ),
    (
        "timesheet",
        "agent period_start period_end regular_hours overtime_hours",
        [
            ("Maya", "2026-01-01", "2026-01-31", 160, 20, "paid"),
            ("Omar", "2026-01-01", "2026-01-31", 150, 10, "approved"),
            ("Lena", "2026-01-01", "2026-01-31", 140, 0, "approved"),
            ("Maya", "2026-02-01", "2026-02-28", 80, 12, "submitted"),
            ("Omar", "2026-02-01", "2026-02-28", 85, 5, "open"),
            ("Lena", "2025-12-01", "2025-12-31", 155, 15, "paid"),
        ],
    ),
    (
        "bonus_award",
        "agent reason amount awarded_on",
        [
            ("Maya", "quality", 50000, "2026-01-15", "paid"),
            ("Omar", "quality", 30000, "2026-02-01", "approved"),
            ("Lena", "hiring", 20000, "2026-01-20", "nominated"),
            ("Maya", "retention", 40000, "2025-12-10", "rejected"),
            ("Omar", "retention", 35000, "2026-01-05", "paid"),
            ("Lena", "quality", 25000, "2026-02-10", "nominated"),
            ("Maya", "hiring", 15000, "2025-11-20", "nominated"),
        ],
    ),
    (
        "referral",
        "referrer candidate_name bonus",
        [
            ("Maya", "Ana", 100000, "bonus_paid"),
            ("Maya", "Ben", 100000, "hired"),
            ("Omar", "Cid", 75000, "screening"),
            ("Omar", "Dee", 75000, "rejected"),
            ("Lena", "Eli", 50000, "submitted"),
            ("Lena", "Fay", 50000, "bonus_paid"),
        ],
    ),
]
AGENT_REF = {"expense_claim": "agent", "timesheet": "agent", "bonus_award": "agent"}


def scenario(store, seeder):
    agents = {name: named_agent(seeder, name) for name in ("Maya", "Omar", "Lena")}
    seeded = {}
    for entity, keys, rows in TABLES:
        made = []
        for row in rows:
            values = dict(zip(keys.split(), row[:-1], strict=True))
            if entity in AGENT_REF:
                values["agent"] = agents[values["agent"]]["id"]
            elif entity == "referral":
                values["referrer"] = agents[values["referrer"]]["id"]
                values["candidate_email"] = f"{values['candidate_name'].lower()}@example.test"
            if entity == "expense_claim":
                values["description"] = f"claim {len(made)}"
            record = seeder.seed(entity, **values)
            steps = PATHS.get((entity, row[-1]), ())
            made.append(walk_record(store, entity, record, *steps) if steps else record)
        seeded[entity] = made
    return agents, seeded


def codes(records):
    return [record["code"] for record in records]


def test_finance_desk_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "finance")
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    banded = {
        "expense_ageing_bands": (
            "band claims amount_cents largest_cents share_bp avg_age_days_x10",
            [
                ("0-7", 0, 0, 0, 0, 0),
                ("8-30", 0, 0, 0, 0, 0),
                ("31-60", 0, 0, 0, 0, 0),
                ("61+", 0, 0, 0, 0, 0),
            ],
        )
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded=banded)


def test_budget_reports_exact(store, seeder):
    _, seeded = scenario(store, seeder)
    budget = codes(seeded["budget"])
    expiry = report_result(store, "budget_expiry_risk", as_of=AS_OF)
    assert expiry["alerts"] == 1
    keys = "code name owner status amount_cents window_days days_elapsed days_remaining"
    expect_rows(
        expiry,
        keys + " overdue_days elapsed_bp",
        (budget[5], "Jan Support", "Lena", "active", 400000, 31, 31, -15, 15, 10000),
        (budget[2], "Feb Overtime", "Maya", "active", 200000, 28, 15, 13, 0, 5357),
        (budget[0], "Q1 Ops", "Maya", "active", 1200000, 90, 46, 44, 0, 5111),
        (budget[1], "Q1 Training", "Omar", "approved", 300000, 90, 46, 44, 0, 5111),
    )
    owners = report_result(store, "budget_owner_concentration")
    assert owners["alerts"] == 1
    keys = "owner budgets live_cents draft_cents closed_cents largest_live_cents live_share_bp"
    expect_rows(
        owners,
        keys,
        ("Maya", 2, 1400000, 0, 0, 1200000, 6666),
        ("Lena", 2, 400000, 0, 500000, 400000, 1904),
        ("Omar", 2, 300000, 150000, 0, 300000, 1428),
    )
    overlap = report_result(store, "budget_period_overlap")
    assert overlap["alerts"] == 1
    expect_rows(
        overlap,
        "owner first_budget second_budget overlap_days combined_cents",
        ("Maya", "Q1 Ops", "Feb Overtime", 28, 1400000),
    )


def check(store, name, alerts, keys, *rows, **params):
    result = report_result(store, name, **params)
    assert result["alerts"] == alerts, name
    expect_rows(result, keys, *rows)


def test_expense_reports_exact(store, seeder):
    scenario(store, seeder)
    check(
        store,
        "expense_ageing_bands",
        2,
        "band claims amount_cents largest_cents share_bp avg_age_days_x10",
        ("0-7", 3, 47000, 30000, 7500, 30),
        ("8-30", 0, 0, 0, 0, 0),
        ("31-60", 1, 45000, 45000, 2500, 360),
        ("61+", 0, 0, 0, 0, 0),
        as_of=AS_OF,
    )
    check(
        store,
        "expense_decision_rate_by_category",
        2,
        "category claims submitted approved paid rejected decided "
        "approval_bp amount_cents approved_cents avg_claim_cents",
        ("meals", 3, 2, 1, 0, 0, 1, 10000, 29000, 12000, 9666),
        ("equipment", 3, 1, 1, 0, 1, 2, 5000, 70000, 25000, 23333),
        ("travel", 3, 1, 0, 1, 1, 2, 5000, 185000, 80000, 61666),
    )
    check(
        store,
        "expense_claimant_load",
        1,
        "agent claims submitted_cents approved_cents rejected_cents "
        "total_cents largest_cents submitted_share_bp",
        ("Maya", 3, 75000, 12000, 0, 87000, 45000, 6666),
        ("Omar", 3, 9000, 80000, 15000, 104000, 80000, 3333),
        ("Lena", 3, 8000, 25000, 60000, 93000, 60000, 3333),
    )
    check(
        store,
        "expense_incurred_month_profile",
        2,
        "month claims submitted approved_or_paid rejected amount_cents approved_cents approval_bp",
        ("2025-12", 1, 0, 0, 1, 60000, 0, 0),
        ("2026-01", 4, 1, 2, 1, 165000, 105000, 6666),
        ("2026-02", 4, 3, 1, 0, 59000, 12000, 10000),
    )


def test_expense_ageing_band_boundaries(store, seeder):
    maya = named_agent(seeder, "Maya")
    # Ages at AS_OF: 7, 8, 30, 31, 60, 61 days; amounts name their band.
    for incurred, amount in (
        ("2026-02-08", 1000),
        ("2026-02-07", 2000),
        ("2026-01-16", 4000),
        ("2026-01-15", 8000),
        ("2025-12-17", 16000),
        ("2025-12-16", 32000),
    ):
        seeder.seed(
            "expense_claim",
            agent=maya["id"],
            category="travel",
            amount=amount,
            incurred_on=incurred,
            description="boundary claim",
        )
    check(
        store,
        "expense_ageing_bands",
        0,
        "band claims amount_cents largest_cents share_bp avg_age_days_x10",
        ("0-7", 1, 1000, 1000, 1666, 70),
        ("8-30", 2, 6000, 4000, 3333, 190),
        ("31-60", 2, 24000, 16000, 3333, 455),
        ("61+", 1, 32000, 32000, 1666, 610),
        as_of=AS_OF,
    )


def test_payroll_reports_exact(store, seeder):
    _, seeded = scenario(store, seeder)
    payroll = codes(seeded["payroll_run"])
    check(
        store,
        "payroll_cost_per_head",
        1,
        "period_start period_end status runs gross_cents headcount "
        "per_head_cents period_days daily_gross_cents",
        ("2025-12-01", "2025-12-31", "paid", 1, 900000, 10, 90000, 31, 29032),
        ("2026-01-01", "2026-01-31", "paid", 1, 990000, 11, 90000, 31, 31935),
        ("2026-01-15", "2026-02-14", "calculated", 1, 200000, 2, 100000, 31, 6451),
        ("2026-02-01", "2026-02-28", "approved", 1, 1050000, 12, 87500, 28, 37500),
        ("2026-03-01", "2026-03-31", "draft", 1, 1100000, 12, 91666, 31, 35483),
    )
    check(
        store,
        "payroll_period_growth",
        2,
        "period_start runs gross_cents headcount per_head_cents prev_gross_cents growth_bp",
        ("2025-12-01", 1, 900000, 10, 90000, 0, 0),
        ("2026-01-01", 1, 990000, 11, 90000, 900000, 1000),
        ("2026-02-01", 1, 1050000, 12, 87500, 990000, 606),
    )
    check(
        store,
        "payroll_timesheet_coverage",
        3,
        "code period_start period_end status gross_cents headcount "
        "timesheet_agents coverage_bp gap",
        (payroll[0], "2025-12-01", "2025-12-31", "paid", 900000, 10, 1, 1000, 9),
        (payroll[1], "2026-01-01", "2026-01-31", "paid", 990000, 11, 3, 2727, 8),
        (payroll[2], "2026-02-01", "2026-02-28", "approved", 1050000, 12, 0, 0, 12),
    )


def test_timesheet_reports_exact(store, seeder):
    scenario(store, seeder)
    check(
        store,
        "timesheet_overtime_share_by_agent",
        1,
        "agent sheets regular_hours overtime_hours total_hours overtime_bp "
        "paid_sheets unapproved_sheets",
        ("Maya", 2, 160, 20, 180, 1111, 1, 1),
        ("Omar", 2, 150, 10, 160, 625, 0, 1),
        ("Lena", 2, 295, 15, 310, 483, 1, 0),
    )
    check(
        store,
        "timesheet_period_load",
        2,
        "period_start sheets agents regular_hours overtime_hours total_hours "
        "avg_total_hours_x10 overtime_bp",
        ("2025-12-01", 1, 1, 155, 15, 170, 1700, 882),
        ("2026-01-01", 3, 3, 450, 30, 480, 1600, 625),
        ("2026-02-01", 2, 2, 165, 17, 182, 910, 934),
    )
    check(
        store,
        "timesheet_approval_backlog",
        2,
        "agent backlog_sheets oldest_period_start age_days regular_hours "
        "overtime_hours total_hours",
        ("Maya", 1, "2026-02-01", 14, 80, 12, 92),
        ("Omar", 1, "2026-02-01", 14, 85, 5, 90),
        as_of=AS_OF,
    )


def test_bonus_and_referral_reports_exact(store, seeder):
    _, seeded = scenario(store, seeder)
    bonus = codes(seeded["bonus_award"])
    check(
        store,
        "bonus_decision_rate_by_reason",
        2,
        "reason awards nominated approved paid rejected decided approval_bp "
        "amount_cents paid_cents avg_award_cents",
        ("quality", 3, 1, 1, 1, 0, 2, 10000, 105000, 50000, 35000),
        ("retention", 2, 0, 0, 1, 1, 2, 5000, 75000, 35000, 37500),
        ("hiring", 2, 2, 0, 0, 0, 0, 0, 35000, 0, 17500),
    )
    check(
        store,
        "bonus_nomination_ageing",
        1,
        "code agent reason amount_cents awarded_on age_days age_band",
        (bonus[6], "Maya", "hiring", 15000, "2025-11-20", 87, "stale"),
        (bonus[2], "Lena", "hiring", 20000, "2026-01-20", 26, "ageing"),
        (bonus[5], "Lena", "quality", 25000, "2026-02-10", 5, "fresh"),
        as_of=AS_OF,
    )
    check(
        store,
        "referral_conversion_by_referrer",
        2,
        "referrer referrals screening hired bonus_paid rejected converted "
        "conversion_bp bonus_cents paid_bonus_cents pending",
        ("Lena", 2, 0, 0, 1, 0, 1, 10000, 100000, 50000, 1),
        ("Maya", 2, 0, 1, 1, 0, 2, 10000, 200000, 100000, 0),
        ("Omar", 2, 1, 0, 0, 1, 0, 0, 150000, 0, 1),
    )
    check(
        store,
        "referral_bonus_exposure",
        1,
        "status referrals bonus_cents avg_bonus_cents share_bp largest_cents",
        ("bonus_paid", 2, 150000, 75000, 3333, 100000),
        ("hired", 1, 100000, 100000, 2222, 100000),
        ("rejected", 1, 75000, 75000, 1666, 75000),
        ("screening", 1, 75000, 75000, 1666, 75000),
        ("submitted", 1, 50000, 50000, 1111, 50000),
    )


def test_bonus_ageing_band_boundaries(store, seeder):
    maya = named_agent(seeder, "Maya")
    # Ages at AS_OF: 14 and 15 (fresh/ageing edge), 30 and 31 (ageing/stale).
    made = [
        seeder.seed(
            "bonus_award", agent=maya["id"], reason="quality", amount=amount, awarded_on=awarded
        )
        for awarded, amount in (
            ("2026-02-01", 1000),
            ("2026-01-31", 2000),
            ("2026-01-16", 4000),
            ("2026-01-15", 8000),
        )
    ]
    check(
        store,
        "bonus_nomination_ageing",
        1,
        "code agent reason amount_cents awarded_on age_days age_band",
        (made[3]["code"], "Maya", "quality", 8000, "2026-01-15", 31, "stale"),
        (made[2]["code"], "Maya", "quality", 4000, "2026-01-16", 30, "ageing"),
        (made[1]["code"], "Maya", "quality", 2000, "2026-01-31", 15, "ageing"),
        (made[0]["code"], "Maya", "quality", 1000, "2026-02-01", 14, "fresh"),
        as_of=AS_OF,
    )


def test_earnings_and_liabilities_reports_exact(store, seeder):
    scenario(store, seeder)
    check(
        store,
        "agent_earnings_mix",
        1,
        "agent expense_cents bonus_cents referral_cents total_cents bonus_share_bp",
        ("Maya", 12000, 50000, 100000, 162000, 3086),
        ("Omar", 80000, 65000, 0, 145000, 4482),
        ("Lena", 25000, 0, 50000, 75000, 0),
    )
    check(
        store,
        "finance_open_liabilities",
        1,
        "source items amount_cents avg_item_cents share_bp",
        ("approved_payroll", 1, 1050000, 1050000, 7669),
        ("hired_referral_bonuses", 1, 100000, 100000, 730),
        ("submitted_expenses", 4, 92000, 23000, 672),
        ("nominated_bonuses", 3, 60000, 20000, 438),
        ("approved_expenses", 2, 37000, 18500, 270),
        ("approved_bonuses", 1, 30000, 30000, 219),
    )


def test_payroll_growth_negative_and_flat(store, seeder):
    for start, end, gross in (
        ("2026-01-01", "2026-01-31", 1000000),
        ("2026-02-01", "2026-02-28", 900000),
        ("2026-03-01", "2026-03-31", 900000),
    ):
        run = seeder.seed(
            "payroll_run", period_start=start, period_end=end, gross_total=gross, headcount=10
        )
        walk_record(store, "payroll_run", run, "calculated", "approved")
    check(
        store,
        "payroll_period_growth",
        0,
        "period_start runs gross_cents headcount per_head_cents prev_gross_cents growth_bp",
        ("2026-01-01", 1, 1000000, 10, 100000, 0, 0),
        ("2026-02-01", 1, 900000, 10, 90000, 1000000, -1000),
        ("2026-03-01", 1, 900000, 10, 90000, 900000, 0),
    )


def test_liabilities_single_source_and_earnings_exclusion(store, seeder):
    maya = named_agent(seeder, "Maya")
    seeder.seed(
        "bonus_award", agent=maya["id"], reason="quality", amount=25000, awarded_on="2026-02-01"
    )
    claim = seeder.seed(
        "expense_claim",
        agent=maya["id"],
        category="meals",
        amount=9000,
        incurred_on="2026-02-01",
        description="rejected claim",
    )
    walk_record(store, "expense_claim", claim, "rejected")
    check(
        store,
        "agent_earnings_mix",
        0,
        "agent expense_cents bonus_cents referral_cents total_cents bonus_share_bp",
    )
    check(
        store,
        "finance_open_liabilities",
        1,
        "source items amount_cents avg_item_cents share_bp",
        ("nominated_bonuses", 1, 25000, 25000, 10000),
    )


def test_budget_expiry_window_boundaries(store, seeder):
    made = []
    for name, start, end, amount, owner, status in (
        ("Ends Today", "2026-02-01", AS_OF, 100000, "Maya", "active"),
        ("Starts Today", AS_OF, "2026-03-15", 200000, "Omar", "approved"),
        ("Starts Later", "2026-03-01", "2026-03-31", 300000, "Lena", "approved"),
    ):
        budget = seeder.seed(
            "budget", name=name, period_start=start, period_end=end, amount=amount, owner=owner
        )
        made.append(walk_record(store, "budget", budget, *PATHS[("budget", status)]))
    keys = "code name owner status amount_cents window_days days_elapsed days_remaining"
    check(
        store,
        "budget_expiry_risk",
        0,
        keys + " overdue_days elapsed_bp",
        (made[0]["code"], "Ends Today", "Maya", "active", 100000, 15, 15, 0, 0, 10000),
        (made[1]["code"], "Starts Today", "Omar", "approved", 200000, 29, 1, 28, 0, 344),
        (made[2]["code"], "Starts Later", "Lena", "approved", 300000, 31, 0, 44, 0, 0),
        as_of=AS_OF,
    )


REASON = "desk review complete"


def seeded(seeder, store, entity, status, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS.get((entity, status), ())
    return walk_record(store, entity, record, *steps) if steps else record


def refusals(store, name, watch, cases):
    """Each refusal keeps every watched record at its watched status."""
    for code, params in cases:
        refuse_action(store, code, name, **params)
        for entity, record, status in watch:
            assert status_of(store, entity, record["code"]) == status, code


def claim(seeder, store, agent, amount, incurred, status="submitted", category="travel"):
    return seeded(
        seeder,
        store,
        "expense_claim",
        status,
        agent=agent["id"],
        category=category,
        amount=amount,
        incurred_on=incurred,
        description="desk claim",
    )


def test_approve_expense_guard(store, seeder):
    maya = named_agent(seeder, "Maya")
    main = claim(seeder, store, maya, 45000, "2026-01-10")
    result = act(store, "approve_expense_guard", claim=main["code"], as_of=AS_OF, reason=REASON)
    assert result == {
        "claim": main["code"],
        "agent": "Maya",
        "category": "travel",
        "amount_cents": 45000,
        "status": "approved",
        "age_days": 36,
    }
    assert status_of(store, "expense_claim", main["code"]) == "approved"
    refuse_action(
        store,
        "expense_not_submitted",
        "approve_expense_guard",
        claim=main["code"],
        as_of=AS_OF,
        reason=REASON,
    )
    assert status_of(store, "expense_claim", main["code"]) == "approved"


def test_approve_expense_guard_at_cap_and_age_limit(store, seeder):
    maya = named_agent(seeder, "Maya")
    # Exactly the 100000-cent cap, incurred exactly 90 days before AS_OF.
    main = claim(seeder, store, maya, 100000, "2025-11-17", category="equipment")
    result = act(store, "approve_expense_guard", claim=main["code"], as_of=AS_OF, reason=REASON)
    assert result["amount_cents"] == 100000 and result["age_days"] == 90
    assert result["status"] == "approved" and result["category"] == "equipment"
    assert status_of(store, "expense_claim", main["code"]) == "approved"


def test_approve_expense_refusals_unchanged(store, seeder):
    maya = named_agent(seeder, "Maya")
    main = claim(seeder, store, maya, 45000, "2026-01-10")
    approved = claim(seeder, store, maya, 12000, "2026-02-01", "approved", "meals")
    over_cap = claim(seeder, store, maya, 100001, "2026-02-01", category="equipment")
    duplicate = claim(seeder, store, maya, 45000, "2026-01-10", "approved")
    base = {"claim": main["code"], "as_of": AS_OF, "reason": REASON}
    watch = [
        ("expense_claim", main, "submitted"),
        ("expense_claim", approved, "approved"),
        ("expense_claim", over_cap, "submitted"),
        ("expense_claim", duplicate, "approved"),
    ]
    refusals(
        store,
        "approve_expense_guard",
        watch,
        [
            ("expense_reason_short", {**base, "reason": "short"}),
            ("expense_not_submitted", {**base, "claim": approved["code"]}),
            ("expense_over_approval_cap", {**base, "claim": over_cap["code"]}),
            ("expense_incurred_in_future", {**base, "as_of": "2026-01-09"}),
            ("expense_too_old_to_approve", {**base, "as_of": "2026-04-11"}),
            ("expense_duplicate_approved", base),
        ],
    )


def award(seeder, store, agent, amount, awarded, status="approved", reason="quality"):
    return seeded(
        seeder,
        store,
        "bonus_award",
        status,
        agent=agent["id"],
        reason=reason,
        amount=amount,
        awarded_on=awarded,
    )


def test_pay_bonus_guard(store, seeder):
    omar = named_agent(seeder, "Omar")
    main = award(seeder, store, omar, 30000, "2026-02-01")
    result = act(store, "pay_bonus_guard", award=main["code"], as_of=AS_OF, reason=REASON)
    assert result == {
        "award": main["code"],
        "agent": "Omar",
        "reason": "quality",
        "amount_cents": 30000,
        "status": "paid",
        "days_since_award": 14,
    }
    assert status_of(store, "bonus_award", main["code"]) == "paid"
    refuse_action(
        store,
        "bonus_not_approved",
        "pay_bonus_guard",
        award=main["code"],
        as_of=AS_OF,
        reason=REASON,
    )
    assert status_of(store, "bonus_award", main["code"]) == "paid"


def test_pay_bonus_refusals_unchanged(store, seeder):
    omar = named_agent(seeder, "Omar")
    main = award(seeder, store, omar, 30000, "2026-02-01")
    nominated = award(seeder, store, omar, 20000, "2026-01-20", "nominated", "hiring")
    zero = award(seeder, store, omar, 0, "2026-02-01", reason="retention")
    duplicate = award(seeder, store, omar, 30000, "2026-01-15", "paid")
    base = {"award": main["code"], "as_of": AS_OF, "reason": REASON}
    watch = [
        ("bonus_award", main, "approved"),
        ("bonus_award", nominated, "nominated"),
        ("bonus_award", zero, "approved"),
        ("bonus_award", duplicate, "paid"),
    ]
    refusals(
        store,
        "pay_bonus_guard",
        watch,
        [
            ("bonus_reason_short", {**base, "reason": "short"}),
            ("bonus_not_approved", {**base, "award": nominated["code"]}),
            ("bonus_amount_zero", {**base, "award": zero["code"]}),
            ("bonus_awarded_in_future", {**base, "as_of": "2026-01-31"}),
            ("bonus_duplicate_paid", base),
        ],
    )


def budget_rec(seeder, store, name, start, end, amount, owner, status="active"):
    return seeded(
        seeder,
        store,
        "budget",
        status,
        name=name,
        period_start=start,
        period_end=end,
        amount=amount,
        owner=owner,
    )


def test_close_budget_guard(store, seeder):
    main = budget_rec(seeder, store, "Jan Support", "2026-01-01", "2026-01-31", 400000, "Lena")
    result = act(store, "close_budget_guard", budget=main["code"], as_of=AS_OF, reason=REASON)
    assert result == {
        "budget": main["code"],
        "name": "Jan Support",
        "owner": "Lena",
        "amount_cents": 400000,
        "status": "closed",
        "window_days": 31,
        "days_since_end": 15,
    }
    assert status_of(store, "budget", main["code"]) == "closed"
    refuse_action(
        store,
        "budget_not_active",
        "close_budget_guard",
        budget=main["code"],
        as_of=AS_OF,
        reason=REASON,
    )
    assert status_of(store, "budget", main["code"]) == "closed"


def test_close_budget_refusals_unchanged(store, seeder):
    maya = named_agent(seeder, "Maya")
    main = budget_rec(seeder, store, "Jan Support", "2026-01-01", "2026-01-31", 400000, "Lena")
    approved = budget_rec(
        seeder, store, "Q1 Training", "2026-01-01", "2026-03-31", 300000, "Omar", "approved"
    )
    pending = claim(seeder, store, maya, 9000, "2026-01-10", category="meals")
    base = {"budget": main["code"], "as_of": AS_OF, "reason": REASON}
    watch = [
        ("budget", main, "active"),
        ("budget", approved, "approved"),
        ("expense_claim", pending, "submitted"),
    ]
    refusals(
        store,
        "close_budget_guard",
        watch,
        [
            ("budget_reason_short", {**base, "reason": "short"}),
            ("budget_not_active", {**base, "budget": approved["code"]}),
            ("budget_not_started", {**base, "as_of": "2025-12-31"}),
            ("budget_period_open", {**base, "as_of": "2026-01-30"}),
            ("budget_has_pending_expenses", base),
        ],
    )


def payroll_rec(seeder, store, start, end, gross, headcount, status="approved"):
    return seeded(
        seeder,
        store,
        "payroll_run",
        status,
        period_start=start,
        period_end=end,
        gross_total=gross,
        headcount=headcount,
    )


def test_pay_payroll_guard(store, seeder):
    main = payroll_rec(seeder, store, "2026-02-01", "2026-02-28", 1050000, 12)
    result = act(store, "pay_payroll_guard", run=main["code"], as_of="2026-02-28", reason=REASON)
    assert result == {
        "run": main["code"],
        "period_start": "2026-02-01",
        "period_end": "2026-02-28",
        "gross_cents": 1050000,
        "headcount": 12,
        "per_head_cents": 87500,
        "period_days": 28,
        "status": "paid",
    }
    assert status_of(store, "payroll_run", main["code"]) == "paid"
    refuse_action(
        store,
        "payroll_not_approved",
        "pay_payroll_guard",
        run=main["code"],
        as_of="2026-02-28",
        reason=REASON,
    )
    assert status_of(store, "payroll_run", main["code"]) == "paid"


def test_pay_payroll_refusals_unchanged(store, seeder):
    maya = named_agent(seeder, "Maya")
    main = payroll_rec(seeder, store, "2026-02-01", "2026-02-28", 1050000, 12)
    calculated = payroll_rec(seeder, store, "2026-03-01", "2026-03-31", 1100000, 12, "calculated")
    no_heads = payroll_rec(seeder, store, "2026-04-01", "2026-04-30", 500000, 0)
    no_gross = payroll_rec(seeder, store, "2026-05-01", "2026-05-31", 0, 5)
    overlap = payroll_rec(seeder, store, "2026-01-15", "2026-02-14", 200000, 2, "paid")
    june = payroll_rec(seeder, store, "2026-06-01", "2026-06-30", 600000, 6)
    sheet = seeded(
        seeder,
        store,
        "timesheet",
        "submitted",
        agent=maya["id"],
        period_start="2026-06-01",
        period_end="2026-06-30",
        regular_hours=160,
        overtime_hours=10,
    )
    base = {"run": main["code"], "as_of": "2026-02-28", "reason": REASON}
    watch = [
        ("payroll_run", main, "approved"),
        ("payroll_run", calculated, "calculated"),
        ("payroll_run", no_heads, "approved"),
        ("payroll_run", no_gross, "approved"),
        ("payroll_run", overlap, "paid"),
        ("payroll_run", june, "approved"),
        ("timesheet", sheet, "submitted"),
    ]
    refusals(
        store,
        "pay_payroll_guard",
        watch,
        [
            ("payroll_reason_short", {**base, "reason": "short"}),
            ("payroll_not_approved", {**base, "run": calculated["code"], "as_of": "2026-03-31"}),
            ("payroll_headcount_zero", {**base, "run": no_heads["code"], "as_of": "2026-04-30"}),
            ("payroll_gross_zero", {**base, "run": no_gross["code"], "as_of": "2026-05-31"}),
            ("payroll_period_open", {**base, "as_of": "2026-02-27"}),
            ("payroll_overlap_paid", base),
            ("payroll_timesheets_pending", {**base, "run": june["code"], "as_of": "2026-06-30"}),
        ],
    )


def referral_rec(seeder, store, referrer, candidate, email, bonus, status="hired"):
    return seeded(
        seeder,
        store,
        "referral",
        status,
        referrer=referrer["id"],
        candidate_name=candidate,
        candidate_email=email,
        bonus=bonus,
    )


def test_pay_referral_bonus_guard(store, seeder):
    maya = named_agent(seeder, "Maya")
    main = referral_rec(seeder, store, maya, "Ben", "ben@example.test", 100000)
    result = act(store, "pay_referral_bonus_guard", referral=main["code"], reason=REASON)
    assert result == {
        "referral": main["code"],
        "referrer": "Maya",
        "candidate_name": "Ben",
        "bonus_cents": 100000,
        "status": "bonus_paid",
    }
    assert status_of(store, "referral", main["code"]) == "bonus_paid"
    refuse_action(
        store,
        "referral_not_hired",
        "pay_referral_bonus_guard",
        referral=main["code"],
        reason=REASON,
    )
    assert status_of(store, "referral", main["code"]) == "bonus_paid"


def test_pay_referral_bonus_refusals_unchanged(store, seeder):
    maya = named_agent(seeder, "Maya")
    omar = named_agent(seeder, "Omar")
    main = referral_rec(seeder, store, maya, "Ben", "ben@example.test", 100000)
    screening = referral_rec(seeder, store, omar, "Cid", "cid@example.test", 75000, "screening")
    zero = referral_rec(seeder, store, omar, "Dee", "dee@example.test", 0)
    bad_email = referral_rec(seeder, store, omar, "Eli", "eli.example.test", 50000)
    self_ref = referral_rec(seeder, store, maya, "Maya", "Maya@example.test", 50000)
    paid = referral_rec(seeder, store, omar, "Ben", "BEN@example.test", 100000, "bonus_paid")
    base = {"referral": main["code"], "reason": REASON}
    watch = [
        ("referral", main, "hired"),
        ("referral", screening, "screening"),
        ("referral", zero, "hired"),
        ("referral", bad_email, "hired"),
        ("referral", self_ref, "hired"),
        ("referral", paid, "bonus_paid"),
    ]
    refusals(
        store,
        "pay_referral_bonus_guard",
        watch,
        [
            ("referral_reason_short", {**base, "reason": "short"}),
            ("referral_not_hired", {**base, "referral": screening["code"]}),
            ("referral_bonus_zero", {**base, "referral": zero["code"]}),
            ("referral_email_invalid", {**base, "referral": bad_email["code"]}),
            ("referral_self_referral", {**base, "referral": self_ref["code"]}),
            ("referral_candidate_already_paid", base),
        ],
    )
