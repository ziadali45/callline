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
from harness import ACTOR, refused, status_of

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


def table(result, keys):
    """Whole ordered rows as tuples, asserting no column is left out."""
    keys = keys.split()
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
    assert table(
        coverage, "queue work_date shifts agents scheduled_minutes break_minutes net_minutes"
    ) == [
        ("Alpha Rd", "2026-04-06", 3, 3, 960, 105, 855),
        ("Beta Rd", "2026-04-06", 1, 1, 240, 30, 210),
        ("Alpha Rd", "2026-04-07", 1, 1, 480, 45, 435),
        ("Beta Rd", "2026-04-07", 1, 1, 240, 20, 220),
    ]
    gap = result_of(store, "roster_coverage_gap_by_queue_day")
    assert gap["alerts"] == 1  # only 2026-04-08 Alpha has roster without shifts
    assert table(gap, "queue work_date rostered shifts gap") == [
        ("Alpha Rd", "2026-04-06", 2, 3, -1),
        ("Beta Rd", "2026-04-06", 0, 1, -1),
        ("Alpha Rd", "2026-04-07", 0, 1, -1),
        ("Beta Rd", "2026-04-07", 1, 1, 0),
        ("Alpha Rd", "2026-04-08", 1, 0, 1),
    ]
    by_queue = result_of(store, "missed_shift_rate_by_queue")
    assert by_queue["alerts"] == 2
    keys = "queue decided completed missed missed_pct_x100"
    assert table(by_queue, keys) == [("Beta Rd", 3, 1, 2, 6666), ("Alpha Rd", 3, 2, 1, 3333)]
    by_agent = result_of(store, "missed_shift_rate_by_agent")
    assert by_agent["alerts"] == 3
    keys = "agent decided completed missed missed_pct_x100"
    assert table(by_agent, keys) == [(n, 2, 1, 1, 5000) for n in ("Ada Rd", "Ben Rd", "Cy Rd")]
    breaks = result_of(store, "break_minute_load_by_agent")
    assert breaks["alerts"] == 1  # only Cy breaks past 15% of scheduled time
    keys = (
        "agent shifts scheduled_minutes break_minutes net_minutes "
        "break_pct_x100 break_per_shift_x100"
    )
    assert table(breaks, keys) == [
        ("Cy Rd", 1, 240, 60, 180, 2500, 6000),
        ("Ada Rd", 3, 960, 80, 880, 833, 2666),
        ("Ben Rd", 2, 720, 60, 660, 833, 3000),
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
    keys = (
        "agent status shifts net_shift_minutes overtime_hours overtime_minutes "
        "worked_minutes leave_days absences committed_minutes"
    )
    assert table(balance, keys) == [
        ("Ada Rd", "active", 3, 880, 4, 240, 1120, 2, 1, 2080),
        ("Ben Rd", "active", 2, 660, 2, 120, 780, 1, 0, 1260),
        ("Cy Rd", "training", 1, 180, 0, 0, 180, 0, 2, 180),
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
    assert table(by_agent, "agent requests hours share_pct_x100") == [
        ("Ada Ot", 2, 16, 5000),
        ("Ben Ot", 2, 10, 3125),
        ("Cy Ot", 1, 4, 1250),
        ("Dee Ot", 1, 2, 625),
    ]
    by_team = result_of(store, "overtime_concentration_by_team")
    assert by_team["alerts"] == 1
    assert table(by_team, "team requests hours share_pct_x100") == [
        ("North Ot", 4, 26, 8666),
        ("South Ot", 1, 4, 1333),
    ]
    premium = result_of(store, "overtime_premium_load_by_agent")
    assert premium["alerts"] == 1  # only Ada passes 1500 premium points
    keys = "agent requests hours premium_points weighted_rate_pct_x100 top_rate_pct"
    assert table(premium, keys) == [
        ("Ada Ot", 2, 16, 1600, 10000, 100),
        ("Ben Ot", 2, 10, 300, 3000, 50),
        ("Cy Ot", 1, 4, 300, 7500, 75),
        ("Dee Ot", 1, 2, 20, 1000, 10),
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
    keys = (
        "first_agent second_agent first_kind second_kind overlap_starts_on "
        "overlap_ends_on overlap_days"
    )
    assert table(pairs, keys) == [
        ("Ada Lo", "Ben Lo", "annual", "sick", "2026-05-06", "2026-05-08", 3),
        ("Ben Lo", "Cy Lo", "sick", "annual", "2026-05-08", "2026-05-10", 3),
        ("Ben Lo", "Dee Lo", "sick", "annual", "2026-05-07", "2026-05-09", 3),
        ("Ada Lo", "Dee Lo", "annual", "annual", "2026-05-07", "2026-05-08", 2),
        ("Cy Lo", "Dee Lo", "annual", "annual", "2026-05-08", "2026-05-09", 2),
        ("Ada Lo", "Cy Lo", "annual", "annual", "2026-05-08", "2026-05-08", 1),
    ]
    risk = result_of(store, "leave_overlap_risk_by_team")
    assert risk["alerts"] == 1
    keys = "team overlapping_pairs overlap_days longest_overlap_days"
    assert table(risk, keys) == [("North Lo", 3, 7, 3)]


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
    keys = "agent absences sick unauthorised emergency "
    keys += "other_kind verified first_absence last_absence span_days density_pct_x100"
    assert table(pattern_rows, keys) == [
        ("Ada Ab", 4, 2, 1, 1, 0, 3, "2026-04-06", "2026-04-21", 16, 2500),
        ("Ben Ab", 2, 1, 0, 0, 1, 1, "2026-04-06", "2026-04-08", 3, 6666),
    ]
    weekday = result_of(store, "absence_by_weekday_kind")
    assert weekday["alerts"] == 0  # three Monday sick absences do not exceed three
    assert table(weekday, "weekday kind absences share_pct_x100") == [
        (1, "emergency", 1, 1666),
        (1, "sick", 3, 5000),
        (2, "unauthorised", 1, 1666),
        (3, "other", 1, 1666),
    ]
    lag = result_of(store, "absence_notice_lag_by_agent")
    assert lag["alerts"] == 2
    keys = "agent absences notified late_notice same_day_notice early_notice still_reported"
    assert table(lag, keys) == [("Ada Ab", 4, 3, 1, 1, 1, 1), ("Ben Ab", 2, 2, 1, 1, 0, 1)]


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
    keys = "queue entries planned published "
    keys += "worked absent cancelled unpublished_pct_x100 earliest_planned_date"
    assert table(backlog, keys) == [
        ("Beta Ro", 3, 1, 0, 2, 0, 0, 3333, "2026-04-09"),
        ("Alpha Ro", 5, 1, 1, 1, 1, 1, 2000, "2026-04-10"),
    ]
    outcome = result_of(store, "roster_outcome_by_pattern")
    assert outcome["alerts"] == 1  # only the retired pattern has two absences
    keys = "pattern pattern_status break_minutes entries planned "
    keys += "published worked absent cancelled worked_pct_x100 planned_break_total"
    assert table(outcome, keys) == [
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
    keys = "requester swaps completed rejected open_swaps completion_pct_x100"
    assert table(by_requester, keys) == [
        ("Ada Sw", 5, 2, 0, 3, 4000),
        ("Ben Sw", 1, 0, 0, 1, 0),
        ("Cy Sw", 1, 1, 0, 0, 10000),
    ]
    cover_load = result_of(store, "swap_cover_load_by_agent")
    assert cover_load["alerts"] == 1  # Ben completed three covers
    keys = "cover covers completed rejected open_covers requesters"
    assert table(cover_load, keys) == [("Ben Sw", 4, 3, 0, 1, 2), ("Cy Sw", 3, 0, 0, 3, 2)]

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
    keys = "holiday holiday_date paid status roster_entries "
    keys += "rostered_agents shifts shift_agents scheduled_minutes unstaffed"
    assert table(staffing, keys) == [
        ("Founders Sw", "2026-04-06", 1, "observed", 2, 2, 2, 2, 720, 0),
        ("Quiet Sw", "2026-04-13", 0, "declared", 0, 0, 0, 0, 0, 1),
        ("Busy Sw", "2026-04-20", 1, "declared", 1, 1, 1, 1, 480, 0),
    ]


# --- Actions -----------------------------------------------------------------


def test_cancel_shift_with_cover_action_and_refusals(store, seeder):
    s = seeder
    where = queue(s, "Cover Q")
    ada, ben, dee, eve, fay = (
        agent(s, store, n) for n in ("Ada Cv", "Ben Cv", "Dee Cv", "Eve Cv", "Fay Cv")
    )
    cy = agent(s, store, "Cy Cv", stage="applicant")
    main = shift(s, store, ada, where, "2026-06-01", "08:00", "16:00", breaks=45)
    result = act(
        store,
        "cancel_shift_with_cover",
        shift=main["code"],
        cover=ben["code"],
        reason="family emergency",
    )
    assert result["shift"] == main["code"] and result["cover"] == ben["code"]
    assert result["queue"] == where["code"] and result["replacement"].startswith("SHF-")
    replacement = records.get_record(store, "shift", result["replacement"])
    assert (replacement["agent"], replacement["queue"], replacement["status"]) == (
        ben["id"],
        where["id"],
        "scheduled",
    )
    assert (
        replacement["starts_at"],
        replacement["ends_at"],
        replacement["planned_break_minutes"],
    ) == ("2026-06-01T08:00:00+00:00", "2026-06-01T16:00:00+00:00", 45)
    cancelled = records.get_record(store, "shift", main["code"])
    assert cancelled["status"] == "cancelled" and "family emergency" in cancelled["notes"]

    plain = shift(s, store, ada, where, "2026-06-02", "08:00", "16:00")
    shift(s, store, dee, where, "2026-06-03", "08:00", "16:00")
    clash = shift(s, store, ada, where, "2026-06-03", "08:00", "16:00")
    leave(s, store, eve, "annual", "2026-06-04", "2026-06-05", 2, ("approved",))
    on_leave = shift(s, store, ada, where, "2026-06-04", "08:00", "16:00")
    absence(s, store, fay, "2026-06-05", "sick")
    absent = shift(s, store, ada, where, "2026-06-05", "08:00", "16:00")
    gone = shift(s, store, ada, where, "2026-06-06", "08:00", "16:00", 30, ("cancelled",))
    before = count_rows(store, "shift")
    cases = [
        ("cover_is_owner", plain, ada),
        ("cover_not_active", plain, cy),
        ("cover_overlapping_shift", clash, dee),
        ("cover_on_leave", on_leave, eve),
        ("cover_absent", absent, fay),
        ("shift_not_cancellable", gone, ben),
    ]
    for code, target, cover in cases:
        refused(
            code,
            act,
            store,
            "cancel_shift_with_cover",
            shift=target["code"],
            cover=cover["code"],
            reason="cover please",
        )
        expected = "cancelled" if target is gone else "scheduled"
        assert status_of(store, "shift", target["code"]) == expected
    assert count_rows(store, "shift") == before  # no replacement was booked


def test_approve_leave_with_balance_action_and_refusals(store, seeder):
    s = seeder
    where = queue(s, "Balance Q")
    ada = agent(s, store, "Ada Ba")
    leave(s, store, ada, "annual", "2026-05-04", "2026-05-13", 10, ("approved",))
    leave(s, store, ada, "sick", "2026-05-18", "2026-05-20", 3, ("approved",))
    wanted = leave(s, store, ada, "annual", "2026-06-01", "2026-06-05", 5)
    for day in ("2026-06-01", "2026-06-03", "2026-06-08"):
        shift(s, store, ada, where, day, "08:00", "16:00")
    refused(
        "leave_allowance_exceeded",
        act,
        store,
        "approve_leave_with_balance",
        leave=wanted["code"],
        allowance_days=14,
    )  # 10 used + 5 wanted > 14
    assert status_of(store, "leave_request", wanted["code"]) == "requested"
    overlap = leave(s, store, ada, "unpaid", "2026-05-12", "2026-05-14", 3)
    refused(
        "leave_overlap",
        act,
        store,
        "approve_leave_with_balance",
        leave=overlap["code"],
        allowance_days=99,
    )
    assert status_of(store, "leave_request", overlap["code"]) == "requested"
    result = act(store, "approve_leave_with_balance", leave=wanted["code"], allowance_days=15)
    assert result == {
        "leave": wanted["code"],
        "kind": "annual",
        "days": 5,
        "used_before": 10,
        "remaining_after": 0,
        "scheduled_shifts": 2,
    }
    assert status_of(store, "leave_request", wanted["code"]) == "approved"
    refused(
        "leave_not_requested",
        act,
        store,
        "approve_leave_with_balance",
        leave=wanted["code"],
        allowance_days=99,
    )
    refused(
        "out_of_range",
        act,
        store,
        "approve_leave_with_balance",
        leave=overlap["code"],
        allowance_days=0,
    )


def test_complete_swap_action_and_refusals(store, seeder):
    s = seeder
    where = queue(s, "Complete Swap Q")
    ada, ben, cy, eve, fay = (
        agent(s, store, n) for n in ("Ada Cs", "Ben Cs", "Cy Cs", "Eve Cs", "Fay Cs")
    )
    dee = agent(s, store, "Dee Cs", stage="applicant")
    main_shift = shift(s, store, ada, where, "2026-06-01", "08:00", "16:00")
    main = swap(s, store, main_shift, ada, ben)
    result = act(store, "complete_swap", swap=main["code"])
    assert result == {
        "swap": main["code"],
        "shift": main_shift["code"],
        "requester": ada["code"],
        "cover": ben["code"],
    }
    assert records.get_record(store, "shift", main_shift["code"])["agent"] == ben["id"]
    assert status_of(store, "shift_swap", main["code"]) == "completed"
    refused("swap_not_open", act, store, "complete_swap", swap=main["code"])
    approved_shift = shift(s, store, ada, where, "2026-06-02", "08:00", "16:00")
    approved = swap(s, store, approved_shift, ada, ben, ("approved",))
    assert act(store, "complete_swap", swap=approved["code"])["cover"] == ben["code"]
    assert status_of(store, "shift_swap", approved["code"]) == "completed"

    stale_shift = shift(s, store, ada, where, "2026-06-03", "08:00", "16:00")
    stale = swap(s, store, stale_shift, ada, ben)
    records.update_record(store, "shift", stale_shift["code"], {"agent": cy["id"]}, ACTOR)
    gone_shift = shift(s, store, ada, where, "2026-06-04", "08:00", "16:00", 30, ("cancelled",))
    gone = swap(s, store, gone_shift, ada, ben)
    inactive_shift = shift(s, store, ada, where, "2026-06-05", "08:00", "16:00")
    inactive = swap(s, store, inactive_shift, ada, dee)
    shift(s, store, ben, where, "2026-06-06", "08:00", "16:00")
    clash_shift = shift(s, store, ada, where, "2026-06-06", "08:00", "16:00")
    clash = swap(s, store, clash_shift, ada, ben)
    leave(s, store, eve, "annual", "2026-06-07", "2026-06-07", 1, ("approved",))
    leave_shift = shift(s, store, ada, where, "2026-06-07", "08:00", "16:00")
    on_leave = swap(s, store, leave_shift, ada, eve)
    absence(s, store, fay, "2026-06-08", "emergency")
    absent_shift = shift(s, store, ada, where, "2026-06-08", "08:00", "16:00")
    absent = swap(s, store, absent_shift, ada, fay)
    cases = [
        ("swap_stale", stale, stale_shift, cy["id"]),
        ("swap_shift_not_scheduled", gone, gone_shift, ada["id"]),
        ("cover_not_active", inactive, inactive_shift, ada["id"]),
        ("cover_overlapping_shift", clash, clash_shift, ada["id"]),
        ("cover_on_leave", on_leave, leave_shift, ada["id"]),
        ("cover_absent", absent, absent_shift, ada["id"]),
    ]
    for code, record, target, owner in cases:
        refused(code, act, store, "complete_swap", swap=record["code"])
        assert status_of(store, "shift_swap", record["code"]) == "requested"
        assert records.get_record(store, "shift", target["code"])["agent"] == owner


def test_mark_roster_worked_action_and_refusals(store, seeder):
    s = seeder
    where, other = queue(s, "Worked Q"), queue(s, "Other Worked Q")
    ada, ben, cy, dee = (agent(s, store, n) for n in ("Ada Wk", "Ben Wk", "Cy Wk", "Dee Wk"))
    early = pattern(s, store, "Early Wk", 30)
    draft = pattern(s, store, "Draft Wk", 30, stage="draft")
    first = roster(s, store, ada, early, "2026-06-01", where, ("published",))
    second = roster(s, store, ben, early, "2026-06-01", where, ("published",))
    elsewhere = roster(s, store, cy, early, "2026-06-01", other)
    tomorrow = roster(s, store, dee, early, "2026-06-02", where, ("published",))
    result = act(store, "mark_roster_worked", work_date="2026-06-01", queue=where["code"])
    assert result == {
        "work_date": "2026-06-01",
        "queue": where["code"],
        "worked": [first["code"], second["code"]],
        "count": 2,
    }
    assert status_of(store, "roster_entry", first["code"]) == "worked"
    assert status_of(store, "roster_entry", second["code"]) == "worked"
    assert status_of(store, "roster_entry", elsewhere["code"]) == "planned"
    assert status_of(store, "roster_entry", tomorrow["code"]) == "published"
    refused(
        "roster_none_published",
        act,
        store,
        "mark_roster_worked",
        work_date="2026-06-01",
        queue=where["code"],
    )

    published = roster(s, store, ada, early, "2026-06-03", where, ("published",))
    roster(s, store, ben, early, "2026-06-03", where)
    refused(
        "roster_unpublished_entries",
        act,
        store,
        "mark_roster_worked",
        work_date="2026-06-03",
        queue=where["code"],
    )
    assert status_of(store, "roster_entry", published["code"]) == "published"
    refused(
        "roster_none_published",
        act,
        store,
        "mark_roster_worked",
        work_date="2026-06-04",
        queue=where["code"],
    )
    absence(s, store, cy, "2026-06-05", "sick")
    absent = roster(s, store, cy, early, "2026-06-05", where, ("published",))
    refused(
        "roster_agent_absent",
        act,
        store,
        "mark_roster_worked",
        work_date="2026-06-05",
        queue=where["code"],
    )
    assert status_of(store, "roster_entry", absent["code"]) == "published"
    drafted = roster(s, store, dee, draft, "2026-06-06", where, ("published",))
    refused(
        "roster_pattern_not_active",
        act,
        store,
        "mark_roster_worked",
        work_date="2026-06-06",
        queue=where["code"],
    )
    assert status_of(store, "roster_entry", drafted["code"]) == "published"


def test_reject_overtime_over_cap_action_and_refusals(store, seeder):
    s = seeder
    ada = agent(s, store, "Ada Cap")
    overtime(s, store, ada, "2026-06-01", 10, path=("approved",))
    overtime(s, store, ada, "2026-06-02", 6, path=("approved",))
    overtime(s, store, ada, "2026-06-03", 4, path=("approved", "rejected", "worked"))
    overtime(s, store, ada, "2026-07-01", 16, path=("approved",))  # other month
    wanted = overtime(s, store, ada, "2026-06-10", 5)
    result = act(
        store,
        "reject_overtime_over_cap",
        request=wanted["code"],
        cap_hours=24,
        reason="monthly cap reached",
    )
    assert result == {
        "request": wanted["code"],
        "hours": 5,
        "approved_before": 20,
        "cap_hours": 24,
        "month": "2026-06",
    }
    rejected = records.get_record(store, "overtime_request", wanted["code"])
    assert rejected["status"] == "rejected" and "monthly cap reached" in rejected["notes"]
    fits = overtime(s, store, ada, "2026-06-11", 4)  # 20 + 4 reaches, not breaches, 24
    refused(
        "overtime_within_cap",
        act,
        store,
        "reject_overtime_over_cap",
        request=fits["code"],
        cap_hours=24,
        reason="cap",
    )
    assert status_of(store, "overtime_request", fits["code"]) == "requested"
    refused(
        "overtime_not_requested",
        act,
        store,
        "reject_overtime_over_cap",
        request=wanted["code"],
        cap_hours=1,
        reason="cap",
    )
    refused(
        "out_of_range",
        act,
        store,
        "reject_overtime_over_cap",
        request=fits["code"],
        cap_hours=0,
        reason="cap",
    )
