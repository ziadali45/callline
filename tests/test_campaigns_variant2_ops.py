"""Second variant scenario exact tests for the campaigns group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_campaigns_variant_ops import seed_campaigns_variant


def seed_campaigns_variant2(seeder, store):
    seed_campaigns_variant(seeder, store)

    client = seeder.seed("client", name="Zeta Logistics", industry="logistics")
    move_record(store, "client", client, "active")
    campaign = seeder.seed(
        "campaign",
        client=client["id"],
        name="Winter Push",
        starts_on="2026-11-01",
        ends_on="2026-11-30",
        budget=90000,
        target_conversions=20,
    )
    move_record(store, "campaign", campaign, "active")
    lead_list = seeder.seed(
        "campaign_list",
        campaign=campaign["id"],
        name="Winter Main",
        source="crm",
        record_count=400,
        loaded_on="2026-10-20",
    )
    for status in ("ready", "in_use"):
        move_record(store, "campaign_list", lead_list, status)
    agent = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    for status in ("training", "active"):
        move_record(store, "agent", agent, status)
    leads = []
    for name, priority, attempts, statuses in (
        ("Lead Ten", 1, 3, ("queued", "contacted", "converted")),
        ("Lead Eleven", 1, 2, ("queued", "contacted", "converted")),
        ("Lead Twelve", 2, 1, ("queued",)),
        ("Lead Thirteen", 3, 5, ("queued", "contacted", "do_not_call")),
    ):
        lead = seeder.seed(
            "lead", list=lead_list["id"], name=name, priority=priority, attempts=attempts
        )
        for status in statuses:
            move_record(store, "lead", lead, status)
        leads.append(lead)
    for lead, outcome, verified in (
        (leads[0], "converted", True),
        (leads[1], "converted", True),
        (leads[2], "no_answer", False),
        (leads[3], "refused", True),
    ):
        attempt = seeder.seed(
            "lead_attempt",
            lead=lead["id"],
            agent=agent["id"],
            attempted_at="2026-11-02T10:00:00+00:00",
            outcome=outcome,
        )
        if verified:
            move_record(store, "lead_attempt", attempt, "verified")
    queue = seeder.seed("queue", name="Winter Queue", channel="voice")
    move_record(store, "queue", queue, "active")
    for version, statuses in ((1, ("approved", "active", "retired")), (2, ("approved", "active"))):
        script = seeder.seed("script", name="Winter Opener", queue=queue["id"], version=version)
        for status in statuses:
            move_record(store, "script", script, status)
    for title, author, due, statuses in (
        ("Winter Offer", "fay", "2026-11-15", ("published",)),
        ("Winter Terms", "gil", "2026-12-01", ("published", "review_due")),
    ):
        article = seeder.seed(
            "knowledge_article", title=title, category="campaigns", author=author, review_due_on=due
        )
        for status in statuses:
            move_record(store, "knowledge_article", article, status)


def test_campaign_budget_efficiency_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "campaign_budget_efficiency_review"),
        "code name status budget target_conversions budget_per_target starts_on ends_on ",
        ("CMP-0001", "Spring Push", "active", 100000, 10, 10000, "2026-03-01", "2026-03-31"),
        ("CMP-0002", "Winback", "draft", 50000, 5, 10000, "2026-02-01", "2026-02-28"),
        ("CMP-0003", "Autumn Push", "active", 75000, 15, 5000, "2026-09-01", "2026-09-30"),
        ("CMP-0004", "Winter Push", "active", 90000, 20, 4500, "2026-11-01", "2026-11-30"),
    )


def test_campaign_list_source_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "campaign_list_source_review"),
        "source lists records in_use first_loaded ",
        ("crm", 2, 500, 2, "2026-02-20"),
        ("import", 1, 40, 0, "2026-01-20"),
        ("partner", 1, 250, 1, "2026-08-20"),
    )


def test_lead_priority_attempts_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "lead_priority_attempts_review"),
        "priority leads attempts converted do_not_call most_attempts ",
        (1, 6, 11, 4, 0, 3),
        (2, 4, 8, 0, 2, 4),
        (3, 3, 9, 1, 1, 5),
    )


def test_lead_attempt_result_mix_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "lead_attempt_result_mix_review"),
        "outcome attempts verified agents leads ",
        ("converted", 5, 5, 4, 5),
        ("no_answer", 3, 0, 3, 3),
        ("refused", 3, 1, 3, 3),
    )


def test_script_queue_version_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "script_queue_version_review"),
        "queue scripts active first_version latest_version ",
        ("QUE-0001", 2, 1, 1, 2),
        ("QUE-0003", 2, 1, 1, 2),
        ("QUE-0004", 2, 1, 1, 2),
    )


def test_knowledge_author_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "knowledge_author_review"),
        "author articles published review_due earliest_due ",
        ("ann", 2, 1, 0, "2026-01-10"),
        ("bob", 2, 1, 0, "2025-01-01"),
        ("cara", 2, 1, 0, "2026-09-15"),
        ("fay", 1, 1, 0, "2026-11-15"),
        ("gil", 1, 0, 1, "2026-12-01"),
    )


def test_campaign_funnel_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "campaign_funnel_review"),
        "campaign name status leads converted do_not_call conversion_bp target_conversions budget ",
        ("CMP-0001", "Spring Push", "active", 4, 1, 1, 2500, 10, 100000),
        ("CMP-0002", "Winback", "draft", 1, 1, 0, 10000, 5, 50000),
        ("CMP-0003", "Autumn Push", "active", 4, 1, 1, 2500, 15, 75000),
        ("CMP-0004", "Winter Push", "active", 4, 2, 1, 5000, 20, 90000),
    )


def test_campaign_list_burn_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "campaign_list_burn_review"),
        "list name status record_count leads terminal_leads attempts source ",
        ("CML-0001", "Main", "in_use", 100, 4, 2, 6, "crm"),
        ("CML-0002", "Old", "loading", 40, 1, 1, 4, "import"),
        ("CML-0003", "Autumn Main", "in_use", 250, 4, 2, 7, "partner"),
        ("CML-0004", "Winter Main", "in_use", 400, 4, 3, 11, "crm"),
    )


def test_lead_attempt_outcome_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "lead_attempt_outcome_review"),
        "outcome status attempts leads agents first_attempt last_attempt ",
        (
            "converted",
            "verified",
            5,
            5,
            4,
            "2026-02-02T10:00:00+00:00",
            "2026-11-02T10:00:00+00:00",
        ),
        (
            "no_answer",
            "recorded",
            3,
            3,
            3,
            "2026-03-02T11:00:00+00:00",
            "2026-11-02T10:00:00+00:00",
        ),
        ("refused", "recorded", 2, 2, 2, "2026-03-03T10:00:00+00:00", "2026-09-03T10:00:00+00:00"),
        ("refused", "verified", 1, 1, 1, "2026-11-02T10:00:00+00:00", "2026-11-02T10:00:00+00:00"),
    )


def test_lead_priority_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "lead_priority_review"),
        "priority leads attempts most_attempts queued contacted ",
        (1, 2, 2, 1, 1, 1),
        (2, 2, 1, 1, 1, 0),
        (3, 1, 0, 0, 0, 0),
    )


def test_script_currency_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "script_currency_review"),
        "queue scripts active_scripts highest_version active_version ",
        ("QUE-0001", 2, 1, 2, 2),
        ("QUE-0002", 0, 0, None, None),
        ("QUE-0003", 2, 1, 2, 2),
        ("QUE-0004", 2, 1, 2, 2),
    )


def test_knowledge_review_horizon_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "knowledge_review_horizon", as_of="2026-01-15"),
        "horizon articles published categories earliest_due ",
        ("overdue", 1, 0, 1, "2026-01-10"),
        ("within_30d", 1, 1, 1, "2026-02-01"),
        ("later", 5, 3, 2, "2026-06-01"),
    )


def test_campaign_client_spend_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "campaign_client_spend_review"),
        "client campaigns active_campaigns budget target_conversions budget_per_target ",
        ("CLI-0001", 1, 1, 100000, 10, 10000),
        ("CLI-0007", 1, 1, 90000, 20, 4500),
        ("CLI-0005", 1, 1, 75000, 15, 5000),
        ("CLI-0002", 1, 0, 50000, 5, 10000),
    )


def test_agent_campaign_attempt_review_variant2_exact(store, seeder):
    seed_campaigns_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_campaign_attempt_review"),
        "agent attempts leads converted conversion_bp verified ",
        ("AGT-0001", 2, 2, 1, 5000, 1),
        ("AGT-0002", 2, 2, 1, 5000, 1),
        ("AGT-0004", 4, 4, 2, 5000, 3),
        ("AGT-0003", 3, 3, 1, 3333, 1),
    )
