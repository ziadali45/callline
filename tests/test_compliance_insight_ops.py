"""Exact-figure scenarios for compliance insight reports and actions."""

import callline.actions_compliance_insight
import callline.reports_compliance_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "check_owner_workload",
    "finding_severity_by_area",
    "repeat_data_requesters",
    "breach_discovery_weekday",
    "consent_source_purpose_mix",
    "complaint_client_severity",
    "check_evidence_gaps",
    "finding_due_horizon",
]
ACTION_NAMES = [
    "waive_check_guard",
    "accept_finding_risk_guard",
    "reject_data_request_guard",
    "close_complaint_guard",
]


def scenario(store, seeder):
    alpha = seeder.seed("client", name="Alpha")
    access = seeder.seed(
        "compliance_check",
        name="Access review",
        area="access",
        owner="Maya",
        due_on="2026-02-01",
        evidence_ref="ev-1",
    )
    walk_record(store, "compliance_check", access, "in_progress")
    retention = seeder.seed(
        "compliance_check",
        name="Retention sweep",
        area="retention",
        owner="Omar",
        due_on="2026-03-01",
    )
    findings = []
    for check, severity, due_on, status in [
        (access, "critical", "2026-02-01", "open"),
        (access, "medium", "2026-02-20", "open"),
        (retention, "high", "2026-01-15", "resolved"),
        (retention, "low", "2026-04-01", "open"),
    ]:
        finding = seeder.seed(
            "audit_finding",
            compliance_check=check["id"],
            title=f"f-{severity}",
            severity=severity,
            found_on="2026-01-01",
            due_on=due_on,
        )
        if status == "resolved":
            walk_record(store, "audit_finding", finding, "in_progress", "resolved")
        findings.append(finding)
    for requester, kind, status in [
        ("cust-a", "access", "received"),
        ("cust-a", "erasure", "in_progress"),
        ("cust-b", "export", "fulfilled"),
    ]:
        request = seeder.seed(
            "data_request",
            requester_ref=requester,
            kind=kind,
            received_on="2026-01-10",
            due_on="2026-02-09",
        )
        if status != "received":
            walk_record(store, "data_request", request, "in_progress")
            if status == "fulfilled":
                walk_record(store, "data_request", request, "fulfilled")
    seeder.seed(
        "breach_incident",
        title="CRM leak",
        severity="critical",
        discovered_at="2026-02-09T00:00:00+00:00",
        records_affected=500,
        notified=False,
    )
    seeder.seed(
        "breach_incident",
        title="Mail error",
        severity="low",
        discovered_at="2026-02-09T12:00:00+00:00",
        records_affected=5,
        notified=True,
    )
    for purpose, source, granted, status in [
        ("marketing", "voice", True, "active"),
        ("marketing", "voice", True, "withdrawn"),
        ("surveys", "email", False, "active"),
    ]:
        consent = seeder.seed(
            "consent_record",
            customer_ref=f"c-{purpose}",
            purpose=purpose,
            source=source,
            granted=granted,
        )
        if status == "withdrawn":
            walk_record(store, "consent_record", consent, "withdrawn")
    for severity, status in [("high", "investigating"), ("medium", "upheld")]:
        complaint = seeder.seed(
            "complaint",
            client=alpha["id"],
            customer_ref="case-1",
            category="billing",
            received_at="2026-02-01T00:00:00+00:00",
            severity=severity,
        )
        if status != "received":
            walk_record(store, "complaint", complaint, "investigating")
            if status == "upheld":
                walk_record(store, "complaint", complaint, "upheld")
    return {"access": access, "retention": retention, "findings": findings}


def test_compliance_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "compliance")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_compliance_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    workload = report_result(store, "check_owner_workload", as_of=AS_OF)
    keys = "owner checks open_checks failed_checks findings open_findings overdue_findings"
    assert row_tuples(workload, keys) == [
        ("Maya", 1, 1, 0, 2, 2, 1),
        ("Omar", 1, 1, 0, 2, 1, 0),
    ]
    assert workload["alerts"] == 1
    severity = report_result(store, "finding_severity_by_area")
    keys = "area findings open_findings critical_open high_open resolved accepted_risk"
    assert row_tuples(severity, keys + " severe_open_bp") == [
        ("access", 2, 2, 1, 0, 0, 0, 5000),
        ("retention", 2, 1, 0, 0, 1, 0, 0),
    ]
    repeat = report_result(store, "repeat_data_requesters")
    keys = "requester_ref requests open_requests erasure_requests fulfilled rejected"
    assert row_tuples(repeat, keys + " first_received_on latest_due_on") == [
        ("cust-a", 2, 2, 1, 0, 0, "2026-01-10", "2026-02-09")
    ]
    weekday = report_result(store, "breach_discovery_weekday")
    keys = "weekday incidents records_affected unnotified largest_incident severe_incidents"
    assert row_tuples(weekday, keys) == [(1, 2, 505, 1, 500, 1)]
    consent = report_result(store, "consent_source_purpose_mix")
    keys = "source purpose records granted active_granted withdrawn expired active_granted_bp"
    assert row_tuples(consent, keys) == [
        ("voice", "marketing", 2, 2, 1, 1, 0, 5000),
        ("email", "surveys", 1, 0, 0, 0, 0, 0),
    ]
    complaints = report_result(store, "complaint_client_severity")
    keys = "client complaints high_severity open_complaints upheld rejected closed uphold_bp"
    assert row_tuples(complaints, keys) == [("Alpha", 2, 1, 1, 1, 0, 0, 10000)]
    gaps = report_result(store, "check_evidence_gaps")
    keys = "area status checks without_evidence with_evidence missing_bp earliest_due_on"
    assert row_tuples(gaps, keys) == [
        ("retention", "scheduled", 1, 1, 0, 10000, "2026-03-01"),
        ("access", "in_progress", 1, 0, 1, 0, "2026-02-01"),
    ]
    horizon = report_result(store, "finding_due_horizon", as_of=AS_OF)
    keys = "horizon findings critical high earliest_due_on share_bp"
    assert row_tuples(horizon, keys) == [
        ("overdue", 1, 1, 0, "2026-02-01", 3333),
        ("due_7d", 1, 0, 0, "2026-02-20", 3333),
        ("later", 1, 0, 0, "2026-04-01", 3333),
    ]


def test_compliance_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    refusals(
        store,
        "waive_check_guard",
        (
            "check_has_severe_finding",
            {"check": seeded["access"]["code"], "reason": "risk accepted"},
        ),
        ("waiver_reason_short", {"check": seeded["retention"]["code"], "reason": "short"}),
    )
    result = act(
        store, "waive_check_guard", check=seeded["retention"]["code"], reason="risk accepted"
    )
    exact(
        result,
        check=seeded["retention"]["code"],
        status="waived",
        area="retention",
        open_findings=1,
    )
    medium = seeded["findings"][1]
    result = act(
        store,
        "accept_finding_risk_guard",
        finding=medium["code"],
        review_on="2026-05-01",
        reason="compensating control",
    )
    exact(
        result,
        finding=medium["code"],
        status="accepted_risk",
        severity="medium",
        review_on="2026-05-01",
    )
    critical = seeded["findings"][0]
    refusals(
        store,
        "accept_finding_risk_guard",
        (
            "critical_risk_not_acceptable",
            {
                "finding": critical["code"],
                "review_on": "2026-05-01",
                "reason": "compensating control",
            },
        ),
        (
            "finding_not_open",
            {
                "finding": medium["code"],
                "review_on": "2026-05-01",
                "reason": "compensating control",
            },
        ),
    )
    request = seeder.seed(
        "data_request",
        requester_ref="cust-q",
        kind="access",
        received_on="2026-02-01",
        due_on="2026-03-03",
    )
    result = act(
        store,
        "reject_data_request_guard",
        request=request["code"],
        decided_on="2026-02-15",
        reason="identity not verified",
    )
    exact(
        result,
        request=request["code"],
        kind="access",
        status="rejected",
        basis="identity not verified",
    )
    refusals(
        store,
        "reject_data_request_guard",
        (
            "request_not_open",
            {
                "request": request["code"],
                "decided_on": "2026-02-15",
                "reason": "identity not verified",
            },
        ),
    )
    complaint = seeder.seed(
        "complaint",
        customer_ref="case-9",
        category="service",
        received_at="2026-02-01T00:00:00+00:00",
        severity="low",
    )
    walk_record(store, "complaint", complaint, "investigating", "upheld", "rejected")
    result = act(
        store, "close_complaint_guard", complaint=complaint["code"], reason="outcome explained"
    )
    exact(
        result,
        complaint=complaint["code"],
        status="closed",
        category="service",
        open_siblings=0,
    )
    assert status_of(store, "complaint", complaint["code"]) == "closed"
