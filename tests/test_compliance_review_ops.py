"""Review depth tests for the compliance group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "compliance_check_load_review",
    "audit_finding_severity_review",
    "data_request_horizon_review",
    "data_request_kind_review",
    "breach_incident_review",
    "consent_purpose_review",
    "complaint_category_review",
    "client_complaint_review",
]


def test_compliance_review_registered(store):
    assert_desk_registered(REPORTS, [], "compliance")


def test_compliance_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("compliance_check_load_review", ("--as-of", "2026-01-15")),
            ("audit_finding_severity_review", ("--as-of", "2026-01-15")),
            ("data_request_horizon_review", ("--as-of", "2026-01-15")),
            ("data_request_kind_review", ()),
            ("breach_incident_review", ()),
            ("consent_purpose_review", ()),
            ("complaint_category_review", ()),
            ("client_complaint_review", ()),
        ],
    )


def seed_compliance_review(seeder, store):

    check1 = seeder.seed(
        "compliance_check",
        name="PCI Review",
        area="payments",
        due_on="2026-01-10",
        owner="ann",
        evidence_ref="ev-1",
    )
    check2 = seeder.seed(
        "compliance_check",
        name="GDPR Review",
        area="privacy",
        due_on="2026-02-01",
        owner="bob",
        evidence_ref="ev-2",
    )
    seeder.seed(
        "compliance_check",
        name="PCI Followup",
        area="payments",
        due_on="2026-03-01",
        owner="ann",
        evidence_ref="ev-3",
    )
    move_record(store, "compliance_check", check1, "in_progress")
    move_record(store, "compliance_check", check1, "passed")
    move_record(store, "compliance_check", check1, "failed")
    move_record(store, "compliance_check", check2, "in_progress")
    move_record(store, "compliance_check", check2, "passed")
    f1 = seeder.seed(
        "audit_finding",
        compliance_check=check1["id"],
        title="Token storage",
        severity="critical",
        found_on="2026-01-05",
        due_on="2026-01-12",
    )
    seeder.seed(
        "audit_finding",
        compliance_check=check1["id"],
        title="Log retention",
        severity="medium",
        found_on="2026-01-05",
        due_on="2026-02-15",
    )
    f3 = seeder.seed(
        "audit_finding",
        compliance_check=check2["id"],
        title="Access review",
        severity="high",
        found_on="2026-01-06",
        due_on="2026-01-20",
    )
    move_record(store, "audit_finding", f1, "in_progress")
    move_record(store, "audit_finding", f3, "in_progress")
    move_record(store, "audit_finding", f3, "resolved")
    d1 = seeder.seed(
        "data_request",
        requester_ref="cust-1",
        kind="access",
        received_on="2026-01-01",
        due_on="2026-01-10",
    )
    seeder.seed(
        "data_request",
        requester_ref="cust-2",
        kind="erasure",
        received_on="2026-01-10",
        due_on="2026-01-20",
    )
    seeder.seed(
        "data_request",
        requester_ref="cust-3",
        kind="access",
        received_on="2026-01-12",
        due_on="2026-03-01",
    )
    d4 = seeder.seed(
        "data_request",
        requester_ref="cust-4",
        kind="export",
        received_on="2025-12-01",
        due_on="2025-12-20",
    )
    move_record(store, "data_request", d1, "in_progress")
    move_record(store, "data_request", d4, "in_progress")
    move_record(store, "data_request", d4, "fulfilled")
    b1 = seeder.seed(
        "breach_incident",
        title="Mailbox exposure",
        severity="high",
        discovered_at="2026-01-08T09:00:00+00:00",
        records_affected=500,
        notified=True,
    )
    b2 = seeder.seed(
        "breach_incident",
        title="Lost laptop",
        severity="medium",
        discovered_at="2026-01-09T09:00:00+00:00",
        records_affected=20,
        notified=False,
    )
    move_record(store, "breach_incident", b1, "contained")
    move_record(store, "breach_incident", b1, "notified")
    move_record(store, "breach_incident", b2, "contained")
    seeder.seed(
        "consent_record",
        customer_ref="cust-1",
        purpose="marketing",
        granted=True,
        captured_at="2026-01-01T10:00:00+00:00",
        source="web",
    )
    c2 = seeder.seed(
        "consent_record",
        customer_ref="cust-2",
        purpose="marketing",
        granted=True,
        captured_at="2026-01-02T10:00:00+00:00",
        source="phone",
    )
    seeder.seed(
        "consent_record",
        customer_ref="cust-3",
        purpose="recording",
        granted=False,
        captured_at="2026-01-03T10:00:00+00:00",
        source="web",
    )
    move_record(store, "consent_record", c2, "withdrawn")
    client = seeder.seed("client", name="Alpha", industry="retail")
    client2 = seeder.seed("client", name="Beta", industry="travel")
    p1 = seeder.seed(
        "complaint",
        client=client["id"],
        customer_ref="cust-1",
        category="billing",
        severity="high",
        received_at="2026-01-12T10:00:00+00:00",
    )
    p2 = seeder.seed(
        "complaint",
        client=client["id"],
        customer_ref="cust-2",
        category="billing",
        severity="low",
        received_at="2026-01-13T10:00:00+00:00",
    )
    seeder.seed(
        "complaint",
        client=client2["id"],
        customer_ref="cust-3",
        category="service",
        severity="medium",
        received_at="2026-01-14T10:00:00+00:00",
    )
    move_record(store, "complaint", p1, "investigating")
    move_record(store, "complaint", p2, "investigating")
    move_record(store, "complaint", p2, "upheld")
    move_record(store, "complaint", p2, "closed")


def test_compliance_check_load_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "compliance_check_load_review", as_of="2026-01-15"),
        "area status checks overdue owners earliest_due ",
        ("payments", "failed", 1, 1, 1, "2026-01-10"),
        ("payments", "scheduled", 1, 0, 1, "2026-03-01"),
        ("privacy", "passed", 1, 0, 1, "2026-02-01"),
    )


def test_audit_finding_severity_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "audit_finding_severity_review", as_of="2026-01-15"),
        "severity status findings overdue checks earliest_due ",
        ("critical", "in_progress", 1, 1, 1, "2026-01-12"),
        ("high", "resolved", 1, 0, 1, "2026-01-20"),
        ("medium", "open", 1, 0, 1, "2026-02-15"),
    )


def test_data_request_horizon_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "data_request_horizon_review", as_of="2026-01-15"),
        "horizon requests kinds earliest_due ",
        ("overdue", 1, 1, "2026-01-10"),
        ("within_week", 1, 1, "2026-01-20"),
        ("later", 1, 1, "2026-03-01"),
    )


def test_data_request_kind_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "data_request_kind_review"),
        "kind status requests first_received latest_due window_days ",
        ("access", "in_progress", 1, "2026-01-01", "2026-01-10", 9),
        ("access", "received", 1, "2026-01-12", "2026-03-01", 48),
        ("erasure", "received", 1, "2026-01-10", "2026-01-20", 10),
        ("export", "fulfilled", 1, "2025-12-01", "2025-12-20", 19),
    )


def test_breach_incident_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "breach_incident_review"),
        "severity incidents records_affected notified closed "
        "contained_or_notified largest_incident ",
        ("high", 1, 500, 1, 0, 1, 500),
        ("medium", 1, 20, 0, 0, 1, 20),
    )


def test_consent_purpose_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "consent_purpose_review"),
        "purpose records granted active withdrawn expired sources ",
        ("marketing", 2, 2, 1, 1, 0, 2),
        ("recording", 1, 0, 1, 0, 0, 1),
    )


def test_complaint_category_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "complaint_category_review"),
        "category severity complaints open_complaints closed clients ",
        ("billing", "high", 1, 1, 0, 1),
        ("billing", "low", 1, 0, 1, 1),
        ("service", "medium", 1, 1, 0, 1),
    )


def test_client_complaint_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "client_complaint_review"),
        "client name complaints open_complaints high_severity latest_received ",
        ("CLI-0001", "Alpha", 2, 1, 1, "2026-01-13T10:00:00+00:00"),
        ("CLI-0002", "Beta", 1, 1, 0, "2026-01-14T10:00:00+00:00"),
    )
