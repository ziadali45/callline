"""Exact-figure scenarios for the scheduling-desk reports and actions.

One shared table-driven scenario seeds agents, queues, shifts, swaps,
absences, leave, overtime, and holidays around 2026-03-15. Reports
assert whole ordered rows (every column, named in the key string) and
alert counts; action refusals assert nothing changed. Ratios are
integer basis points and liability caps at the requested days.
"""

import callline.actions_scheduling_desk
import callline.reports_scheduling_desk
import callline.reports_scheduling_desk_load  # noqa: F401  (registers the desk)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    refuse_action,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-03-15"
REPORT_NAMES = [
    "swap_reciprocity_by_agent",
    "swap_pair_balance",
    "open_swap_lead_time_bands",
    "swap_outcome_rate_by_queue",
    "swap_cover_concentration",
    "absence_repeat_spells_by_agent",
    "absence_kind_mix_by_month",
    "absence_cluster_by_date",
    "absence_after_leave_by_agent",
    "absence_unverified_ageing_bands",
    "leave_liability_by_kind",
    "leave_liability_by_agent",
    "leave_start_lead_bands",
    "overtime_approval_backlog_by_agent",
    "overtime_approval_load_by_month",
    "overtime_rate_band_mix",
    "holiday_coverage_by_site",
    "holiday_shift_load_by_queue",
    "holiday_leave_collision",
]
ACTION_NAMES = [
    "approve_swap_with_fairness",
    "verify_absence_guard",
    "approve_overtime_within_load",
    "reject_leave_over_liability",
    "observe_holiday_guard",
]
PATHS = {
    ("shift", "completed"): ("in_progress", "completed"),
    ("shift_swap", "approved"): ("approved",),
    ("shift_swap", "completed"): ("approved", "completed"),
    ("shift_swap", "rejected"): ("rejected",),
    ("absence", "verified"): ("verified",),
    ("absence", "closed"): ("verified", "closed"),
    ("leave_request", "approved"): ("approved",),
    ("leave_request", "taken"): ("approved", "rejected", "taken"),
    ("leave_request", "rejected"): ("rejected",),
    ("overtime_request", "approved"): ("approved",),
    ("overtime_request", "worked"): ("approved", "rejected", "worked"),
    ("overtime_request", "rejected"): ("rejected",),
    ("holiday", "observed"): ("observed",),
}
# Each row ends with the status to walk the record to; agents and
# queues are named, shifts are referenced by their table index.
TABLES = [
    ("shift", "agent queue day start end", [
            ("Ada", "Alpha", "2026-03-10", "08", "16", "completed"),
            ("Ada", "Alpha", "2026-03-11", "08", "16", "completed"),
            ("Ben", "Beta", "2026-03-10", "08", "16", "completed"),
            ("Ada", "Alpha", "2026-03-13", "08", "16", "scheduled"),
            ("Cy", "Alpha", "2026-03-16", "08", "16", "scheduled"),
            ("Dee", "Beta", "2026-03-20", "08", "16", "scheduled"),
            ("Ben", "Beta", "2026-03-14", "08", "16", "scheduled"),
            ("Dee", "Alpha", "2026-03-12", "08", "16", "scheduled"),
            ("Cy", "Alpha", "2026-03-09", "08", "16", "completed"),
            ("Ben", "Beta", "2026-03-25", "08", "16", "scheduled"),
            ("Ada", "Alpha", "2026-03-17", "08", "16", "scheduled"),
            ("Ben", "Beta", "2026-03-17", "08", "12", "scheduled"),
            ("Cy", "Alpha", "2026-03-18", "08", "16", "scheduled"),
            ("Dee", "Beta", "2026-03-18", "08", "16", "scheduled"),
        ],
    ),
    ("shift_swap", "shift requester cover", [
            (0, "Ada", "Ben", "completed"),
            (1, "Ada", "Ben", "completed"),
            (2, "Ben", "Ada", "completed"),
            (3, "Ada", "Cy", "approved"),
            (4, "Cy", "Ben", "requested"),
            (5, "Dee", "Ben", "approved"),
            (6, "Ben", "Cy", "requested"),
            (7, "Dee", "Ada", "requested"),
            (8, "Cy", "Ada", "completed"),
            (9, "Ben", "Dee", "requested"),
        ],
    ),
    ("absence", "agent absence_date kind notified", [
            ("Ada", "2026-02-02", "sick", "2026-02-01", "verified"),
            ("Ada", "2026-02-16", "sick", "2026-02-16", "closed"),
            ("Ada", "2026-03-02", "unauthorised", None, "reported"),
            ("Ben", "2026-03-02", "sick", "2026-03-03", "verified"),
            ("Ben", "2026-03-03", "emergency", "2026-03-03", "reported"),
            ("Cy", "2026-03-02", "sick", None, "reported"),
            ("Cy", "2026-01-12", "other", "2026-01-12", "closed"),
            ("Dee", "2026-02-16", "unauthorised", "2026-02-17", "verified"),
        ],
    ),
    ("leave_request", "agent kind starts_on ends_on days", [
            ("Ada", "annual", "2026-01-26", "2026-01-30", 5, "taken"),
            ("Ada", "annual", "2026-03-23", "2026-03-27", 5, "approved"),
            ("Ben", "sick", "2026-02-23", "2026-02-25", 3, "approved"),
            ("Ben", "sick", "2026-03-13", "2026-03-16", 3, "approved"),
            ("Cy", "annual", "2026-02-16", "2026-02-20", 5, "approved"),
            ("Cy", "parental", "2026-04-06", "2026-04-17", 10, "approved"),
            ("Dee", "unpaid", "2026-03-30", "2026-04-03", 5, "requested"),
            ("Dee", "annual", "2026-03-16", "2026-03-18", 3, "requested"),
            ("Ben", "annual", "2026-03-17", "2026-03-18", 2, "approved"),
            ("Ada", "sick", "2026-03-02", "2026-03-03", 2, "rejected"),
            ("Cy", "annual", "2026-03-18", "2026-03-19", 2, "approved"),
            ("Dee", "annual", "2026-05-04", "2026-05-08", 5, "approved"),
        ],
    ),
    ("overtime_request", "agent work_date hours rate_multiplier_pct", [
            ("Ada", "2026-03-05", 4, 50, "approved"),
            ("Ada", "2026-03-20", 6, 50, "requested"),
            ("Ada", "2026-03-01", 2, 0, "worked"),
            ("Ben", "2026-03-10", 8, 100, "requested"),
            ("Ben", "2026-03-22", 4, 25, "requested"),
            ("Cy", "2026-02-18", 5, 50, "approved"),
            ("Cy", "2026-03-25", 3, 75, "requested"),
            ("Dee", "2026-03-08", 4, 0, "rejected"),
            ("Dee", "2026-04-02", 6, 25, "requested"),
            ("Ben", "2026-02-10", 4, 50, "worked"),
        ],
    ),
    ("holiday", "name holiday_date site paid", [
            ("Spring Day", "2026-03-17", "North Site", True, "declared"),
            ("Founders Day", "2026-03-18", "North Site", True, "declared"),
            ("Quiet Day", "2026-04-01", None, False, "declared"),
            ("Winter Day", "2026-03-01", "North Site", True, "observed"),
        ],
    ),
]


def agent(seeder, store, name, stage="active"):
    slug = name.lower()
    who = seeder.seed("agent", name=name, email=f"{slug}@desk.test", employee_no=f"D-{slug}")
    if stage in ("training", "active"):
        walk_record(store, "agent", who, "training")
    if stage == "active":
        walk_record(store, "agent", who, "active")
    return who


def put(store, seeder, entity, target, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS.get((entity, target), ())
    return walk_record(store, entity, record, *steps) if steps else record


def scenario(store, seeder):
    agents = {name: agent(seeder, store, name) for name in ("Ada", "Ben", "Cy", "Dee")}
    queues = {name: seeder.seed("queue", name=name) for name in ("Alpha", "Beta")}
    sites = {"North Site": seeder.seed("site", name="North Site")}
    seeded = {}
    for entity, keys, rows in TABLES:
        made = []
        for row in rows:
            values = dict(zip(keys.split(), row[:-1], strict=True))
            if entity == "shift":
                values["agent"] = agents[values["agent"]]["id"]
                values["queue"] = queues[values["queue"]]["id"]
                day, start, end = values.pop("day"), values.pop("start"), values.pop("end")
                values["starts_at"] = f"{day}T{start}:00:00+00:00"
                values["ends_at"] = f"{day}T{end}:00:00+00:00"
                values["planned_break_minutes"] = 30
            elif entity == "shift_swap":
                values["shift"] = seeded["shift"][values["shift"]]["id"]
                values["requester"] = agents[values["requester"]]["id"]
                values["cover"] = agents[values["cover"]]["id"]
            elif entity == "absence":
                values["agent"] = agents[values["agent"]]["id"]
                notified = values.pop("notified")
                if notified is not None:
                    values["notified_at"] = f"{notified}T07:30:00+00:00"
            elif entity in ("leave_request", "overtime_request"):
                values["agent"] = agents[values["agent"]]["id"]
                if entity == "overtime_request":
                    values["reason"] = "desk cover"
            elif entity == "holiday":
                site = values.pop("site")
                if site is not None:
                    values["site"] = sites[site]["id"]
            made.append(put(store, seeder, entity, row[-1], **values))
        seeded[entity] = made
    return seeded


# --- registration ------------------------------------------------------------


def test_scheduling_desk_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "scheduling")
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    banded = {
        "open_swap_lead_time_bands": (
            "band open_swaps requesters covers queues share_bp past_due",
            [("past", 0, 0, 0, 0, 0, 0), ("0-1", 0, 0, 0, 0, 0, 0),
             ("2-7", 0, 0, 0, 0, 0, 0), ("8+", 0, 0, 0, 0, 0, 0)],
        ),
        "absence_unverified_ageing_bands": (
            "band reported agents unauthorised share_bp overdue_unverified",
            [("0-7", 0, 0, 0, 0, 0), ("8-14", 0, 0, 0, 0, 0),
             ("15-30", 0, 0, 0, 0, 0), ("31+", 0, 0, 0, 0, 0)],
        ),
        "leave_start_lead_bands": (
            "band requests days agents approved pending share_bp",
            [("past", 0, 0, 0, 0, 0, 0), ("0-7", 0, 0, 0, 0, 0, 0),
             ("8-30", 0, 0, 0, 0, 0, 0), ("31+", 0, 0, 0, 0, 0, 0)],
        ),
        "overtime_rate_band_mix": (
            "band requests hours approved_worked_hours pending_hours premium_points share_bp",
            [("0", 0, 0, 0, 0, 0, 0), ("1-25", 0, 0, 0, 0, 0, 0),
             ("26-50", 0, 0, 0, 0, 0, 0), ("51+", 0, 0, 0, 0, 0, 0)],
        ),
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded)


# --- swap reports ------------------------------------------------------------


def test_swap_fairness_reports_exact(store, seeder):
    scenario(store, seeder)
    recip = report_result(store, "swap_reciprocity_by_agent")
    assert recip["alerts"] == 1
    keys = "agent requests requests_completed covers covers_completed net_covers reciprocity_bp"
    assert row_tuples(recip, keys) == [
        ("Ben", 3, 1, 4, 2, 1, 5000),
        ("Ada", 3, 2, 3, 2, 0, 10000),
        ("Dee", 2, 0, 1, 0, 0, 0),
        ("Cy", 2, 1, 2, 0, -1, 0),
    ]
    pairs = report_result(store, "swap_pair_balance")
    assert pairs["alerts"] == 6
    keys = "requester cover swaps completed rejected open_swaps reverse_completed balance"
    assert row_tuples(pairs, keys) == [
        ("Ada", "Ben", 2, 2, 0, 0, 1, 1),
        ("Cy", "Ada", 1, 1, 0, 0, 0, 1),
        ("Ben", "Cy", 1, 0, 0, 1, 0, 0),
        ("Ben", "Dee", 1, 0, 0, 1, 0, 0),
        ("Cy", "Ben", 1, 0, 0, 1, 0, 0),
        ("Dee", "Ada", 1, 0, 0, 1, 0, 0),
        ("Dee", "Ben", 1, 0, 0, 1, 0, 0),
        ("Ada", "Cy", 1, 0, 0, 1, 1, -1),
        ("Ben", "Ada", 1, 1, 0, 0, 2, -1),
    ]
    lead = report_result(store, "open_swap_lead_time_bands", as_of=AS_OF)
    assert lead["alerts"] == 1
    keys = "band open_swaps requesters covers queues share_bp past_due"
    assert row_tuples(lead, keys) == [
        ("past", 3, 3, 2, 2, 5000, 3),
        ("0-1", 1, 1, 1, 1, 1666, 0),
        ("2-7", 1, 1, 1, 1, 1666, 0),
        ("8+", 1, 1, 1, 1, 1666, 0),
    ]
    outcome = report_result(store, "swap_outcome_rate_by_queue")
    assert outcome["alerts"] == 2
    keys = "queue swaps completed open_swaps completion_bp"
    assert row_tuples(outcome, keys) == [
        ("Beta", 4, 1, 3, 2500),
        ("Alpha", 6, 3, 3, 5000),
    ]
    concentration = report_result(store, "swap_cover_concentration")
    assert concentration["alerts"] == 2
    keys = "cover covers completed open_covers requesters queues share_bp"
    assert row_tuples(concentration, keys) == [
        ("Ada", 3, 2, 1, 3, 2, 5000),
        ("Ben", 4, 2, 2, 3, 2, 5000),
        ("Cy", 2, 0, 2, 2, 2, 0),
        ("Dee", 1, 0, 1, 1, 1, 0),
    ]
