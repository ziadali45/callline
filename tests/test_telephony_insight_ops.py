"""Exact-figure scenarios for telephony insight reports and actions."""

import callline.actions_telephony_insight
import callline.reports_telephony_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    named_agent,
    named_queue,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "trunk_provider_site_matrix",
    "extension_number_prefix_load",
    "ivr_flow_version_span_by_queue",
    "ivr_node_digit_coverage_by_flow",
    "recording_month_consent_profile",
    "retention_policy_category_window",
    "trunk_channel_cost_bands",
    "recording_queue_duration_profile",
]
ACTION_NAMES = [
    "suspend_trunk_guard",
    "release_extension_guard",
    "start_ivr_testing_guard",
    "delete_recording_guard",
]


def scenario(store, seeder):
    north = seeder.seed("site", name="North")
    walk_record(store, "site", north, "active")
    support = named_queue(seeder, "Support")
    walk_record(store, "queue", support, "active")
    sales = named_queue(seeder, "Sales")
    maya = named_agent(seeder, "Maya")
    maya = seeder.seed(
        "agent",
        name="Maya Site",
        email="maya.site@example.test",
        employee_no="Maya Site",
        site=north["id"],
    )
    walk_record(store, "agent", maya, "training", "active")
    trunks = []
    for name, provider, channels, cost, site, status in [
        ("T1", "Acme", 20, 20000, north["id"], "active"),
        ("T2", "Acme", 5, 7500, north["id"], "provisioning"),
        ("T3", "Beta", 100, 50000, None, "suspended"),
    ]:
        values = {
            "name": name,
            "provider": provider,
            "channels": channels,
            "monthly_cost": cost,
        }
        if site is not None:
            values["site"] = site
        trunk = seeder.seed("trunk", **values)
        if status == "active":
            walk_record(store, "trunk", trunk, "active")
        elif status == "suspended":
            walk_record(store, "trunk", trunk, "active", "suspended")
        trunks.append(trunk)
    extensions = []
    for number, owner_kind, owner, site, status in [
        ("1001", "agent", maya["id"], north["id"], "assigned"),
        ("1002", "queue", support["id"], north["id"], "available"),
        ("2001", "agent", maya["id"], None, "disabled"),
        ("2002", "queue", sales["id"], None, "available"),
    ]:
        values = {"number": number, owner_kind: owner}
        if site is not None:
            values["site"] = site
        extension = seeder.seed("extension", **values)
        if status == "assigned":
            walk_record(store, "extension", extension, "assigned")
        elif status == "disabled":
            walk_record(store, "extension", extension, "assigned", "disabled")
        extensions.append(extension)
    flows = []
    for name, queue, version, status in [
        ("Support Live", support, 1, "live"),
        ("Support Draft", support, 2, "draft"),
        ("Sales IVR", sales, 1, "testing"),
    ]:
        flow = seeder.seed(
            "ivr_flow",
            name=name,
            queue=queue["id"],
            version=version,
            entry_number="0800",
        )
        if status == "testing":
            walk_record(store, "ivr_flow", flow, "testing")
        elif status == "live":
            walk_record(store, "ivr_flow", flow, "testing", "live")
        flows.append(flow)
    for flow, name, kind, digit, status in [
        (flows[0], "Welcome", "menu", "1", "active"),
        (flows[0], "Transfer", "transfer", "2", "active"),
        (flows[0], "Old", "prompt", None, "retired"),
        (flows[1], "Menu", "menu", "1", "active"),
        (flows[1], "Bye", "hangup", None, "active"),
        (flows[2], "Start", "menu", "0", "active"),
    ]:
        values = {"flow": flow["id"], "name": name, "kind": kind}
        if digit is not None:
            values["digit"] = digit
        node = seeder.seed("ivr_node", **values)
        if status == "retired":
            walk_record(store, "ivr_node", node, "retired")
    recordings = []
    for queue, recorded, duration, consent, retention, status in [
        (support, "2026-01-10T10:00:00+00:00", 300, True, "2026-01-31", "stored"),
        (support, "2026-02-10T10:00:00+00:00", 120, False, "2027-02-01", "reviewed"),
        (sales, "2026-01-20T10:00:00+00:00", 60, True, "2026-01-25", "legal_hold"),
    ]:
        call = seeder.seed("call", queue=queue["id"], started_at=recorded)
        recording = seeder.seed(
            "recording",
            call=call["id"],
            duration_seconds=duration,
            recorded_at=recorded,
            retention_until=retention,
            consent=consent,
        )
        if status != "stored":
            walk_record(store, "recording", recording, status)
        recordings.append(recording)
    for name, category, days, basis, status in [
        ("Voice main", "voice", 365, "contract", "active"),
        ("Voice draft", "voice", 180, "regulation", "draft"),
        ("Chat main", "chat", 90, "contract", "active"),
        ("Chat old", "chat", 30, "policy", "superseded"),
    ]:
        policy = seeder.seed(
            "retention_policy",
            name=name,
            category=category,
            retain_days=days,
            legal_basis=basis,
        )
        if status == "active":
            walk_record(store, "retention_policy", policy, "active")
        elif status == "superseded":
            walk_record(store, "retention_policy", policy, "active", "superseded")
    return {
        "north": north,
        "support": support,
        "sales": sales,
        "maya": maya,
        "trunks": trunks,
        "extensions": extensions,
        "flows": flows,
        "recordings": recordings,
    }


def test_telephony_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "telephony")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_telephony_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    matrix = report_result(store, "trunk_provider_site_matrix")
    keys = (
        "provider site trunks channels monthly_cost_cents active_trunks "
        "suspended_trunks provisioning_trunks cost_per_channel_cents"
    )
    assert row_tuples(matrix, keys) == [
        ("Beta", "no-site", 1, 100, 50000, 0, 1, 0, 500),
        ("Acme", "North", 2, 25, 27500, 1, 0, 1, 1100),
    ]
    prefixes = report_result(store, "extension_number_prefix_load")
    keys = (
        "prefix extensions assigned available disabled agent_owned queue_owned "
        "without_site assigned_bp"
    )
    assert row_tuples(prefixes, keys) == [
        ("10", 2, 1, 1, 0, 1, 1, 0, 5000),
        ("20", 2, 0, 1, 1, 1, 1, 2, 0),
    ]
    span = report_result(store, "ivr_flow_version_span_by_queue")
    keys = (
        "queue flows min_version max_version live_flows draft_flows testing_flows "
        "retired_flows nodes active_nodes retired_nodes"
    )
    assert row_tuples(span, keys) == [
        ("Sales", 1, 1, 1, 0, 0, 1, 0, 1, 1, 0),
        ("Support", 2, 1, 2, 1, 1, 0, 0, 5, 4, 1),
    ]
    digits = report_result(store, "ivr_node_digit_coverage_by_flow")
    keys = (
        "flow flow_status nodes menu_nodes transfer_nodes voicemail_nodes "
        "with_digit active_nodes digit_bp"
    )
    assert row_tuples(digits, keys) == [
        ("Sales IVR", "testing", 1, 1, 0, 0, 1, 1, 10000),
        ("Support Draft", "draft", 2, 1, 0, 0, 1, 2, 5000),
        ("Support Live", "live", 3, 1, 1, 0, 2, 2, 6666),
    ]
    months = report_result(store, "recording_month_consent_profile", as_of=AS_OF)
    keys = (
        "recorded_month recordings duration_seconds avg_duration_x100 with_consent "
        "without_consent legal_hold deleted past_retention consent_bp"
    )
    assert row_tuples(months, keys) == [
        ("2026-01", 2, 360, 18000, 2, 0, 1, 0, 2, 10000),
        ("2026-02", 1, 120, 12000, 0, 1, 0, 0, 0, 0),
    ]
    policies = report_result(store, "retention_policy_category_window")
    keys = (
        "category policies active_policies draft_policies superseded_policies "
        "min_retain_days max_retain_days avg_retain_days_x100 legal_bases"
    )
    assert row_tuples(policies, keys) == [
        ("chat", 2, 1, 0, 1, 30, 90, 6000, 2),
        ("voice", 2, 1, 1, 0, 180, 365, 27250, 2),
    ]
    bands = report_result(store, "trunk_channel_cost_bands")
    keys = (
        "channel_band trunks channels monthly_cost_cents active_trunks "
        "cost_per_channel_cents providers"
    )
    assert row_tuples(bands, keys) == [
        ("under_10", 1, 5, 7500, 0, 1500, 1),
        ("10_29", 1, 20, 20000, 1, 1000, 1),
        ("100_plus", 1, 100, 50000, 0, 500, 1),
    ]
    queues = report_result(store, "recording_queue_duration_profile", as_of=AS_OF)
    keys = (
        "queue recordings duration_seconds avg_duration_x100 with_consent "
        "legal_hold deleted past_retention"
    )
    assert row_tuples(queues, keys) == [
        ("Sales", 1, 60, 6000, 1, 1, 0, 1),
        ("Support", 2, 420, 21000, 1, 0, 0, 1),
    ]


def test_telephony_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    trunk = seeded["trunks"][0]
    result = act(store, "suspend_trunk_guard", trunk=trunk["code"], reason="provider maintenance")
    exact(
        result,
        trunk=trunk["code"],
        provider="Acme",
        channels=20,
        status="suspended",
        site=seeded["north"]["code"],
        assigned_extensions=1,
    )
    refusals(
        store,
        "suspend_trunk_guard",
        (
            "trunk_not_active",
            {"trunk": seeded["trunks"][1]["code"], "reason": "provider maintenance"},
        ),
        ("trunk_not_active", {"trunk": trunk["code"], "reason": "provider maintenance"}),
    )
    extension = seeded["extensions"][0]
    result = act(
        store,
        "release_extension_guard",
        extension=extension["code"],
        reason="agent relocated",
    )
    exact(
        result,
        extension=extension["code"],
        number="1001",
        status="available",
        owner_kind="agent",
        released_owner=seeded["maya"]["code"],
    )
    refusals(
        store,
        "release_extension_guard",
        ("extension_not_assigned", {"extension": extension["code"], "reason": "agent relocated"}),
    )
    draft = seeded["flows"][1]
    result = act(store, "start_ivr_testing_guard", flow=draft["code"], reason="ready for testing")
    exact(
        result,
        flow=draft["code"],
        name="Support Draft",
        version=2,
        status="testing",
        queue=seeded["support"]["code"],
        active_nodes=2,
        menu_nodes=1,
    )
    empty = seeder.seed(
        "ivr_flow",
        name="Empty Draft",
        queue=seeded["support"]["id"],
        version=3,
        entry_number="0801",
    )
    prompt_only = seeder.seed(
        "ivr_flow",
        name="Prompt Draft",
        queue=seeded["support"]["id"],
        version=4,
        entry_number="0802",
    )
    seeder.seed("ivr_node", flow=prompt_only["id"], name="Hello", kind="prompt")
    refusals(
        store,
        "start_ivr_testing_guard",
        ("ivr_flow_not_draft", {"flow": draft["code"], "reason": "ready for testing"}),
        ("ivr_flow_without_nodes", {"flow": empty["code"], "reason": "ready for testing"}),
        ("ivr_flow_without_menu", {"flow": prompt_only["code"], "reason": "ready for testing"}),
    )
    recording = seeded["recordings"][0]
    result = act(
        store,
        "delete_recording_guard",
        recording=recording["code"],
        as_of=AS_OF,
        reason="retention lapsed",
    )
    assert result["status"] == "deleted"
    assert result["duration_seconds"] == 300
    assert result["days_past_retention"] == 15
    refusals(
        store,
        "delete_recording_guard",
        (
            "recording_retention_active",
            {
                "recording": seeded["recordings"][1]["code"],
                "as_of": AS_OF,
                "reason": "retention lapsed",
            },
        ),
        (
            "recording_on_legal_hold",
            {
                "recording": seeded["recordings"][2]["code"],
                "as_of": AS_OF,
                "reason": "retention lapsed",
            },
        ),
        (
            "recording_not_deletable",
            {"recording": recording["code"], "as_of": AS_OF, "reason": "retention lapsed"},
        ),
    )
    assert status_of(store, "recording", recording["code"]) == "deleted"
