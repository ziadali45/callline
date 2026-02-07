"""Variant scenario exact tests for the campaigns group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_campaigns_review_ops import seed_campaigns_review


def seed_campaigns_variant(seeder, store):
    seed_campaigns_review(seeder, store)

    client = seeder.seed("client", name="Delta Health", industry="healthcare")
    move_record(store, "client", client, "active")
    campaign = seeder.seed(
        "campaign",
        client=client["id"],
        name="Autumn Push",
        starts_on="2026-09-01",
        ends_on="2026-09-30",
        budget=75000,
        target_conversions=15,
    )
    move_record(store, "campaign", campaign, "active")
    lead_list = seeder.seed(
        "campaign_list",
        campaign=campaign["id"],
        name="Autumn Main",
        source="partner",
        record_count=250,
        loaded_on="2026-08-20",
    )
    move_record(store, "campaign_list", lead_list, "ready")
    move_record(store, "campaign_list", lead_list, "in_use")
    agent = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    move_record(store, "agent", agent, "training")
    move_record(store, "agent", agent, "active")
    leads = []
    for name, priority, attempts in (
        ("Lead Six", 1, 2),
        ("Lead Seven", 1, 1),
        ("Lead Eight", 2, 4),
        ("Lead Nine", 3, 0),
    ):
        leads.append(
            seeder.seed(
                "lead", list=lead_list["id"], name=name, priority=priority, attempts=attempts
            )
        )
    for lead, statuses in (
        (leads[0], ("queued", "contacted", "converted")),
        (leads[1], ("queued", "contacted")),
        (leads[2], ("queued", "contacted", "do_not_call")),
    ):
        for status in statuses:
            move_record(store, "lead", lead, status)
    attempt = seeder.seed(
        "lead_attempt",
        lead=leads[0]["id"],
        agent=agent["id"],
        attempted_at="2026-09-02T10:00:00+00:00",
        outcome="converted",
    )
    move_record(store, "lead_attempt", attempt, "verified")
    seeder.seed(
        "lead_attempt",
        lead=leads[1]["id"],
        agent=agent["id"],
        attempted_at="2026-09-02T11:00:00+00:00",
        outcome="no_answer",
    )
    seeder.seed(
        "lead_attempt",
        lead=leads[2]["id"],
        agent=agent["id"],
        attempted_at="2026-09-03T10:00:00+00:00",
        outcome="refused",
    )
    queue = seeder.seed("queue", name="Campaign Queue", channel="voice")
    move_record(store, "queue", queue, "active")
    script = seeder.seed("script", name="Autumn Opener", queue=queue["id"], version=1)
    script2 = seeder.seed("script", name="Autumn Opener", queue=queue["id"], version=2)
    for entry in (script, script2):
        move_record(store, "script", entry, "approved")
        move_record(store, "script", entry, "active")
    move_record(store, "script", script, "retired")
    article = seeder.seed(
        "knowledge_article",
        title="Autumn Offer",
        category="campaigns",
        author="cara",
        review_due_on="2026-09-15",
    )
    move_record(store, "knowledge_article", article, "published")
    seeder.seed(
        "knowledge_article",
        title="Offer Terms",
        category="campaigns",
        author="cara",
        review_due_on="2026-10-01",
    )


def test_campaign_budget_efficiency_review_variant_exact(store, seeder):
    seed_campaigns_variant(seeder, store)
    expect_rows(
        report_result(store, "campaign_budget_efficiency_review"),
        "code name status budget target_conversions budget_per_target starts_on ends_on ",
        ("CMP-0001", "Spring Push", "active", 100000, 10, 10000, "2026-03-01", "2026-03-31"),
        ("CMP-0002", "Winback", "draft", 50000, 5, 10000, "2026-02-01", "2026-02-28"),
        ("CMP-0003", "Autumn Push", "active", 75000, 15, 5000, "2026-09-01", "2026-09-30"),
    )


def test_campaign_list_source_review_variant_exact(store, seeder):
    seed_campaigns_variant(seeder, store)
    expect_rows(
        report_result(store, "campaign_list_source_review"),
        "source lists records in_use first_loaded ",
        ("crm", 1, 100, 1, "2026-02-20"),
        ("import", 1, 40, 0, "2026-01-20"),
        ("partner", 1, 250, 1, "2026-08-20"),
    )


def test_lead_priority_attempts_review_variant_exact(store, seeder):
    seed_campaigns_variant(seeder, store)
    expect_rows(
        report_result(store, "lead_priority_attempts_review"),
        "priority leads attempts converted do_not_call most_attempts ",
        (1, 4, 6, 2, 0, 2),
        (2, 3, 7, 0, 2, 4),
        (3, 2, 4, 1, 0, 4),
    )


def test_lead_attempt_result_mix_review_variant_exact(store, seeder):
    seed_campaigns_variant(seeder, store)
    expect_rows(
        report_result(store, "lead_attempt_result_mix_review"),
        "outcome attempts verified agents leads ",
        ("converted", 3, 3, 3, 3),
        ("no_answer", 2, 0, 2, 2),
        ("refused", 2, 0, 2, 2),
    )


def test_script_queue_version_review_variant_exact(store, seeder):
    seed_campaigns_variant(seeder, store)
    expect_rows(
        report_result(store, "script_queue_version_review"),
        "queue scripts active first_version latest_version ",
        ("QUE-0001", 2, 1, 1, 2),
        ("QUE-0003", 2, 1, 1, 2),
    )


def test_knowledge_author_review_variant_exact(store, seeder):
    seed_campaigns_variant(seeder, store)
    expect_rows(
        report_result(store, "knowledge_author_review"),
        "author articles published review_due earliest_due ",
        ("ann", 2, 1, 0, "2026-01-10"),
        ("bob", 2, 1, 0, "2025-01-01"),
        ("cara", 2, 1, 0, "2026-09-15"),
    )
