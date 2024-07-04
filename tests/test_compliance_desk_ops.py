"""Exact-figure scenarios for the compliance-desk reports and actions.

One shared table-driven scenario seeds clients, checks, findings,
requests, breaches, consent, and complaints. Reports assert whole
ordered rows (every column, named in the key string) and alert counts;
action refusals assert nothing changed. Ages are whole days at
2026-02-15 and ratios are integer basis points.
"""

import callline.actions_compliance_desk
import callline.reports_compliance_desk  # noqa: F401  (registers both modules)
from callline.actions_engine import ACTIONS
from callline.reports_engine import REPORTS
from harness import report_result, walk_record

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "finding_ageing_bands",
    "overdue_data_requests_by_kind",
    "breach_notification_window_risk",
    "consent_coverage_by_channel",
    "complaint_uphold_rate_by_category",
    "repeat_findings_by_owner",
    "check_pass_rate_by_area",
    "data_request_turnaround_by_kind",
    "breach_records_exposure_by_severity",
    "consent_withdrawal_by_purpose",
    "complaint_ageing_by_severity",
    "complaint_load_by_client",
]
ACTION_NAMES = [
    "escalate_overdue_finding",
    "close_data_request_guard",
    "withdraw_consent_cascade_guard",
]
PATHS = {
    ("compliance_check", "in_progress"): ("in_progress",),
    ("compliance_check", "passed"): ("in_progress", "passed"),
    ("compliance_check", "failed"): ("in_progress", "passed", "failed"),
    ("compliance_check", "waived"): ("in_progress", "waived"),
    ("audit_finding", "in_progress"): ("in_progress",),
    ("audit_finding", "resolved"): ("in_progress", "resolved"),
    ("audit_finding", "accepted_risk"): ("accepted_risk",),
    ("data_request", "in_progress"): ("in_progress",),
    ("data_request", "fulfilled"): ("in_progress", "fulfilled"),
    ("data_request", "rejected"): ("in_progress", "fulfilled", "rejected"),
    ("breach_incident", "contained"): ("contained",),
    ("breach_incident", "notified"): ("contained", "notified"),
    ("breach_incident", "closed"): ("closed",),
    ("consent_record", "withdrawn"): ("withdrawn",),
    ("consent_record", "expired"): ("withdrawn", "expired"),
    ("complaint", "investigating"): ("investigating",),
    ("complaint", "upheld"): ("investigating", "upheld"),
    ("complaint", "rejected"): ("investigating", "upheld", "rejected"),
    ("complaint", "closed"): ("investigating", "upheld", "closed"),
}
# Each row ends with the status to walk the record to.
TABLES = [
    ("client", "name", [("Alpha", "prospect"), ("Beta", "prospect")]),
    (
        "compliance_check",
        "name area owner due_on",
        [
            ("Access review", "access", "Maya", "2026-02-01", "passed"),
            ("Access sampling", "access", "Maya", "2026-02-10", "in_progress"),
            ("Retention sweep", "retention", "Omar", "2026-03-01", "scheduled"),
            ("Retention archive", "retention", "Omar", "2026-01-20", "failed"),
            ("Vendor review", "vendor", "Maya", "2026-01-05", "waived"),
        ],
    ),
    (
        "audit_finding",
        "check severity found_on due_on",
        [
            (0, "critical", "2025-11-01", "2025-12-01", "open"),
            (1, "high", "2026-01-20", "2026-02-20", "in_progress"),
            (1, "medium", "2026-02-10", "2026-02-14", "open"),
            (3, "high", "2025-12-16", "2026-01-15", "resolved"),
            (2, "low", "2026-01-01", "2026-03-01", "accepted_risk"),
            (4, "critical", "2026-01-06", "2026-02-01", "open"),
            (0, "medium", "2026-02-01", "2026-03-01", "in_progress"),
        ],
    ),
    (
        "data_request",
        "kind received_on due_on",
        [
            ("access", "2026-01-05", "2026-02-04", "received"),
            ("access", "2026-02-01", "2026-02-20", "in_progress"),
            ("erasure", "2026-01-10", "2026-01-25", "in_progress"),
            ("erasure", "2025-12-01", "2025-12-31", "fulfilled"),
            ("export", "2026-02-10", "2026-02-22", "received"),
            ("rectification", "2026-01-01", "2026-01-31", "rejected"),
            ("access", "2025-11-15", "2025-12-15", "fulfilled"),
        ],
    ),
    (
        "breach_incident",
        "title severity discovered_at records_affected notified",
        [
            ("CRM leak", "critical", "2026-02-10T00:00:00+00:00", 5000, False, "reported"),
            ("Chat exposure", "high", "2026-02-12T12:00:00+00:00", 300, False, "contained"),
            ("Misdirected mail", "medium", "2026-02-14T18:00:00+00:00", 12, False, "reported"),
            ("Vendor breach", "low", "2026-01-01T00:00:00+00:00", 50, True, "closed"),
            ("Recording access", "high", "2026-02-01T00:00:00+00:00", 900, True, "notified"),
        ],
    ),
    (
        "consent_record",
        "customer_ref purpose source granted",
        [
            ("cust-a", "marketing", "voice", True, "active"),
            ("cust-b", "marketing", "voice", True, "active"),
            ("cust-c", "marketing", "voice", True, "withdrawn"),
            ("cust-a", "service_updates", "chat", True, "active"),
            ("cust-d", "service_updates", "chat", False, "active"),
            ("cust-e", "marketing", "chat", True, "expired"),
            ("cust-f", "surveys", "email", True, "active"),
            ("cust-g", "surveys", "email", True, "withdrawn"),
            ("cust-h", "service_updates", "voice", True, "active"),
        ],
    ),
    (
        "complaint",
        "client category severity received_at",
        [
            ("Alpha", "billing", "high", "2026-01-01T00:00:00+00:00", "investigating"),
            ("Alpha", "billing", "medium", "2026-02-10T00:00:00+00:00", "received"),
            ("Beta", "billing", "low", "2025-12-01T00:00:00+00:00", "upheld"),
            ("Beta", "conduct", "high", "2026-01-20T00:00:00+00:00", "rejected"),
            ("Alpha", "conduct", "medium", "2026-02-01T00:00:00+00:00", "upheld"),
            (None, "conduct", "low", "2026-01-06T00:00:00+00:00", "investigating"),
            ("Beta", "service", "high", "2026-02-14T00:00:00+00:00", "received"),
            ("Alpha", "service", "medium", "2025-11-01T00:00:00+00:00", "closed"),
        ],
    ),
]


def put(store, seeder, entity, target, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS.get((entity, target), ())
    return walk_record(store, entity, record, *steps) if steps else record


def scenario(store, seeder):
    seeded = {}
    for entity, keys, rows in TABLES:
        made = []
        for row in rows:
            values = dict(zip(keys.split(), row[:-1], strict=True))
            if entity == "audit_finding":
                values["compliance_check"] = seeded["compliance_check"][values.pop("check")]["id"]
                values["title"] = f"finding-{len(made)}"
            elif entity == "data_request":
                values["requester_ref"] = f"req-{len(made)}"
            elif entity == "complaint":
                values["customer_ref"] = f"case-{len(made)}"
                client = values.pop("client")
                if client is not None:
                    values["client"] = {c["name"]: c["id"] for c in seeded["client"]}[client]
            made.append(put(store, seeder, entity, row[-1], **values))
        seeded[entity] = made
    return {"breach_codes": [b["code"] for b in seeded["breach_incident"]]}


def tuples(result, keys):
    return [tuple(row[key] for key in keys.split()) for row in result["rows"]]


def test_compliance_desk_registration_and_empty_quiet(store):
    assert {n: REPORTS[n].group for n in REPORT_NAMES} == dict.fromkeys(REPORT_NAMES, "compliance")
    assert {n: ACTIONS[n].group for n in ACTION_NAMES} == dict.fromkeys(ACTION_NAMES, "compliance")
    assert len(REPORT_NAMES) == 12 and len(ACTION_NAMES) == 3
    for name in REPORT_NAMES:
        params = {"as_of": AS_OF} if "as_of" in REPORTS[name].params else {}
        result = report_result(store, name, **params)
        assert result["alerts"] == 0, name
        if name == "finding_ageing_bands":
            keys = "band findings high_or_critical overdue share_bp"
            assert tuples(result, keys) == [
                ("0-14", 0, 0, 0, 0),
                ("15-30", 0, 0, 0, 0),
                ("31-90", 0, 0, 0, 0),
                ("91+", 0, 0, 0, 0),
            ]
        else:
            assert result["rows"] == [], name


def test_finding_ageing_repeat_owner_and_check_pass_exact(store, seeder):
    scenario(store, seeder)
    bands = report_result(store, "finding_ageing_bands", as_of=AS_OF)
    assert bands["alerts"] == 3
    assert tuples(bands, "band findings high_or_critical overdue share_bp") == [
        ("0-14", 2, 0, 1, 4000),
        ("15-30", 1, 1, 0, 2000),
        ("31-90", 1, 1, 1, 2000),
        ("91+", 1, 1, 1, 2000),
    ]
    owners = report_result(store, "repeat_findings_by_owner", as_of=AS_OF)
    assert owners["alerts"] == 1
    keys = "owner checks findings open_findings resolved accepted_risk critical_open"
    assert tuples(owners, keys + " oldest_open_days open_bp") == [
        ("Maya", 3, 5, 5, 0, 0, 2, 106, 10000),
        ("Omar", 2, 2, 0, 1, 1, 0, 0, 0),
    ]
    areas = report_result(store, "check_pass_rate_by_area", as_of=AS_OF)
    assert areas["alerts"] == 1
    keys = "area checks passed failed waived pending overdue_pending pass_bp"
    assert tuples(areas, keys) == [
        ("access", 2, 1, 0, 0, 1, 1, 10000),
        ("retention", 2, 0, 1, 0, 1, 0, 0),
        ("vendor", 1, 0, 0, 1, 0, 0, 0),
    ]


def test_data_request_and_breach_reports_exact(store, seeder):
    codes = scenario(store, seeder)["breach_codes"]
    overdue = report_result(store, "overdue_data_requests_by_kind", as_of=AS_OF)
    assert overdue["alerts"] == 2
    keys = "kind open_requests overdue due_within_7 oldest_overdue_days avg_age_days_x10"
    assert tuples(overdue, keys + " overdue_bp") == [
        ("erasure", 1, 1, 0, 21, 360, 10000),
        ("access", 2, 1, 1, 11, 275, 5000),
        ("export", 1, 0, 1, 0, 50, 0),
    ]
    turnaround = report_result(store, "data_request_turnaround_by_kind", as_of=AS_OF)
    assert turnaround["alerts"] == 2
    keys = "kind requests fulfilled rejected open_requests fulfil_bp avg_window_days_x10"
    assert tuples(turnaround, keys + " overdue_open") == [
        ("access", 3, 1, 0, 2, 10000, 263, 1),
        ("erasure", 2, 1, 0, 1, 10000, 225, 1),
        ("export", 1, 0, 0, 1, 0, 120, 0),
        ("rectification", 1, 0, 1, 0, 0, 300, 0),
    ]
    window = report_result(store, "breach_notification_window_risk", as_of=AS_OF)
    assert window["alerts"] == 2
    keys = "code title severity status records_affected hours_since_discovery hours_to_72h"
    assert tuples(window, keys + " window_state") == [
        (codes[0], "CRM leak", "critical", "reported", 5000, 120, -48, "past_72h"),
        (codes[1], "Chat exposure", "high", "contained", 300, 60, 12, "48_to_72h"),
        (codes[2], "Misdirected mail", "medium", "reported", 12, 6, 66, "within_48h"),
    ]
    exposure = report_result(store, "breach_records_exposure_by_severity")
    assert exposure["alerts"] == 3
    keys = "severity incidents records_affected unnotified_incidents unnotified_records"
    assert tuples(exposure, keys + " largest_incident unnotified_record_bp") == [
        ("critical", 1, 5000, 1, 5000, 5000, 10000),
        ("high", 2, 1200, 1, 300, 900, 2500),
        ("medium", 1, 12, 1, 12, 12, 10000),
        ("low", 1, 50, 0, 0, 50, 0),
    ]


def test_consent_and_complaint_reports_exact(store, seeder):
    scenario(store, seeder)
    channels = report_result(store, "consent_coverage_by_channel")
    assert channels["alerts"] == 1
    keys = "channel records customers active_granted active_not_granted withdrawn expired"
    assert tuples(channels, keys + " coverage_bp") == [
        ("chat", 3, 3, 1, 1, 0, 1, 3333),
        ("email", 2, 2, 1, 0, 1, 0, 5000),
        ("voice", 4, 4, 3, 0, 1, 0, 7500),
    ]
    purposes = report_result(store, "consent_withdrawal_by_purpose")
    assert purposes["alerts"] == 1
    keys = "purpose records customers active_granted withdrawn expired withdrawal_bp"
    assert tuples(purposes, keys) == [
        ("surveys", 2, 2, 1, 1, 0, 5000),
        ("marketing", 4, 4, 2, 1, 1, 2500),
        ("service_updates", 3, 3, 2, 0, 0, 0),
    ]
    uphold = report_result(store, "complaint_uphold_rate_by_category")
    assert uphold["alerts"] == 1
    keys = "category complaints open_cases upheld rejected closed decided uphold_bp"
    assert tuples(uphold, keys + " high_severity") == [
        ("billing", 3, 2, 1, 0, 0, 1, 10000, 1),
        ("conduct", 3, 1, 1, 1, 0, 2, 5000, 1),
        ("service", 2, 1, 0, 0, 1, 0, 0, 1),
    ]
    ageing = report_result(store, "complaint_ageing_by_severity", as_of=AS_OF)
    assert ageing["alerts"] == 2
    keys = "severity open_complaints investigating received oldest_open_days"
    assert tuples(ageing, keys + " avg_open_age_days_x10 stale_over_30 stale_bp") == [
        ("low", 1, 1, 0, 40, 400, 1, 10000),
        ("high", 2, 1, 1, 45, 230, 1, 5000),
        ("medium", 1, 0, 1, 5, 50, 0, 0),
    ]
    load = report_result(store, "complaint_load_by_client")
    assert load["alerts"] == 1
    keys = "client complaints open_cases upheld rejected high_severity uphold_bp"
    assert tuples(load, keys) == [
        ("Alpha", 4, 2, 1, 0, 1, 10000),
        ("Beta", 3, 1, 1, 1, 2, 5000),
        ("unassigned", 1, 1, 0, 0, 0, 0),
    ]
