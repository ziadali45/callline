"""Second review depth tests for the telephony group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_telephony_review_ops import seed_telephony_review

REPORTS = [
    "trunk_provider_cost_review",
    "extension_site_mix_review",
    "ivr_flow_node_review",
    "ivr_node_type_mix_review",
    "recording_consent_mix_review",
    "retention_category_review",
]


def test_telephony_review2_registered(store):
    assert_desk_registered(REPORTS, [], "telephony")


def test_telephony_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("trunk_provider_cost_review", ()),
            ("extension_site_mix_review", ()),
            ("ivr_flow_node_review", ()),
            ("ivr_node_type_mix_review", ()),
            ("recording_consent_mix_review", ()),
            ("retention_category_review", ()),
        ],
    )


def test_trunk_provider_cost_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "trunk_provider_cost_review"),
        "provider trunks active channels monthly_cost cost_per_channel",
        ("telco-a", 2, 2, 42, 126000, 3000),
        ("telco-b", 1, 0, 10, 40000, 4000),
    )


def test_extension_site_mix_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "extension_site_mix_review"),
        "site status extensions agents queues",
        ("SIT-0001", "assigned", 1, 1, 0),
        ("SIT-0001", "disabled", 1, 0, 1),
        ("SIT-0002", "available", 1, 1, 0),
    )


def test_ivr_flow_node_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "ivr_flow_node_review"),
        "flow name status version nodes active_nodes",
        ("IVR-0001", "Main Menu", "live", 3, 3, 2),
        ("IVR-0002", "Sales Menu", "draft", 1, 1, 1),
    )


def test_ivr_node_type_mix_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "ivr_node_type_mix_review"),
        "kind nodes active flows",
        ("menu", 1, 0, 1),
        ("prompt", 2, 2, 2),
        ("transfer", 1, 1, 1),
    )


def test_recording_consent_mix_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "recording_consent_mix_review"),
        "consent status recordings duration_seconds earliest_retention",
        (0, "legal_hold", 1, 600, "2027-06-01"),
        (1, "deleted", 1, 60, "2025-01-15"),
        (1, "reviewed", 1, 120, "2026-02-01"),
        (1, "stored", 1, 300, "2026-01-10"),
    )


def test_retention_category_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "retention_category_review"),
        "category policies active shortest_days longest_days",
        ("calls", 2, 1, 90, 365),
        ("legal", 1, 1, 2555, 2555),
    )
