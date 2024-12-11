"""Exact-figure scenarios for campaigns depth reports."""

import callline.reports_campaigns_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "client_campaign_load",
    "list_source_load",
    "lead_priority_mix",
    "attempt_outcome_load",
    "script_version_load",
    "article_category_load",
    "campaign_lead_depth",
    "agent_attempt_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    client = seeder.seed("client", name="Acme")
    maya = named_agent(seeder, "Maya")
    campaign = seeder.seed(
        "campaign", client=client["id"], name="Spring", budget=500000, target_conversions=100
    )
    walk_record(store, "campaign", campaign, "active")
    lst = seeder.seed(
        "campaign_list", campaign=campaign["id"], name="main", source="purchased", record_count=1000
    )
    walk_record(store, "campaign_list", lst, "ready")
    lead = seeder.seed("lead", list=lst["id"], name="Ben", priority=1, attempts=2)
    walk_record(store, "lead", lead, "queued", "contacted", "converted")
    seeder.seed("lead_attempt", lead=lead["id"], agent=maya["id"], outcome="converted")
    script = seeder.seed("script", name="Opening", version=3)
    walk_record(store, "script", script, "approved", "active")
    article = seeder.seed(
        "knowledge_article", title="Refunds", category="billing", review_due_on="2026-06-01"
    )
    walk_record(store, "knowledge_article", article, "published")
    assert report_result(store, "client_campaign_load")["rows"][0]["budget_cents"] == 500000
    assert report_result(store, "list_source_load")["rows"][0]["records"] == 1000
    assert report_result(store, "lead_priority_mix")["rows"][0]["converted"] == 1
    assert report_result(store, "attempt_outcome_load")["rows"][0]["attempts"] == 1
    assert report_result(store, "script_version_load")["rows"][0]["active"] == 1
    assert report_result(store, "article_category_load")["rows"][0]["published"] == 1
    assert row_tuples(
        report_result(store, "campaign_lead_depth"), "campaign lists leads converted attempts"
    ) == [("Spring", 1, 1, 1, 2)]
    assert row_tuples(
        report_result(store, "agent_attempt_depth"), "agent attempts leads conversions"
    ) == [("Maya", 1, 1, 1)]
