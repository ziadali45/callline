"""Exact-figure scenarios for campaigns insight reports and actions."""

import callline.actions_campaigns_insight
import callline.reports_campaigns_insight  # noqa: F401  (registers both)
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
    "campaign_client_window_load",
    "campaign_list_source_yield",
    "lead_priority_attempt_shape",
    "lead_attempt_hour_outcome",
    "script_version_span_by_queue",
    "knowledge_review_horizon_by_category",
    "campaign_depth_by_campaign",
    "lead_attempt_agent_outcome_mix",
]
ACTION_NAMES = [
    "complete_campaign_guard",
    "exhaust_campaign_list_guard",
    "activate_script_guard",
    "publish_knowledge_guard",
]


def scenario(store, seeder):
    client = seeder.seed("client", name="Acme")
    campaign = seeder.seed(
        "campaign",
        client=client["id"],
        name="Spring",
        starts_on="2026-01-01",
        ends_on="2026-01-31",
        budget=100000,
        target_conversions=2,
    )
    walk_record(store, "campaign", campaign, "active")
    maya = named_agent(seeder, "Maya")
    lists = []
    for name, source, records, status in [
        ("Main", "web", 100, "in_use"),
        ("Old", "partner", 50, "ready"),
    ]:
        campaign_list = seeder.seed(
            "campaign_list",
            campaign=campaign["id"],
            name=name,
            source=source,
            record_count=records,
            loaded_on="2026-01-01",
        )
        if status == "ready":
            walk_record(store, "campaign_list", campaign_list, "ready")
        elif status == "in_use":
            walk_record(store, "campaign_list", campaign_list, "ready", "in_use")
        lists.append(campaign_list)
    leads = []
    for campaign_list, name, priority, attempts, status in [
        (lists[0], "Ana", 1, 2, "converted"),
        (lists[0], "Ben", 1, 3, "contacted"),
        (lists[0], "Cid", 5, 0, "do_not_call"),
        (lists[1], "Dee", 5, 6, "exhausted"),
    ]:
        lead = seeder.seed(
            "lead",
            list=campaign_list["id"],
            name=name,
            priority=priority,
            attempts=attempts,
        )
        if status == "converted":
            walk_record(store, "lead", lead, "queued", "contacted", "converted")
        elif status == "contacted":
            walk_record(store, "lead", lead, "queued", "contacted")
        elif status == "do_not_call":
            walk_record(store, "lead", lead, "do_not_call")
        elif status == "exhausted":
            walk_record(store, "lead", lead, "queued", "contacted", "converted", "exhausted")
        leads.append(lead)
    for lead, outcome, attempted, status in [
        (leads[0], "converted", "2026-01-10T09:00:00+00:00", "verified"),
        (leads[1], "callback", "2026-01-10T09:30:00+00:00", "recorded"),
        (leads[1], "no_answer", "2026-01-10T10:00:00+00:00", "recorded"),
    ]:
        attempt = seeder.seed(
            "lead_attempt",
            lead=lead["id"],
            agent=maya["id"],
            attempted_at=attempted,
            outcome=outcome,
        )
        if status == "verified":
            walk_record(store, "lead_attempt", attempt, "verified")
    queue = seeder.seed("queue", name="Sales")
    scripts = []
    for version, status, approver in [(1, "active", "Maya"), (2, "approved", "Maya")]:
        script = seeder.seed(
            "script",
            name="Pitch",
            queue=queue["id"],
            version=version,
            approved_by=approver,
        )
        walk_record(store, "script", script, "approved")
        if status == "active":
            walk_record(store, "script", script, "active")
        scripts.append(script)
    articles = []
    for title, category, review, status in [
        ("Refunds", "policy", "2026-03-01", "published"),
        ("Shipping", "policy", "2026-01-01", "review_due"),
        ("Returns", "guide", "2026-06-01", "draft"),
    ]:
        article = seeder.seed(
            "knowledge_article",
            title=title,
            category=category,
            author="Maya",
            review_due_on=review,
        )
        if status == "published":
            walk_record(store, "knowledge_article", article, "published")
        elif status == "review_due":
            walk_record(store, "knowledge_article", article, "published", "review_due")
        articles.append(article)
    return {
        "campaign": campaign,
        "lists": lists,
        "leads": leads,
        "scripts": scripts,
        "articles": articles,
    }


def test_campaigns_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "campaigns")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_campaigns_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    window = report_result(store, "campaign_client_window_load")
    keys = (
        "client start_month campaigns budget_cents target_conversions "
        "active_campaigns paused_campaigns completed_campaigns earliest_start latest_end"
    )
    assert row_tuples(window, keys) == [
        ("Acme", "2026-01", 1, 100000, 2, 1, 0, 0, "2026-01-01", "2026-01-31")
    ]
    yield_rows = report_result(store, "campaign_list_source_yield")
    keys = "source lists record_count leads converted do_not_call exhausted conversion_bp"
    assert row_tuples(yield_rows, keys) == [
        ("web", 1, 100, 3, 1, 1, 0, 3333),
        ("partner", 1, 50, 1, 0, 0, 1, 0),
    ]
    shape = report_result(store, "lead_priority_attempt_shape")
    keys = "priority attempt_band leads converted contacted exhausted do_not_call avg_attempts_x100"
    assert row_tuples(shape, keys) == [
        (1, "1_2", 1, 1, 0, 0, 0, 200),
        (1, "3_4", 1, 0, 1, 0, 0, 300),
        (5, "none", 1, 0, 0, 0, 1, 0),
        (5, "5_plus", 1, 0, 0, 1, 0, 600),
    ]
    hours = report_result(store, "lead_attempt_hour_outcome")
    keys = "attempt_hour outcome attempts leads agents verified"
    assert row_tuples(hours, keys) == [
        (9, "callback", 1, 1, 1, 0),
        (9, "converted", 1, 1, 1, 1),
        (10, "no_answer", 1, 1, 1, 0),
    ]
    span = report_result(store, "script_version_span_by_queue")
    keys = (
        "queue scripts min_version max_version active_scripts approved_scripts "
        "draft_scripts retired_scripts with_approver"
    )
    assert row_tuples(span, keys) == [("Sales", 2, 1, 2, 1, 1, 0, 0, 2)]
    horizon = report_result(store, "knowledge_review_horizon_by_category", as_of=AS_OF)
    keys = "category horizon articles published review_due authors earliest_review_due"
    assert row_tuples(horizon, keys) == [
        ("policy", "overdue", 1, 0, 1, 1, "2026-01-01"),
        ("policy", "due_30d", 1, 1, 0, 1, "2026-03-01"),
        ("guide", "draft", 1, 0, 0, 1, "2026-06-01"),
    ]
    depth = report_result(store, "campaign_depth_by_campaign")
    keys = (
        "campaign campaign_status lists record_count leads converted attempts "
        "budget_cents target_conversions"
    )
    assert row_tuples(depth, keys) == [("Spring", "active", 2, 150, 4, 1, 3, 100000, 2)]
    mix = report_result(store, "lead_attempt_agent_outcome_mix")
    keys = "agent attempts converted callbacks refused unreachable conversion_bp leads_touched"
    assert row_tuples(mix, keys) == [("Maya", 3, 1, 1, 0, 1, 3333, 2)]


def test_campaigns_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    campaign = seeded["campaign"]
    refusals(
        store,
        "complete_campaign_guard",
        (
            "campaign_window_open",
            {"campaign": campaign["code"], "as_of": "2026-01-15", "reason": "window ended"},
        ),
    )
    result = act(
        store,
        "complete_campaign_guard",
        campaign=campaign["code"],
        as_of=AS_OF,
        reason="window ended",
    )
    exact(
        result,
        campaign=campaign["code"],
        name="Spring",
        status="completed",
        converted=1,
        target_conversions=2,
        target_bp=5000,
    )
    campaign_list = seeded["lists"][0]
    refusals(
        store,
        "exhaust_campaign_list_guard",
        ("list_has_open_leads", {"list": campaign_list["code"], "reason": "leads finished"}),
        ("list_not_in_use", {"list": seeded["lists"][1]["code"], "reason": "leads finished"}),
    )
    script = seeded["scripts"][1]
    result = act(
        store, "activate_script_guard", script=script["code"], reason="new version approved"
    )
    exact(result, script=script["code"], name="Pitch", version=2, status="active")
    refusals(
        store,
        "activate_script_guard",
        ("script_not_approved", {"script": script["code"], "reason": "new version approved"}),
    )
    article = seeded["articles"][2]
    result = act(
        store,
        "publish_knowledge_guard",
        article=article["code"],
        as_of=AS_OF,
        reason="content reviewed",
    )
    exact(
        result,
        article=article["code"],
        title="Returns",
        category="guide",
        status="published",
        days_to_review=106,
    )
    refusals(
        store,
        "publish_knowledge_guard",
        (
            "article_not_draft",
            {"article": article["code"], "as_of": AS_OF, "reason": "content reviewed"},
        ),
    )
    assert status_of(store, "knowledge_article", article["code"]) == "published"
