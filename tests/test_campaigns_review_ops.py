"""Review depth tests for the campaigns group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "campaign_funnel_review",
    "campaign_list_burn_review",
    "lead_attempt_outcome_review",
    "lead_priority_review",
    "script_currency_review",
    "knowledge_review_horizon",
    "campaign_client_spend_review",
    "agent_campaign_attempt_review",
]


def test_campaigns_review_registered(store):
    assert_desk_registered(REPORTS, [], "campaigns")


def test_campaigns_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("campaign_funnel_review", ()),
            ("campaign_list_burn_review", ()),
            ("lead_attempt_outcome_review", ()),
            ("lead_priority_review", ()),
            ("script_currency_review", ()),
            ("knowledge_review_horizon", ("--as-of", "2026-01-15")),
            ("campaign_client_spend_review", ()),
            ("agent_campaign_attempt_review", ()),
        ],
    )


def seed_campaigns_review(seeder, store):

    client = seeder.seed("client", name="Alpha", industry="retail")
    client2 = seeder.seed("client", name="Beta", industry="travel")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    camp = seeder.seed(
        "campaign",
        client=client["id"],
        name="Spring Push",
        starts_on="2026-03-01",
        ends_on="2026-03-31",
        budget=100000,
        target_conversions=10,
    )
    camp2 = seeder.seed(
        "campaign",
        client=client2["id"],
        name="Winback",
        starts_on="2026-02-01",
        ends_on="2026-02-28",
        budget=50000,
        target_conversions=5,
    )
    move_record(store, "campaign", camp, "active")
    lst = seeder.seed(
        "campaign_list",
        campaign=camp["id"],
        name="Main",
        source="crm",
        record_count=100,
        loaded_on="2026-02-20",
    )
    lst2 = seeder.seed(
        "campaign_list",
        campaign=camp2["id"],
        name="Old",
        source="import",
        record_count=40,
        loaded_on="2026-01-20",
    )
    move_record(store, "campaign_list", lst, "ready")
    move_record(store, "campaign_list", lst, "in_use")
    leads = []
    for name, priority, attempts in (
        ("Lead One", 1, 2),
        ("Lead Two", 1, 1),
        ("Lead Three", 2, 3),
        ("Lead Four", 2, 0),
    ):
        leads.append(
            seeder.seed("lead", list=lst["id"], name=name, priority=priority, attempts=attempts)
        )
    other = seeder.seed("lead", list=lst2["id"], name="Lead Five", priority=3, attempts=4)
    move_record(store, "lead", leads[0], "queued")
    move_record(store, "lead", leads[0], "contacted")
    move_record(store, "lead", leads[0], "converted")
    move_record(store, "lead", leads[1], "queued")
    move_record(store, "lead", leads[2], "queued")
    move_record(store, "lead", leads[2], "contacted")
    move_record(store, "lead", leads[2], "exhausted")
    move_record(store, "lead", leads[2], "do_not_call")
    move_record(store, "lead", other, "queued")
    move_record(store, "lead", other, "contacted")
    move_record(store, "lead", other, "converted")
    t1 = seeder.seed(
        "lead_attempt",
        lead=leads[0]["id"],
        agent=ann["id"],
        attempted_at="2026-03-02T10:00:00+00:00",
        outcome="converted",
    )
    seeder.seed(
        "lead_attempt",
        lead=leads[1]["id"],
        agent=ann["id"],
        attempted_at="2026-03-02T11:00:00+00:00",
        outcome="no_answer",
    )
    seeder.seed(
        "lead_attempt",
        lead=leads[2]["id"],
        agent=bob["id"],
        attempted_at="2026-03-03T10:00:00+00:00",
        outcome="refused",
    )
    t4 = seeder.seed(
        "lead_attempt",
        lead=other["id"],
        agent=bob["id"],
        attempted_at="2026-02-02T10:00:00+00:00",
        outcome="converted",
    )
    move_record(store, "lead_attempt", t1, "verified")
    move_record(store, "lead_attempt", t4, "verified")
    queue = seeder.seed("queue", name="Sales", channel="voice")
    seeder.seed("queue", name="Desk", channel="chat")
    scr1 = seeder.seed("script", name="Opener", queue=queue["id"], version=1)
    scr2 = seeder.seed("script", name="Opener", queue=queue["id"], version=2)
    for scr in (scr1, scr2):
        move_record(store, "script", scr, "approved")
        move_record(store, "script", scr, "active")
    move_record(store, "script", scr1, "retired")
    seeder.seed(
        "knowledge_article",
        title="Refunds",
        category="billing",
        author="ann",
        review_due_on="2026-01-10",
    )
    k2 = seeder.seed(
        "knowledge_article",
        title="Shipping",
        category="orders",
        author="bob",
        review_due_on="2026-02-01",
    )
    k3 = seeder.seed(
        "knowledge_article",
        title="Returns",
        category="orders",
        author="ann",
        review_due_on="2026-06-01",
    )
    k4 = seeder.seed(
        "knowledge_article",
        title="Old Policy",
        category="billing",
        author="bob",
        review_due_on="2025-01-01",
    )
    for article in (k2, k3, k4):
        move_record(store, "knowledge_article", article, "published")
    move_record(store, "knowledge_article", k4, "review_due")
    move_record(store, "knowledge_article", k4, "archived")


def test_campaign_funnel_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "campaign_funnel_review"),
        "campaign name status leads converted do_not_call conversion_bp target_conversions budget ",
        ("CMP-0001", "Spring Push", "active", 4, 1, 1, 2500, 10, 100000),
        ("CMP-0002", "Winback", "draft", 1, 1, 0, 10000, 5, 50000),
    )


def test_campaign_list_burn_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "campaign_list_burn_review"),
        "list name status record_count leads terminal_leads attempts source ",
        ("CML-0001", "Main", "in_use", 100, 4, 2, 6, "crm"),
        ("CML-0002", "Old", "loading", 40, 1, 1, 4, "import"),
    )


def test_lead_attempt_outcome_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "lead_attempt_outcome_review"),
        "outcome status attempts leads agents first_attempt last_attempt ",
        (
            "converted",
            "verified",
            2,
            2,
            2,
            "2026-02-02T10:00:00+00:00",
            "2026-03-02T10:00:00+00:00",
        ),
        (
            "no_answer",
            "recorded",
            1,
            1,
            1,
            "2026-03-02T11:00:00+00:00",
            "2026-03-02T11:00:00+00:00",
        ),
        ("refused", "recorded", 1, 1, 1, "2026-03-03T10:00:00+00:00", "2026-03-03T10:00:00+00:00"),
    )


def test_lead_priority_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "lead_priority_review"),
        "priority leads attempts most_attempts queued contacted ",
        (1, 1, 1, 1, 1, 0),
        (2, 1, 0, 0, 0, 0),
    )


def test_script_currency_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "script_currency_review"),
        "queue scripts active_scripts highest_version active_version ",
        ("QUE-0001", 2, 1, 2, 2),
        ("QUE-0002", 0, 0, None, None),
    )


def test_knowledge_review_horizon_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "knowledge_review_horizon", as_of="2026-01-15"),
        "horizon articles published categories earliest_due ",
        ("overdue", 1, 0, 1, "2026-01-10"),
        ("within_30d", 1, 1, 1, "2026-02-01"),
        ("later", 1, 1, 1, "2026-06-01"),
    )


def test_campaign_client_spend_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "campaign_client_spend_review"),
        "client campaigns active_campaigns budget target_conversions budget_per_target ",
        ("CLI-0001", 1, 1, 100000, 10, 10000),
        ("CLI-0002", 1, 0, 50000, 5, 10000),
    )


def test_agent_campaign_attempt_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "agent_campaign_attempt_review"),
        "agent attempts leads converted conversion_bp verified ",
        ("AGT-0001", 2, 2, 1, 5000, 1),
        ("AGT-0002", 2, 2, 1, 5000, 1),
    )
