"""Seeded exact-figure scenarios for telephony desk depth.

Every report assertion is the whole ordered row list, hand-computed
from the seed; ratios are integer basis points and day bands are
counted from the bound ``AS_OF`` date. Action payloads are exact
dicts and refusals assert their stable code with records unchanged.
"""

import pytest

from callline import (
    actions_telephony_desk,
    records,
    reports_telephony_desk,
    reports_telephony_retention,
)
from callline.actions_engine import ACTIONS
from callline.reports_engine import REPORTS
from harness import (
    ACTOR,
    act,
    move_record,
    named_agent,
    refused,
    report_result,
    status_of,
    walk_record,
)

REGISTERED = (actions_telephony_desk, reports_telephony_desk, reports_telephony_retention)
AS_OF = "2026-04-10"

DESK_REPORTS = (
    "trunk_headroom_by_site", "trunk_status_mix_by_provider",
    "provider_cost_per_channel", "trunk_channel_concentration_by_site",
    "extension_assignment_coverage_by_site", "extension_owner_mix",
    "agent_extension_load", "ivr_flow_node_shape",
    "ivr_kind_mix_by_flow_status", "ivr_live_coverage_by_queue",
)
RETENTION_REPORTS = (
    "recording_consent_coverage_by_queue", "recording_consent_by_status",
    "retention_expiry_pipeline_by_queue", "retention_policy_coverage",
    "legal_hold_load_by_queue", "recording_duration_bands_by_queue",
    "recording_age_bands_by_status", "retention_window_by_queue",
    "call_recording_coverage_by_queue",
)
DATED = {
    "retention_expiry_pipeline_by_queue", "legal_hold_load_by_queue",
    "recording_age_bands_by_status", "retention_window_by_queue",
}
DESK_ACTIONS = (
    "decommission_trunk_guard", "assign_extension_site_check",
    "retire_ivr_flow_live_guard", "place_recording_legal_hold",
    "release_recording_hold",
)


def rows(store, name, **params):
    return [tuple(row.values()) for row in report_result(store, name, **params)["rows"]]


def alerts(store, name, **params):
    return report_result(store, name, **params)["alerts"]


def site(seeder, name):
    return seeder.seed("site", name=name)


def trunk_at(store, seeder, name, provider, channels, cost, site_id, status="active"):
    trunk = seeder.seed(
        "trunk", name=name, provider=provider, channels=channels, monthly_cost=cost, site=site_id
    )
    paths = {"provisioning": (), "active": ("active",),
             "suspended": ("active", "suspended"),
             "decommissioned": ("active", "suspended", "decommissioned")}
    return walk_record(store, "trunk", trunk, *paths[status])


def extension_at(store, seeder, number, status="available", **values):
    extension = seeder.seed("extension", number=number, **values)
    if status in ("assigned", "disabled"):
        extension = move_record(store, "extension", extension, "assigned")
    if status == "disabled":
        extension = move_record(store, "extension", extension, "disabled")
    return extension


def active_agent(store, seeder, name, site_id=None):
    agent = named_agent(seeder, name)
    if site_id is not None:
        agent = records.update_record(store, "agent", agent["code"], {"site": site_id}, ACTOR)
    return walk_record(store, "agent", agent, "training", "active")


def flow_at(store, seeder, name, queue, version, entry, status="live"):
    flow = seeder.seed(
        "ivr_flow", name=name, queue=queue["id"], version=version, entry_number=entry
    )
    paths = {"draft": (), "testing": ("testing",), "live": ("testing", "live"),
             "retired": ("testing", "live", "retired")}
    return walk_record(store, "ivr_flow", flow, *paths[status])


def node_at(store, seeder, flow, name, kind, status="active"):
    node = seeder.seed("ivr_node", flow=flow["id"], name=name, kind=kind)
    if status == "retired":
        node = move_record(store, "ivr_node", node, "retired")
    return node


def rec_on_call(store, seeder, call, seconds, status="stored", **values):
    values.setdefault("recorded_at", "2026-04-01T10:00:00+00:00")
    values.setdefault("retention_until", "2026-07-01")
    values.setdefault("consent", True)
    recording = seeder.seed("recording", call=call["id"], duration_seconds=seconds, **values)
    paths = {"stored": (), "reviewed": ("reviewed",), "legal_hold": ("legal_hold",)}
    return walk_record(store, "recording", recording, *paths[status])


def recording_at(store, seeder, queue, seconds, status="stored", **values):
    call = seeder.seed("call", queue=queue["id"])
    return rec_on_call(store, seeder, call, seconds, status, **values)


def policy_at(store, seeder, name, category, days, basis, status="active"):
    policy = seeder.seed(
        "retention_policy", name=name, category=category, retain_days=days, legal_basis=basis
    )
    paths = {"draft": (), "active": ("active",), "superseded": ("active", "superseded")}
    return walk_record(store, "retention_policy", policy, *paths[status])


def test_catalogue_registers_telephony_group():
    for name in DESK_REPORTS + RETENTION_REPORTS:
        assert REPORTS[name].group == "telephony"
    for name in DESK_ACTIONS:
        assert ACTIONS[name].group == "telephony"


@pytest.mark.parametrize("name", DESK_REPORTS + RETENTION_REPORTS)
def test_reports_empty_on_fresh_store(store, name):
    params = {"as_of": AS_OF} if name in DATED else {}
    result = report_result(store, name, **params)
    assert result["rows"] == []
    assert result["alerts"] == 0


def test_trunk_headroom_by_site(store, seeder):
    north, south = site(seeder, "North"), site(seeder, "South")
    site(seeder, "East")  # no trunks: excluded
    trunk_at(store, seeder, "n1", "Alpha", 10, 10000, north["id"])
    trunk_at(store, seeder, "n2", "Beta", 30, 30000, north["id"])
    trunk_at(store, seeder, "n3", "Alpha", 100, 90000, north["id"], "suspended")
    trunk_at(store, seeder, "s1", "Alpha", 8, 8000, south["id"])
    for number in ("1001", "1002", "1003"):
        extension_at(store, seeder, number, "assigned", site=north["id"])
    extension_at(store, seeder, "1004", "available", site=north["id"])
    for index in range(8):
        extension_at(store, seeder, f"20{index:02d}", "assigned", site=south["id"])
    # South is saturated (10000bp); North uses 3 of 40 channels (750bp).
    assert rows(store, "trunk_headroom_by_site") == [
        ("South", 1, 8, 8, 0, 10000),
        ("North", 2, 40, 3, 37, 750),
    ]
    assert alerts(store, "trunk_headroom_by_site") == 1


def test_trunk_status_mix_and_provider_cost(store, seeder):
    north = site(seeder, "North")
    trunk_at(store, seeder, "a1", "Alpha", 10, 20000, north["id"])
    trunk_at(store, seeder, "a2", "Alpha", 30, 30000, north["id"])
    trunk_at(store, seeder, "a3", "Alpha", 5, 5000, north["id"], "suspended")
    trunk_at(store, seeder, "a4", "Alpha", 5, 5000, north["id"], "provisioning")
    trunk_at(store, seeder, "b1", "Beta", 8, 80000, north["id"])
    trunk_at(store, seeder, "b2", "Beta", 8, 80000, north["id"], "decommissioned")
    assert rows(store, "trunk_status_mix_by_provider") == [
        ("Alpha", 4, 2, 1, 1, 0, 5000, 40),
        ("Beta", 2, 1, 0, 0, 1, 5000, 8),
    ]
    assert alerts(store, "trunk_status_mix_by_provider") == 1
    # Beta: 80000/8 = 10000c per channel, 80000 of 130000 total (6153bp).
    assert rows(store, "provider_cost_per_channel") == [
        ("Beta", 1, 8, 80000, 10000, 6153),
        ("Alpha", 2, 40, 50000, 1250, 3846),
    ]
    assert alerts(store, "provider_cost_per_channel") == 1


def test_trunk_channel_concentration_by_site(store, seeder):
    north, south = site(seeder, "North"), site(seeder, "South")
    trunk_at(store, seeder, "n1", "Alpha", 10, 10000, north["id"])
    trunk_at(store, seeder, "n2", "Beta", 30, 30000, north["id"])
    trunk_at(store, seeder, "s1", "Alpha", 10, 12000, south["id"])
    trunk_at(store, seeder, "x1", "Alpha", 100, 99000, None)  # siteless: excluded
    # 40 of 50 sited channels sit at North (8000bp).
    assert rows(store, "trunk_channel_concentration_by_site") == [
        ("North", 2, 2, 40, 8000, 40000),
        ("South", 1, 1, 10, 2000, 12000),
    ]
    assert alerts(store, "trunk_channel_concentration_by_site") == 1


def test_extension_coverage_and_owner_mix(store, seeder):
    north, south = site(seeder, "North"), site(seeder, "South")
    queue = seeder.seed("queue", name="Support")
    extension_at(store, seeder, "1001", "assigned", site=north["id"])
    extension_at(store, seeder, "1002", "available", site=north["id"])
    extension_at(store, seeder, "1003", "assigned", site=north["id"], queue=queue["id"])
    extension_at(store, seeder, "1004", "available", site=north["id"], agent=None)
    extension_at(store, seeder, "2001", "disabled", site=south["id"], queue=queue["id"])
    extension_at(store, seeder, "2002", "assigned", site=south["id"])
    extension_at(store, seeder, "3001", "available", agent=None)
    assert rows(store, "extension_assignment_coverage_by_site") == [
        ("North", 4, 2, 2, 0, 2, 1, 1, 5000),
        ("South", 2, 1, 0, 1, 1, 1, 0, 5000),
        ("no-site", 1, 0, 1, 0, 0, 0, 1, 0),
    ]
    assert alerts(store, "extension_assignment_coverage_by_site") == 2
    # Agent-owned 3 of 7 (4285bp); none and queue tie at 2 (2857bp).
    assert rows(store, "extension_owner_mix") == [
        ("agent", 3, 2, 1, 0, 4285, 0),
        ("none", 2, 0, 2, 0, 2857, 0),
        ("queue", 2, 1, 0, 1, 2857, 0),
    ]
    assert alerts(store, "extension_owner_mix") == 0


def test_agent_extension_load(store, seeder):
    north, south = site(seeder, "North"), site(seeder, "South")
    amy = active_agent(store, seeder, "amy")
    ben = named_agent(seeder, "ben")
    named_agent(seeder, "cid")  # holds nothing: excluded
    extension_at(store, seeder, "1001", "assigned", agent=amy["id"], site=north["id"])
    extension_at(store, seeder, "1002", "available", agent=amy["id"], site=south["id"])
    extension_at(store, seeder, "1003", "disabled", agent=amy["id"], site=north["id"])
    extension_at(store, seeder, "1004", "assigned", agent=ben["id"], site=north["id"])
    assert rows(store, "agent_extension_load") == [
        ("amy", "active", 3, 1, 1, 1, 2),
        ("ben", "applicant", 1, 1, 0, 0, 1),
    ]
    assert alerts(store, "agent_extension_load") == 1


def test_ivr_flow_node_shape(store, seeder):
    support = seeder.seed("queue", name="Support")
    sales = seeder.seed("queue", name="Sales")
    main = flow_at(store, seeder, "main", support, 2, "100", "live")
    for name, kind in (
        ("greet", "menu"),
        ("hours", "prompt"),
        ("agent", "transfer"),
        ("bye", "hangup"),
    ):
        node_at(store, seeder, main, name, kind)
    node_at(store, seeder, main, "old-menu", "menu", "retired")
    legacy = flow_at(store, seeder, "legacy", support, 1, "101", "retired")
    node_at(store, seeder, legacy, "menu", "menu")
    node_at(store, seeder, legacy, "mail", "voicemail")
    sales_flow = flow_at(store, seeder, "sales", sales, 1, "200", "testing")
    node_at(store, seeder, sales_flow, "menu", "menu")
    node_at(store, seeder, sales_flow, "pitch", "prompt")
    flow_at(store, seeder, "empty", sales, 1, "201", "draft")
    # Only the testing sales flow has active nodes but no terminal node.
    assert rows(store, "ivr_flow_node_shape") == [
        ("sales", 1, "testing", "Sales", 2, 0, 2, 1, 0, 1),
        ("main", 2, "live", "Support", 4, 1, 4, 1, 1, 0),
        ("legacy", 1, "retired", "Support", 2, 0, 2, 1, 1, 0),
        ("empty", 1, "draft", "Sales", 0, 0, 0, 0, 0, 0),
    ]
    assert alerts(store, "ivr_flow_node_shape") == 1


def test_ivr_kind_mix_by_flow_status(store, seeder):
    support = seeder.seed("queue", name="Support")
    sales = seeder.seed("queue", name="Sales")
    live = flow_at(store, seeder, "main", support, 1, "100", "live")
    node_at(store, seeder, live, "menu-a", "menu")
    node_at(store, seeder, live, "menu-b", "menu")
    node_at(store, seeder, live, "hours", "prompt")
    node_at(store, seeder, live, "bye", "hangup")
    node_at(store, seeder, live, "old", "transfer", "retired")  # excluded
    draft = flow_at(store, seeder, "sales", sales, 1, "200", "draft")
    node_at(store, seeder, draft, "menu", "menu")
    node_at(store, seeder, draft, "agent", "transfer")
    retired = flow_at(store, seeder, "legacy", support, 1, "101", "retired")
    node_at(store, seeder, retired, "mail", "voicemail")
    assert rows(store, "ivr_kind_mix_by_flow_status") == [
        ("draft", "menu", 1, 1, 5000),
        ("draft", "transfer", 1, 1, 5000),
        ("live", "menu", 2, 1, 5000),
        ("live", "hangup", 1, 1, 2500),
        ("live", "prompt", 1, 1, 2500),
        ("retired", "voicemail", 1, 1, 10000),
    ]
    assert alerts(store, "ivr_kind_mix_by_flow_status") == 1


def test_ivr_live_coverage_by_queue(store, seeder):
    support = seeder.seed("queue", name="Support")
    sales = seeder.seed("queue", name="Sales")
    seeder.seed("queue", name="Billing")  # no flows at all
    flow_at(store, seeder, "main", support, 1, "100", "live")
    flow_at(store, seeder, "main", support, 2, "100", "live")
    flow_at(store, seeder, "next", support, 1, "102", "draft")
    flow_at(store, seeder, "old", support, 1, "103", "retired")
    flow_at(store, seeder, "sales", sales, 1, "200", "testing")
    flow_at(store, seeder, "sales-next", sales, 1, "201", "draft")
    assert rows(store, "ivr_live_coverage_by_queue") == [
        ("Billing", 0, 0, 0, 0, 0, 0, 1),
        ("Sales", 2, 0, 2, 0, 0, 0, 1),
        ("Support", 4, 2, 1, 1, 1, 5000, 0),
    ]
    assert alerts(store, "ivr_live_coverage_by_queue") == 2
