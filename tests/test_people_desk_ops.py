"""Exact-figure scenarios for the people-desk reports and actions.

One shared table-driven scenario seeds agents, teams, memberships,
skills, patterns, and roster entries at 2026-02-15. Reports assert
whole ordered rows (every column, named in the key string) and alert
counts; action refusals are table-driven and assert nothing changed.
Ages are whole days and ratios are integer basis points.
"""

import callline.actions_people_desk
import callline.reports_people_depth
import callline.reports_people_desk  # noqa: F401  (registers both modules)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    named_queue,
    refuse_action,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "team_capacity_headroom_by_team",
    "team_role_mix_by_team",
    "team_membership_tenure_bands",
    "team_churn_by_team",
    "skill_depth_by_skill",
    "skill_expert_shortage_by_skill",
    "team_skill_depth_by_team",
    "agent_skill_breadth_bands",
    "skill_expiry_window_by_skill",
    "language_coverage_by_language",
    "language_coverage_by_team",
    "pattern_load_by_pattern",
    "roster_load_by_weekday",
    "roster_load_by_agent_window",
    "agent_tenure_bands",
    "tenure_mix_by_team",
    "tenure_mix_by_employment",
    "hiring_cohort_tenure_by_year",
    "team_queue_capacity_by_queue",
]
ACTION_NAMES = [
    "assign_agent_to_team_guard",
    "promote_team_member_guard",
    "renew_agent_skill_guard",
    "retire_shift_pattern_guard",
    "disband_team_guard",
]


def banded_zero(columns, labels):
    return columns, [(label,) + (0,) * (len(columns.split()) - 1) for label in labels]


PATHS = {
    ("agent", "training"): ("training",),
    ("agent", "active"): ("training", "active"),
    ("agent", "on_leave"): ("training", "active", "on_leave"),
    ("team", "active"): ("active",),
    ("team", "disbanded"): ("active", "disbanded"),
    ("team_member", "left"): ("left",),
    ("skill", "active"): ("active",),
    ("agent_skill", "expired"): ("expired",),
    ("agent_skill", "revoked"): ("revoked",),
    ("shift_pattern", "active"): ("active",),
    ("shift_pattern", "retired"): ("active", "retired"),
    ("roster_entry", "published"): ("published",),
    ("roster_entry", "worked"): ("published", "worked"),
    ("roster_entry", "absent"): ("published", "worked", "absent"),
    ("roster_entry", "cancelled"): ("cancelled",),
}
# Each row ends with the status to walk the record to.
TABLES = [
    (
        "agent",
        "name hired_on employment languages",
        [
            ("Maya", "2024-02-15", "full_time", "en,ar", "active"),
            ("Omar", "2025-02-15", "full_time", "en,fr", "active"),
            ("Lena", "2025-08-15", "part_time", "en,de", "active"),
            ("Yusuf", "2025-11-17", "full_time", "ar,en", "active"),
            ("Priya", "2025-12-17", "full_time", "en,es", "training"),
            ("Tomas", "2026-01-16", "contractor", "en", "active"),
            ("Sara", "2023-02-15", "full_time", "ar,fr,en", "on_leave"),
            ("Noah", "2025-05-17", "part_time", "fr,en", "active"),
        ],
    ),
    (
        "team",
        "name max_size queue location",
        [
            ("Alpha", 4, "Voice", "Cairo", "active"),
            ("Beta", 3, "Chat", "Cairo", "active"),
            ("Gamma", 2, None, "Giza", "forming"),
            ("Delta", 5, "Voice", "Giza", "disbanded"),
        ],
    ),
    (
        "team_member",
        "team agent role joined_on",
        [
            ("Gamma", "Omar", "agent", "2025-01-15", "left"),
            ("Beta", "Lena", "agent", "2025-06-15", "left"),
            ("Delta", "Maya", "team_lead", "2024-03-01", "left"),
            ("Alpha", "Maya", "team_lead", "2025-02-15", "active"),
            ("Alpha", "Omar", "senior", "2025-08-15", "active"),
            ("Alpha", "Lena", "agent", "2025-11-17", "active"),
            ("Alpha", "Tomas", "qa", "2026-01-16", "active"),
            ("Beta", "Yusuf", "team_lead", "2025-11-17", "active"),
            ("Beta", "Noah", "senior", "2025-05-17", "active"),
            ("Beta", "Sara", "agent", "2024-02-15", "active"),
            ("Gamma", "Priya", "agent", "2026-01-16", "active"),
        ],
    ),
    (
        "skill",
        "name category certification_required",
        [
            ("Billing", "support", True, "active"),
            ("Retention", "sales", True, "active"),
            ("Technical", "support", False, "active"),
        ],
    ),
    (
        "agent_skill",
        "agent skill level certified_on expires_on",
        [
            ("Maya", "Billing", 5, "2025-02-15", "2026-03-17", "active"),
            ("Maya", "Retention", 4, "2025-02-15", "2027-02-15", "active"),
            ("Omar", "Billing", 4, "2025-03-01", "2026-02-20", "active"),
            ("Omar", "Technical", 3, "2025-05-16", "2026-05-16", "active"),
            ("Lena", "Billing", 2, "2025-09-01", "2026-01-15", "active"),
            ("Lena", "Technical", 5, "2025-09-01", "2026-04-16", "active"),
            ("Yusuf", "Retention", 5, "2025-12-01", "2026-02-15", "active"),
            ("Yusuf", "Billing", 3, "2025-12-01", None, "active"),
            ("Noah", "Retention", 2, "2025-06-01", "2025-12-17", "expired"),
            ("Noah", "Technical", 4, "2025-06-01", "2026-11-15", "active"),
            ("Sara", "Billing", 4, "2024-02-15", "2026-08-15", "active"),
            ("Tomas", "Technical", 1, "2026-01-20", "2026-03-01", "active"),
            ("Tomas", "Billing", 3, "2026-01-20", "2026-07-20", "revoked"),
            ("Priya", "Retention", 1, "2026-01-10", "2026-06-15", "active"),
        ],
    ),
    (
        "shift_pattern",
        "name start_time end_time break_minutes days",
        [
            ("Early", "06:00", "14:00", 30, "mon-fri", "active"),
            ("Late", "14:00", "22:30", 45, "mon-sat", "active"),
            ("Night", "22:00", "06:00", 60, "daily", "active"),
            ("Weekend", "09:00", "17:00", 30, "sat,sun", "draft"),
            ("Legacy", "08:00", "16:00", 30, "mon-fri", "retired"),
        ],
    ),
    (
        "roster_entry",
        "agent pattern work_date queue",
        [
            ("Maya", "Early", "2026-02-16", "Voice", "published"),
            ("Maya", "Early", "2026-02-17", "Voice", "planned"),
            ("Omar", "Late", "2026-02-16", "Voice", "published"),
            ("Omar", "Late", "2026-02-10", "Voice", "worked"),
            ("Lena", "Night", "2026-02-16", "Chat", "planned"),
            ("Lena", "Night", "2026-02-09", "Chat", "absent"),
            ("Yusuf", "Early", "2026-02-15", "Chat", "published"),
            ("Yusuf", "Late", "2026-02-20", "Chat", "planned"),
            ("Noah", "Late", "2026-02-16", "Chat", "published"),
            ("Noah", "Weekend", "2026-02-21", None, "planned"),
            ("Tomas", "Night", "2026-02-14", "Voice", "absent"),
            ("Tomas", "Early", "2026-02-18", "Voice", "cancelled"),
            ("Sara", "Early", "2026-02-16", "Voice", "planned"),
            ("Priya", "Weekend", "2026-02-22", None, "planned"),
            ("Maya", "Legacy", "2026-01-05", "Voice", "worked"),
            ("Omar", "Weekend", "2026-02-08", None, "cancelled"),
        ],
    ),
]
REFS = {
    "team": "team",
    "agent": "agent",
    "skill": "skill",
    "pattern": "shift_pattern",
    "queue": "queue",
}


def put(store, seeder, entity, target, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS.get((entity, target), ())
    return walk_record(store, entity, record, *steps) if steps else record


def scenario(store, seeder):
    seeded: dict[str, dict[str, dict]] = {
        "queue": {n: named_queue(seeder, n) for n in ("Voice", "Chat")}
    }
    for entity, keys, rows in TABLES:
        made = {}
        for row in rows:
            values = dict(zip(keys.split(), row[:-1], strict=True))
            if entity == "agent":
                values |= {"email": f"{values['name']}@example.test", "employee_no": values["name"]}
            for field in list(values):
                if field in REFS and isinstance(values[field], str):
                    values[field] = seeded[REFS[field]][values[field]]["id"]
            pair = entity in ("team_member", "agent_skill")
            key = (
                f"{row[0]}:{row[2]}"
                if entity == "roster_entry"
                else f"{row[0]}:{row[1]}"
                if pair
                else str(row[0])
            )
            made[key] = put(store, seeder, entity, row[-1], **values)
        seeded[entity] = made
    return seeded


def test_people_desk_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "people")
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    from callline.reports_engine import REPORTS

    assert all("CAST(" not in REPORTS[name].sql.upper() for name in REPORT_NAMES)
    banded = {
        "team_membership_tenure_bands": banded_zero(
            "band members teams agents leads share_bp", ("0-89", "90-364", "365-729", "730+")
        ),
        "agent_skill_breadth_bands": banded_zero(
            "band agents expert_agents share_bp", ("0", "1", "2", "3+")
        ),
        "language_coverage_by_language": banded_zero(
            "language speakers share_bp teams_covered expert_speakers "
            "on_leave_speakers uncovered_teams",
            ("ar", "de", "en", "es", "fr"),
        ),
        "roster_load_by_weekday": banded_zero(
            "weekday entries agents patterns planned published worked "
            "absent cancelled absent_bp share_bp",
            ("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"),
        ),
        "agent_tenure_bands": banded_zero(
            "band agents active training on_leave share_bp avg_days_x10",
            ("0-89", "90-364", "365-729", "730+"),
        ),
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded)


def test_team_capacity_and_role_mix_exact(store, seeder):
    scenario(store, seeder)
    capacity = report_result(store, "team_capacity_headroom_by_team")
    assert capacity["alerts"] == 2
    keys = "team status max_size members headroom utilisation_bp leads senior_plus qa"
    assert row_tuples(capacity, keys) == [
        ("Alpha", "active", 4, 4, 0, 10000, 1, 2, 1),
        ("Beta", "active", 3, 3, 0, 10000, 1, 2, 0),
        ("Gamma", "forming", 2, 1, 1, 5000, 0, 0, 0),
        ("Delta", "disbanded", 5, 0, 5, 0, 0, 0, 0),
    ]
    roles = report_result(store, "team_role_mix_by_team")
    assert roles["alerts"] == 0
    keys = "team members agents seniors leads qa lead_bp senior_plus_bp members_per_lead_x10"
    assert row_tuples(roles, keys) == [
        ("Alpha", 4, 1, 1, 1, 1, 2500, 5000, 40),
        ("Beta", 3, 1, 1, 1, 0, 3333, 6666, 30),
        ("Gamma", 1, 1, 0, 0, 0, 0, 0, 10),
        ("Delta", 0, 0, 0, 0, 0, 0, 0, 0),
    ]


def test_membership_tenure_and_churn_exact(store, seeder):
    scenario(store, seeder)
    bands = report_result(store, "team_membership_tenure_bands", as_of=AS_OF)
    assert bands["alerts"] == 0
    assert row_tuples(bands, "band members teams agents leads share_bp") == [
        ("0-89", 2, 2, 2, 0, 2500),
        ("90-364", 4, 2, 4, 1, 5000),
        ("365-729", 1, 1, 1, 1, 1250),
        ("730+", 1, 1, 1, 0, 1250),
    ]
    churn = report_result(store, "team_churn_by_team", as_of=AS_OF)
    assert churn["alerts"] == 2
    keys = "team status active left_members total left_bp avg_active_days_x10 oldest_active_days"
    assert row_tuples(churn, keys) == [
        ("Delta", "disbanded", 0, 1, 1, 10000, 0, 0),
        ("Gamma", "forming", 1, 1, 2, 5000, 300, 30),
        ("Beta", "active", 3, 1, 4, 2500, 3650, 731),
        ("Alpha", "active", 4, 0, 4, 0, 1672, 365),
    ]


def test_skill_depth_and_shortage_exact(store, seeder):
    scenario(store, seeder)
    depth = report_result(store, "skill_depth_by_skill", as_of=AS_OF)
    assert depth["alerts"] == 3
    keys = "skill category certified experts novices avg_level_x100 expert_bp expired revoked"
    assert row_tuples(depth, keys + " expiring_30") == [
        ("Technical", "support", 4, 2, 1, 325, 5000, 0, 0, 1),
        ("Billing", "support", 5, 3, 1, 360, 6000, 0, 1, 2),
        ("Retention", "sales", 3, 2, 1, 333, 6666, 1, 0, 1),
    ]
    shortage = report_result(store, "skill_expert_shortage_by_skill")
    assert shortage["alerts"] == 2
    assert row_tuples(shortage, "skill certified experts top_level expert_teams shortage") == [
        ("Retention", 3, 2, 5, 2, 1),
        ("Technical", 4, 2, 5, 2, 1),
    ]


def test_team_skill_depth_and_breadth_exact(store, seeder):
    scenario(store, seeder)
    depth = report_result(store, "team_skill_depth_by_team")
    assert depth["alerts"] == 0
    keys = "team members skilled_members skill_rows distinct_skills expert_members avg_level_x100"
    assert row_tuples(depth, keys + " skilled_bp unskilled_members") == [
        ("Delta", 0, 0, 0, 0, 0, 0, 0, 0),
        ("Alpha", 4, 4, 7, 3, 3, 342, 10000, 0),
        ("Beta", 3, 3, 4, 3, 3, 400, 10000, 0),
        ("Gamma", 1, 1, 1, 1, 0, 100, 10000, 0),
    ]
    breadth = report_result(store, "agent_skill_breadth_bands")
    assert breadth["alerts"] == 1
    assert row_tuples(breadth, "band agents expert_agents share_bp") == [
        ("0", 0, 0, 0),
        ("1", 2, 1, 3333),
        ("2", 4, 4, 6666),
        ("3+", 0, 0, 0),
    ]


def test_skill_expiry_and_language_coverage_exact(store, seeder):
    scenario(store, seeder)
    expiry = report_result(store, "skill_expiry_window_by_skill", as_of=AS_OF)
    assert expiry["alerts"] == 1
    keys = "skill active overdue_active due_0_30 due_31_90 due_after_90 no_expiry expired_status"
    assert row_tuples(expiry, keys + " at_risk_bp") == [
        ("Billing", 5, 1, 2, 0, 1, 1, 0, 6000),
        ("Retention", 3, 0, 1, 0, 2, 0, 1, 3333),
        ("Technical", 4, 0, 1, 2, 1, 0, 0, 2500),
    ]
    langs = report_result(store, "language_coverage_by_language")
    assert langs["alerts"] == 2
    keys = "language speakers share_bp teams_covered expert_speakers on_leave_speakers"
    assert row_tuples(langs, keys + " uncovered_teams") == [
        ("es", 0, 0, 0, 0, 0, 2),
        ("de", 1, 1666, 1, 1, 0, 1),
        ("ar", 2, 3333, 2, 2, 1, 0),
        ("fr", 2, 3333, 2, 2, 1, 0),
        ("en", 6, 10000, 2, 5, 1, 0),
    ]


def test_language_by_team_and_pattern_load_exact(store, seeder):
    scenario(store, seeder)
    teams = report_result(store, "language_coverage_by_team")
    assert teams["alerts"] == 2
    keys = "team members en ar fr es de multilingual multilingual_bp uncovered_languages"
    assert row_tuples(teams, keys) == [
        ("Delta", 0, 0, 0, 0, 0, 0, 0, 0, 5),
        ("Gamma", 1, 1, 0, 0, 1, 0, 1, 10000, 3),
        ("Beta", 3, 3, 2, 2, 0, 0, 3, 10000, 2),
        ("Alpha", 4, 4, 1, 1, 0, 1, 3, 7500, 1),
    ]
    patterns = report_result(store, "pattern_load_by_pattern")
    assert patterns["alerts"] == 1
    keys = "pattern status start_time end_time break_minutes gross_minutes net_minutes"
    keys += " roster_entries agents published worked absent cancelled absent_bp"
    assert row_tuples(patterns, keys) == [
        ("Early", "active", "06:00", "14:00", 30, 480, 450, 5, 4, 2, 0, 0, 1, 0),
        ("Late", "active", "14:00", "22:30", 45, 510, 465, 4, 3, 2, 1, 0, 0, 0),
        ("Night", "active", "22:00", "06:00", 60, 480, 420, 3, 2, 0, 0, 2, 0, 10000),
        ("Weekend", "draft", "09:00", "17:00", 30, 480, 450, 3, 3, 0, 0, 0, 1, 0),
        ("Legacy", "retired", "08:00", "16:00", 30, 480, 450, 1, 1, 0, 1, 0, 0, 0),
    ]


def test_roster_weekday_and_window_load_exact(store, seeder):
    scenario(store, seeder)
    weekdays = report_result(store, "roster_load_by_weekday")
    assert weekdays["alerts"] == 2
    keys = "weekday entries agents patterns planned published worked absent cancelled"
    assert row_tuples(weekdays, keys + " absent_bp share_bp") == [
        ("monday", 7, 5, 4, 2, 3, 1, 1, 0, 5000, 4375),
        ("sunday", 3, 3, 2, 1, 1, 0, 0, 1, 0, 1875),
        ("tuesday", 2, 2, 2, 1, 0, 1, 0, 0, 0, 1250),
        ("saturday", 2, 2, 2, 1, 0, 0, 1, 0, 10000, 1250),
        ("wednesday", 1, 1, 1, 0, 0, 0, 0, 1, 0, 625),
        ("friday", 1, 1, 1, 1, 0, 0, 0, 0, 0, 625),
        ("thursday", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    ]
    window = report_result(store, "roster_load_by_agent_window", as_of=AS_OF)
    assert window["alerts"] == 6
    keys = "agent agent_status entries planned published patterns queues span_days unpublished_bp"
    assert row_tuples(window, keys) == [
        ("Maya", "active", 2, 1, 1, 1, 1, 1, 5000),
        ("Noah", "active", 2, 1, 1, 2, 1, 5, 5000),
        ("Yusuf", "active", 2, 1, 1, 2, 1, 5, 5000),
        ("Lena", "active", 1, 1, 0, 1, 1, 0, 10000),
        ("Omar", "active", 1, 0, 1, 1, 1, 0, 0),
        ("Priya", "training", 1, 1, 0, 1, 0, 0, 10000),
        ("Sara", "on_leave", 1, 1, 0, 1, 1, 0, 10000),
    ]


def test_agent_tenure_bands_and_team_mix_exact(store, seeder):
    scenario(store, seeder)
    bands = report_result(store, "agent_tenure_bands", as_of=AS_OF)
    assert bands["alerts"] == 0
    keys = "band agents active training on_leave share_bp avg_days_x10"
    assert row_tuples(bands, keys) == [
        ("0-89", 2, 1, 1, 0, 2500, 450),
        ("90-364", 3, 3, 0, 0, 3750, 1826),
        ("365-729", 1, 1, 0, 0, 1250, 3650),
        ("730+", 2, 1, 0, 1, 2500, 9135),
    ]
    mix = report_result(store, "tenure_mix_by_team", as_of=AS_OF)
    assert mix["alerts"] == 1
    keys = "team members avg_tenure_days_x10 new_under_90 established_90_364 veteran_365_plus"
    assert row_tuples(mix, keys + " new_bp veteran_bp oldest_days") == [
        ("Gamma", 1, 600, 1, 0, 0, 10000, 0, 60),
        ("Alpha", 4, 3275, 1, 1, 2, 2500, 5000, 731),
        ("Beta", 3, 4866, 0, 2, 1, 0, 3333, 1096),
        ("Delta", 0, 0, 0, 0, 0, 0, 0, 0),
    ]


def test_tenure_by_employment_and_cohort_exact(store, seeder):
    scenario(store, seeder)
    employment = report_result(store, "tenure_mix_by_employment", as_of=AS_OF)
    assert employment["alerts"] == 1
    keys = "employment agents active training on_leave avg_days_x10 new_under_90"
    assert row_tuples(employment, keys + " veteran_365_plus new_bp veteran_bp") == [
        ("full_time", 5, 3, 1, 1, 4684, 1, 3, 2000, 6000),
        ("part_time", 2, 2, 0, 0, 2290, 0, 0, 0, 0),
        ("contractor", 1, 1, 0, 0, 300, 1, 0, 10000, 0),
    ]
    cohorts = report_result(store, "hiring_cohort_tenure_by_year", as_of=AS_OF)
    assert cohorts["alerts"] == 1
    keys = "cohort agents active training on_leave exited avg_days_x10 share_bp"
    assert row_tuples(cohorts, keys) == [
        ("2023", 1, 0, 0, 1, 0, 10960, 1250),
        ("2024", 1, 1, 0, 0, 0, 7310, 1250),
        ("2025", 5, 4, 1, 0, 0, 1946, 6250),
        ("2026", 1, 1, 0, 0, 0, 300, 1250),
    ]


def test_team_queue_capacity_exact(store, seeder):
    scenario(store, seeder)
    result = report_result(store, "team_queue_capacity_by_queue")
    assert result["alerts"] == 2
    keys = "queue teams active_teams capacity members headroom utilisation_bp leads"
    assert row_tuples(result, keys) == [
        ("Chat", 1, 1, 3, 3, 0, 10000, 1),
        ("Voice", 2, 1, 4, 4, 0, 10000, 1),
        ("unassigned", 1, 0, 2, 1, 1, 5000, 0),
    ]


def fresh_agent(store, seeder, name, hired_on="2025-06-01"):
    who = seeder.seed(
        "agent",
        name=name,
        email=f"{name}@example.test",
        employee_no=name,
        hired_on=hired_on,
        languages="en",
        employment="full_time",
    )
    return walk_record(store, "agent", who, "training", "active")


def fresh_team(store, seeder, name, max_size=3):
    team = seeder.seed("team", name=name, max_size=max_size)
    return walk_record(store, "team", team, "active")


def member_role(store, code):
    row = store.conn.execute("SELECT role FROM team_member WHERE code = ?", (code,)).fetchone()
    return row[0]


def test_assign_agent_to_team_guard_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    nia, ola = fresh_agent(store, seeder, "Nia"), fresh_agent(store, seeder, "Ola")
    epsilon = fresh_team(store, seeder, "Epsilon", max_size=2)
    base = {
        "agent": nia["code"],
        "team": epsilon["code"],
        "role": "senior",
        "joined_on": AS_OF,
        "reason": "cover the voice queue",
    }
    refusals = [
        ("assignment_reason_short", {**base, "reason": "short"}),
        ("assignment_role_unknown", {**base, "role": "manager"}),
        ("agent_not_active", {**base, "agent": seeded["agent"]["Priya"]["code"]}),
        ("team_not_active", {**base, "team": seeded["team"]["Gamma"]["code"]}),
        ("joined_before_hired", {**base, "joined_on": "2025-01-01"}),
        ("agent_already_in_team", {**base, "agent": seeded["agent"]["Maya"]["code"]}),
        (
            "team_at_capacity",
            {**base, "agent": ola["code"], "team": seeded["team"]["Alpha"]["code"]},
        ),
    ]
    for code, params in refusals:
        refuse_action(store, code, "assign_agent_to_team_guard", **params)
    count = store.conn.execute("SELECT COUNT(*) FROM team_member").fetchone()[0]
    assert count == 11
    result = act(store, "assign_agent_to_team_guard", **base)
    assert result == {
        "member": "TMB-0012",
        "agent": nia["code"],
        "team": epsilon["code"],
        "role": "senior",
        "members_after": 1,
        "headroom_after": 1,
        "leads_after": 0,
    }
    assert status_of(store, "team_member", result["member"]) == "active"


def test_promote_team_member_guard_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    ruth, epsilon = fresh_agent(store, seeder, "Ruth"), fresh_team(store, seeder, "Epsilon")
    ruth_member = seeder.seed(
        "team_member", team=epsilon["id"], agent=ruth["id"], role="senior", joined_on="2025-01-01"
    )
    members = seeded["team_member"]
    base = {
        "member": members["Alpha:Omar"]["code"],
        "new_role": "team_lead",
        "as_of": AS_OF,
        "reason": "ready to lead the team",
    }
    refusals = [
        ("promotion_reason_short", {**base, "reason": "short"}),
        ("promotion_role_unknown", {**base, "new_role": "manager"}),
        ("member_not_active", {**base, "member": members["Gamma:Omar"]["code"]}),
        ("team_not_active", {**base, "member": members["Gamma:Priya"]["code"], "new_role": "qa"}),
        (
            "agent_not_active",
            {**base, "member": members["Beta:Sara"]["code"], "new_role": "senior"},
        ),
        (
            "promotion_not_an_increase",
            {**base, "member": members["Alpha:Maya"]["code"], "new_role": "senior"},
        ),
        ("promotion_step_too_large", {**base, "member": members["Alpha:Lena"]["code"]}),
        (
            "promotion_tenure_short",
            {**base, "member": members["Alpha:Tomas"]["code"], "new_role": "senior"},
        ),
        ("promotion_needs_expert_skill", {**base, "member": ruth_member["code"]}),
    ]
    for code, params in refusals:
        refuse_action(store, code, "promote_team_member_guard", **params)
    assert member_role(store, base["member"]) == "senior"
    result = act(store, "promote_team_member_guard", **base)
    assert result == {
        "member": base["member"],
        "agent": seeded["agent"]["Omar"]["code"],
        "team": seeded["team"]["Alpha"]["code"],
        "role_from": "senior",
        "role_to": "team_lead",
        "days_in_team": 184,
        "leads_after": 2,
    }
    assert member_role(store, base["member"]) == "team_lead"


def test_renew_agent_skill_guard_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    skills = seeded["agent_skill"]
    base = {
        "agent_skill": skills["Maya:Billing"]["code"],
        "level": 5,
        "certified_on": AS_OF,
        "expires_on": "2027-02-15",
        "reason": "annual recertification passed",
    }
    refusals = [
        ("renewal_reason_short", {**base, "reason": "short"}),
        ("renewal_level_out_of_range", {**base, "level": 0}),
        ("skill_not_active", {**base, "agent_skill": skills["Noah:Retention"]["code"]}),
        ("agent_not_active", {**base, "agent_skill": skills["Sara:Billing"]["code"]}),
        (
            "renewal_level_downgrade",
            {**base, "agent_skill": skills["Omar:Billing"]["code"], "level": 3},
        ),
        ("renewal_not_newer", {**base, "certified_on": "2025-02-15"}),
        ("renewal_expiry_not_after_certification", {**base, "expires_on": AS_OF}),
        ("renewal_window_too_long", {**base, "expires_on": "2028-03-01"}),
        ("renewal_expiry_not_extended", {**base, "expires_on": "2026-03-01"}),
    ]
    for code, params in refusals:
        refuse_action(store, code, "renew_agent_skill_guard", **params)
    row = store.conn.execute(
        "SELECT level, certified_on, expires_on FROM agent_skill WHERE code = ?",
        (base["agent_skill"],),
    ).fetchone()
    assert tuple(row) == (5, "2025-02-15", "2026-03-17")
    result = act(store, "renew_agent_skill_guard", **base)
    assert result == {
        "agent_skill": base["agent_skill"],
        "agent": seeded["agent"]["Maya"]["code"],
        "skill": seeded["skill"]["Billing"]["code"],
        "level_from": 5,
        "level_to": 5,
        "certified_on": AS_OF,
        "expires_on": "2027-02-15",
        "validity_days": 365,
    }


def test_retire_shift_pattern_guard_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    split = seeder.seed(
        "shift_pattern",
        name="Split",
        start_time="10:00",
        end_time="18:00",
        break_minutes=30,
        days="mon-fri",
    )
    split = walk_record(store, "shift_pattern", split, "active")
    entry = seeder.seed(
        "roster_entry",
        agent=seeded["agent"]["Maya"]["id"],
        pattern=split["id"],
        work_date="2026-02-10",
    )
    walk_record(store, "roster_entry", entry, "published", "worked")
    base = {"pattern": split["code"], "as_of": AS_OF, "reason": "pattern no longer offered"}
    refusals = [
        ("retirement_reason_short", {**base, "reason": "short"}),
        ("pattern_already_retired", {**base, "pattern": seeded["shift_pattern"]["Legacy"]["code"]}),
        (
            "pattern_has_future_roster",
            {**base, "pattern": seeded["shift_pattern"]["Early"]["code"]},
        ),
    ]
    for code, params in refusals:
        refuse_action(store, code, "retire_shift_pattern_guard", **params)
    assert status_of(store, "shift_pattern", split["code"]) == "active"
    assert status_of(store, "shift_pattern", seeded["shift_pattern"]["Early"]["code"]) == "active"
    result = act(store, "retire_shift_pattern_guard", **base)
    assert result == {
        "pattern": split["code"],
        "status": "retired",
        "future_entries": 0,
        "past_entries": 1,
        "agents": 1,
    }


def test_disband_team_guard_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    nia, ola = fresh_agent(store, seeder, "Nia"), fresh_agent(store, seeder, "Ola")
    epsilon, zeta = fresh_team(store, seeder, "Epsilon"), fresh_team(store, seeder, "Zeta")
    lead = seeder.seed(
        "team_member", team=epsilon["id"], agent=nia["id"], role="team_lead", joined_on="2025-06-01"
    )
    seeder.seed(
        "team_member", team=zeta["id"], agent=ola["id"], role="agent", joined_on="2025-06-01"
    )
    base = {"team": epsilon["code"], "as_of": AS_OF, "reason": "queue moved to another site"}
    refusals = [
        ("disband_reason_short", {**base, "reason": "short"}),
        ("team_already_disbanded", {**base, "team": seeded["team"]["Delta"]["code"]}),
        ("disband_blocked_by_future_roster", {**base, "team": seeded["team"]["Alpha"]["code"]}),
        ("disband_needs_lead", {**base, "team": zeta["code"]}),
    ]
    for code, params in refusals:
        refuse_action(store, code, "disband_team_guard", **params)
    assert status_of(store, "team", epsilon["code"]) == "active"
    assert status_of(store, "team", zeta["code"]) == "active"
    result = act(store, "disband_team_guard", **base)
    assert result == {
        "team": epsilon["code"],
        "status": "disbanded",
        "members_left": 1,
        "member_codes": [lead["code"]],
        "leads_left": 1,
    }
    assert status_of(store, "team_member", lead["code"]) == "left"
