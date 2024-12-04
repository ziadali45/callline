"""Exact-figure scenarios for queues insight reports and actions."""

import callline.actions_queues_insight
import callline.reports_queues_insight  # noqa: F401  (registers both)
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
    "queue_client_channel_priority",
    "skill_category_supply",
    "sla_policy_strictness_by_queue",
    "disposition_category_flags",
    "wrapup_category_limits",
    "overflow_target_load",
    "queue_configuration_depth",
    "queue_skill_weight_bands",
]
ACTION_NAMES = [
    "resume_queue_guard",
    "activate_skill_guard",
    "supersede_sla_policy_guard",
    "retire_wrapup_code_guard",
]


def scenario(store, seeder):
    client = seeder.seed("client", name="Acme")
    support = seeder.seed(
        "queue",
        name="Support",
        client=client["id"],
        channel="voice",
        priority=2,
        target_answer_seconds=20,
    )
    walk_record(store, "queue", support, "active", "paused")
    sales = seeder.seed(
        "queue",
        name="Sales",
        client=client["id"],
        channel="chat",
        priority=5,
        target_answer_seconds=60,
        overflow_queue=support["id"],
    )
    walk_record(store, "queue", sales, "active")
    billing = seeder.seed("skill", name="Billing", category="finance", certification_required=True)
    walk_record(store, "skill", billing, "active")
    empathy = seeder.seed("skill", name="Empathy", category="soft")
    maya = named_agent(seeder, "Maya")
    seeder.seed("agent_skill", agent=maya["id"], skill=billing["id"], level=5)
    for queue, skill, level, weight, status in [
        (support, billing, 3, 60, "active"),
        (sales, billing, 2, 20, "active"),
        (sales, empathy, 1, 80, "retired"),
    ]:
        requirement = seeder.seed(
            "queue_skill",
            queue=queue["id"],
            skill=skill["id"],
            minimum_level=level,
            weight=weight,
        )
        if status == "retired":
            walk_record(store, "queue_skill", requirement, "retired")
    policies = []
    for queue, name, within, pct, hours, penalty, status in [
        (support, "Standard", 20, 80, 24, 1000, "active"),
        (support, "Strict", 10, 90, 12, 2000, "active"),
        (sales, "Draft", 30, 70, 48, 500, "draft"),
    ]:
        policy = seeder.seed(
            "sla_policy",
            queue=queue["id"],
            name=name,
            answer_within_seconds=within,
            answer_pct=pct,
            resolution_hours=hours,
            penalty_per_point=penalty,
        )
        if status == "active":
            walk_record(store, "sla_policy", policy, "active")
        policies.append(policy)
    for name, category, callback, sale, status in [
        ("Resolved", "outcome", False, False, "active"),
        ("Callback", "outcome", True, False, "active"),
        ("Sale", "sales", False, True, "retired"),
    ]:
        disposition = seeder.seed(
            "disposition",
            name=name,
            category=category,
            requires_callback=callback,
            counts_as_sale=sale,
        )
        if status == "retired":
            walk_record(store, "disposition", disposition, "retired")
    codes = []
    for name, category, seconds, status in [
        ("Notes", "admin", 60, "active"),
        ("Tags", "admin", 30, "active"),
        ("Survey", "quality", 120, "retired"),
    ]:
        code = seeder.seed("wrapup_code", name=name, category=category, max_seconds=seconds)
        if status == "retired":
            walk_record(store, "wrapup_code", code, "retired")
        codes.append(code)
    return {
        "client": client,
        "support": support,
        "sales": sales,
        "billing": billing,
        "empathy": empathy,
        "policies": policies,
        "codes": codes,
    }


def test_queues_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "queues")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_queues_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    priority = report_result(store, "queue_client_channel_priority")
    keys = (
        "client channel priority_band queues active_queues paused_queues "
        "planned_queues avg_target_x100 with_overflow"
    )
    assert row_tuples(priority, keys) == [
        ("Acme", "chat", "medium", 1, 1, 0, 0, 6000, 1),
        ("Acme", "voice", "high", 1, 0, 1, 0, 2000, 0),
    ]
    supply = report_result(store, "skill_category_supply")
    keys = (
        "category skills active_skills certification_skills holders "
        "active_holders expert_holders avg_level_x100"
    )
    assert row_tuples(supply, keys) == [
        ("finance", 1, 1, 1, 1, 1, 1, 500),
        ("soft", 1, 0, 0, 0, 0, 0, 0),
    ]
    strictness = report_result(store, "sla_policy_strictness_by_queue")
    keys = (
        "queue policies active_policies draft_policies superseded_policies "
        "fastest_answer_seconds highest_answer_pct shortest_resolution_hours "
        "active_penalty_cents"
    )
    assert row_tuples(strictness, keys) == [
        ("Sales", 1, 0, 1, 0, 30, 70, 48, 0),
        ("Support", 2, 2, 0, 0, 10, 90, 12, 3000),
    ]
    flags = report_result(store, "disposition_category_flags")
    keys = (
        "category dispositions active retired requires_callback counts_as_sale "
        "callback_and_sale active_bp"
    )
    assert row_tuples(flags, keys) == [
        ("outcome", 2, 2, 0, 1, 0, 0, 10000),
        ("sales", 1, 0, 1, 0, 1, 0, 0),
    ]
    limits = report_result(store, "wrapup_category_limits")
    keys = (
        "category codes active_codes retired_codes min_max_seconds "
        "max_max_seconds avg_max_x100 tight_codes"
    )
    assert row_tuples(limits, keys) == [
        ("admin", 2, 2, 0, 30, 60, 4500, 1),
        ("quality", 1, 0, 1, 120, 120, 12000, 0),
    ]
    overflow = report_result(store, "overflow_target_load")
    keys = (
        "overflow_queue target_status source_queues active_sources "
        "paused_sources priority_total highest_priority"
    )
    assert row_tuples(overflow, keys) == [("Support", "paused", 1, 1, 0, 5, 5)]
    depth = report_result(store, "queue_configuration_depth")
    keys = (
        "queue channel queue_status priority active_skills skill_weight "
        "active_sla_policies active_teams live_ivr_flows assigned_extensions"
    )
    assert row_tuples(depth, keys) == [
        ("Support", "voice", "paused", 2, 1, 60, 2, 0, 0, 0),
        ("Sales", "chat", "active", 5, 1, 20, 0, 0, 0, 0),
    ]
    bands = report_result(store, "queue_skill_weight_bands")
    keys = (
        "weight_band requirements active_requirements retired_requirements "
        "avg_minimum_x100 queues skills"
    )
    assert row_tuples(bands, keys) == [
        ("under_25", 1, 1, 0, 200, 1, 1),
        ("50_74", 1, 1, 0, 300, 1, 1),
        ("75_plus", 1, 0, 1, 100, 1, 1),
    ]


def test_queues_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    support = seeded["support"]
    result = act(store, "resume_queue_guard", queue=support["code"], reason="cover restored")
    exact(
        result,
        queue=support["code"],
        name="Support",
        channel="voice",
        status="active",
        active_skills=1,
        active_policies=2,
    )
    refusals(
        store,
        "resume_queue_guard",
        ("queue_not_paused", {"queue": support["code"], "reason": "cover restored"}),
    )
    empathy = seeded["empathy"]
    result = act(store, "activate_skill_guard", skill=empathy["code"], reason="training complete")
    exact(
        result,
        skill=empathy["code"],
        name="Empathy",
        category="soft",
        status="active",
        active_holders=0,
    )
    refusals(
        store,
        "activate_skill_guard",
        ("skill_not_draft", {"skill": empathy["code"], "reason": "training complete"}),
    )
    policy = seeded["policies"][0]
    result = act(
        store,
        "supersede_sla_policy_guard",
        policy=policy["code"],
        reason="strict policy adopted",
    )
    exact(
        result,
        policy=policy["code"],
        name="Standard",
        status="superseded",
        queue=support["code"],
        successors=1,
    )
    refusals(
        store,
        "supersede_sla_policy_guard",
        (
            "sla_without_successor",
            {"policy": seeded["policies"][1]["code"], "reason": "strict policy adopted"},
        ),
        ("sla_not_active", {"policy": policy["code"], "reason": "strict policy adopted"}),
    )
    code = seeded["codes"][0]
    result = act(
        store, "retire_wrapup_code_guard", wrapup_code=code["code"], reason="process simplified"
    )
    exact(
        result,
        wrapup_code=code["code"],
        name="Notes",
        category="admin",
        status="retired",
        active_siblings=1,
    )
    refusals(
        store,
        "retire_wrapup_code_guard",
        ("wrapup_not_active", {"wrapup_code": code["code"], "reason": "process simplified"}),
        (
            "wrapup_category_empty",
            {"wrapup_code": seeded["codes"][1]["code"], "reason": "process simplified"},
        ),
    )
    assert status_of(store, "wrapup_code", code["code"]) == "retired"
