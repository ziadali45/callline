"""Exact-figure scenarios for telephony and workforce operations."""

import pytest

from callline import analytics, records
from callline.reports import REPORTS
from callline.reports_engine import run_report
from callline.store import Store
from harness import ACTOR, Seeder, act, refuse_action, refused, run_json
from harness import move_record as move
from harness import walk_record as walk


def rows(result):
    return [tuple(row.values()) for row in result["rows"]]


def jrows(payload, *keys):  # CLI JSON sorts keys, so name the columns
    return [tuple(row[key] for key in keys) for row in payload["rows"]]


def recording(store, sd, queue, seconds, targets=(), **overrides):
    call = walk(
        store, "call", sd.seed("call", queue=queue["id"]), "ringing", "answered", "completed"
    )
    rec = sd.seed("recording", call=call["id"], duration_seconds=seconds, **overrides)
    return walk(store, "recording", rec, *targets)


def forecast(sd, queue, contacts, aht, date="2026-04-01", start="09:00"):
    return sd.seed(
        "forecast",
        queue=queue["id"],
        forecast_date=date,
        interval_start=start,
        expected_contacts=contacts,
        expected_aht_seconds=aht,
    )


def published(store, sd, queue, contacts, aht, **kwargs):
    return move(store, "forecast", forecast(sd, queue, contacts, aht, **kwargs), "published")


def snapshot(sd, queue, offered, answered, abandoned, wait=7):
    return sd.seed(
        "service_snapshot",
        queue=queue["id"],
        offered=offered,
        answered=answered,
        abandoned=abandoned,
        avg_wait_seconds=wait,
    )


def plan(sd, queue, date, required, planned, shrink):
    return sd.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date=date,
        required_agents=required,
        planned_agents=planned,
        shrinkage_pct=shrink,
    )


def confirmed(store, sd, agent, kind, minutes):
    event = sd.seed("adherence_event", agent=agent["id"], kind=kind, minutes=minutes)
    return walk(store, "adherence_event", event, "excused", "confirmed")


TW = sorted(n for n, s in REPORTS.items() if s.group in ("telephony", "workforce"))


@pytest.mark.parametrize("name", TW)
def test_reports_empty(store, name):
    # Base plus desk reports in both groups; exact count guards the catalogue.
    assert len(TW) == 64
    params = {
        p: "2026-06-01" if p in ("as_of", "on_date", "from_date") else 14
        for p in REPORTS[name].params
    }
    result = run_report(store, name, params)
    assert (result["rows"], result["row_count"], result["alerts"]) == ([], 0, 0)


# --- Telephony reports ---


def test_provider_cost_and_headroom(store, seeder):
    specs = [
        ("Alpha 1", "AlphaTel", 30, 12345),
        ("Alpha 2", "AlphaTel", 12, 7655),
        ("Beta 1", "BetaCom", 50, 9999),
        ("Alpha old", "AlphaTel", 99, 55500),
    ]
    site = seeder.seed("site", name="Headroom Site")
    trunks = [
        seeder.seed("trunk", name=n, provider=p, channels=c, monthly_cost=m, site=site["id"])
        for n, p, c, m in specs
    ]
    seeder.seed(
        "trunk",
        name="Beta pending",
        provider="BetaCom",
        channels=77,
        monthly_cost=111,
        site=site["id"],
    )
    for trunk in trunks:
        move(store, "trunk", trunk, "active")
    move(store, "trunk", trunks[3], "suspended")
    # Suspended/provisioning excluded; Alpha cost per channel beats Beta.
    assert rows(run_report(store, "provider_cost_per_channel", {})) == [
        ("AlphaTel", 2, 42, 20000, 476, 6666),
        ("BetaCom", 1, 50, 9999, 199, 3333),
    ]
    site_id = site["id"]
    for number in ("7201", "7202"):
        ext = seeder.seed("extension", number=number, site=site_id)
        move(store, "extension", ext, "assigned")
    seeder.seed("extension", number="7203", site=site_id)  # available: no channel used
    # Headroom is channels minus assigned extensions at the trunk's site.
    assert rows(run_report(store, "trunk_utilisation_headroom", {})) == [
        ("Alpha old", 99, 2, 97),
        ("Beta pending", 77, 2, 75),
        ("Beta 1", 50, 2, 48),
        ("Alpha 1", 30, 2, 28),
        ("Alpha 2", 12, 2, 10),
    ]


def test_extension_coverage_by_site(store, seeder):
    north = seeder.seed("site", name="North TW")
    south = seeder.seed("site", name="South TW")
    agent = seeder.seed("agent", name="Site Agent")
    number = 7100
    for site, count, targets in [
        (north, 4, ()),
        (south, 3, ()),
        (north, 2, ("assigned",)),
        (None, 1, ("assigned", "disabled")),
    ]:
        for _ in range(count):
            number += 1
            ext = seeder.seed(
                "extension",
                number=str(number),
                agent=agent["id"],
                site=site["id"] if site else None,
            )
            walk(store, "extension", ext, *targets)
    assert rows(run_report(store, "extension_assignment_coverage_by_site", {})) == [
        ("North TW", 6, 2, 4, 0, 6, 0, 0, 3333),
        ("South TW", 3, 0, 3, 0, 3, 0, 0, 0),
        ("no-site", 1, 0, 0, 1, 1, 0, 0, 0),
    ]


def test_ivr_flows_live_and_nodes(store, seeder):
    billing = seeder.seed("queue", name="Billing")
    sales = seeder.seed("queue", name="Sales")
    specs = [
        ("Billing main", billing, 3, "0800111", ("testing", "live")),
        ("Sales main", sales, 1, "0800222", ("testing", "live")),
        ("Draft flow", billing, 4, "0800333", ()),
        ("Old flow", billing, 2, "0800555", ("testing", "live", "retired")),
    ]
    flows = {}
    for name, queue, version, entry, targets in specs:
        flows[name] = seeder.seed(
            "ivr_flow", name=name, queue=queue["id"], version=version, entry_number=entry
        )
        walk(store, "ivr_flow", flows[name], *targets)
    assert rows(run_report(store, "ivr_flows_live", {})) == [
        ("Billing main", 3, "Billing", "0800111"),
        ("Sales main", 1, "Sales", "0800222"),
    ]
    main = flows["Billing main"]
    for name, kind in [
        ("root", "menu"),
        ("billing", "menu"),
        ("sales", "menu"),
        ("greeting", "prompt"),
        ("hours", "prompt"),
        ("agent", "transfer"),
    ]:
        seeder.seed("ivr_node", flow=main["id"], name=name, kind=kind)
    old = seeder.seed("ivr_node", flow=main["id"], name="old", kind="menu")
    move(store, "ivr_node", old, "retired")
    assert rows(run_report(store, "ivr_nodes_by_kind", {})) == [
        ("menu", 3),
        ("prompt", 2),
        ("transfer", 1),
    ]


def test_recording_reports(store, seeder):
    billing = seeder.seed("queue", name="Rec Billing")
    sales = seeder.seed("queue", name="Rec Sales")
    made = {"recorded_at": "2025-06-15T10:00:00+00:00"}
    past = recording(store, seeder, billing, 111, retention_until="2026-01-10", **made)
    reviewed = recording(
        store, seeder, billing, 333, ("reviewed",), retention_until="2026-01-05", **made
    )
    recording(store, seeder, billing, 44, ("legal_hold",), retention_until="2026-01-01", **made)
    recording(store, seeder, sales, 222, retention_until="2027-01-01", **made)
    assert rows(run_report(store, "recording_consent_by_status", {})) == [
        ("legal_hold", 1, 0, 1, 0, 2500, 44),
        ("reviewed", 1, 0, 1, 0, 2500, 333),
        ("stored", 2, 0, 2, 0, 5000, 333),
    ]
    assert rows(run_report(store, "recording_consent_coverage_by_queue", {})) == [
        ("Rec Billing", 3, 0, 3, 0, 488, 488),
        ("Rec Sales", 1, 0, 1, 0, 222, 222),
    ]
    result = run_report(store, "recordings_past_retention", {"as_of": "2026-02-01"})
    # Legal-hold and in-retention rows excluded; oldest retention first.
    assert rows(result) == [
        (reviewed["code"], "2026-01-05", 333),
        (past["code"], "2026-01-10", 111),
    ]
    assert result["alerts"] == 2
    on_day = run_report(store, "recordings_past_retention", {"as_of": "2026-01-10"})
    assert rows(on_day) == [(reviewed["code"], "2026-01-05", 333)]  # retention day not past
    specs = [
        ("Voice 90", "voice", 90, ("active",)),
        ("Voice 365", "voice", 365, ("active",)),
        ("Chat 30", "chat", 30, ("active",)),
        ("Voice draft", "voice", 999, ()),
        ("Chat old", "chat", 720, ("active", "superseded")),
    ]
    for name, category, days, targets in specs:
        policy = seeder.seed(
            "retention_policy",
            name=name,
            category=category,
            retain_days=days,
            legal_basis="consent",
        )
        walk(store, "retention_policy", policy, *targets)
    assert rows(run_report(store, "retention_policy_coverage", {})) == [
        ("chat", 2, 1, 0, 1, 30, 720, 375, 1, 5000),
        ("voice", 3, 2, 1, 0, 90, 999, 484, 1, 6666),
    ]


# --- Workforce reports ---


def test_forecast_reports(store, seeder):
    billing = seeder.seed("queue", name="Fc Billing")
    sales = seeder.seed("queue", name="Fc Sales")
    published(store, seeder, billing, 120, 300)
    published(store, seeder, billing, 80, 200, start="09:30")
    published(store, seeder, sales, 50, 180)
    forecast(seeder, billing, 999, 999, start="10:00")  # draft excluded everywhere
    move(store, "forecast", published(store, seeder, sales, 888, 888, start="10:00"), "superseded")
    assert rows(run_report(store, "forecast_by_queue", {})) == [
        ("Fc Billing", 200, 250.0),
        ("Fc Sales", 50, 180.0),
    ]
    inputs = run_report(store, "forecast_accuracy_inputs", {"on_date": "2026-04-01"})
    assert rows(inputs) == [("Fc Billing", 200), ("Fc Sales", 50)]
    assert rows(run_report(store, "forecast_accuracy_inputs", {"on_date": "2026-04-02"})) == []
    snapshot(seeder, billing, 100, 90, 10, wait=9)
    snapshot(seeder, billing, 140, 126, 14, wait=11)
    snapshot(seeder, sales, 40, 40, 0, wait=5)
    # Two forecasts x two snapshots fan out: expected 200x2, offered 240x2.
    assert rows(run_report(store, "forecast_variance", {})) == [
        ("Fc Billing", 400, 480),
        ("Fc Sales", 50, 40),
    ]
    levels = run_report(store, "service_levels", {})
    assert rows(levels) == [("Fc Billing", 240, 216, 24, 10.0), ("Fc Sales", 40, 40, 0, 5.0)]
    assert levels["alerts"] == 1


def test_staffing_gaps(store, seeder):
    specs = [
        ("Gap Billing", "2026-04-02", 10, 14, 20, ("approved",)),
        ("Gap Sales", "2026-04-02", 8, 8, 0, ("approved", "executed")),
        ("Gap Support", "2026-04-03", 5, 8, 10, ("approved",)),
    ]
    queues = {}
    for name, date, required, planned, shrink, targets in specs:
        queues[name] = seeder.seed("queue", name=name)
        draft = plan(seeder, queues[name], date, required, planned, shrink)
        walk(store, "staffing_plan", draft, *targets)
    plan(seeder, queues["Gap Billing"], "2026-04-04", 20, 2, 0)  # draft excluded
    assert rows(run_report(store, "staffing_gaps", {})) == [
        ("Gap Sales", "2026-04-02", 8, 8, 0),
        ("Gap Support", "2026-04-03", 5, 8, 3),
        ("Gap Billing", "2026-04-02", 10, 14, 4),
    ]


def test_adherence_reports(store, seeder):
    heavy = seeder.seed("agent", name="Heavy")
    light = seeder.seed("agent", name="Light")
    for kind, minutes in [("late_login", 70), ("late_login", 23), ("long_break", 55)]:
        confirmed(store, seeder, heavy, kind, minutes)
    confirmed(store, seeder, light, "long_break", 45)
    seeder.seed("adherence_event", agent=light["id"], kind="aux_overrun", minutes=99)
    excused = seeder.seed("adherence_event", agent=heavy["id"], kind="early_logout", minutes=88)
    move(store, "adherence_event", excused, "excused")
    by_kind = run_report(store, "adherence_excused_share_by_kind", {})
    assert rows(by_kind) == [
        ("long_break", 2, 0, 0, 2, 100, 0),
        ("late_login", 2, 0, 0, 2, 93, 0),
        ("aux_overrun", 1, 1, 0, 0, 0, 0),
        ("early_logout", 1, 0, 1, 0, 0, 10000),
    ]
    assert by_kind["alerts"] == 1
    by_agent = run_report(store, "adherence_kind_mix_by_agent", {})
    assert [(r["agent"], r["kind"], r["minutes"]) for r in by_agent["rows"]] == [
        ("Heavy", "late_login", 93),
        ("Heavy", "long_break", 55),
        ("Light", "long_break", 45),
    ]
    assert by_agent["alerts"] == 1


def test_aux_headroom_and_breaks_flagged(store, seeder):
    repeat = seeder.seed("agent", name="Repeat")
    single = seeder.seed("agent", name="Single")
    lunch = seeder.seed("aux_code", name="Lunch", category="meal", max_minutes=60, paid=True)
    comfort = seeder.seed("aux_code", name="Comfort", category="break", max_minutes=45)
    seeder.seed("aux_code", name="Training", category="work", max_minutes=120)
    entries = [
        (repeat, lunch, 31, ("closed", "flagged")),
        (repeat, lunch, 14, ("closed", "flagged")),
        (repeat, lunch, 15, ("closed",)),
        (single, comfort, 41, ("closed", "flagged")),
        (single, comfort, 12, ("closed",)),
        (single, comfort, 9, ()),
    ]
    for agent, aux, minutes, targets in entries:
        entry = seeder.seed("break_entry", agent=agent["id"], aux_code=aux["id"], minutes=minutes)
        walk(store, "break_entry", entry, *targets)
    assert rows(run_report(store, "aux_code_headroom_by_code", {})) == [
        ("Comfort", "break", 0, 45, 3, 62, 2066, 4592, 0),
        ("Lunch", "meal", 1, 60, 3, 60, 2000, 3333, 0),
        ("Training", "work", 0, 120, 0, 0, None, None, 0),
    ]
    flagged = run_report(store, "breaks_flagged", {})
    assert rows(flagged) == [("Repeat", 2, 45), ("Single", 1, 41)]
    assert flagged["alerts"] == 2


# --- Actions ---


def test_assign_and_disable_extension(store, seeder):
    queue = seeder.seed("queue", name="Ext Queue")
    site = seeder.seed("site")
    agent = walk(
        store,
        "agent",
        seeder.seed("agent", name="New Owner", site=site["id"]),
        "training",
        "active",
    )
    ext = seeder.seed("extension", number="7301", queue=queue["id"], site=site["id"])
    refuse_action(
        store,
        "bad_transition",
        "disable_extension",
        extension=ext["code"],
    )
    result = act(store, "assign_extension_site_check", extension=ext["code"], agent=agent["code"])
    assert result["extension"] == ext["code"] and result["number"] == "7301"
    updated = records.get_record(store, "extension", ext["code"])
    assert (updated["agent"], updated["queue"], updated["status"]) == (
        agent["id"],
        None,
        "assigned",
    )
    other = walk(
        store,
        "agent",
        seeder.seed("agent", name="Other Owner", site=site["id"]),
        "training",
        "active",
    )
    act(
        store, "assign_extension_site_check", extension=ext["code"], agent=other["code"]
    )  # reassign
    updated = records.get_record(store, "extension", ext["code"])
    assert (updated["agent"], updated["status"]) == (other["id"], "assigned")
    assert act(store, "disable_extension", extension=ext["code"]) == {"extension": ext["code"]}
    refuse_action(
        store,
        "bad_transition",
        "disable_extension",
        extension=ext["code"],
    )
    refuse_action(
        store,
        "extension_disabled",
        "assign_extension_site_check",
        extension=ext["code"],
        agent=agent["code"],
    )
    updated = records.get_record(store, "extension", ext["code"])
    assert (updated["agent"], updated["status"]) == (other["id"], "disabled")


def test_publish_forecast_and_unknown_records(store, seeder):
    queue = seeder.seed("queue", name="Publish Q")
    fc = forecast(seeder, queue, 321, 234, date="2026-06-02", start="08:00")
    assert act(store, "publish_forecast_supersede", forecast=fc["code"])["forecast"] == fc["code"]
    assert records.get_record(store, "forecast", fc["code"])["status"] == "published"
    refuse_action(
        store,
        "forecast_not_draft",
        "publish_forecast_supersede",
        forecast=fc["code"],
    )
    move(store, "forecast", fc, "superseded")
    refuse_action(
        store,
        "forecast_not_draft",
        "publish_forecast_supersede",
        forecast=fc["code"],
    )
    ext = seeder.seed("extension", number="7304", queue=queue["id"])
    refuse_action(
        store,
        "not_found",
        "assign_extension_site_check",
        extension=ext["code"],
        agent="AGT-9998",
    )
    refuse_action(
        store,
        "not_found",
        "disable_extension",
        extension="EXT-9999",
    )
    refuse_action(
        store,
        "not_found",
        "publish_forecast_supersede",
        forecast="FOR-9999",
    )
    updated = records.get_record(store, "extension", ext["code"])
    assert (updated["agent"], updated["queue"], updated["status"]) == (
        None,
        queue["id"],
        "available",
    )


# --- Validators ---


def test_extension_owner(store, seeder):
    agent = seeder.seed("agent", name="Owner Agent")
    queue = seeder.seed("queue", name="Owner Queue")
    refused(
        "extension_owner",
        seeder.seed,
        "extension",
        number="7401",
        agent=agent["id"],
        queue=queue["id"],
    )
    by_queue = seeder.seed("extension", number="7403", queue=queue["id"])
    assert (by_queue["agent"], by_queue["queue"]) == (None, queue["id"])
    unowned = seeder.seed("extension", number="7404", agent=None)
    refused("extension_owner", move, store, "extension", unowned, "assigned")
    records.update_record(store, "extension", unowned["code"], {"agent": agent["id"]}, ACTOR)
    assert move(store, "extension", unowned, "assigned")["status"] == "assigned"
    refused(
        "extension_owner",
        records.update_record,
        store,
        "extension",
        unowned["code"],
        {"agent": None},
        ACTOR,
    )  # clearing the only owner
    refused(
        "extension_owner",
        records.update_record,
        store,
        "extension",
        unowned["code"],
        {"queue": queue["id"]},
        ACTOR,
    )  # adding a second owner
    swapped = records.update_record(
        store, "extension", unowned["code"], {"agent": None, "queue": queue["id"]}, ACTOR
    )
    assert (swapped["agent"], swapped["queue"], swapped["status"]) == (
        None,
        queue["id"],
        "assigned",
    )


@pytest.mark.parametrize(
    ("until", "ok"), [("2026-03-09", False), ("2026-03-10", True), ("2026-03-11", True)]
)
def test_recording_retention(store, seeder, until, ok):
    queue = seeder.seed("queue", name=f"Retention {until}")
    if not ok:
        refused(
            "recording_retention",
            recording,
            store,
            seeder,
            queue,
            432,
            recorded_at="2026-03-10T23:30:00+00:00",
            retention_until=until,
        )
        return
    rec = recording(
        store, seeder, queue, 432, recorded_at="2026-03-10T23:30:00+00:00", retention_until=until
    )
    assert rec["retention_until"] == until
    if until == "2026-03-11":
        refused(
            "recording_retention",
            records.update_record,
            store,
            "recording",
            rec["code"],
            {"retention_until": "2026-03-09"},
            ACTOR,
        )
        walk(store, "recording", rec, "legal_hold")
        # Deletion is only reachable from legal hold; the validator refuses it there.
        refused("recording_retention", move, store, "recording", rec, "deleted")
        assert records.get_record(store, "recording", rec["code"])["status"] == "legal_hold"


@pytest.mark.parametrize(
    ("required", "planned", "shrink", "ok"),
    [
        (10, 12, 20, False),
        (10, 13, 20, True),
        (10, 10, 0, True),
        (10, 11, 10, False),
        (7, 10, 30, True),
        (7, 9, 30, False),
        (0, 0, 50, True),
    ],
)
def test_staffing_gap(store, seeder, required, planned, shrink, ok):
    # Effective cover is planned * (100 - shrink) // 100; a short draft is allowed.
    queue = seeder.seed("queue", name=f"Gap {required}-{planned}-{shrink}")
    draft = plan(seeder, queue, "2026-04-05", required, planned, shrink)
    assert draft["status"] == "draft"
    if not ok:
        error = refused("staffing_gap", move, store, "staffing_plan", draft, "approved")
        assert f"need {required}" in error.message
        assert records.get_record(store, "staffing_plan", draft["code"])["status"] == "draft"
        return
    assert move(store, "staffing_plan", draft, "approved")["status"] == "approved"
    if (required, planned) == (10, 13):
        refused(
            "staffing_gap",
            records.update_record,
            store,
            "staffing_plan",
            draft["code"],
            {"planned_agents": 12},
            ACTOR,
        )


@pytest.mark.parametrize(("minutes", "ok"), [(14, True), (15, True), (16, False)])
def test_break_limit(store, seeder, minutes, ok):
    agent = seeder.seed("agent", name=f"Break {minutes}")
    aux = seeder.seed("aux_code", name=f"Aux {minutes}", category="break", max_minutes=15)
    if not ok:
        error = refused(
            "break_limit",
            seeder.seed,
            "break_entry",
            agent=agent["id"],
            aux_code=aux["id"],
            minutes=minutes,
        )
        assert "15-minute" in error.message
        return
    entry = seeder.seed("break_entry", agent=agent["id"], aux_code=aux["id"], minutes=minutes)
    assert entry["minutes"] == minutes
    if minutes == 15:
        refused(
            "break_limit",
            records.update_record,
            store,
            "break_entry",
            entry["code"],
            {"minutes": 16},
            ACTOR,
        )
        smaller = seeder.seed("aux_code", name="Small Aux", category="break", max_minutes=10)
        refused(
            "break_limit",
            records.update_record,
            store,
            "break_entry",
            entry["code"],
            {"aux_code": smaller["id"]},
            ACTOR,
        )


@pytest.mark.parametrize(
    ("offered", "answered", "abandoned", "ok"),
    [
        (100, 90, 10, True),
        (100, 90, 11, False),
        (50, 0, 50, True),
        (50, 51, 0, False),
        (0, 0, 0, True),
        (80, 70, 5, True),
    ],
)
def test_snapshot_math(store, seeder, offered, answered, abandoned, ok):
    queue = seeder.seed("queue", name=f"Snap {offered}-{answered}-{abandoned}")
    if not ok:
        refused("snapshot_math", snapshot, seeder, queue, offered, answered, abandoned)
        return
    snap = snapshot(seeder, queue, offered, answered, abandoned)  # may be below offered
    assert snap["offered"] == offered
    if (offered, answered, abandoned) == (100, 90, 10):
        refused(
            "snapshot_math",
            records.update_record,
            store,
            "service_snapshot",
            snap["code"],
            {"abandoned": 11},
            ACTOR,
        )


# --- Lifecycle refusals ---


@pytest.mark.parametrize(
    ("entity", "targets", "bad"),
    [
        ("trunk", (), "decommissioned"),
        ("trunk", ("active",), "provisioning"),
        ("extension", (), "disabled"),
        ("extension", ("assigned", "disabled"), "available"),
        ("ivr_flow", (), "live"),
        ("ivr_flow", ("testing", "live", "retired"), "testing"),
        ("ivr_node", ("retired",), "active"),
        ("recording", (), "deleted"),
        ("retention_policy", (), "superseded"),
        ("forecast", (), "superseded"),
        ("staffing_plan", (), "executed"),
        ("adherence_event", (), "confirmed"),
        ("adherence_event", ("excused", "confirmed"), "excused"),
        ("aux_code", ("retired",), "active"),
        ("break_entry", (), "flagged"),
        ("break_entry", ("closed", "flagged"), "closed"),
        ("service_snapshot", ("reviewed",), "captured"),
    ],
)
def test_lifecycle_refusals(store, seeder, entity, targets, bad):
    record = seeder.seed(entity)
    current = walk(store, entity, record, *targets)
    refused("bad_transition", move, store, entity, current, bad)
    assert records.get_record(store, entity, record["code"])["status"] == current["status"]


# --- Analytics-adjacent figures from report rows ---


def test_report_figures_feed_analytics(store, seeder):
    queue = seeder.seed("queue", name="Analytics Q")
    published(store, seeder, queue, 240, 300, date="2026-08-03")
    snapshot(seeder, queue, 300, 261, 39, wait=15)
    row = run_report(store, "service_levels", {})["rows"][0]
    assert analytics.service_level(row["answered"], row["offered"]) == 87
    assert analytics.abandon_rate(row["abandoned"], row["offered"]) == 13
    variance = run_report(store, "forecast_variance", {})["rows"][0]
    assert (variance["expected"], variance["offered"]) == (240, 300)
    assert analytics.forecast_accuracy(variance["expected"], variance["offered"]) == 75
    assert analytics.traffic_erlangs(120, 300) == 20.0
    assert analytics.agents_for_service_level(120, 300, 80, 20) == 25
    assert analytics.service_level_erlang(120, 300, 25, 20) == 85
    move(store, "staffing_plan", plan(seeder, queue, "2026-08-04", 10, 14, 20), "approved")
    gap = run_report(store, "staffing_gaps", {})["rows"][0]
    assert (gap["gap"], analytics.shrinkage(gap["required_agents"], 20)) == (4, 13)
    assert gap["planned_agents"] == 13 + 1
    trunk = seeder.seed(
        "trunk", name="Analytics Trunk", provider="AlphaTel", channels=40, monthly_cost=20000
    )
    move(store, "trunk", trunk, "active")
    for seconds in (1500, 1200, 300):
        recording(store, seeder, queue, seconds)
    provider = run_report(store, "provider_cost_per_channel", {})["rows"][0]
    headroom = run_report(store, "trunk_utilisation_headroom", {})["rows"][0]
    assert headroom["headroom_channels"] == 40
    assert analytics.cost_per_contact(provider["monthly_cost_cents"], 3) == 6667
    stored = run_report(store, "recording_consent_by_status", {})["rows"][0]
    assert (stored["status"], stored["seconds"]) == ("stored", 3000)
    assert analytics.occupancy(stored["seconds"] - 300, 3600) == 75


# --- CLI leaves ---


def seed_cli_db(db_path, build):
    opened = Store.open(db_path)
    try:
        return build(opened, Seeder(opened))
    finally:
        opened.close()


def test_cli_extension_and_trunk_leaves(db_path, capsys):
    def cli_agent(s, sd):
        site = sd.seed("site")
        return walk(
            s, "agent", sd.seed("agent", name="CLI Agent", site=site["id"]), "training", "active"
        )

    agent = seed_cli_db(db_path, cli_agent)
    code, payload, _ = run_json(db_path, capsys, "extension", "add", "--number", "7601")
    assert (code, payload["number"], payload["status"]) == (0, "7601", "available")
    assert payload["code"].startswith("EXT-")
    ext = payload["code"]
    code, payload, _ = run_json(
        db_path,
        capsys,
        "action",
        "assign_extension_site_check",
        "--extension",
        ext,
        "--agent",
        agent["code"],
    )
    assert (
        code == 0
        and payload["result"]["extension"] == ext
        and payload["result"]["number"] == "7601"
    )
    code, payload, _ = run_json(db_path, capsys, "extension", "show", ext)
    assert (code, payload["agent"], payload["queue"], payload["status"]) == (
        0,
        agent["id"],
        None,
        "assigned",
    )
    code, payload, _ = run_json(db_path, capsys, "action", "disable_extension", "--extension", ext)
    assert (code, payload["result"]) == (0, {"extension": ext})
    code, payload, err = run_json(
        db_path, capsys, "action", "disable_extension", "--extension", ext
    )
    assert (code, payload) == (1, None)
    assert "bad_transition" in err
    code, payload, _ = run_json(db_path, capsys, "extension", "list", "--status", "disabled")
    assert (code, payload["total"], payload["rows"][0]["number"]) == (0, 1, "7601")
    code, payload, _ = run_json(
        db_path,
        capsys,
        "trunk",
        "add",
        "--name",
        "CLI Trunk",
        "--provider",
        "AlphaTel",
        "--channels",
        "24",
        "--monthly-cost",
        "199.99",
    )
    assert code == 0
    assert (
        payload["channels"],
        payload["monthly_cost"],
        payload["monthly_cost_display"],
        payload["status"],
    ) == (24, 19999, "199.99", "provisioning")
    code, payload, _ = run_json(db_path, capsys, "trunk", "transition", payload["code"], "active")
    assert (code, payload["status"]) == (0, "active")
    code, payload, _ = run_json(db_path, capsys, "report", "provider_cost_per_channel")
    assert code == 0
    assert jrows(payload, "provider", "active_trunks", "channels", "monthly_cost_cents") == [
        ("AlphaTel", 1, 24, 19999)
    ]


def test_cli_publish_forecast_accuracy_and_analyse(db_path, capsys):
    def build(store, seeder):
        queue = seeder.seed("queue", name="CLI Fc Queue")
        return forecast(seeder, queue, 432, 210, date="2026-09-01")["code"]

    fc = seed_cli_db(db_path, build)
    args = ("report", "forecast_accuracy_inputs", "--on-date", "2026-09-01")
    code, payload, _ = run_json(db_path, capsys, *args)
    assert (code, payload["rows"]) == (0, [])  # still draft
    code, payload, _ = run_json(
        db_path, capsys, "action", "publish_forecast_supersede", "--forecast", fc
    )
    assert code == 0 and payload["result"]["forecast"] == fc
    code, payload, _ = run_json(db_path, capsys, *args)
    assert code == 0
    assert jrows(payload, "queue", "forecast_contacts") == [("CLI Fc Queue", 432)]
    code, payload, _ = run_json(
        db_path,
        capsys,
        "analyse",
        "--contacts",
        "120",
        "--aht",
        "300",
        "--target-pct",
        "80",
        "--target-seconds",
        "20",
        "--shrinkage-pct",
        "30",
    )
    assert code == 0
    assert payload == {
        "contacts": 120,
        "aht_seconds": 300,
        "erlangs": 20.0,
        "agents": 25,
        "roster_with_shrinkage": 36,
        "predicted_service_level": 85,
    }


def test_cli_snapshot_refusal_staffing_and_retention(db_path, capsys):
    def build(store, seeder):
        queue = seeder.seed("queue", name="CLI Snap Queue")
        move(store, "staffing_plan", plan(seeder, queue, "2026-09-02", 6, 9, 10), "approved")
        rec = recording(
            store,
            seeder,
            queue,
            987,
            recorded_at="2025-01-15T10:00:00+00:00",
            retention_until="2026-01-15",
        )
        return queue["code"], rec["code"]

    queue_code, rec_code = seed_cli_db(db_path, build)
    add = (
        "service_snapshot",
        "add",
        "--queue",
        queue_code,
        "--captured-at",
        "2026-09-02T09:00:00+00:00",
        "--offered",
        "10",
        "--answered",
        "9",
        "--avg-wait-seconds",
        "5",
    )
    code, payload, err = run_json(db_path, capsys, *add, "--abandoned", "2")
    assert (code, payload) == (1, None)
    assert "snapshot_math" in err
    code, payload, _ = run_json(db_path, capsys, *add, "--abandoned", "1")
    assert (code, payload["offered"], payload["answered"], payload["abandoned"]) == (0, 10, 9, 1)
    code, payload, _ = run_json(db_path, capsys, "report", "staffing_gaps")
    assert code == 0
    assert jrows(payload, "queue", "plan_date", "required_agents", "planned_agents", "gap") == [
        ("CLI Snap Queue", "2026-09-02", 6, 9, 3)
    ]
    code, payload, _ = run_json(
        db_path, capsys, "report", "recordings_past_retention", "--as-of", "2026-01-16"
    )
    assert code == 1  # an alert row makes the answer partial
    assert payload["alerts"] == 1
    assert jrows(payload, "code", "retention_until", "duration_seconds") == [
        (rec_code, "2026-01-15", 987)
    ]
