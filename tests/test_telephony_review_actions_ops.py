"""Telephony review action tests: exact results and refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_telephony(store, seeder):
    north = seeder.seed("site", name="North", capacity_seats=50)
    south = seeder.seed("site", name="South", capacity_seats=20)
    busy = seeder.seed(
        "trunk",
        name="North Backup",
        provider="telco-b",
        channels=10,
        monthly_cost=40000,
        site=north["id"],
    )
    quiet = seeder.seed(
        "trunk",
        name="South Backup",
        provider="telco-b",
        channels=10,
        monthly_cost=40000,
        site=south["id"],
    )
    for trunk in (busy, quiet):
        move_record(store, "trunk", trunk, "active")
        move_record(store, "trunk", trunk, "suspended")
    agent = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    extension = seeder.seed("extension", number="1001", agent=agent["id"], site=north["id"])
    move_record(store, "extension", extension, "assigned")
    queue = seeder.seed("queue", name="Support", channel="voice")
    disposition = seeder.seed("disposition", name="Resolved", category="support")
    call = seeder.seed(
        "call",
        queue=queue["id"],
        agent=agent["id"],
        disposition=disposition["id"],
        talk_seconds=240,
    )
    old = seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=120,
        recorded_at="2025-01-14T10:00:00+00:00",
        retention_until="2026-01-10",
        consent=True,
    )
    live = seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=120,
        recorded_at="2026-01-14T10:00:00+00:00",
        retention_until="2027-01-10",
        consent=True,
    )
    for recording in (old, live):
        move_record(store, "recording", recording, "reviewed")
    return busy, quiet, old, live


def test_decommission_trunk_review_guard(store, seeder):
    busy, quiet, _old, _live = seed_telephony(store, seeder)
    refuse_action(
        store,
        "trunk_extensions_assigned",
        "decommission_trunk_review_guard",
        trunk=busy["code"],
        reason="provider contract ended",
    )
    result = act(
        store,
        "decommission_trunk_review_guard",
        trunk=quiet["code"],
        reason="provider contract ended",
    )
    exact(result, trunk=quiet["code"], status="decommissioned", assigned_extensions=0)
    assert status_of(store, "trunk", quiet["code"]) == "decommissioned"


def test_delete_recording_review_guard(store, seeder):
    _busy, _quiet, old, live = seed_telephony(store, seeder)
    refuse_action(
        store,
        "recording_retention_live",
        "delete_recording_review_guard",
        recording=live["code"],
        as_of="2026-01-15",
        reason="retention period elapsed",
    )
    result = act(
        store,
        "delete_recording_review_guard",
        recording=old["code"],
        as_of="2026-01-15",
        reason="retention period elapsed",
    )
    exact(result, recording=old["code"], status="deleted", retention_until="2026-01-10")
