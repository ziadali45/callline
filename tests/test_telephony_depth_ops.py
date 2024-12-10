"""Exact-figure scenarios for telephony depth reports."""

import callline.reports_telephony_depth  # noqa: F401
from harness import assert_reports_empty_quiet, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "trunk_provider_load",
    "extension_site_mix",
    "ivr_version_load",
    "ivr_node_kind_mix",
    "recording_consent_load",
    "retention_category_load",
    "queue_telephony_depth",
    "site_trunk_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    site = seeder.seed("site", name="North")
    queue = seeder.seed("queue", name="Tel Q")
    trunk = seeder.seed(
        "trunk", name="Main", provider="AlphaTel", channels=30, monthly_cost=30000, site=site["id"]
    )
    walk_record(store, "trunk", trunk, "active")
    ext = seeder.seed("extension", number="7001", queue=queue["id"], site=site["id"])
    walk_record(store, "extension", ext, "assigned")
    flow = seeder.seed(
        "ivr_flow", name="Main flow", queue=queue["id"], version=2, entry_number="0800"
    )
    walk_record(store, "ivr_flow", flow, "testing", "live")
    seeder.seed("ivr_node", flow=flow["id"], name="root", kind="menu", digit="1")
    call = seeder.seed("call", queue=queue["id"])
    seeder.seed("recording", call=call["id"], duration_seconds=120, consent=True)
    seeder.seed(
        "retention_policy", name="Voice", category="voice", retain_days=365, legal_basis="consent"
    )
    assert row_tuples(
        report_result(store, "trunk_provider_load"),
        "provider trunks channels monthly_cost_cents active cost_per_channel_x100",
    ) == [("AlphaTel", 1, 30, 30000, 1, 100000)]
    assert report_result(store, "extension_site_mix")["rows"][0]["assigned"] == 1
    assert report_result(store, "ivr_version_load")["rows"][0]["live"] == 1
    assert report_result(store, "ivr_node_kind_mix")["rows"][0]["nodes"] == 1
    assert report_result(store, "recording_consent_load")["rows"][0]["duration_seconds"] == 120
    assert report_result(store, "retention_category_load")["rows"][0]["max_retain_days"] == 365
    assert row_tuples(
        report_result(store, "queue_telephony_depth"), "queue extensions ivr_flows calls"
    ) == [("Tel Q", 1, 1, 1)]
    assert report_result(store, "site_trunk_depth")["rows"][0]["channels"] == 30
