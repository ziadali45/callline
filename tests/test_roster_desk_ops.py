"""Seeded exact-figure scenarios for the roster desk reports and actions.

Every report is asserted as a whole ordered list of row dicts with
hand-computed figures (scaled-integer percentages included), every action
by its exact payload plus the records it leaves behind, and every refusal
by its stable code with the records unchanged.
"""

import callline.actions_roster_desk
import callline.reports_roster_desk  # noqa: F401  (registers the reports)
from callline import records
from callline.actions_engine import ACTIONS, run_action
from callline.reports_engine import REPORTS, run_report
from harness import ACTOR

REPORT_NAMES = (
    "queue_day_coverage",
    "roster_coverage_gap_by_queue_day",
    "missed_shift_rate_by_queue",
    "missed_shift_rate_by_agent",
    "overtime_concentration_by_agent",
    "overtime_concentration_by_team",
    "overtime_premium_load_by_agent",
    "leave_overlap_pairs",
    "leave_overlap_risk_by_team",
    "absence_pattern_by_agent",
    "absence_by_weekday_kind",
    "absence_notice_lag_by_agent",
    "roster_publication_backlog_by_queue",
    "roster_outcome_by_pattern",
    "swap_completion_by_requester",
    "swap_cover_load_by_agent",
    "holiday_staffing",
    "break_minute_load_by_agent",
    "agent_hours_balance",
)
ACTION_NAMES = (
    "cancel_shift_with_cover",
    "approve_leave_with_balance",
    "complete_swap",
    "mark_roster_worked",
    "reject_overtime_over_cap",
)


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def move(store, entity, record, target):
    return records.transition_record(store, entity, record["code"], target, ACTOR)


def walk(store, entity, record, *targets):
    for target in targets:
        move(store, entity, record, target)
    return record


def result_of(store, name):
    result = run_report(store, name)
    assert result["report"] == name
    assert result["row_count"] == len(result["rows"])
    return result


def table(result, *keys):
    """Whole ordered rows as tuples, asserting no column is left out."""
    assert all(set(row) == set(keys) for row in result["rows"])
    return [tuple(row[key] for key in keys) for row in result["rows"]]


def agent(s, store, name, stage="active"):
    slug = name.lower().replace(" ", ".")
    who = s.seed("agent", name=name, email=f"{slug}@desk.test", employee_no=f"D-{slug}")
    if stage in ("training", "active"):
        move(store, "agent", who, "training")
    if stage == "active":
        move(store, "agent", who, "active")
    return who


def queue(s, name):
    return s.seed("queue", name=name)


def shift(s, store, who, where, day, start, end, breaks=30, path=()):
    record = s.seed(
        "shift",
        agent=who["id"],
        queue=where["id"],
        starts_at=f"{day}T{start}:00+00:00",
        ends_at=f"{day}T{end}:00+00:00",
        planned_break_minutes=breaks,
    )
    return walk(store, "shift", record, *path)


def leave(s, store, who, kind, starts, ends, days, path=()):
    record = s.seed(
        "leave_request",
        agent=who["id"],
        kind=kind,
        starts_on=starts,
        ends_on=ends,
        days=days,
    )
    return walk(store, "leave_request", record, *path)


def overtime(s, store, who, day, hours, rate=50, path=()):
    record = s.seed(
        "overtime_request",
        agent=who["id"],
        work_date=day,
        hours=hours,
        rate_multiplier_pct=rate,
        reason="desk cover",
    )
    return walk(store, "overtime_request", record, *path)


def pattern(s, store, name, breaks, stage="active"):
    record = s.seed(
        "shift_pattern",
        name=name,
        start_time="08:00",
        end_time="16:00",
        break_minutes=breaks,
        days="mon-fri",
    )
    if stage in ("active", "retired"):
        move(store, "shift_pattern", record, "active")
    if stage == "retired":
        move(store, "shift_pattern", record, "retired")
    return record


def roster(s, store, who, pat, day, where=None, path=()):
    fields = {"agent": who["id"], "pattern": pat["id"], "work_date": day}
    if where is not None:
        fields["queue"] = where["id"]
    return walk(store, "roster_entry", s.seed("roster_entry", **fields), *path)


def absence(s, store, who, day, kind, notified=None, path=()):
    fields = {"agent": who["id"], "absence_date": day, "kind": kind}
    if notified is not None:
        fields["notified_at"] = f"{notified}T07:30:00+00:00"
    return walk(store, "absence", s.seed("absence", **fields), *path)


def join_team(s, who, team_name):
    team = s.seed("team", name=team_name, max_size=10)
    s.seed("team_member", team=team["id"], agent=who["id"])
    return team


def count_rows(store, table):
    return store.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


# --- Registration and the empty desk ---------------------------------------


def test_roster_desk_registration_and_empty_reports(store):
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    for name in REPORT_NAMES:
        assert REPORTS[name].group == "scheduling"
        result = result_of(store, name)
        assert result["rows"] == [] and result["alerts"] == 0
    for name in ACTION_NAMES:
        assert ACTIONS[name].group == "scheduling"


# --- Coverage, missed rates, breaks, and the hours balance -----------------


def test_coverage_missed_break_and_balance_reports(store, seeder):
    s = seeder
    alpha, beta = queue(s, "Alpha Rd"), queue(s, "Beta Rd")
    ada = agent(s, store, "Ada Rd")
    ben = agent(s, store, "Ben Rd")
    cy = agent(s, store, "Cy Rd", stage="training")
    agent(s, store, "Dee Rd", stage="applicant")  # excluded from the balance
    shift(s, store, ada, alpha, "2026-04-06", "08:00", "16:00", breaks=30)
    shift(s, store, ben, alpha, "2026-04-06", "08:00", "12:00", 15, ("in_progress",))
    shift(s, store, cy, alpha, "2026-04-06", "12:00", "16:00", 60, ("in_progress", "completed"))
    shift(s, store, ada, beta, "2026-04-06", "17:00", "21:00", breaks=30)
    shift(s, store, ben, alpha, "2026-04-07", "08:00", "16:00", 45, ("in_progress", "completed"))
    shift(s, store, ada, alpha, "2026-04-07", "08:00", "10:00", 10, ("missed",))
    shift(s, store, cy, alpha, "2026-04-07", "08:00", "09:00", 5, ("cancelled",))
    shift(s, store, ada, beta, "2026-04-07", "08:00", "12:00", 20, ("in_progress", "completed"))
    shift(s, store, ben, beta, "2026-04-07", "17:00", "21:00", 20, ("missed",))
    shift(s, store, cy, beta, "2026-04-07", "08:00", "12:00", 90, ("missed",))
    early = pattern(s, store, "Early Rd", 30)
    roster(s, store, ada, early, "2026-04-06", alpha, ("published",))
    roster(s, store, ben, early, "2026-04-06", alpha, ("published", "worked"))
    roster(s, store, cy, early, "2026-04-06", alpha)  # planned: not rostered cover
    roster(s, store, ada, early, "2026-04-07", beta, ("published",))
    roster(s, store, ben, early, "2026-04-08", alpha, ("published",))
    roster(s, store, cy, early, "2026-04-08", None, ("published",))  # no queue: ignored

    coverage = result_of(store, "queue_day_coverage")
    assert coverage["alerts"] == 0
    assert coverage["rows"] == [
        {
            "queue": "Alpha Rd",
            "work_date": "2026-04-06",
            "shifts": 3,
            "agents": 3,
            "scheduled_minutes": 960,
            "break_minutes": 105,
            "net_minutes": 855,
        },
        {
            "queue": "Beta Rd",
            "work_date": "2026-04-06",
            "shifts": 1,
            "agents": 1,
            "scheduled_minutes": 240,
            "break_minutes": 30,
            "net_minutes": 210,
        },
        {
            "queue": "Alpha Rd",
            "work_date": "2026-04-07",
            "shifts": 1,
            "agents": 1,
            "scheduled_minutes": 480,
            "break_minutes": 45,
            "net_minutes": 435,
        },
        {
            "queue": "Beta Rd",
            "work_date": "2026-04-07",
            "shifts": 1,
            "agents": 1,
            "scheduled_minutes": 240,
            "break_minutes": 20,
            "net_minutes": 220,
        },
    ]
    gap = result_of(store, "roster_coverage_gap_by_queue_day")
    assert gap["alerts"] == 1  # only 2026-04-08 Alpha has roster without shifts
    assert gap["rows"] == [
        {"queue": "Alpha Rd", "work_date": "2026-04-06", "rostered": 2, "shifts": 3, "gap": -1},
        {"queue": "Beta Rd", "work_date": "2026-04-06", "rostered": 0, "shifts": 1, "gap": -1},
        {"queue": "Alpha Rd", "work_date": "2026-04-07", "rostered": 0, "shifts": 1, "gap": -1},
        {"queue": "Beta Rd", "work_date": "2026-04-07", "rostered": 1, "shifts": 1, "gap": 0},
        {"queue": "Alpha Rd", "work_date": "2026-04-08", "rostered": 1, "shifts": 0, "gap": 1},
    ]
    by_queue = result_of(store, "missed_shift_rate_by_queue")
    assert by_queue["alerts"] == 2
    assert by_queue["rows"] == [
        {"queue": "Beta Rd", "decided": 3, "completed": 1, "missed": 2, "missed_pct_x100": 6666},
        {"queue": "Alpha Rd", "decided": 3, "completed": 2, "missed": 1, "missed_pct_x100": 3333},
    ]
    by_agent = result_of(store, "missed_shift_rate_by_agent")
    assert by_agent["alerts"] == 3
    assert by_agent["rows"] == [
        {"agent": name, "decided": 2, "completed": 1, "missed": 1, "missed_pct_x100": 5000}
        for name in ("Ada Rd", "Ben Rd", "Cy Rd")
    ]
    breaks = result_of(store, "break_minute_load_by_agent")
    assert breaks["alerts"] == 1  # only Cy breaks past 15% of scheduled time
    assert breaks["rows"] == [
        {
            "agent": "Cy Rd",
            "shifts": 1,
            "scheduled_minutes": 240,
            "break_minutes": 60,
            "net_minutes": 180,
            "break_pct_x100": 2500,
            "break_per_shift_x100": 6000,
        },
        {
            "agent": "Ada Rd",
            "shifts": 3,
            "scheduled_minutes": 960,
            "break_minutes": 80,
            "net_minutes": 880,
            "break_pct_x100": 833,
            "break_per_shift_x100": 2666,
        },
        {
            "agent": "Ben Rd",
            "shifts": 2,
            "scheduled_minutes": 720,
            "break_minutes": 60,
            "net_minutes": 660,
            "break_pct_x100": 833,
            "break_per_shift_x100": 3000,
        },
    ]

    overtime(s, store, ada, "2026-04-06", 4, path=("approved",))
    overtime(s, store, ben, "2026-04-07", 2, path=("approved", "rejected", "worked"))
    overtime(s, store, cy, "2026-04-07", 9)  # requested: excluded
    leave(s, store, ada, "annual", "2026-05-04", "2026-05-05", 2, ("approved",))
    leave(s, store, ben, "annual", "2026-05-04", "2026-05-04", 1, ("approved", "rejected", "taken"))
    absence(s, store, ada, "2026-03-02", "sick")
    absence(s, store, cy, "2026-03-02", "sick")
    absence(s, store, cy, "2026-03-09", "emergency")
    balance = result_of(store, "agent_hours_balance")
    assert balance["alerts"] == 0
    assert balance["rows"] == [
        {
            "agent": "Ada Rd",
            "status": "active",
            "shifts": 3,
            "net_shift_minutes": 880,
            "overtime_hours": 4,
            "overtime_minutes": 240,
            "worked_minutes": 1120,
            "leave_days": 2,
            "absences": 1,
            "committed_minutes": 2080,
        },
        {
            "agent": "Ben Rd",
            "status": "active",
            "shifts": 2,
            "net_shift_minutes": 660,
            "overtime_hours": 2,
            "overtime_minutes": 120,
            "worked_minutes": 780,
            "leave_days": 1,
            "absences": 0,
            "committed_minutes": 1260,
        },
        {
            "agent": "Cy Rd",
            "status": "training",
            "shifts": 1,
            "net_shift_minutes": 180,
            "overtime_hours": 0,
            "overtime_minutes": 0,
            "worked_minutes": 180,
            "leave_days": 0,
            "absences": 2,
            "committed_minutes": 180,
        },
    ]


# --- Overtime concentration and premium load --------------------------------


def test_overtime_concentration_and_premium_reports(store, seeder):
    s = seeder
    ada, ben, cy, dee = (agent(s, store, n) for n in ("Ada Ot", "Ben Ot", "Cy Ot", "Dee Ot"))
    north = join_team(s, ada, "North Ot")
    s.seed("team_member", team=north["id"], agent=ben["id"])
    join_team(s, cy, "South Ot")  # Dee has no team: outside the team denominator
    overtime(s, store, ada, "2026-03-02", 10, rate=100, path=("approved",))
    overtime(s, store, ada, "2026-03-03", 6, rate=100, path=("approved",))
    overtime(s, store, ada, "2026-03-04", 16)  # requested: excluded
    overtime(s, store, ada, "2026-03-05", 4, path=("rejected",))  # excluded
    overtime(s, store, ben, "2026-03-02", 8, rate=25, path=("approved", "rejected", "worked"))
    overtime(s, store, ben, "2026-03-03", 2, rate=50, path=("approved",))
    overtime(s, store, cy, "2026-03-02", 4, rate=75, path=("approved",))
    overtime(s, store, dee, "2026-03-02", 2, rate=10, path=("approved",))

    by_agent = result_of(store, "overtime_concentration_by_agent")
    assert by_agent["alerts"] == 2  # Ada 50% and Ben 31.25% exceed a quarter
    assert by_agent["rows"] == [
        {"agent": "Ada Ot", "requests": 2, "hours": 16, "share_pct_x100": 5000},
        {"agent": "Ben Ot", "requests": 2, "hours": 10, "share_pct_x100": 3125},
        {"agent": "Cy Ot", "requests": 1, "hours": 4, "share_pct_x100": 1250},
        {"agent": "Dee Ot", "requests": 1, "hours": 2, "share_pct_x100": 625},
    ]
    by_team = result_of(store, "overtime_concentration_by_team")
    assert by_team["alerts"] == 1
    assert by_team["rows"] == [
        {"team": "North Ot", "requests": 4, "hours": 26, "share_pct_x100": 8666},
        {"team": "South Ot", "requests": 1, "hours": 4, "share_pct_x100": 1333},
    ]
    premium = result_of(store, "overtime_premium_load_by_agent")
    assert premium["alerts"] == 1  # only Ada passes 1500 premium points
    assert premium["rows"] == [
        {
            "agent": "Ada Ot",
            "requests": 2,
            "hours": 16,
            "premium_points": 1600,
            "weighted_rate_pct_x100": 10000,
            "top_rate_pct": 100,
        },
        {
            "agent": "Ben Ot",
            "requests": 2,
            "hours": 10,
            "premium_points": 300,
            "weighted_rate_pct_x100": 3000,
            "top_rate_pct": 50,
        },
        {
            "agent": "Cy Ot",
            "requests": 1,
            "hours": 4,
            "premium_points": 300,
            "weighted_rate_pct_x100": 7500,
            "top_rate_pct": 75,
        },
        {
            "agent": "Dee Ot",
            "requests": 1,
            "hours": 2,
            "premium_points": 20,
            "weighted_rate_pct_x100": 1000,
            "top_rate_pct": 10,
        },
    ]


# --- Leave overlap -----------------------------------------------------------


def test_leave_overlap_reports(store, seeder):
    s = seeder
    ada, ben, cy, dee, eve = (
        agent(s, store, n) for n in ("Ada Lo", "Ben Lo", "Cy Lo", "Dee Lo", "Eve Lo")
    )
    north = join_team(s, ada, "North Lo")
    for who in (ben, cy):
        s.seed("team_member", team=north["id"], agent=who["id"])
    join_team(s, dee, "South Lo")
    leave(s, store, ada, "annual", "2026-05-04", "2026-05-08", 5, ("approved",))
    leave(s, store, ben, "sick", "2026-05-06", "2026-05-10", 5, ("approved",))
    leave(s, store, cy, "annual", "2026-05-08", "2026-05-12", 5, ("approved",))
    leave(s, store, dee, "annual", "2026-05-07", "2026-05-09", 3, ("approved",))
    leave(s, store, eve, "annual", "2026-05-04", "2026-05-12", 9)  # requested: excluded
    leave(s, store, ada, "parental", "2026-05-04", "2026-05-12", 9, ("rejected",))

    pairs = result_of(store, "leave_overlap_pairs")
    assert pairs["alerts"] == 3  # the three 3-day overlaps exceed two days
    assert pairs["rows"] == [
        {
            "first_agent": "Ada Lo",
            "second_agent": "Ben Lo",
            "first_kind": "annual",
            "second_kind": "sick",
            "overlap_starts_on": "2026-05-06",
            "overlap_ends_on": "2026-05-08",
            "overlap_days": 3,
        },
        {
            "first_agent": "Ben Lo",
            "second_agent": "Cy Lo",
            "first_kind": "sick",
            "second_kind": "annual",
            "overlap_starts_on": "2026-05-08",
            "overlap_ends_on": "2026-05-10",
            "overlap_days": 3,
        },
        {
            "first_agent": "Ben Lo",
            "second_agent": "Dee Lo",
            "first_kind": "sick",
            "second_kind": "annual",
            "overlap_starts_on": "2026-05-07",
            "overlap_ends_on": "2026-05-09",
            "overlap_days": 3,
        },
        {
            "first_agent": "Ada Lo",
            "second_agent": "Dee Lo",
            "first_kind": "annual",
            "second_kind": "annual",
            "overlap_starts_on": "2026-05-07",
            "overlap_ends_on": "2026-05-08",
            "overlap_days": 2,
        },
        {
            "first_agent": "Cy Lo",
            "second_agent": "Dee Lo",
            "first_kind": "annual",
            "second_kind": "annual",
            "overlap_starts_on": "2026-05-08",
            "overlap_ends_on": "2026-05-09",
            "overlap_days": 2,
        },
        {
            "first_agent": "Ada Lo",
            "second_agent": "Cy Lo",
            "first_kind": "annual",
            "second_kind": "annual",
            "overlap_starts_on": "2026-05-08",
            "overlap_ends_on": "2026-05-08",
            "overlap_days": 1,
        },
    ]
    risk = result_of(store, "leave_overlap_risk_by_team")
    assert risk["alerts"] == 1
    assert risk["rows"] == [
        {"team": "North Lo", "overlapping_pairs": 3, "overlap_days": 7, "longest_overlap_days": 3},
    ]


# --- Absence patterns --------------------------------------------------------


def test_absence_pattern_reports(store, seeder):
    s = seeder
    ada, ben = agent(s, store, "Ada Ab"), agent(s, store, "Ben Ab")
    absence(s, store, ada, "2026-04-06", "sick", "2026-04-07", ("verified",))
    absence(s, store, ada, "2026-04-13", "sick", "2026-04-13")
    absence(s, store, ada, "2026-04-20", "emergency", "2026-04-19", ("verified", "closed"))
    absence(s, store, ada, "2026-04-21", "unauthorised", None, ("verified",))
    absence(s, store, ben, "2026-04-06", "sick", "2026-04-06", ("verified",))
    absence(s, store, ben, "2026-04-08", "other", "2026-04-10")

    pattern_rows = result_of(store, "absence_pattern_by_agent")
    assert pattern_rows["alerts"] == 1
    keys = (
        "agent",
        "absences",
        "sick",
        "unauthorised",
        "emergency",
        "other_kind",
        "verified",
        "first_absence",
        "last_absence",
        "span_days",
        "density_pct_x100",
    )
    assert table(pattern_rows, *keys) == [
        ("Ada Ab", 4, 2, 1, 1, 0, 3, "2026-04-06", "2026-04-21", 16, 2500),
        ("Ben Ab", 2, 1, 0, 0, 1, 1, "2026-04-06", "2026-04-08", 3, 6666),
    ]
    weekday = result_of(store, "absence_by_weekday_kind")
    assert weekday["alerts"] == 0  # three Monday sick absences do not exceed three
    assert table(weekday, "weekday", "kind", "absences", "share_pct_x100") == [
        (1, "emergency", 1, 1666),
        (1, "sick", 3, 5000),
        (2, "unauthorised", 1, 1666),
        (3, "other", 1, 1666),
    ]
    lag = result_of(store, "absence_notice_lag_by_agent")
    assert lag["alerts"] == 2
    keys = (
        "agent",
        "absences",
        "notified",
        "late_notice",
        "same_day_notice",
        "early_notice",
        "still_reported",
    )
    assert table(lag, *keys) == [("Ada Ab", 4, 3, 1, 1, 1, 1), ("Ben Ab", 2, 2, 1, 1, 0, 1)]


# --- Roster backlog and pattern outcomes -------------------------------------


def test_roster_backlog_and_outcome_reports(store, seeder):
    s = seeder
    alpha, beta = queue(s, "Alpha Ro"), queue(s, "Beta Ro")
    ada, ben, cy, dee = (agent(s, store, n) for n in ("Ada Ro", "Ben Ro", "Cy Ro", "Dee Ro"))
    early = pattern(s, store, "Early Ro", 30)
    late = pattern(s, store, "Late Ro", 45)
    old = pattern(s, store, "Old Ro", 15, stage="retired")
    pattern(s, store, "Unused Ro", 20, stage="draft")
    roster(s, store, ada, early, "2026-04-06", alpha, ("published", "worked"))
    roster(s, store, ben, early, "2026-04-07", alpha, ("published", "worked", "absent"))
    roster(s, store, cy, early, "2026-04-08", alpha, ("published",))
    roster(s, store, dee, early, "2026-04-09", beta)
    roster(s, store, ada, late, "2026-04-07", beta, ("published", "worked"))
    roster(s, store, ben, late, "2026-04-08", beta, ("published", "worked"))
    roster(s, store, cy, late, "2026-04-09", alpha, ("cancelled",))
    roster(s, store, dee, late, "2026-04-10", alpha)
    roster(s, store, ada, old, "2026-04-08", None, ("published", "worked", "absent"))
    roster(s, store, ben, old, "2026-04-09", None, ("published", "worked", "absent"))

    backlog = result_of(store, "roster_publication_backlog_by_queue")
    assert backlog["alerts"] == 2
    keys = (
        "queue",
        "entries",
        "planned",
        "published",
        "worked",
        "absent",
        "cancelled",
        "unpublished_pct_x100",
        "earliest_planned_date",
    )
    assert table(backlog, *keys) == [
        ("Beta Ro", 3, 1, 0, 2, 0, 0, 3333, "2026-04-09"),
        ("Alpha Ro", 5, 1, 1, 1, 1, 1, 2000, "2026-04-10"),
    ]
    outcome = result_of(store, "roster_outcome_by_pattern")
    assert outcome["alerts"] == 1  # only the retired pattern has two absences
    keys = (
        "pattern",
        "pattern_status",
        "break_minutes",
        "entries",
        "planned",
        "published",
        "worked",
        "absent",
        "cancelled",
        "worked_pct_x100",
        "planned_break_total",
    )
    assert table(outcome, *keys) == [
        ("Early Ro", "active", 30, 4, 1, 1, 1, 1, 0, 5000, 120),
        ("Late Ro", "active", 45, 4, 1, 0, 2, 0, 1, 10000, 180),
        ("Old Ro", "retired", 15, 2, 0, 0, 0, 2, 0, 0, 30),
        ("Unused Ro", "draft", 20, 0, 0, 0, 0, 0, 0, 0, 0),
    ]


# --- Swaps and holiday staffing ----------------------------------------------


def swap(s, store, record, requester, cover, path=()):
    seeded = s.seed("shift_swap", shift=record["id"], requester=requester["id"], cover=cover["id"])
    return walk(store, "shift_swap", seeded, *path)


def test_swap_and_holiday_staffing_reports(store, seeder):
    s = seeder
    where = queue(s, "Alpha Sw")
    ada, ben, cy = (agent(s, store, n) for n in ("Ada Sw", "Ben Sw", "Cy Sw"))
    done = ("approved", "completed")
    for day, path in (("2026-04-06", done), ("2026-04-07", done), ("2026-04-08", ())):
        swap(s, store, shift(s, store, ada, where, day, "08:00", "16:00"), ada, ben, path)
    swap(s, store, shift(s, store, ada, where, "2026-04-09", "08:00", "16:00"), ada, cy)
    swap(
        s,
        store,
        shift(s, store, ada, where, "2026-04-12", "08:00", "16:00"),
        ada,
        cy,
        ("approved",),
    )
    swap(
        s,
        store,
        shift(s, store, ben, where, "2026-04-10", "08:00", "16:00"),
        ben,
        cy,
        ("approved",),
    )
    swap(s, store, shift(s, store, cy, where, "2026-04-11", "08:00", "16:00"), cy, ben, done)

    by_requester = result_of(store, "swap_completion_by_requester")
    assert by_requester["alerts"] == 1  # Ada has three open swaps
    keys = ("requester", "swaps", "completed", "rejected", "open_swaps", "completion_pct_x100")
    assert table(by_requester, *keys) == [
        ("Ada Sw", 5, 2, 0, 3, 4000),
        ("Ben Sw", 1, 0, 0, 1, 0),
        ("Cy Sw", 1, 1, 0, 0, 10000),
    ]
    cover_load = result_of(store, "swap_cover_load_by_agent")
    assert cover_load["alerts"] == 1  # Ben completed three covers
    keys = ("cover", "covers", "completed", "rejected", "open_covers", "requesters")
    assert table(cover_load, *keys) == [("Ben Sw", 4, 3, 0, 1, 2), ("Cy Sw", 3, 0, 0, 3, 2)]

    early = pattern(s, store, "Early Sw", 30)
    roster(s, store, ada, early, "2026-04-06", where, ("published",))
    roster(s, store, ben, early, "2026-04-06", where, ("published", "worked"))
    roster(s, store, cy, early, "2026-04-20", where, ("published",))
    shift(s, store, ben, where, "2026-04-06", "08:00", "12:00")
    shift(s, store, cy, where, "2026-04-06", "12:00", "16:00", 30, ("cancelled",))
    shift(s, store, ada, where, "2026-04-20", "08:00", "16:00", 30, ("in_progress", "completed"))
    shift(s, store, ben, where, "2026-04-20", "08:00", "12:00", 30, ("missed",))
    founders = s.seed("holiday", name="Founders Sw", holiday_date="2026-04-06", paid=True)
    move(store, "holiday", founders, "observed")
    s.seed("holiday", name="Quiet Sw", holiday_date="2026-04-13", paid=False)
    s.seed("holiday", name="Busy Sw", holiday_date="2026-04-20", paid=True)

    staffing = result_of(store, "holiday_staffing")
    assert staffing["alerts"] == 1
    keys = (
        "holiday",
        "holiday_date",
        "paid",
        "status",
        "roster_entries",
        "rostered_agents",
        "shifts",
        "shift_agents",
        "scheduled_minutes",
        "unstaffed",
    )
    assert table(staffing, *keys) == [
        ("Founders Sw", "2026-04-06", 1, "observed", 2, 2, 2, 2, 720, 0),
        ("Quiet Sw", "2026-04-13", 0, "declared", 0, 0, 0, 0, 0, 1),
        ("Busy Sw", "2026-04-20", 1, "declared", 1, 1, 1, 1, 480, 0),
    ]
