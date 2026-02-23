"""Variant scenario exact tests for the compliance group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_compliance_review_ops import seed_compliance_review


def seed_compliance_variant(seeder, store):
    seed_compliance_review(seeder, store)

    check = seeder.seed(
        "compliance_check",
        name="SOC Review",
        area="security",
        due_on="2026-02-15",
        owner="cara",
        evidence_ref="ev-9",
    )
    check2 = seeder.seed(
        "compliance_check",
        name="PCI Annual",
        area="payments",
        due_on="2026-03-15",
        owner="ann",
        evidence_ref="ev-10",
    )
    move_record(store, "compliance_check", check, "in_progress")
    move_record(store, "compliance_check", check, "passed")
    move_record(store, "compliance_check", check2, "in_progress")
    finding = seeder.seed(
        "audit_finding",
        compliance_check=check["id"],
        title="Access logging",
        severity="high",
        found_on="2026-01-10",
        due_on="2026-02-01",
    )
    move_record(store, "audit_finding", finding, "in_progress")
    move_record(store, "audit_finding", finding, "resolved")
    seeder.seed(
        "audit_finding",
        compliance_check=check2["id"],
        title="Key rotation",
        severity="critical",
        found_on="2026-01-11",
        due_on="2026-01-25",
    )
    request = seeder.seed(
        "data_request",
        requester_ref="cust-9",
        kind="access",
        received_on="2026-01-05",
        due_on="2026-02-04",
    )
    move_record(store, "data_request", request, "in_progress")
    request2 = seeder.seed(
        "data_request",
        requester_ref="cust-10",
        kind="erasure",
        received_on="2025-12-20",
        due_on="2026-01-19",
    )
    move_record(store, "data_request", request2, "in_progress")
    move_record(store, "data_request", request2, "fulfilled")
    breach = seeder.seed(
        "breach_incident",
        title="Report exposure",
        severity="critical",
        discovered_at="2026-01-12T09:00:00+00:00",
        records_affected=1200,
        notified=True,
    )
    move_record(store, "breach_incident", breach, "contained")
    move_record(store, "breach_incident", breach, "notified")
    move_record(store, "breach_incident", breach, "closed")
    seeder.seed(
        "consent_record",
        customer_ref="cust-9",
        purpose="marketing",
        granted=True,
        captured_at="2026-01-05T10:00:00+00:00",
        source="web",
    )
    consent = seeder.seed(
        "consent_record",
        customer_ref="cust-10",
        purpose="recording",
        granted=True,
        captured_at="2026-01-06T10:00:00+00:00",
        source="phone",
    )
    move_record(store, "consent_record", consent, "withdrawn")
    client = seeder.seed("client", name="Delta Health", industry="healthcare")
    move_record(store, "client", client, "active")
    complaint = seeder.seed(
        "complaint",
        client=client["id"],
        customer_ref="cust-9",
        category="service",
        severity="high",
        received_at="2026-01-13T10:00:00+00:00",
    )
    move_record(store, "complaint", complaint, "investigating")
    move_record(store, "complaint", complaint, "upheld")
    seeder.seed(
        "complaint",
        client=client["id"],
        customer_ref="cust-10",
        category="billing",
        severity="medium",
        received_at="2026-01-14T10:00:00+00:00",
    )


def test_compliance_owner_load_review_variant_exact(store, seeder):
    seed_compliance_variant(seeder, store)
    expect_rows(
        report_result(store, "compliance_owner_load_review"),
        "owner checks passed failed in_progress earliest_due ",
        ("ann", 3, 0, 1, 1, "2026-01-10"),
        ("bob", 1, 1, 0, 0, "2026-02-01"),
        ("cara", 1, 1, 0, 0, "2026-02-15"),
    )


def test_finding_severity_age_review_variant_exact(store, seeder):
    seed_compliance_variant(seeder, store)
    expect_rows(
        report_result(store, "finding_severity_age_review"),
        "severity findings resolved open_findings first_found earliest_due ",
        ("critical", 2, 0, 2, "2026-01-05", "2026-01-12"),
        ("high", 2, 2, 0, "2026-01-06", "2026-01-20"),
        ("medium", 1, 0, 1, "2026-01-05", "2026-02-15"),
    )


def test_data_request_type_mix_review_variant_exact(store, seeder):
    seed_compliance_variant(seeder, store)
    expect_rows(
        report_result(store, "data_request_type_mix_review"),
        "kind requests fulfilled in_progress earliest_due ",
        ("access", 3, 0, 2, "2026-01-10"),
        ("erasure", 2, 1, 0, "2026-01-19"),
        ("export", 1, 1, 0, "2025-12-20"),
    )


def test_breach_severity_records_review_variant_exact(store, seeder):
    seed_compliance_variant(seeder, store)
    expect_rows(
        report_result(store, "breach_severity_records_review"),
        "severity incidents records_affected notified closed ",
        ("critical", 1, 1200, 1, 1),
        ("high", 1, 500, 1, 0),
        ("medium", 1, 20, 0, 0),
    )


def test_consent_purpose_source_review_variant_exact(store, seeder):
    seed_compliance_variant(seeder, store)
    expect_rows(
        report_result(store, "consent_purpose_source_review"),
        "purpose source records granted withdrawn ",
        ("marketing", "phone", 1, 1, 1),
        ("marketing", "web", 2, 2, 0),
        ("recording", "phone", 1, 1, 1),
        ("recording", "web", 1, 0, 0),
    )


def test_complaint_client_severity_review_variant_exact(store, seeder):
    seed_compliance_variant(seeder, store)
    expect_rows(
        report_result(store, "complaint_client_severity_review"),
        "client severity complaints closed upheld ",
        ("CLI-0001", "high", 1, 0, 0),
        ("CLI-0001", "low", 1, 1, 0),
        ("CLI-0002", "medium", 1, 0, 0),
        ("CLI-0003", "high", 1, 0, 1),
        ("CLI-0003", "medium", 1, 0, 0),
    )
