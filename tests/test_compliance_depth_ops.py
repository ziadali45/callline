"""Exact-figure scenarios for compliance depth reports."""

import callline.reports_compliance_depth  # noqa: F401
from harness import assert_reports_empty_quiet, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "check_area_load",
    "finding_severity_load",
    "data_request_kind_load",
    "breach_severity_exposure",
    "consent_purpose_mix",
    "complaint_category_load",
    "check_owner_depth",
    "client_complaint_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    check = seeder.seed(
        "compliance_check", name="PCI", area="payments", owner="ops.lead", due_on="2026-03-01"
    )
    walk_record(store, "compliance_check", check, "in_progress", "passed")
    seeder.seed("audit_finding", compliance_check=check["id"], title="Gap", severity="high")
    seeder.seed("data_request", requester_ref="cust-1", kind="access")
    seeder.seed("breach_incident", title="Leak", severity="high", records_affected=50)
    seeder.seed(
        "consent_record", customer_ref="cust-1", purpose="marketing", granted=True, source="web"
    )
    client = seeder.seed("client", name="Acme")
    seeder.seed(
        "complaint", client=client["id"], customer_ref="cust-1", category="billing", severity="high"
    )
    assert row_tuples(
        report_result(store, "check_area_load"),
        "area checks passed failed in_progress owners earliest_due",
    ) == [("payments", 1, 1, 0, 0, 1, "2026-03-01")]
    assert row_tuples(
        report_result(store, "finding_severity_load"),
        "severity findings open_findings resolved accepted_risk checks",
    ) == [("high", 1, 1, 0, 0, 1)]
    assert report_result(store, "data_request_kind_load")["rows"][0]["requests"] == 1
    assert report_result(store, "breach_severity_exposure")["rows"][0]["records_affected"] == 50
    assert report_result(store, "consent_purpose_mix")["rows"][0]["granted"] == 1
    assert report_result(store, "complaint_category_load")["rows"][0]["complaints"] == 1
    assert report_result(store, "check_owner_depth")["rows"][0]["owner"] == "ops.lead"
    assert row_tuples(
        report_result(store, "client_complaint_depth"),
        "client complaints upheld high_severity categories",
    ) == [("Acme", 1, 0, 1, 1)]
