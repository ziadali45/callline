"""Second variant scenario exact tests for the compliance group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_compliance_variant_ops import seed_compliance_variant


def seed_compliance_variant2(seeder, store):
    seed_compliance_variant(seeder, store)

    check = seeder.seed(
        "compliance_check",
        name="ISO Review",
        area="security",
        due_on="2026-04-15",
        owner="fay",
        evidence_ref="ev-20",
    )
    check2 = seeder.seed(
        "compliance_check",
        name="GDPR Annual",
        area="privacy",
        due_on="2026-05-01",
        owner="gil",
        evidence_ref="ev-21",
    )
    for entry, statuses in (
        (check, ("in_progress", "passed")),
        (check2, ("in_progress", "passed", "failed")),
    ):
        for status in statuses:
            move_record(store, "compliance_check", entry, status)
    for entry, title, severity, statuses in (
        (check, "Vendor access", "medium", ("in_progress", "resolved")),
        (check2, "Retention gap", "critical", ("in_progress",)),
    ):
        finding = seeder.seed(
            "audit_finding",
            compliance_check=entry["id"],
            title=title,
            severity=severity,
            found_on="2026-01-12",
            due_on="2026-02-12",
        )
        for status in statuses:
            move_record(store, "audit_finding", finding, status)
    for ref, kind, statuses in (
        ("cust-20", "export", ("in_progress", "fulfilled")),
        ("cust-21", "access", ("in_progress",)),
    ):
        request = seeder.seed(
            "data_request",
            requester_ref=ref,
            kind=kind,
            received_on="2026-01-06",
            due_on="2026-02-05",
        )
        for status in statuses:
            move_record(store, "data_request", request, status)
    breach = seeder.seed(
        "breach_incident",
        title="Archive exposure",
        severity="high",
        discovered_at="2026-01-13T09:00:00+00:00",
        records_affected=800,
        notified=True,
    )
    for status in ("contained", "notified"):
        move_record(store, "breach_incident", breach, status)
    for ref, purpose, granted, source, statuses in (
        ("cust-20", "marketing", True, "web", ()),
        ("cust-21", "recording", False, "phone", ()),
        ("cust-22", "marketing", True, "phone", ("withdrawn",)),
    ):
        consent = seeder.seed(
            "consent_record",
            customer_ref=ref,
            purpose=purpose,
            granted=granted,
            captured_at="2026-01-07T10:00:00+00:00",
            source=source,
        )
        for status in statuses:
            move_record(store, "consent_record", consent, status)
    client = seeder.seed("client", name="Zeta Logistics", industry="logistics")
    move_record(store, "client", client, "active")
    for ref, category, severity, statuses in (
        ("cust-20", "billing", "high", ("investigating", "upheld", "closed")),
        ("cust-21", "service", "low", ("investigating",)),
    ):
        complaint = seeder.seed(
            "complaint",
            client=client["id"],
            customer_ref=ref,
            category=category,
            severity=severity,
            received_at="2026-01-14T10:00:00+00:00",
        )
        for status in statuses:
            move_record(store, "complaint", complaint, status)


def test_compliance_owner_load_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "compliance_owner_load_review"),
        "owner checks passed failed in_progress earliest_due ",
        ("ann", 3, 0, 1, 1, "2026-01-10"),
        ("bob", 1, 1, 0, 0, "2026-02-01"),
        ("cara", 1, 1, 0, 0, "2026-02-15"),
        ("fay", 1, 1, 0, 0, "2026-04-15"),
        ("gil", 1, 0, 1, 0, "2026-05-01"),
    )


def test_finding_severity_age_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "finding_severity_age_review"),
        "severity findings resolved open_findings first_found earliest_due ",
        ("critical", 3, 0, 3, "2026-01-05", "2026-01-12"),
        ("high", 2, 2, 0, "2026-01-06", "2026-01-20"),
        ("medium", 2, 1, 1, "2026-01-05", "2026-02-12"),
    )


def test_data_request_type_mix_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "data_request_type_mix_review"),
        "kind requests fulfilled in_progress earliest_due ",
        ("access", 4, 0, 3, "2026-01-10"),
        ("erasure", 2, 1, 0, "2026-01-19"),
        ("export", 2, 2, 0, "2025-12-20"),
    )


def test_breach_severity_records_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "breach_severity_records_review"),
        "severity incidents records_affected notified closed ",
        ("high", 2, 1300, 2, 0),
        ("critical", 1, 1200, 1, 1),
        ("medium", 1, 20, 0, 0),
    )


def test_consent_purpose_source_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "consent_purpose_source_review"),
        "purpose source records granted withdrawn ",
        ("marketing", "phone", 2, 2, 2),
        ("marketing", "web", 3, 3, 0),
        ("recording", "phone", 2, 1, 1),
        ("recording", "web", 1, 0, 0),
    )


def test_complaint_client_severity_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "complaint_client_severity_review"),
        "client severity complaints closed upheld ",
        ("CLI-0001", "high", 1, 0, 0),
        ("CLI-0001", "low", 1, 1, 0),
        ("CLI-0002", "medium", 1, 0, 0),
        ("CLI-0003", "high", 1, 0, 1),
        ("CLI-0003", "medium", 1, 0, 0),
        ("CLI-0004", "high", 1, 1, 0),
        ("CLI-0004", "low", 1, 0, 0),
    )


def test_compliance_check_load_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "compliance_check_load_review", as_of="2026-01-15"),
        "area status checks overdue owners earliest_due ",
        ("payments", "failed", 1, 1, 1, "2026-01-10"),
        ("payments", "in_progress", 1, 0, 1, "2026-03-15"),
        ("payments", "scheduled", 1, 0, 1, "2026-03-01"),
        ("privacy", "failed", 1, 0, 1, "2026-05-01"),
        ("privacy", "passed", 1, 0, 1, "2026-02-01"),
        ("security", "passed", 2, 0, 2, "2026-02-15"),
    )


def test_audit_finding_severity_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "audit_finding_severity_review", as_of="2026-01-15"),
        "severity status findings overdue checks earliest_due ",
        ("critical", "in_progress", 2, 1, 2, "2026-01-12"),
        ("critical", "open", 1, 0, 1, "2026-01-25"),
        ("high", "resolved", 2, 0, 2, "2026-01-20"),
        ("medium", "open", 1, 0, 1, "2026-02-15"),
        ("medium", "resolved", 1, 0, 1, "2026-02-12"),
    )


def test_data_request_horizon_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "data_request_horizon_review", as_of="2026-01-15"),
        "horizon requests kinds earliest_due ",
        ("overdue", 1, 1, "2026-01-10"),
        ("within_week", 1, 1, "2026-01-20"),
        ("within_30d", 2, 1, "2026-02-04"),
        ("later", 1, 1, "2026-03-01"),
    )


def test_data_request_kind_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "data_request_kind_review"),
        "kind status requests first_received latest_due window_days ",
        ("access", "in_progress", 3, "2026-01-01", "2026-02-05", 69),
        ("access", "received", 1, "2026-01-12", "2026-03-01", 48),
        ("erasure", "fulfilled", 1, "2025-12-20", "2026-01-19", 30),
        ("erasure", "received", 1, "2026-01-10", "2026-01-20", 10),
        ("export", "fulfilled", 2, "2025-12-01", "2026-02-05", 49),
    )


def test_breach_incident_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "breach_incident_review"),
        "severity incidents records_affected notified closed "
        "contained_or_notified largest_incident ",
        ("critical", 1, 1200, 1, 1, 0, 1200),
        ("high", 2, 1300, 2, 0, 2, 800),
        ("medium", 1, 20, 0, 0, 1, 20),
    )


def test_consent_purpose_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "consent_purpose_review"),
        "purpose records granted active withdrawn expired sources ",
        ("marketing", 5, 5, 3, 2, 0, 2),
        ("recording", 3, 1, 2, 1, 0, 2),
    )


def test_complaint_category_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "complaint_category_review"),
        "category severity complaints open_complaints closed clients ",
        ("billing", "high", 2, 1, 1, 2),
        ("billing", "low", 1, 0, 1, 1),
        ("billing", "medium", 1, 1, 0, 1),
        ("service", "high", 1, 0, 0, 1),
        ("service", "low", 1, 1, 0, 1),
        ("service", "medium", 1, 1, 0, 1),
    )


def test_client_complaint_review_variant2_exact(store, seeder):
    seed_compliance_variant2(seeder, store)
    expect_rows(
        report_result(store, "client_complaint_review"),
        "client name complaints open_complaints high_severity latest_received ",
        ("CLI-0001", "Alpha", 2, 1, 1, "2026-01-13T10:00:00+00:00"),
        ("CLI-0003", "Delta Health", 2, 1, 1, "2026-01-14T10:00:00+00:00"),
        ("CLI-0004", "Zeta Logistics", 2, 1, 1, "2026-01-14T10:00:00+00:00"),
        ("CLI-0002", "Beta", 1, 1, 0, "2026-01-14T10:00:00+00:00"),
    )
