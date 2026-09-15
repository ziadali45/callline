"""Exact-figure scenarios for the queues-desk reports and actions.

One shared scenario seeds clients, queues, skills, queue skills, SLA
policies, dispositions, wrapup codes, agents with skills, calls, and
staffing plans. Reports assert whole ordered rows (every column, named
in the key string) and alert counts; actions assert exact payloads and
refusals assert the records are unchanged. Ages are whole days at
2026-02-15 and ratios are integer basis points.
"""

import callline.actions_queues_desk
import callline.reports_queues_desk
import callline.reports_queues_load  # noqa: F401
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
    "queue_skill_gap_by_queue",
    "skill_demand_by_category",
    "queue_sla_coverage_by_queue",
    "sla_policy_strictness_by_channel",
    "queue_outcome_mix_by_queue",
    "disposition_outcome_by_category",
    "wrapup_overrun_by_queue",
    "wrapup_code_span_by_category",
    "overflow_depth_by_queue",
    "queue_priority_pressure_by_client",
    "skill_certification_expiry_risk",
    "agent_skill_depth_by_agent",
    "queue_staffing_depth_by_queue",
    "staffing_plan_horizon_bands",
    "queue_answer_target_attainment",
    "sla_penalty_exposure_by_queue",
    "callback_disposition_ageing_by_queue",
    "skill_level_supply_by_skill",
    "queue_qualified_agent_depth",
]
ACTION_NAMES = [
    "pause_queue_guard",
    "activate_sla_policy_guard",
    "retire_skill_guard",
    "retire_disposition_guard",
    "approve_staffing_plan_guard",
]
PATHS = {
    ("queue", "active"): ("active",),
    ("queue", "paused"): ("active", "paused"),
    ("queue", "planned"): (),
    ("queue", "retired"): ("active", "paused", "retired"),
    ("skill", "active"): ("active",),
    ("skill", "draft"): (),
    ("skill", "retired"): ("active", "retired"),
    ("queue_skill", "active"): (),
    ("queue_skill", "retired"): ("retired",),
    ("sla_policy", "draft"): (),
    ("sla_policy", "active"): ("active",),
    ("sla_policy", "superseded"): ("active", "superseded"),
    ("disposition", "active"): (),
    ("disposition", "retired"): ("retired",),
    ("wrapup_code", "active"): (),
    ("wrapup_code", "retired"): ("retired",),
    ("agent", "active"): ("training", "active"),
    ("agent", "training"): ("training",),
    ("agent_skill", "active"): (),
    ("agent_skill", "expired"): ("expired",),
    ("agent_skill", "revoked"): ("revoked",),
    ("call", "completed"): ("ringing", "answered", "completed"),
    ("call", "abandoned"): ("abandoned",),
    ("call", "ringing"): ("ringing",),
    ("staffing_plan", "draft"): (),
    ("staffing_plan", "approved"): ("approved",),
    ("staffing_plan", "executed"): ("approved", "executed"),
}
QUEUES = [
    ("Sales Chat", "Alpha", "chat", 2, 30, None, "active"),
    ("Sales Voice", "Alpha", "voice", 1, 20, "Sales Chat", "active"),
    ("Support Voice", "Beta", "voice", 1, 15, "Sales Voice", "paused"),
    ("Billing Email", "Beta", "email", 3, 60, "Support Voice", "planned"),
    ("Legacy Social", "Alpha", "social", 5, 90, None, "retired"),
]
SKILLS = [
    ("Product Knowledge", "product", False, "active"),
    ("Payments", "product", True, "active"),
    ("Retention", "soft", False, "active"),
    ("Compliance", "regulatory", True, "active"),
    ("Typing", "digital", False, "active"),
    ("Old CRM", "digital", True, "retired"),
    ("New Channel", "digital", False, "draft"),
]
QUEUE_SKILLS = [
    ("Sales Voice", "Product Knowledge", 3, 50, "active"),
    ("Sales Voice", "Payments", 4, 30, "active"),
    ("Sales Voice", "Retention", 2, 20, "active"),
    ("Sales Chat", "Product Knowledge", 2, 40, "active"),
    ("Sales Chat", "Typing", 5, 40, "active"),
    ("Support Voice", "Retention", 4, 60, "active"),
    ("Support Voice", "Compliance", 5, 60, "active"),
    ("Billing Email", "Payments", 3, 70, "active"),
    ("Billing Email", "Compliance", 2, 30, "active"),
    ("Legacy Social", "Old CRM", 1, 10, "retired"),
    ("Sales Chat", "Retention", 2, 10, "retired"),
]
SLA_POLICIES = [
    ("Sales Voice", "Voice standard", 20, 90, 24, 500, "active"),
    ("Sales Voice", "Voice legacy", 30, 80, 48, 300, "superseded"),
    ("Sales Chat", "Chat standard", 45, 85, 72, 200, "active"),
    ("Sales Chat", "Chat tightened", 30, 90, 24, 250, "draft"),
    ("Support Voice", "Support draft", 10, 95, 4, 1000, "draft"),
    ("Billing Email", "Billing standard", 60, 80, 120, 100, "active"),
    ("Legacy Social", "Legacy standard", 90, 70, 168, 50, "superseded"),
]
DISPOSITIONS = [
    ("Sale", "sales", False, True, "active"),
    ("Callback Booked", "sales", True, False, "active"),
    ("Resolved", "service", False, False, "active"),
    ("Complaint", "service", True, False, "active"),
    ("Wrong Number", "admin", False, False, "retired"),
    ("Upsell", "sales", False, True, "active"),
]
WRAPUPS = [
    ("Notes", "admin", 60, "active"),
    ("Payment", "sales", 120, "active"),
    ("Escalation", "service", 180, "active"),
    ("Quick Close", "admin", 30, "active"),
    ("Legacy", "admin", 300, "retired"),
    ("Callback Setup", "sales", 45, "active"),
]
AGENT_SKILLS = [
    ("Ana", "Product Knowledge", 5, "2025-01-01", "2027-01-01", "active"),
    ("Ana", "Payments", 4, "2025-03-01", "2026-03-01", "active"),
    ("Ana", "Retention", 3, None, None, "active"),
    ("Ben", "Product Knowledge", 2, None, None, "active"),
    ("Ben", "Typing", 4, "2025-05-01", "2026-05-01", "active"),
    ("Ben", "Compliance", 3, "2025-01-01", "2026-01-01", "active"),
    ("Cy", "Retention", 5, "2025-02-01", "2026-02-20", "active"),
    ("Cy", "Compliance", 4, "2025-06-01", "2027-06-01", "active"),
    ("Dee", "Payments", 2, "2024-01-01", "2026-06-01", "revoked"),
    ("Dee", "Old CRM", 3, "2023-01-01", "2025-01-01", "expired"),
]
CALLS = [
    ("Sales Voice", "Ana", "Sale", 10, 300, 45, "2026-02-14", "completed"),
    (
        "Sales Voice",
        "Ana",
        "Callback Booked",
        25,
        240,
        75,
        "2026-02-10",
        "completed",
    ),
    ("Sales Voice", "Cy", "Complaint", 40, 600, 150, "2026-01-20", "completed"),
    ("Sales Voice", None, None, 90, 0, 0, "2026-02-15", "abandoned"),
    ("Sales Chat", "Ben", "Sale", 5, 180, 30, "2026-02-13", "completed"),
    ("Sales Chat", "Ben", "Resolved", 15, 200, 90, "2026-02-12", "completed"),
    ("Sales Chat", None, "Callback Booked", 35, 0, 0, "2026-02-15", "ringing"),
    ("Support Voice", "Cy", "Complaint", 60, 900, 200, "2026-01-05", "completed"),
    ("Support Voice", "Cy", None, 12, 100, 20, "2026-02-01", "completed"),
    ("Sales Voice", "Dee", "Upsell", 20, 150, 65, "2026-02-11", "completed"),
]
STAFFING = [
    ("Sales Voice", "2026-02-16", 5, 6, 10, "approved"),
    ("Sales Voice", "2026-02-17", 4, 5, 0, "approved"),
    ("Sales Chat", "2026-02-16", 3, 4, 25, "approved"),
    ("Support Voice", "2026-02-16", 2, 3, 0, "draft"),
    ("Sales Voice", "2026-02-01", 9, 10, 0, "executed"),
    ("Sales Chat", "2026-02-20", 2, 2, 50, "draft"),
]


def put(store, seeder, entity, target, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS[(entity, target)]
    return walk_record(store, entity, record, *steps) if steps else record


def load(store, seeder, seeded, entity, keys, rows, into=None):
    """Seed table rows; ``field:ref`` keys resolve names through seeded dicts."""
    made = []
    for row in rows:
        values = {}
        for key, value in zip(keys.split(), row[:-1], strict=True):
            field, _, ref = key.partition(":")
            if value is not None:
                values[field] = seeded[ref][value]["id"] if ref else value
        record = put(store, seeder, entity, row[-1], **values)
        made.append(record)
        if into is not None:
            into[row[0]] = record
    return made


def scenario(store, seeder):
    seeded = {"client": {n: seeder.seed("client", name=n) for n in ("Alpha", "Beta")}}
    seeded["queue"] = {}
    keys = "name client:client channel priority target_answer_seconds overflow_queue:queue"
    load(store, seeder, seeded, "queue", keys, QUEUES, into=seeded["queue"])
    seeded["skill"] = {}
    keys = "name category certification_required"
    load(store, seeder, seeded, "skill", keys, SKILLS, into=seeded["skill"])
    keys = "queue:queue skill:skill minimum_level weight"
    seeded["queue_skill"] = load(store, seeder, seeded, "queue_skill", keys, QUEUE_SKILLS)
    keys = "queue:queue name answer_within_seconds answer_pct resolution_hours penalty_per_point"
    seeded["sla_policy"] = load(store, seeder, seeded, "sla_policy", keys, SLA_POLICIES)
    seeded["disposition"] = {}
    keys = "name category requires_callback counts_as_sale"
    load(store, seeder, seeded, "disposition", keys, DISPOSITIONS, into=seeded["disposition"])
    seeded["wrapup_code"] = {}
    load(
        store,
        seeder,
        seeded,
        "wrapup_code",
        "name category max_seconds",
        WRAPUPS,
        into=seeded["wrapup_code"],
    )
    agents = {}
    for name in ("Ana", "Ben", "Cy", "Dee"):
        agents[name] = walk_record(store, "agent", named_agent(seeder, name), "training", "active")
    agents["Eli"] = walk_record(store, "agent", named_agent(seeder, "Eli"), "training")
    seeded["agent"] = agents
    keys = "agent:agent skill:skill level certified_on expires_on"
    seeded["agent_skill"] = load(store, seeder, seeded, "agent_skill", keys, AGENT_SKILLS)
    calls = [(*row[:7], f"caller-{i}", row[7]) for i, row in enumerate(CALLS)]
    keys = "queue:queue agent:agent disposition:disposition wait_seconds talk_seconds"
    seeded["call"] = load(
        store, seeder, seeded, "call", keys + " wrapup_seconds started_at caller_number", calls
    )
    keys = "queue:queue plan_date required_agents planned_agents shrinkage_pct"
    seeded["staffing_plan"] = load(store, seeder, seeded, "staffing_plan", keys, STAFFING)
    return seeded


def test_queues_desk_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "queues")
    banded = {
        "staffing_plan_horizon_bands": (
            "band plans approved draft required_agents planned_agents effective_agents"
            " share_bp stale_approved",
            [
                ("past", 0, 0, 0, 0, 0, 0, 0, 0),
                ("0-7", 0, 0, 0, 0, 0, 0, 0, 0),
                ("8-30", 0, 0, 0, 0, 0, 0, 0, 0),
                ("31+", 0, 0, 0, 0, 0, 0, 0, 0),
            ],
        )
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded)


def test_queue_skill_gap_and_skill_demand_exact(store, seeder):
    scenario(store, seeder)
    gaps = report_result(store, "queue_skill_gap_by_queue")
    assert gaps["alerts"] == 1
    keys = "queue channel priority skills_required cert_skills total_weight avg_min_level_x10"
    expect_rows(
        gaps,
        keys + " max_min_level uncovered_skills coverage_bp",
        ("Sales Chat", "chat", 2, 2, 0, 80, 35, 5, 1, 5000),
        ("Sales Voice", "voice", 1, 3, 1, 100, 30, 4, 0, 10000),
    )
    demand = report_result(store, "skill_demand_by_category")
    assert demand["alerts"] == 2
    keys = "category skills cert_required queues_using assignments total_weight avg_min_level_x10"
    expect_rows(
        demand,
        keys + " uncovered_assignments demand_share_bp",
        ("regulatory", 1, 1, 2, 2, 90, 35, 1, 2250),
        ("digital", 1, 0, 1, 1, 40, 50, 1, 1000),
        ("product", 2, 1, 3, 4, 190, 30, 0, 4750),
        ("soft", 1, 0, 2, 2, 80, 30, 0, 2000),
    )


def test_queue_sla_coverage_and_strictness_exact(store, seeder):
    scenario(store, seeder)
    coverage = report_result(store, "queue_sla_coverage_by_queue")
    assert coverage["alerts"] == 1
    keys = "queue status channel priority target_answer_seconds active_policies draft_policies"
    expect_rows(
        coverage,
        keys + " strictest_within_seconds best_answer_pct longest_resolution_hours"
        " penalty_per_point_total missing_active_policy",
        ("Support Voice", "paused", "voice", 1, 15, 0, 1, 0, 0, 0, 0, 1),
        ("Sales Voice", "active", "voice", 1, 20, 1, 0, 20, 90, 24, 500, 0),
        ("Sales Chat", "active", "chat", 2, 30, 1, 1, 45, 85, 72, 200, 0),
        ("Billing Email", "planned", "email", 3, 60, 1, 0, 60, 80, 120, 100, 0),
    )
    strict = report_result(store, "sla_policy_strictness_by_channel")
    assert strict["alerts"] == 1
    keys = "channel queues_with_policy active_policies avg_within_seconds_x10 min_within_seconds"
    expect_rows(
        strict,
        keys + " avg_answer_pct_x10 max_penalty_per_point total_penalty_per_point"
        " tighter_than_target looser_than_target",
        ("chat", 1, 1, 450, 45, 850, 200, 200, 0, 1),
        ("email", 1, 1, 600, 60, 800, 100, 100, 0, 0),
        ("voice", 1, 1, 200, 20, 900, 500, 500, 0, 0),
    )


def test_queue_outcome_mix_and_disposition_category_exact(store, seeder):
    scenario(store, seeder)
    mix = report_result(store, "queue_outcome_mix_by_queue")
    assert mix["alerts"] == 1
    keys = "queue status channel calls completed abandoned ringing sale_calls callback_calls"
    expect_rows(
        mix,
        keys + " complaint_calls avg_wait_seconds_x10 avg_talk_seconds_x10 abandon_bp"
        " in_flight completed_bp unassigned dispositioned",
        ("Sales Voice", "active", "voice", 5, 4, 1, 0, 2, 2, 1, 370, 3225, 2000, 0, 8000, 1, 4),
        ("Sales Chat", "active", "chat", 3, 2, 0, 1, 1, 1, 0, 183, 1900, 0, 1, 6666, 1, 3),
        ("Support Voice", "paused", "voice", 2, 2, 0, 0, 0, 1, 1, 360, 5000, 0, 0, 10000, 0, 1),
    )
    outcome = report_result(store, "disposition_outcome_by_category")
    assert outcome["alerts"] == 1
    keys = "category dispositions active_dispositions retired_dispositions sale_dispositions"
    expect_rows(
        outcome,
        keys + " callback_dispositions calls completed_calls avg_talk_seconds_x10 call_share_bp",
        ("sales", 3, 3, 0, 2, 1, 5, 4, 1740, 6250),
        ("service", 2, 2, 0, 0, 1, 3, 3, 5666, 3750),
        ("admin", 1, 0, 1, 0, 0, 0, 0, 0, 0),
    )


def test_wrapup_overrun_and_code_span_exact(store, seeder):
    scenario(store, seeder)
    overrun = report_result(store, "wrapup_overrun_by_queue")
    assert overrun["alerts"] == 2
    keys = "queue completed_calls avg_wrapup_seconds_x10 max_wrapup_seconds over_60 over_120"
    expect_rows(
        overrun,
        keys + " over_60_bp total_wrapup_seconds wrapup_share_of_handle_bp",
        ("Support Voice", 2, 1100, 200, 1, 1, 5000, 220, 1803),
        ("Sales Voice", 4, 837, 150, 3, 1, 7500, 335, 2061),
        ("Sales Chat", 2, 600, 90, 1, 0, 5000, 120, 2400),
    )
    span = report_result(store, "wrapup_code_span_by_category")
    assert span["alerts"] == 1
    keys = "category codes active_codes retired_codes min_max_seconds avg_max_seconds_x10"
    expect_rows(
        span,
        keys + " max_max_seconds tight_codes active_share_bp",
        ("admin", 3, 2, 1, 30, 1300, 300, 1, 4000),
        ("sales", 2, 2, 0, 45, 825, 120, 1, 4000),
        ("service", 1, 1, 0, 180, 1800, 180, 0, 2000),
    )


def test_overflow_depth_and_client_pressure_exact(store, seeder):
    scenario(store, seeder)
    depth = report_result(store, "overflow_depth_by_queue")
    assert depth["alerts"] == 1
    keys = "queue status priority overflow_to overflow_status chain_depth terminal_queue"
    expect_rows(
        depth,
        keys + " inbound_overflow_queues overflow_to_inactive",
        ("Billing Email", "planned", 3, "Support Voice", "paused", 3, "Sales Chat", 0, 1),
        ("Support Voice", "paused", 1, "Sales Voice", "active", 2, "Sales Chat", 1, 0),
        ("Sales Voice", "active", 1, "Sales Chat", "active", 1, "Sales Chat", 1, 0),
    )
    pressure = report_result(store, "queue_priority_pressure_by_client")
    assert pressure["alerts"] == 1
    keys = "client queues active_queues paused_queues planned_queues retired_queues"
    expect_rows(
        pressure,
        keys + " high_priority_active avg_priority_active_x10 avg_target_active_x10"
        " active_channels",
        ("Alpha", 3, 2, 0, 0, 1, 2, 15, 250, 2),
        ("Beta", 2, 0, 1, 1, 0, 0, 0, 0, 0),
    )


def test_skill_expiry_risk_and_agent_depth_exact(store, seeder):
    scenario(store, seeder)
    risk = report_result(store, "skill_certification_expiry_risk", as_of=AS_OF)
    assert risk["alerts"] == 1
    keys = "skill category certification_required holders expiring_30 past_expiry no_expiry"
    expect_rows(
        risk,
        keys + " earliest_expiry_days avg_level_x10",
        ("Compliance", "regulatory", 1, 2, 0, 1, 0, -45, 35),
        ("Retention", "soft", 0, 2, 1, 0, 1, 5, 40),
        ("Payments", "product", 1, 1, 1, 0, 0, 14, 40),
        ("Typing", "digital", 0, 1, 0, 0, 0, 75, 40),
        ("Product Knowledge", "product", 0, 2, 0, 0, 1, 320, 35),
    )
    depth = report_result(store, "agent_skill_depth_by_agent", as_of=AS_OF)
    assert depth["alerts"] == 1
    keys = "agent skills cert_skills avg_level_x10 max_level expiring_30 past_expiry no_expiry"
    expect_rows(
        depth,
        keys + " queues_partially_qualified",
        ("Ben", 3, 1, 30, 4, 0, 1, 1, 2),
        ("Ana", 3, 1, 40, 5, 1, 0, 1, 3),
        ("Cy", 2, 1, 45, 5, 1, 0, 0, 3),
        ("Dee", 0, 0, 0, 0, 0, 0, 0, 0),
    )


def test_queue_staffing_depth_and_horizon_bands_exact(store, seeder):
    scenario(store, seeder)
    depth = report_result(store, "queue_staffing_depth_by_queue", as_of=AS_OF)
    assert depth["alerts"] == 2
    keys = "queue status approved_future_plans next_plan_days required_total planned_total"
    expect_rows(
        depth,
        keys + " effective_total coverage_bp avg_shrinkage_x10 draft_plans missing_future_plan",
        ("Support Voice", "paused", 0, -1, 0, 0, 0, 0, 0, 1, 1),
        ("Billing Email", "planned", 0, -1, 0, 0, 0, 0, 0, 0, 1),
        ("Sales Voice", "active", 2, 1, 9, 11, 10, 11111, 50, 0, 0),
        ("Sales Chat", "active", 1, 1, 3, 4, 3, 10000, 250, 1, 0),
    )
    bands = report_result(store, "staffing_plan_horizon_bands", as_of=AS_OF)
    assert bands["alerts"] == 0
    keys = "band plans approved draft required_agents planned_agents effective_agents share_bp"
    expect_rows(
        bands,
        keys + " stale_approved",
        ("past", 0, 0, 0, 0, 0, 0, 0, 0),
        ("0-7", 5, 3, 2, 16, 20, 17, 10000, 0),
        ("8-30", 0, 0, 0, 0, 0, 0, 0, 0),
        ("31+", 0, 0, 0, 0, 0, 0, 0, 0),
    )


def test_answer_target_attainment_and_penalty_exposure_exact(store, seeder):
    scenario(store, seeder)
    attainment = report_result(store, "queue_answer_target_attainment")
    assert attainment["alerts"] == 2
    keys = "queue target_answer_seconds calls within_target over_target over_double_target"
    expect_rows(
        attainment,
        keys + " avg_wait_seconds_x10 max_wait_seconds within_bp",
        ("Sales Voice", 20, 5, 2, 3, 1, 370, 90, 4000),
        ("Support Voice", 15, 2, 1, 1, 1, 360, 60, 5000),
        ("Sales Chat", 30, 3, 2, 1, 0, 183, 35, 6666),
    )
    exposure = report_result(store, "sla_penalty_exposure_by_queue")
    assert exposure["alerts"] == 2
    keys = "queue policy answer_within_seconds answer_pct penalty_per_point calls"
    expect_rows(
        exposure,
        keys + " answered_within actual_bp shortfall_points penalty_exposure",
        ("Sales Voice", "Voice standard", 20, 90, 500, 5, 2, 4000, 50, 25000),
        ("Sales Chat", "Chat standard", 45, 85, 200, 3, 2, 6666, 19, 3800),
        ("Billing Email", "Billing standard", 60, 80, 100, 0, 0, 0, 0, 0),
    )


def test_callback_ageing_supply_and_qualified_depth_exact(store, seeder):
    scenario(store, seeder)
    ageing = report_result(store, "callback_disposition_ageing_by_queue", as_of=AS_OF)
    assert ageing["alerts"] == 2
    keys = "queue callback_calls oldest_days avg_age_days_x10 within_7 over_14"
    expect_rows(
        ageing,
        keys + " complaint_callbacks",
        ("Support Voice", 1, 41, 410, 0, 1, 1),
        ("Sales Voice", 2, 26, 155, 1, 1, 1),
    )
    supply = report_result(store, "skill_level_supply_by_skill")
    assert supply["alerts"] == 2
    keys = "skill category assignments max_required holders agents_at_or_above_max"
    expect_rows(
        supply,
        keys + " agents_below_max avg_holder_level_x10 cert_holders shortfall",
        ("Compliance", "regulatory", 2, 5, 2, 0, 2, 35, 2, 1),
        ("Typing", "digital", 1, 5, 1, 0, 1, 40, 1, 1),
        ("Payments", "product", 2, 4, 1, 1, 0, 40, 1, 0),
        ("Retention", "soft", 2, 4, 2, 1, 1, 40, 1, 0),
        ("Product Knowledge", "product", 2, 3, 2, 1, 1, 35, 1, 0),
    )
    depth = report_result(store, "queue_qualified_agent_depth")
    assert depth["alerts"] == 2
    keys = "queue priority skills_required qualified_agents active_agents depth_bp thin_depth"
    expect_rows(
        depth,
        keys,
        ("Sales Chat", 2, 2, 0, 4, 0, 1),
        ("Sales Voice", 1, 3, 1, 4, 2500, 1),
    )


def test_pause_queue_guard_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    queues = seeded["queue"]
    voice, chat, support = queues["Sales Voice"], queues["Sales Chat"], queues["Support Voice"]
    refusals = [
        ("queue_pause_reason_short", voice, "short"),
        ("queue_not_active", support, "pause for maintenance"),
        ("queue_has_open_calls", chat, "pause for maintenance"),
    ]
    for code, queue, reason in refusals:
        refuse_action(store, code, "pause_queue_guard", queue=queue["code"], reason=reason)
        assert status_of(store, "queue", queue["code"]) == queue["status"]
    extra = seeder.seed(
        "queue",
        name="Overflow Inbound",
        client=seeded["client"]["Alpha"]["id"],
        channel="voice",
        priority=4,
        target_answer_seconds=25,
        overflow_queue=voice["id"],
    )
    walk_record(store, "queue", extra, "active")
    refuse_action(
        store,
        "queue_is_overflow_target",
        "pause_queue_guard",
        queue=voice["code"],
        reason="pause for maintenance",
    )
    assert status_of(store, "queue", voice["code"]) == "active"
    walk_record(store, "queue", extra, "paused")
    result = act(store, "pause_queue_guard", queue=voice["code"], reason="pause for maintenance")
    assert result == {
        "queue": voice["code"],
        "status_from": "active",
        "status": "paused",
        "active_skills": 3,
        "active_policies": 1,
        "inbound_overflow_queues": 2,
    }
    assert status_of(store, "queue", voice["code"]) == "paused"


def test_activate_sla_policy_guard_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    policies = seeded["sla_policy"]
    standard, tightened, support_draft = policies[2], policies[3], policies[4]
    weak = seeder.seed(
        "sla_policy",
        queue=seeded["queue"]["Sales Chat"]["id"],
        name="Chat weak",
        answer_within_seconds=60,
        answer_pct=80,
        resolution_hours=96,
        penalty_per_point=50,
    )
    refusals = [
        ("sla_activation_reason_short", tightened),
        ("sla_policy_not_draft", standard),
        ("sla_queue_not_active", support_draft),
        ("sla_policy_weaker", weak),
    ]
    for code, policy in refusals:
        reason = "short" if code.endswith("reason_short") else "tighten the chat SLA"
        refuse_action(
            store, code, "activate_sla_policy_guard", policy=policy["code"], reason=reason
        )
        assert status_of(store, "sla_policy", policy["code"]) == policy["status"]
    assert status_of(store, "sla_policy", standard["code"]) == "active"
    result = act(
        store, "activate_sla_policy_guard", policy=tightened["code"], reason="tighten the chat SLA"
    )
    assert result == {
        "policy": tightened["code"],
        "queue": seeded["queue"]["Sales Chat"]["code"],
        "status": "active",
        "superseded": [standard["code"]],
        "answer_within_seconds": 30,
        "answer_pct": 90,
    }
    assert status_of(store, "sla_policy", standard["code"]) == "superseded"
    assert status_of(store, "sla_policy", tightened["code"]) == "active"


def test_retire_skill_guard_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    skills = seeded["skill"]
    held = walk_record(
        store, "skill", seeder.seed("skill", name="Fax Handling", category="digital"), "active"
    )
    seeder.seed("agent_skill", agent=seeded["agent"]["Ana"]["id"], skill=held["id"], level=2)
    refusals = [
        ("skill_retire_reason_short", skills["Typing"], "short"),
        ("skill_not_active", skills["New Channel"], "retire the unused skill"),
        ("skill_in_queue_use", skills["Typing"], "retire the unused skill"),
        ("skill_has_holders", held, "retire the unused skill"),
    ]
    for code, skill, reason in refusals:
        refuse_action(store, code, "retire_skill_guard", skill=skill["code"], reason=reason)
        assert status_of(store, "skill", skill["code"]) == skill["status"]
    fresh = walk_record(
        store, "skill", seeder.seed("skill", name="Pager Handling", category="digital"), "active"
    )
    result = act(store, "retire_skill_guard", skill=fresh["code"], reason="retire the unused skill")
    assert result == {
        "skill": fresh["code"],
        "status": "retired",
        "queue_assignments": 0,
        "agent_holders": 0,
    }
    assert status_of(store, "skill", fresh["code"]) == "retired"


def test_retire_disposition_guard_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    dispositions = seeded["disposition"]
    refusals = [
        ("disposition_retire_reason_short", dispositions["Sale"], "short"),
        ("disposition_not_active", dispositions["Wrong Number"], "retire the stale disposition"),
        ("disposition_has_open_callbacks", dispositions["Callback Booked"], "retire it now please"),
        ("disposition_in_use", dispositions["Sale"], "retire the stale disposition"),
    ]
    for code, disposition, reason in refusals:
        refuse_action(
            store, code, "retire_disposition_guard", disposition=disposition["code"], reason=reason
        )
        assert status_of(store, "disposition", disposition["code"]) == disposition["status"]
    fresh = seeder.seed(
        "disposition", name="Survey Done", category="service", requires_callback=False
    )
    result = act(
        store,
        "retire_disposition_guard",
        disposition=fresh["code"],
        reason="retire the stale disposition",
    )
    assert result == {
        "disposition": fresh["code"],
        "category": "service",
        "status": "retired",
        "counts_as_sale": False,
    }
    assert status_of(store, "disposition", fresh["code"]) == "retired"


def test_approve_staffing_plan_guard_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    plans = seeded["staffing_plan"]
    voice = seeded["queue"]["Sales Voice"]["id"]

    def draft(plan_date, required=4, planned=5, shrinkage=10):
        return seeder.seed(
            "staffing_plan",
            queue=voice,
            plan_date=plan_date,
            required_agents=required,
            planned_agents=planned,
            shrinkage_pct=shrinkage,
        )

    refusals = [
        ("staffing_approval_reason_short", plans[5], "short"),
        ("staffing_plan_not_draft", plans[0], "approve the staffing plan"),
        ("staffing_plan_in_past", draft("2026-02-10"), "approve the staffing plan"),
        ("staffing_plan_too_far", draft("2026-06-01"), "approve the staffing plan"),
        ("staffing_queue_not_active", plans[3], "approve the staffing plan"),
        ("staffing_plan_understaffed", plans[5], "approve the staffing plan"),
    ]
    for code, plan, reason in refusals:
        refuse_action(
            store,
            code,
            "approve_staffing_plan_guard",
            plan=plan["code"],
            as_of=AS_OF,
            reason=reason,
        )
        assert status_of(store, "staffing_plan", plan["code"]) == plan["status"]
    fresh = draft("2026-02-18")
    result = act(
        store,
        "approve_staffing_plan_guard",
        plan=fresh["code"],
        as_of=AS_OF,
        reason="approve the staffing plan",
    )
    assert result == {
        "plan": fresh["code"],
        "queue": seeded["queue"]["Sales Voice"]["code"],
        "status": "approved",
        "plan_date": "2026-02-18",
        "days_until": 3,
        "required_agents": 4,
        "planned_agents": 5,
        "effective_agents": 4,
        "coverage_bp": 10000,
    }
    assert status_of(store, "staffing_plan", fresh["code"]) == "approved"
