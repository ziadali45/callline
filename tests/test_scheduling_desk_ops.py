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
    (
        "shift",
        "agent queue day start end",
        [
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
    (
        "shift_swap",
        "shift requester cover",
        [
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
    (
        "absence",
        "agent absence_date kind notified",
        [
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
    (
        "leave_request",
        "agent kind starts_on ends_on days",
        [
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
    (
        "overtime_request",
        "agent work_date hours rate_multiplier_pct",
        [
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
    (
        "holiday",
        "name holiday_date site paid",
        [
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
            [
                ("past", 0, 0, 0, 0, 0, 0),
                ("0-1", 0, 0, 0, 0, 0, 0),
                ("2-7", 0, 0, 0, 0, 0, 0),
                ("8+", 0, 0, 0, 0, 0, 0),
            ],
        ),
        "absence_unverified_ageing_bands": (
            "band reported agents unauthorised share_bp overdue_unverified",
            [
                ("0-7", 0, 0, 0, 0, 0),
                ("8-14", 0, 0, 0, 0, 0),
                ("15-30", 0, 0, 0, 0, 0),
                ("31+", 0, 0, 0, 0, 0),
            ],
        ),
        "leave_start_lead_bands": (
            "band requests days agents approved pending share_bp",
            [
                ("past", 0, 0, 0, 0, 0, 0),
                ("0-7", 0, 0, 0, 0, 0, 0),
                ("8-30", 0, 0, 0, 0, 0, 0),
                ("31+", 0, 0, 0, 0, 0, 0),
            ],
        ),
        "overtime_rate_band_mix": (
            "band requests hours approved_worked_hours pending_hours premium_points share_bp",
            [
                ("0", 0, 0, 0, 0, 0, 0),
                ("1-25", 0, 0, 0, 0, 0, 0),
                ("26-50", 0, 0, 0, 0, 0, 0),
                ("51+", 0, 0, 0, 0, 0, 0),
            ],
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


# --- absence reports ---------------------------------------------------------


def test_absence_pattern_reports_exact(store, seeder):
    scenario(store, seeder)
    spells = report_result(store, "absence_repeat_spells_by_agent")
    assert spells["alerts"] == 1
    keys = "agent absences kinds sick unauthorised first_date last_date span_days"
    assert row_tuples(spells, keys + " density_bp still_reported") == [
        ("Ada", 3, 2, 2, 1, "2026-02-02", "2026-03-02", 28, 1034, 1),
        ("Ben", 2, 2, 1, 0, "2026-03-02", "2026-03-03", 1, 10000, 1),
        ("Cy", 2, 2, 1, 0, "2026-01-12", "2026-03-02", 49, 400, 1),
        ("Dee", 1, 1, 0, 1, "2026-02-16", "2026-02-16", 0, 10000, 0),
    ]
    mix = report_result(store, "absence_kind_mix_by_month")
    assert mix["alerts"] == 1
    keys = "month absences agents sick unauthorised emergency other unauthorised_bp"
    assert row_tuples(mix, keys) == [
        ("2026-01", 1, 1, 0, 0, 0, 1, 0),
        ("2026-02", 3, 2, 2, 1, 0, 0, 3333),
        ("2026-03", 4, 3, 2, 1, 1, 0, 2500),
    ]
    cluster = report_result(store, "absence_cluster_by_date")
    assert cluster["alerts"] == 1
    keys = "absence_date absences agents kinds sick unauthorised share_bp"
    assert row_tuples(cluster, keys) == [
        ("2026-03-02", 3, 3, 2, 2, 1, 3750),
        ("2026-02-16", 2, 2, 2, 1, 1, 2500),
    ]
    after = report_result(store, "absence_after_leave_by_agent")
    assert after["alerts"] == 1
    assert row_tuples(after, "agent absences after_leave_7d after_bp") == [
        ("Ben", 2, 2, 10000),
        ("Ada", 3, 1, 3333),
        ("Cy", 2, 0, 0),
        ("Dee", 1, 0, 0),
    ]
    ageing = report_result(store, "absence_unverified_ageing_bands", as_of=AS_OF)
    assert ageing["alerts"] == 1
    keys = "band reported agents unauthorised share_bp overdue_unverified"
    assert row_tuples(ageing, keys) == [
        ("0-7", 0, 0, 0, 0, 0),
        ("8-14", 3, 3, 1, 10000, 3),
        ("15-30", 0, 0, 0, 0, 0),
        ("31+", 0, 0, 0, 0, 0),
    ]


# --- leave reports -----------------------------------------------------------


def test_leave_liability_reports_exact(store, seeder):
    scenario(store, seeder)
    by_kind = report_result(store, "leave_liability_by_kind", as_of=AS_OF)
    assert by_kind["alerts"] == 1
    keys = "kind requests agents days_total liability_days pending_requests pending_days"
    assert row_tuples(by_kind, keys + " liability_bp") == [
        ("annual", 4, 4, 14, 14, 1, 3, 10000),
        ("parental", 1, 1, 10, 10, 0, 0, 10000),
        ("sick", 1, 1, 3, 2, 0, 0, 6666),
        ("unpaid", 0, 0, 0, 0, 1, 5, 0),
    ]
    by_agent = report_result(store, "leave_liability_by_agent", as_of=AS_OF)
    assert by_agent["alerts"] == 1
    keys = "agent requests kinds days_total liability_days next_start pending_requests"
    assert row_tuples(by_agent, keys + " pending_days") == [
        ("Cy", 2, 2, 12, 12, "2026-03-18", 0, 0),
        ("Ada", 1, 1, 5, 5, "2026-03-23", 0, 0),
        ("Dee", 1, 1, 5, 5, "2026-05-04", 2, 8),
        ("Ben", 2, 2, 5, 4, "2026-03-13", 0, 0),
    ]
    lead = report_result(store, "leave_start_lead_bands", as_of=AS_OF)
    assert lead["alerts"] == 2
    assert row_tuples(lead, "band requests days agents approved pending share_bp") == [
        ("past", 3, 11, 2, 3, 0, 3000),
        ("0-7", 3, 7, 3, 2, 1, 3000),
        ("8-30", 3, 20, 3, 2, 1, 3000),
        ("31+", 1, 5, 1, 1, 0, 1000),
    ]


# --- overtime reports --------------------------------------------------------


def test_overtime_approval_load_reports_exact(store, seeder):
    scenario(store, seeder)
    backlog = report_result(store, "overtime_approval_backlog_by_agent", as_of=AS_OF)
    assert backlog["alerts"] == 1
    keys = "agent pending_requests pending_hours premium_points oldest_work_date"
    assert row_tuples(backlog, keys + " overdue_pending avg_rate_pct") == [
        ("Ben", 2, 12, 900, "2026-03-10", 1, 62),
        ("Ada", 1, 6, 300, "2026-03-20", 0, 50),
        ("Dee", 1, 6, 150, "2026-04-02", 0, 25),
        ("Cy", 1, 3, 225, "2026-03-25", 0, 75),
    ]
    load = report_result(store, "overtime_approval_load_by_month")
    assert load["alerts"] == 1
    keys = "month requests pending_requests pending_hours approved_hours worked_hours"
    assert row_tuples(load, keys + " rejected_hours approval_bp") == [
        ("2026-02", 2, 0, 0, 5, 4, 0, 10000),
        ("2026-03", 7, 4, 21, 4, 2, 4, 6666),
        ("2026-04", 1, 1, 6, 0, 0, 0, 0),
    ]
    bands = report_result(store, "overtime_rate_band_mix")
    assert bands["alerts"] == 1
    keys = "band requests hours approved_worked_hours pending_hours premium_points share_bp"
    assert row_tuples(bands, keys) == [
        ("0", 2, 6, 2, 0, 0, 1304),
        ("1-25", 2, 10, 0, 10, 250, 2173),
        ("26-50", 4, 19, 13, 6, 950, 4130),
        ("51+", 2, 11, 0, 11, 1025, 2391),
    ]


# --- holiday reports ---------------------------------------------------------


def test_holiday_coverage_reports_exact(store, seeder):
    scenario(store, seeder)
    coverage = report_result(store, "holiday_coverage_by_site", as_of=AS_OF)
    assert coverage["alerts"] == 2
    keys = "site holidays paid declared observed upcoming shifts shift_agents queues uncovered"
    assert row_tuples(coverage, keys) == [
        ("North Site", 3, 3, 2, 1, 2, 4, 4, 2, 1),
        ("all_sites", 1, 0, 1, 0, 1, 0, 0, 0, 1),
    ]
    load = report_result(store, "holiday_shift_load_by_queue")
    assert load["alerts"] == 2
    keys = "queue holiday_shifts agents minutes paid_holiday_shifts share_bp"
    assert row_tuples(load, keys) == [
        ("Alpha", 2, 2, 960, 2, 5000),
        ("Beta", 2, 2, 720, 2, 5000),
    ]
    collision = report_result(store, "holiday_leave_collision", as_of=AS_OF)
    assert collision["alerts"] == 1
    keys = "holiday holiday_date paid status agents_on_leave shifts coverage_gap at_risk"
    assert row_tuples(collision, keys) == [
        ("Spring Day", "2026-03-17", 1, "declared", 1, 2, 1, 0),
        ("Founders Day", "2026-03-18", 1, "declared", 2, 2, 0, 1),
        ("Quiet Day", "2026-04-01", 0, "declared", 0, 0, 0, 0),
    ]


# --- action helpers ----------------------------------------------------------


def shift_on(seeder, store, who, queue, day, status="scheduled"):
    record = seeder.seed(
        "shift",
        agent=who["id"],
        queue=queue["id"],
        starts_at=f"{day}T08:00:00+00:00",
        ends_at=f"{day}T16:00:00+00:00",
        planned_break_minutes=30,
    )
    return _walk(store, "shift", record, status)


def _walk(store, entity, record, status):
    steps = PATHS.get((entity, status), ())
    return walk_record(store, entity, record, *steps) if steps else record


def swap_on(seeder, store, shift, requester, cover, status="requested"):
    record = seeder.seed(
        "shift_swap", shift=shift["id"], requester=requester["id"], cover=cover["id"]
    )
    return _walk(store, "shift_swap", record, status)


def absence_on(seeder, store, who, day, kind="sick", notified=None, status="reported"):
    values = {"agent": who["id"], "absence_date": day, "kind": kind}
    if notified is not None:
        values["notified_at"] = f"{notified}T07:30:00+00:00"
    return _walk(store, "absence", seeder.seed("absence", **values), status)


def leave_on(seeder, store, who, kind, starts, ends, days, status="requested"):
    record = seeder.seed(
        "leave_request", agent=who["id"], kind=kind, starts_on=starts, ends_on=ends, days=days
    )
    return _walk(store, "leave_request", record, status)


def overtime_on(seeder, store, who, day, hours, rate=50, status="requested"):
    record = seeder.seed(
        "overtime_request",
        agent=who["id"],
        work_date=day,
        hours=hours,
        rate_multiplier_pct=rate,
        reason="desk cover",
    )
    return _walk(store, "overtime_request", record, status)


# --- actions: swap and absence -----------------------------------------------


def test_approve_swap_with_fairness_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Fair Q")
    ada, ben, cy, dee, fay = (agent(seeder, store, n) for n in ("Ada", "Ben", "Cy", "Dee", "Fay"))
    eve = agent(seeder, store, "Eve", stage="applicant")
    done_a = swap_on(
        seeder, store, shift_on(seeder, store, ada, queue, "2026-06-01"), ada, ben, "completed"
    )
    swap_on(seeder, store, shift_on(seeder, store, cy, queue, "2026-06-02"), cy, ben, "completed")
    target_shift = shift_on(seeder, store, dee, queue, "2026-06-10")
    target = swap_on(seeder, store, target_shift, dee, ben)
    stale = swap_on(seeder, store, shift_on(seeder, store, ada, queue, "2026-06-17"), dee, ben)
    finished = swap_on(
        seeder, store, shift_on(seeder, store, fay, queue, "2026-06-11", "completed"), fay, cy
    )
    inactive = swap_on(seeder, store, shift_on(seeder, store, dee, queue, "2026-06-12"), dee, eve)
    shift_on(seeder, store, ben, queue, "2026-06-13")
    overlap = swap_on(seeder, store, shift_on(seeder, store, fay, queue, "2026-06-13"), fay, ben)
    leave_on(seeder, store, cy, "annual", "2026-06-14", "2026-06-15", 2, "approved")
    on_leave = swap_on(seeder, store, shift_on(seeder, store, dee, queue, "2026-06-14"), dee, cy)
    absence_on(seeder, store, fay, "2026-06-16")
    absent = swap_on(seeder, store, shift_on(seeder, store, dee, queue, "2026-06-16"), dee, fay)
    cases = [
        ("swap_reason_short", target, 3, "short"),
        ("swap_not_requested", done_a, 3, "fair cover please"),
        ("out_of_range", target, 100, "fair cover please"),
        ("swap_stale", stale, 3, "fair cover please"),
        ("swap_shift_not_scheduled", finished, 3, "fair cover please"),
        ("cover_not_active", inactive, 3, "fair cover please"),
        ("cover_overlapping_shift", overlap, 3, "fair cover please"),
        ("cover_on_leave", on_leave, 3, "fair cover please"),
        ("cover_absent", absent, 3, "fair cover please"),
        ("swap_cover_overloaded", target, 2, "fair cover please"),
    ]
    for code, swap, cap, reason in cases:
        refuse_action(
            store,
            code,
            "approve_swap_with_fairness",
            swap=swap["code"],
            max_net_covers=cap,
            reason=reason,
        )
        expected = "completed" if swap is done_a else "requested"
        assert status_of(store, "shift_swap", swap["code"]) == expected
    result = act(
        store,
        "approve_swap_with_fairness",
        swap=target["code"],
        max_net_covers=3,
        reason="fair cover please",
    )
    assert result == {
        "swap": target["code"],
        "shift": target_shift["code"],
        "requester": dee["code"],
        "cover": ben["code"],
        "status": "approved",
        "cover_net_before": 2,
        "max_net_covers": 3,
    }
    assert status_of(store, "shift_swap", target["code"]) == "approved"


def test_verify_absence_guard_and_refusals(store, seeder):
    ada, ben, cy, dee, fay, gus = (
        agent(seeder, store, n) for n in ("Ada", "Ben", "Cy", "Dee", "Fay", "Gus")
    )
    target = absence_on(seeder, store, ada, "2026-06-01", notified="2026-05-31")
    verified = absence_on(
        seeder, store, ben, "2026-06-01", notified="2026-06-01", status="verified"
    )
    future = absence_on(seeder, store, cy, "2026-06-10", notified="2026-06-09")
    unnotified = absence_on(seeder, store, dee, "2026-06-01")
    duplicate = absence_on(seeder, store, fay, "2026-06-01", notified="2026-06-01")
    absence_on(seeder, store, fay, "2026-06-01", "emergency", notified="2026-06-01")
    leave_on(seeder, store, gus, "annual", "2026-06-01", "2026-06-02", 2, "approved")
    on_leave = absence_on(seeder, store, gus, "2026-06-01", notified="2026-06-01")
    cases = [
        ("absence_reason_short", target, "short"),
        ("absence_not_reported", verified, "evidence checked"),
        ("absence_in_future", future, "evidence checked"),
        ("absence_unnotified", unnotified, "evidence checked"),
        ("absence_duplicate", duplicate, "evidence checked"),
        ("absence_on_leave", on_leave, "evidence checked"),
    ]
    for code, absence, reason in cases:
        refuse_action(
            store,
            code,
            "verify_absence_guard",
            absence=absence["code"],
            as_of="2026-06-02",
            reason=reason,
        )
        expected = "verified" if absence is verified else "reported"
        assert status_of(store, "absence", absence["code"]) == expected
    result = act(
        store,
        "verify_absence_guard",
        absence=target["code"],
        as_of="2026-06-02",
        reason="evidence checked",
    )
    assert result == {
        "absence": target["code"],
        "agent": ada["code"],
        "kind": "sick",
        "status": "verified",
        "notice_lag_days": -1,
    }


# --- actions: overtime and leave ---------------------------------------------


def test_approve_overtime_within_load_and_refusals(store, seeder):
    ada, ben, cy, dee, fay = (agent(seeder, store, n) for n in ("Ada", "Ben", "Cy", "Dee", "Fay"))
    eve = agent(seeder, store, "Eve", stage="applicant")
    approved = overtime_on(seeder, store, ada, "2026-06-03", 4, status="approved")
    target = overtime_on(seeder, store, ada, "2026-06-20", 6)
    past = overtime_on(seeder, store, ben, "2026-06-10", 2)
    pricey = overtime_on(seeder, store, cy, "2026-06-20", 2, rate=100)
    inactive = overtime_on(seeder, store, eve, "2026-06-20", 2)
    absence_on(seeder, store, dee, "2026-06-20")
    absent = overtime_on(seeder, store, dee, "2026-06-20", 2)
    leave_on(seeder, store, fay, "annual", "2026-06-19", "2026-06-21", 3, "approved")
    on_leave = overtime_on(seeder, store, fay, "2026-06-20", 2)
    cases = [
        ("overtime_reason_short", target, 10, "short"),
        ("overtime_not_requested", approved, 10, "load checked"),
        ("out_of_range", target, 0, "load checked"),
        ("overtime_in_past", past, 10, "load checked"),
        ("overtime_rate_excessive", pricey, 10, "load checked"),
        ("overtime_agent_not_active", inactive, 10, "load checked"),
        ("overtime_agent_absent", absent, 10, "load checked"),
        ("overtime_on_leave", on_leave, 10, "load checked"),
        ("overtime_cap_exceeded", target, 9, "load checked"),
    ]
    for code, request, cap, reason in cases:
        refuse_action(
            store,
            code,
            "approve_overtime_within_load",
            request=request["code"],
            as_of="2026-06-15",
            cap_hours=cap,
            reason=reason,
        )
        expected = "approved" if request is approved else "requested"
        assert status_of(store, "overtime_request", request["code"]) == expected
    result = act(
        store,
        "approve_overtime_within_load",
        request=target["code"],
        as_of="2026-06-15",
        cap_hours=10,
        reason="load checked",
    )
    assert result == {
        "request": target["code"],
        "agent": ada["code"],
        "hours": 6,
        "month": "2026-06",
        "approved_before": 4,
        "remaining_after": 0,
        "status": "approved",
    }


def test_reject_leave_over_liability_and_refusals(store, seeder):
    ada = agent(seeder, store, "Ada")
    used = leave_on(seeder, store, ada, "annual", "2026-01-05", "2026-01-16", 10, "approved")
    target = leave_on(seeder, store, ada, "annual", "2026-07-06", "2026-07-10", 5)
    cases = [
        ("leave_reason_short", target, 14, "short"),
        ("leave_not_requested", used, 14, "allowance checked"),
        ("out_of_range", target, 0, "allowance checked"),
        ("leave_within_allowance", target, 15, "allowance checked"),
    ]
    for code, leave, allowance, reason in cases:
        refuse_action(
            store,
            code,
            "reject_leave_over_liability",
            leave=leave["code"],
            allowance_days=allowance,
            reason=reason,
        )
        expected = "approved" if leave is used else "requested"
        assert status_of(store, "leave_request", leave["code"]) == expected
    result = act(
        store,
        "reject_leave_over_liability",
        leave=target["code"],
        allowance_days=14,
        reason="allowance checked",
    )
    assert result == {
        "leave": target["code"],
        "kind": "annual",
        "days": 5,
        "used_before": 10,
        "allowance_days": 14,
        "excess_days": 1,
        "status": "rejected",
    }


# --- actions: holiday --------------------------------------------------------


def test_observe_holiday_guard_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Holiday Q")
    site = seeder.seed("site", name="North Site")
    ada, ben, cy = (agent(seeder, store, n) for n in ("Ada", "Ben", "Cy"))
    spring = seeder.seed(
        "holiday", name="Spring Day", holiday_date="2026-06-01", site=site["id"], paid=True
    )
    shift_on(seeder, store, ada, queue, "2026-06-01")
    shift_on(seeder, store, ben, queue, "2026-06-01")
    leave_on(seeder, store, cy, "annual", "2026-06-01", "2026-06-01", 1, "approved")
    winter = _walk(
        store,
        "holiday",
        seeder.seed(
            "holiday", name="Winter Day", holiday_date="2026-05-01", site=site["id"], paid=True
        ),
        "observed",
    )
    future = seeder.seed(
        "holiday", name="Future Day", holiday_date="2026-06-10", site=site["id"], paid=False
    )
    clash = seeder.seed(
        "holiday", name="Clash Day", holiday_date="2026-06-05", site=site["id"], paid=True
    )
    shift_on(seeder, store, ada, queue, "2026-06-05")
    leave_on(seeder, store, ben, "annual", "2026-06-05", "2026-06-05", 1, "approved")
    leave_on(seeder, store, cy, "annual", "2026-06-05", "2026-06-05", 1, "approved")
    cases = [
        ("holiday_reason_short", spring, "2026-06-01", 2, "short"),
        ("holiday_not_declared", winter, "2026-06-01", 0, "cover checked"),
        ("holiday_not_due", future, "2026-06-01", 0, "cover checked"),
        ("out_of_range", spring, "2026-06-01", 1000, "cover checked"),
        ("holiday_understaffed", spring, "2026-06-01", 3, "cover checked"),
        ("holiday_leave_collision", clash, "2026-06-05", 1, "cover checked"),
    ]
    for code, holiday, as_of, floor, reason in cases:
        refuse_action(
            store,
            code,
            "observe_holiday_guard",
            holiday=holiday["code"],
            as_of=as_of,
            min_agents=floor,
            reason=reason,
        )
        expected = "observed" if holiday is winter else "declared"
        assert status_of(store, "holiday", holiday["code"]) == expected
    result = act(
        store,
        "observe_holiday_guard",
        holiday=spring["code"],
        as_of="2026-06-01",
        min_agents=2,
        reason="cover checked",
    )
    assert result == {
        "holiday": spring["code"],
        "name": "Spring Day",
        "holiday_date": "2026-06-01",
        "status": "observed",
        "shifts": 2,
        "shift_agents": 2,
        "agents_on_leave": 1,
    }
