"""Exact-figure scenarios for the campaign desk reports and actions."""

from __future__ import annotations

import pytest

from callline import actions_campaign_desk, records, reports_campaign_desk
from callline.actions_engine import ACTIONS, run_action
from callline.reports_engine import REPORTS, run_report
from harness import ACTOR, refused, status_of

DESK_REPORTS = (
    "lead_ageing_buckets",
    "lead_attempt_exhaustion",
    "lead_exhaustion_by_list",
    "conversion_by_list_source",
    "conversion_by_lead_priority",
    "list_yield_vs_records",
    "attempt_timing_by_campaign",
    "cost_per_conversion_by_campaign",
    "campaign_budget_by_client",
    "campaign_pace_vs_target",
    "do_not_call_compliance",
    "consent_coverage_by_campaign",
    "script_version_coverage",
    "script_superseded_versions",
    "knowledge_review_backlog",
    "sale_disposition_coverage",
    "agent_attempt_productivity",
    "agent_attempt_outcome_mix",
    "client_queue_script_coverage",
)
DESK_ACTIONS = (
    "exhaust_lead_attempts_guard",
    "convert_lead_sale_disposition",
    "pause_campaign_budget_guard",
    "retire_script_superseded",
    "archive_knowledge_reviewed",
)


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def table(keys, *tuples):
    """Whole ordered rows from compact tuples, keys named once."""
    return [dict(zip(keys.split(), values, strict=True)) for values in tuples]


def rows(store, name, **params):
    result = run_report(store, name, params)
    assert result["report"] == name and result["row_count"] == len(result["rows"])
    return result


def walk(store, entity, record, *steps):
    for step in steps:
        record = records.transition_record(store, entity, record["code"], step, ACTOR)
    return record


def client(store, seeder, name, target="active"):
    record = seeder.seed("client", name=name)
    return walk(store, "client", record, target) if target != "prospect" else record


def campaign(store, seeder, name, owner=None, target="active", **values):
    values.setdefault("budget", 100000)
    values.setdefault("target_conversions", 10)
    if owner is not None:
        values["client"] = owner["id"]
    record = seeder.seed("campaign", name=name, **values)
    paths = {
        "draft": (),
        "active": ("active",),
        "paused": ("active", "paused"),
        "completed": ("active", "paused", "completed"),
        "cancelled": ("cancelled",),
    }
    return walk(store, "campaign", record, *paths[target])


def camp_list(store, seeder, owner, name, target="in_use", **values):
    values.setdefault("source", "purchased")
    values.setdefault("record_count", 100)
    values.setdefault("loaded_on", "2026-03-01")
    record = seeder.seed("campaign_list", campaign=owner["id"], name=name, **values)
    chain = ("loading", "ready", "in_use", "exhausted", "archived")
    return walk(store, "campaign_list", record, *chain[1 : chain.index(target) + 1])


def lead(store, seeder, on_list, name, target="new", **values):
    values.setdefault("attempts", 0)
    values.setdefault("priority", 5)
    values.setdefault("phone_number", f"phone-{name}")
    record = seeder.seed("lead", list=on_list["id"], name=name, **values)
    paths = {
        "new": (),
        "queued": ("queued",),
        "contacted": ("queued", "contacted"),
        "converted": ("queued", "contacted", "converted"),
        "exhausted": ("queued", "contacted", "converted", "exhausted"),
        "do_not_call": ("do_not_call",),
    }
    return walk(store, "lead", record, *paths[target])


def agent(store, seeder, name, target="active"):
    record = seeder.seed(
        "agent", name=name, email=f"{name}@example.test", employee_no=f"emp-{name}"
    )
    paths = {"applicant": (), "training": ("training",), "active": ("training", "active")}
    return walk(store, "agent", record, *paths[target])


def attempt(seeder, on_lead, by, outcome, at):
    return seeder.seed(
        "lead_attempt", lead=on_lead["id"], agent=by["id"], outcome=outcome, attempted_at=at
    )


def queue(store, seeder, name, owner, target="active"):
    record = seeder.seed("queue", name=name, client=owner["id"])
    paths = {"planned": (), "active": ("active",), "paused": ("active", "paused")}
    return walk(store, "queue", record, *paths[target])


def script(store, seeder, name, version, target, on_queue=None):
    values = {"name": name, "version": version}
    if on_queue is not None:
        values["queue"] = on_queue["id"]
    record = seeder.seed("script", **values)
    chain = ("draft", "approved", "active", "retired")
    return walk(store, "script", record, *chain[1 : chain.index(target) + 1])


def article(store, seeder, title, category, due, target="published"):
    record = seeder.seed("knowledge_article", title=title, category=category, review_due_on=due)
    paths = {
        "draft": (),
        "published": ("published",),
        "review_due": ("published", "review_due"),
        "archived": ("published", "archived"),
    }
    return walk(store, "knowledge_article", record, *paths[target])


def test_desk_catalogue_groups():
    assert reports_campaign_desk is not None and actions_campaign_desk is not None
    assert [REPORTS[name].group for name in DESK_REPORTS] == ["campaigns"] * 19
    assert [ACTIONS[name].group for name in DESK_ACTIONS] == ["campaigns"] * 5


def test_lead_ageing_exhaustion_exact(store, seeder):
    alpha = campaign(store, seeder, "Alpha")
    beta = campaign(store, seeder, "Beta")
    old = camp_list(store, seeder, alpha, "a-old", loaded_on="2026-01-01")
    feb = camp_list(store, seeder, alpha, "a-feb", loaded_on="2026-02-10")
    mid = camp_list(store, seeder, alpha, "a-mid", loaded_on="2026-03-05")
    fresh = camp_list(store, seeder, alpha, "a-fresh", loaded_on="2026-03-29")
    beta_fresh = camp_list(store, seeder, beta, "b-fresh", loaded_on="2026-03-29")
    lead(store, seeder, old, "A", "contacted", attempts=6)
    lead(store, seeder, old, "B", "queued", attempts=4)
    lead(store, seeder, old, "C", "new", attempts=0)
    lead(store, seeder, old, "G", "converted", attempts=2)
    lead(store, seeder, old, "H", "do_not_call", attempts=3)
    lead(store, seeder, old, "I", "exhausted", attempts=6)
    lead(store, seeder, feb, "F", "queued", attempts=1)
    lead(store, seeder, mid, "D", "contacted", attempts=5)
    lead(store, seeder, fresh, "E", "new", attempts=0)
    lead(store, seeder, beta_fresh, "J", "contacted", attempts=6)
    lead(store, seeder, beta_fresh, "K", "queued", attempts=6)

    ageing = rows(store, "lead_ageing_buckets", as_of="2026-03-31")
    assert ageing["alerts"] == 0
    assert ageing["rows"] == table(
        "bucket leads attempts untouched",
        ("0-7", 3, 12, 1),
        ("8-30", 1, 5, 0),
        ("31-60", 1, 1, 0),
        ("61+", 3, 10, 1),
    )
    exhaustion = rows(store, "lead_attempt_exhaustion")
    assert exhaustion["alerts"] == 2
    assert exhaustion["rows"] == table(
        "campaign open_leads at_cap near_cap attempts attempts_remaining",
        ("Beta", 2, 2, 0, 12, 0),
        ("Alpha", 6, 1, 2, 16, 20),
    )
    by_list = rows(store, "lead_exhaustion_by_list")
    assert by_list["rows"] == table(
        "list campaign leads exhausted converted open_leads attempts avg_attempts_x100",
        ("a-old", "Alpha", 6, 1, 1, 3, 21, 350),
        ("a-feb", "Alpha", 1, 0, 0, 1, 1, 100),
        ("a-fresh", "Alpha", 1, 0, 0, 1, 0, 0),
        ("a-mid", "Alpha", 1, 0, 0, 1, 5, 500),
        ("b-fresh", "Beta", 2, 0, 0, 2, 12, 600),
    )


def test_conversion_source_priority_yield_exact(store, seeder):
    alpha = campaign(store, seeder, "Alpha")
    purchased = camp_list(store, seeder, alpha, "P", source="purchased", record_count=10)
    referral = camp_list(store, seeder, alpha, "R", source="referral", record_count=4)
    partner = camp_list(store, seeder, alpha, "Q", source="partner", record_count=0)
    lead(store, seeder, purchased, "P1", "converted", attempts=2, priority=1)
    lead(store, seeder, purchased, "P2", "converted", attempts=3, priority=2)
    lead(store, seeder, purchased, "P3", "new", attempts=0, priority=1)
    lead(store, seeder, purchased, "P4", "do_not_call", attempts=1, priority=3)
    lead(store, seeder, referral, "R1", "converted", attempts=1, priority=1)
    lead(store, seeder, referral, "R2", "contacted", attempts=4, priority=2)
    lead(store, seeder, referral, "R3", "exhausted", attempts=6, priority=2)
    lead(store, seeder, partner, "Q1", "new", attempts=0, priority=9)

    source = rows(store, "conversion_by_list_source")
    assert source["rows"] == table(
        "source lists leads converted conversion_bp attempts do_not_call",
        ("purchased", 1, 4, 2, 5000, 6, 1),
        ("referral", 1, 3, 1, 3333, 11, 0),
        ("partner", 1, 1, 0, 0, 0, 0),
    )
    priority = rows(store, "conversion_by_lead_priority")
    assert priority["rows"] == table(
        "priority leads converted conversion_bp do_not_call attempts",
        (1, 3, 2, 6666, 0, 3),
        (2, 3, 1, 3333, 0, 13),
        (3, 1, 0, 0, 1, 1),
        (9, 1, 0, 0, 0, 0),
    )
    yield_rows = rows(store, "list_yield_vs_records")
    assert yield_rows["alerts"] == 2
    assert yield_rows["rows"] == table(
        "list source record_count leads_loaded loaded_bp shortfall_records converted open_leads",
        ("P", "purchased", 10, 4, 4000, 6, 2, 1),
        ("R", "referral", 4, 3, 7500, 1, 1, 1),
        ("Q", "partner", 0, 1, 0, -1, 0, 1),
    )


def test_attempt_timing_and_agent_productivity_exact(store, seeder):
    ada = agent(store, seeder, "Ada")
    ben = agent(store, seeder, "Ben")
    agent(store, seeder, "Cid", target="applicant")
    alpha = campaign(store, seeder, "Alpha")
    beta = campaign(store, seeder, "Beta")
    alpha_list = camp_list(store, seeder, alpha, "alpha-list")
    beta_list = camp_list(store, seeder, beta, "beta-list")
    one = lead(store, seeder, alpha_list, "L1", "converted", attempts=2)
    two = lead(store, seeder, alpha_list, "L2", "converted", attempts=2)
    three = lead(store, seeder, beta_list, "L3", "contacted", attempts=1)
    four = lead(store, seeder, beta_list, "L4", "contacted", attempts=1)
    attempt(seeder, one, ada, "no_answer", "2026-03-01T09:00:00+00:00")
    attempt(seeder, one, ada, "converted", "2026-03-02T09:00:00+00:00")
    attempt(seeder, two, ada, "refused", "2026-03-03T09:00:00+00:00")
    attempt(seeder, three, ada, "callback", "2026-03-04T09:00:00+00:00")
    attempt(seeder, two, ben, "converted", "2026-03-05T09:00:00+00:00")
    attempt(seeder, four, ben, "no_answer", "2026-03-06T09:00:00+00:00")

    timing = rows(store, "attempt_timing_by_campaign")
    assert timing["rows"] == table(
        "campaign attempts leads_touched "
        "agents attempts_per_lead_x100 first_attempt_at last_attempt_at",
        ("Alpha", 4, 2, 2, 200, "2026-03-01T09:00:00+00:00", "2026-03-05T09:00:00+00:00"),
        ("Beta", 2, 2, 2, 100, "2026-03-04T09:00:00+00:00", "2026-03-06T09:00:00+00:00"),
    )
    productivity = rows(store, "agent_attempt_productivity")
    assert productivity["rows"] == table(
        "agent agent_status attempts leads_touched conversions conversion_bp refused no_answer",
        ("Ada", "active", 4, 3, 1, 2500, 1, 1),
        ("Ben", "active", 2, 2, 1, 5000, 0, 1),
        ("Cid", "applicant", 0, 0, 0, 0, 0, 0),
    )
    mix = rows(store, "agent_attempt_outcome_mix")
    assert mix["rows"] == [
        {"agent": "Ada", "outcome": name, "attempts": 1, "share_bp": 2500}
        for name in ("callback", "converted", "no_answer", "refused")
    ] + [
        {"agent": "Ben", "outcome": "converted", "attempts": 1, "share_bp": 5000},
        {"agent": "Ben", "outcome": "no_answer", "attempts": 1, "share_bp": 5000},
    ]


def converted_leads(store, seeder, owner, count, prefix):
    on_list = camp_list(store, seeder, owner, f"{prefix}-list")
    return [
        lead(store, seeder, on_list, f"{prefix}{index}", "converted", attempts=1)
        for index in range(count)
    ]


def test_cost_budget_and_pace_exact(store, seeder):
    acme = client(store, seeder, "Acme")
    globex = client(store, seeder, "Globex")
    alpha = campaign(
        store,
        seeder,
        "Alpha",
        acme,
        budget=120000,
        target_conversions=10,
        starts_on="2026-03-01",
        ends_on="2026-03-31",
    )
    beta = campaign(
        store,
        seeder,
        "Beta",
        acme,
        "paused",
        budget=50000,
        target_conversions=4,
        starts_on="2026-03-01",
        ends_on="2026-03-10",
    )
    gamma = campaign(store, seeder, "Gamma", globex, "draft", budget=30000, target_conversions=0)
    delta = campaign(
        store,
        seeder,
        "Delta",
        globex,
        budget=90000,
        target_conversions=6,
        starts_on="2026-02-01",
        ends_on="2026-02-28",
    )
    converted_leads(store, seeder, alpha, 8, "A")
    converted_leads(store, seeder, beta, 5, "B")
    camp_list(store, seeder, gamma, "gamma-list")
    converted_leads(store, seeder, delta, 3, "D")

    cost = rows(store, "cost_per_conversion_by_campaign")
    assert cost["alerts"] == 2
    assert cost["rows"] == table(
        "campaign budget_cents target_conversions "
        "converted budget_per_target_cents cost_per_conversion_cents cost_vs_plan_bp",
        ("Delta", 90000, 6, 3, 15000, 30000, 20000),
        ("Alpha", 120000, 10, 8, 12000, 15000, 12500),
        ("Beta", 50000, 4, 5, 12500, 10000, 8000),
        ("Gamma", 30000, 0, 0, 0, 0, 0),
    )
    budget = rows(store, "campaign_budget_by_client")
    assert budget["rows"] == table(
        "client campaigns active_campaigns budget_cents target_conversions budget_per_target_cents",
        ("Acme", 2, 1, 170000, 14, 12142),
        ("Globex", 2, 1, 120000, 6, 20000),
    )
    pace = rows(store, "campaign_pace_vs_target", as_of="2026-03-16")
    assert pace["alerts"] == 1
    assert pace["rows"] == table(
        "campaign status window_days elapsed_days "
        "converted target_conversions pace_bp elapsed_bp shortfall_bp",
        ("Delta", "active", 28, 28, 3, 6, 5000, 10000, 5000),
        ("Beta", "paused", 10, 10, 5, 4, 12500, 10000, -2500),
        ("Alpha", "active", 31, 16, 8, 10, 8000, 5161, -2839),
    )


def consent(store, seeder, phone, target="active", granted=True, purpose="campaign_calling"):
    record = seeder.seed(
        "consent_record",
        customer_ref=phone,
        purpose=purpose,
        granted=granted,
        captured_at="2026-03-01T09:00:00+00:00",
        source="web",
    )
    return walk(store, "consent_record", record, "withdrawn") if target == "withdrawn" else record


def test_do_not_call_and_consent_exact(store, seeder):
    alpha = campaign(store, seeder, "Alpha")
    beta = campaign(store, seeder, "Beta")
    alpha_list = camp_list(store, seeder, alpha, "alpha-list")
    beta_list = camp_list(store, seeder, beta, "beta-list")
    for index in range(1, 7):
        lead(store, seeder, alpha_list, f"A{index}", "contacted", attempts=1)
    lead(store, seeder, alpha_list, "A7", "converted", attempts=1)
    lead(store, seeder, alpha_list, "A8", "converted", attempts=1)
    lead(store, seeder, alpha_list, "A9", "do_not_call", attempts=3)
    lead(store, seeder, alpha_list, "A10", "do_not_call", attempts=1)
    for index in range(1, 5):
        lead(store, seeder, beta_list, f"B{index}", "queued", attempts=0)
    consent(store, seeder, "phone-A1")
    consent(store, seeder, "phone-A2")
    consent(store, seeder, "phone-A3", target="withdrawn")
    consent(store, seeder, "phone-A4", granted=False)
    consent(store, seeder, "phone-A5", purpose="newsletter")
    for index in range(1, 5):
        consent(store, seeder, f"phone-B{index}")

    compliance = rows(store, "do_not_call_compliance")
    assert compliance["alerts"] == 1
    assert compliance["rows"] == table(
        "campaign leads do_not_call do_not_call_bp attempts_on_do_not_call",
        ("Alpha", 10, 2, 2000, 4),
        ("Beta", 4, 0, 0, 0),
    )
    coverage = rows(store, "consent_coverage_by_campaign")
    assert coverage["alerts"] == 1
    assert coverage["rows"] == table(
        "campaign leads consented withdrawn uncovered",
        ("Alpha", 6, 2, 1, 4),
        ("Beta", 4, 4, 0, 0),
    )


def test_script_and_client_queue_coverage_exact(store, seeder):
    acme = client(store, seeder, "Acme")
    globex = client(store, seeder, "Globex")
    sales = queue(store, seeder, "Sales", acme)
    support = queue(store, seeder, "Support", acme)
    billing = queue(store, seeder, "Billing", globex, target="planned")
    queue(store, seeder, "Retention", globex)
    script(store, seeder, "Pitch", 1, "retired", sales)
    script(store, seeder, "Pitch", 2, "active", sales)
    script(store, seeder, "Pitch", 3, "approved", sales)
    script(store, seeder, "Care", 1, "active", support)
    script(store, seeder, "Bill", 1, "draft", billing)
    script(store, seeder, "Solo", 1, "active")
    script(store, seeder, "Solo", 2, "retired")

    coverage = rows(store, "script_version_coverage")
    assert coverage["alerts"] == 2
    assert coverage["rows"] == table(
        "queue queue_status scripts active_scripts active_version missing_active_script",
        ("Billing", "planned", 1, 0, 0, 1),
        ("Retention", "active", 0, 0, 0, 1),
        ("Sales", "active", 3, 1, 2, 0),
        ("Support", "active", 1, 1, 1, 0),
    )
    superseded = rows(store, "script_superseded_versions")
    assert superseded["alerts"] == 2
    assert superseded["rows"] == table(
        "script versions highest_version active_version retired pending stale_active",
        ("Pitch", 3, 3, 2, 1, 1, 1),
        ("Solo", 2, 2, 1, 1, 0, 1),
        ("Bill", 1, 1, 0, 0, 1, 0),
        ("Care", 1, 1, 1, 0, 0, 0),
    )
    clients = rows(store, "client_queue_script_coverage")
    assert clients["alerts"] == 1
    assert clients["rows"] == table(
        "client queues active_queues queues_with_active_script uncovered_active_queues",
        ("Globex", 2, 1, 0, 1),
        ("Acme", 2, 2, 2, 0),
    )


def disposition(store, seeder, name, category, target="active", **flags):
    record = seeder.seed("disposition", name=name, category=category, **flags)
    return walk(store, "disposition", record, "retired") if target == "retired" else record


def test_knowledge_backlog_and_dispositions_exact(store, seeder):
    article(store, seeder, "Billing old", "billing", "2026-03-01")
    article(store, seeder, "Billing due", "billing", "2026-03-31", "review_due")
    article(store, seeder, "Billing fresh", "billing", "2026-05-15")
    article(store, seeder, "Shipping old", "shipping", "2026-02-15", "review_due")
    article(store, seeder, "Shipping draft", "shipping", "2026-01-01", "draft")
    article(store, seeder, "Shipping gone", "shipping", "2026-01-01", "archived")
    disposition(store, seeder, "Sale", "sales", counts_as_sale=True)
    disposition(store, seeder, "Upsell", "sales", counts_as_sale=True, requires_callback=True)
    disposition(store, seeder, "Old sale", "sales", "retired", counts_as_sale=True)
    disposition(store, seeder, "Callback", "support", requires_callback=True)
    disposition(store, seeder, "Info", "support")
    disposition(store, seeder, "Gone", "support", "retired", counts_as_sale=True)

    backlog = rows(store, "knowledge_review_backlog", as_of="2026-03-31")
    assert backlog["alerts"] == 2
    assert backlog["rows"] == table(
        "category live_articles overdue due_within_30 oldest_due_on max_overdue_days",
        ("billing", 3, 1, 1, "2026-03-01", 30),
        ("shipping", 1, 1, 0, "2026-02-15", 44),
    )
    coverage = rows(store, "sale_disposition_coverage")
    assert coverage["alerts"] == 1
    assert coverage["rows"] == table(
        "category dispositions active "
        "active_sales active_callbacks retired missing_sale_disposition",
        ("support", 3, 2, 0, 1, 1, 1),
        ("sales", 3, 2, 2, 1, 1, 0),
    )


def attempt_count(store, on_lead):
    row = store.conn.execute(
        "SELECT COUNT(*) FROM lead_attempt WHERE lead = ?", (on_lead["id"],)
    ).fetchone()
    return int(row[0])


def test_exhaust_lead_attempts_guard(store, seeder):
    ada = agent(store, seeder, "Ada")
    alpha = campaign(store, seeder, "Alpha")
    on_list = camp_list(store, seeder, alpha, "alpha-list")
    spent = lead(store, seeder, on_list, "Spent", "contacted", attempts=6)
    for index in range(6):
        attempt(seeder, spent, ada, "no_answer", f"2026-03-0{index + 1}T09:00:00+00:00")
    result = act(
        store, "exhaust_lead_attempts_guard", lead=spent["code"], reason="six attempts used"
    )
    assert result == {"lead": spent["code"], "status": "exhausted", "attempts": 6}
    assert status_of(store, "lead", spent["code"]) == "exhausted"

    fresh = lead(store, seeder, on_list, "Fresh", "contacted", attempts=5)
    for index in range(5):
        attempt(seeder, fresh, ada, "busy", f"2026-03-0{index + 1}T10:00:00+00:00")
    refused(
        "lead_attempts_remaining",
        act,
        store,
        "exhaust_lead_attempts_guard",
        lead=fresh["code"],
        reason="early",
    )
    assert status_of(store, "lead", fresh["code"]) == "contacted"
    assert attempt_count(store, fresh) == 5

    winner = lead(store, seeder, on_list, "Winner", "contacted", attempts=6)
    for index in range(5):
        attempt(seeder, winner, ada, "busy", f"2026-03-0{index + 1}T11:00:00+00:00")
    attempt(seeder, winner, ada, "converted", "2026-03-06T11:00:00+00:00")
    refused(
        "lead_already_converted",
        act,
        store,
        "exhaust_lead_attempts_guard",
        lead=winner["code"],
        reason="wrong",
    )
    assert status_of(store, "lead", winner["code"]) == "contacted"

    quiet = lead(store, seeder, on_list, "Quiet", "do_not_call", attempts=6)
    refused(
        "lead_not_open",
        act,
        store,
        "exhaust_lead_attempts_guard",
        lead=quiet["code"],
        reason="wrong",
    )
    assert status_of(store, "lead", quiet["code"]) == "do_not_call"
    refused(
        "lead_not_open",
        act,
        store,
        "exhaust_lead_attempts_guard",
        lead=spent["code"],
        reason="again",
    )


def test_convert_lead_sale_disposition(store, seeder):
    ada = agent(store, seeder, "Ada")
    alpha = campaign(store, seeder, "Alpha")
    on_list = camp_list(store, seeder, alpha, "alpha-list")
    sale = disposition(store, seeder, "Sale", "sales", counts_as_sale=True)
    info = disposition(store, seeder, "Info", "support")
    old_sale = disposition(store, seeder, "Old sale", "sales", "retired", counts_as_sale=True)
    buyer = lead(store, seeder, on_list, "Buyer", "queued", attempts=2)
    consent(store, seeder, "phone-Buyer")
    result = act(
        store,
        "convert_lead_sale_disposition",
        lead=buyer["code"],
        disposition=sale["code"],
        agent=ada["code"],
        attempted_at="2026-03-10T09:00:00+00:00",
    )
    assert result["lead"] == buyer["code"] and result["status"] == "converted"
    assert result["attempts"] == 3 and result["disposition"] == "Sale"
    made = records.get_record(store, "lead_attempt", result["attempt"])
    assert made["outcome"] == "converted" and made["lead"] == buyer["id"]
    assert records.get_record(store, "lead", buyer["code"])["attempts"] == 3

    def convert(on_lead, disp):
        return act(
            store,
            "convert_lead_sale_disposition",
            lead=on_lead["code"],
            disposition=disp["code"],
            agent=ada["code"],
            attempted_at="2026-03-11T09:00:00+00:00",
        )

    refused("lead_not_open", convert, buyer, sale)
    second = lead(store, seeder, on_list, "Second", "new", attempts=0)
    consent(store, seeder, "phone-Second")
    refused("disposition_not_sale", convert, second, info)
    refused("disposition_retired", convert, second, old_sale)
    assert status_of(store, "lead", second["code"]) == "new"
    assert attempt_count(store, second) == 0

    third = lead(store, seeder, on_list, "Third", "contacted", attempts=1)
    refused("lead_no_consent", convert, third, sale)
    assert status_of(store, "lead", third["code"]) == "contacted"
    assert attempt_count(store, third) == 0

    capped = lead(store, seeder, on_list, "Capped", "contacted", attempts=6)
    consent(store, seeder, "phone-Capped")
    refused("lead_attempts_exhausted", convert, capped, sale)
    assert status_of(store, "lead", capped["code"]) == "contacted"
    assert attempt_count(store, capped) == 0


def test_pause_campaign_budget_guard(store, seeder):
    alpha = campaign(store, seeder, "Alpha", budget=100000, target_conversions=5)
    converted_leads(store, seeder, alpha, 2, "A")
    refused(
        "campaign_budget_remaining",
        act,
        store,
        "pause_campaign_budget_guard",
        campaign=alpha["code"],
        spent_cents=99999,
        reason="early",
    )
    assert status_of(store, "campaign", alpha["code"]) == "active"
    result = act(
        store,
        "pause_campaign_budget_guard",
        campaign=alpha["code"],
        spent_cents=100000,
        reason="budget spent",
    )
    assert result == {
        "campaign": alpha["code"],
        "status": "paused",
        "budget_cents": 100000,
        "spent_cents": 100000,
        "converted": 2,
        "target_conversions": 5,
        "cost_per_conversion_cents": 50000,
    }
    refused(
        "campaign_not_active",
        act,
        store,
        "pause_campaign_budget_guard",
        campaign=alpha["code"],
        spent_cents=100000,
        reason="again",
    )
    beta = campaign(store, seeder, "Beta", budget=40000, target_conversions=3)
    result = act(
        store,
        "pause_campaign_budget_guard",
        campaign=beta["code"],
        spent_cents=45000,
        reason="overspent",
    )
    assert result["converted"] == 0 and result["cost_per_conversion_cents"] == 45000
    gamma = campaign(store, seeder, "Gamma", target="draft", budget=1000)
    refused(
        "campaign_not_active",
        act,
        store,
        "pause_campaign_budget_guard",
        campaign=gamma["code"],
        spent_cents=1000,
        reason="draft",
    )
    assert status_of(store, "campaign", gamma["code"]) == "draft"


def test_retire_script_superseded(store, seeder):
    first = script(store, seeder, "Pitch", 1, "active")
    script(store, seeder, "Pitch", 2, "approved")
    refused(
        "script_not_superseded",
        act,
        store,
        "retire_script_superseded",
        script=first["code"],
        reason="early",
    )
    assert status_of(store, "script", first["code"]) == "active"
    newer = script(store, seeder, "Pitch", 3, "active")
    result = act(store, "retire_script_superseded", script=first["code"], reason="v3 live")
    assert result == {
        "script": first["code"],
        "status": "retired",
        "version": 1,
        "newer_active": 1,
    }
    assert status_of(store, "script", newer["code"]) == "active"
    draft = script(store, seeder, "Care", 1, "draft")
    refused(
        "script_not_active",
        act,
        store,
        "retire_script_superseded",
        script=draft["code"],
        reason="draft",
    )
    assert status_of(store, "script", draft["code"]) == "draft"


def test_archive_knowledge_reviewed(store, seeder):
    old = article(store, seeder, "Billing old", "billing", "2026-03-01")
    refused(
        "knowledge_no_replacement",
        act,
        store,
        "archive_knowledge_reviewed",
        article=old["code"],
        reviewed_on="2026-03-01",
        reason="reviewed",
    )
    assert status_of(store, "knowledge_article", old["code"]) == "published"
    article(store, seeder, "Billing fresh", "billing", "2026-09-01")
    refused(
        "knowledge_review_not_due",
        act,
        store,
        "archive_knowledge_reviewed",
        article=old["code"],
        reviewed_on="2026-02-28",
        reason="early",
    )
    assert status_of(store, "knowledge_article", old["code"]) == "published"
    result = act(
        store,
        "archive_knowledge_reviewed",
        article=old["code"],
        reviewed_on="2026-03-01",
        reason="replaced",
    )
    assert result == {
        "article": old["code"],
        "status": "archived",
        "category": "billing",
        "replacements": 1,
    }
    draft = article(store, seeder, "Shipping draft", "shipping", "2026-03-01", "draft")
    refused(
        "knowledge_not_live",
        act,
        store,
        "archive_knowledge_reviewed",
        article=draft["code"],
        reviewed_on="2026-03-01",
        reason="draft",
    )
    assert status_of(store, "knowledge_article", draft["code"]) == "draft"


@pytest.mark.parametrize("name", DESK_REPORTS)
def test_desk_reports_empty_quiet(store, name):
    params = {"as_of": "2026-03-31"} if "as_of" in REPORTS[name].params else {}
    result = rows(store, name, **params)
    assert result["rows"] == [] and result["alerts"] == 0
