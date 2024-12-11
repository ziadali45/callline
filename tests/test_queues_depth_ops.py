"""Exact-figure scenarios for queues depth views."""

import callline.reports_queues_depth  # noqa: F401
from harness import assert_reports_empty_quiet, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "queue_channel_priority_load",
    "skill_category_load",
    "queue_skill_weight_load",
    "sla_strictness_load",
    "disposition_category_mix",
    "wrapup_category_load",
    "queue_skill_depth_view",
    "client_queue_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    client = seeder.seed("client", name="Acme")
    queue = seeder.seed(
        "queue",
        name="Q1",
        client=client["id"],
        channel="voice",
        priority=1,
        target_answer_seconds=20,
    )
    walk_record(store, "queue", queue, "active")
    skill = seeder.seed("skill", name="Billing", category="product", certification_required=True)
    walk_record(store, "skill", skill, "active")
    seeder.seed("queue_skill", queue=queue["id"], skill=skill["id"], minimum_level=3, weight=2)
    policy = seeder.seed(
        "sla_policy",
        queue=queue["id"],
        name="Gold",
        answer_within_seconds=20,
        answer_pct=80,
        resolution_hours=4,
        penalty_per_point=1000,
    )
    walk_record(store, "sla_policy", policy, "active")
    seeder.seed("disposition", name="Sold", category="sale", counts_as_sale=True)
    seeder.seed("wrapup_code", name="Done", category="close", max_seconds=60)
    assert report_result(store, "queue_channel_priority_load")["rows"][0]["queues"] == 1
    assert report_result(store, "skill_category_load")["rows"][0]["certification_required"] == 1
    assert report_result(store, "queue_skill_weight_load")["rows"][0]["total_weight"] == 2
    assert report_result(store, "sla_strictness_load")["rows"][0]["penalty_cents"] == 1000
    assert report_result(store, "disposition_category_mix")["rows"][0]["counts_as_sale"] == 1
    assert report_result(store, "wrapup_category_load")["rows"][0]["max_seconds"] == 60
    assert row_tuples(
        report_result(store, "queue_skill_depth_view"),
        "queue requirements total_weight max_minimum_level active",
    ) == [("Q1", 1, 2, 3, 1)]
    assert row_tuples(
        report_result(store, "client_queue_depth"), "client queues active channels fastest_target"
    ) == [("Acme", 1, 1, 1, 20)]
