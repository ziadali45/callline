"""Second review depth tests for the compliance group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_compliance_review_ops import seed_compliance_review

REPORTS = [
    "compliance_owner_load_review",
    "finding_severity_age_review",
    "data_request_type_mix_review",
    "breach_severity_records_review",
    "consent_purpose_source_review",
    "complaint_client_severity_review",
]


def test_compliance_review2_registered(store):
    assert_desk_registered(REPORTS, [], "compliance")


def test_compliance_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("compliance_owner_load_review", ()),
            ("finding_severity_age_review", ()),
            ("data_request_type_mix_review", ()),
            ("breach_severity_records_review", ()),
            ("consent_purpose_source_review", ()),
            ("complaint_client_severity_review", ()),
        ],
    )


def test_compliance_owner_load_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "compliance_owner_load_review"),
        "owner checks passed failed in_progress earliest_due",
        ("ann", 2, 0, 1, 0, "2026-01-10"),
        ("bob", 1, 1, 0, 0, "2026-02-01"),
    )


def test_finding_severity_age_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "finding_severity_age_review"),
        "severity findings resolved open_findings first_found earliest_due",
        ("critical", 1, 0, 1, "2026-01-05", "2026-01-12"),
        ("high", 1, 1, 0, "2026-01-06", "2026-01-20"),
        ("medium", 1, 0, 1, "2026-01-05", "2026-02-15"),
    )


def test_data_request_type_mix_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "data_request_type_mix_review"),
        "kind requests fulfilled in_progress earliest_due",
        ("access", 2, 0, 1, "2026-01-10"),
        ("erasure", 1, 0, 0, "2026-01-20"),
        ("export", 1, 1, 0, "2025-12-20"),
    )


def test_breach_severity_records_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "breach_severity_records_review"),
        "severity incidents records_affected notified closed",
        ("high", 1, 500, 1, 0),
        ("medium", 1, 20, 0, 0),
    )


def test_consent_purpose_source_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "consent_purpose_source_review"),
        "purpose source records granted withdrawn",
        ("marketing", "phone", 1, 1, 1),
        ("marketing", "web", 1, 1, 0),
        ("recording", "web", 1, 0, 0),
    )


def test_complaint_client_severity_review_exact(store, seeder):
    seed_compliance_review(seeder, store)
    expect_rows(
        report_result(store, "complaint_client_severity_review"),
        "client severity complaints closed upheld",
        ("CLI-0001", "high", 1, 0, 0),
        ("CLI-0001", "low", 1, 1, 0),
        ("CLI-0002", "medium", 1, 0, 0),
    )
