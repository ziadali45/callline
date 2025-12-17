"""Campaigns review action tests: exact results and stable refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_campaigns(store, seeder):
    client = seeder.seed("client", name="Alpha", industry="retail")
    campaign = seeder.seed(
        "campaign",
        client=client["id"],
        name="Winback",
        starts_on="2026-02-01",
        ends_on="2026-02-28",
        budget=50000,
        target_conversions=2,
    )
    move_record(store, "campaign", campaign, "active")
    lead_list = seeder.seed(
        "campaign_list",
        campaign=campaign["id"],
        name="January",
        source="crm",
        record_count=3,
        loaded_on="2026-01-20",
    )
    move_record(store, "campaign_list", lead_list, "ready")
    move_record(store, "campaign_list", lead_list, "in_use")
    leads = [
        seeder.seed("lead", list=lead_list["id"], name=name, priority=1, attempts=0)
        for name in ("Ada", "Ben", "Cid")
    ]
    return campaign, lead_list, leads


def convert(store, lead):
    for status in ("queued", "contacted", "converted"):
        move_record(store, "lead", lead, status)


def test_complete_campaign_review_guard(store, seeder):
    campaign, _lead_list, leads = seed_campaigns(store, seeder)
    convert(store, leads[0])
    refuse_action(
        store,
        "campaign_target_unmet",
        "complete_campaign_review_guard",
        campaign=campaign["code"],
        reason="target reached this month",
    )
    convert(store, leads[1])
    result = act(
        store,
        "complete_campaign_review_guard",
        campaign=campaign["code"],
        reason="target reached this month",
    )
    exact(
        result,
        campaign=campaign["code"],
        status="completed",
        converted=2,
        target_conversions=2,
    )
    assert status_of(store, "campaign", campaign["code"]) == "completed"


def test_exhaust_list_review_guard(store, seeder):
    _campaign, lead_list, leads = seed_campaigns(store, seeder)
    refuse_action(
        store,
        "list_leads_open",
        "exhaust_list_review_guard",
        campaign_list=lead_list["code"],
        reason="every lead worked to outcome",
    )
    convert(store, leads[0])
    convert(store, leads[1])
    move_record(store, "lead", leads[2], "queued")
    move_record(store, "lead", leads[2], "contacted")
    move_record(store, "lead", leads[2], "do_not_call")
    result = act(
        store,
        "exhaust_list_review_guard",
        campaign_list=lead_list["code"],
        reason="every lead worked to outcome",
    )
    exact(result, campaign_list=lead_list["code"], status="exhausted", open_leads=0)
