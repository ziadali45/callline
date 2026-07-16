"""Control variant2 literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "compliance_check_choice_mix_control",
        "status records choices_declared",
        (("in_progress", 3, 0), ("scheduled", 4, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_numeric_span_control",
        "status records",
        (("in_progress", 3), ("scheduled", 4)),
    ),
    (
        "compliance_check",
        "compliance_check_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "compliance_check",
        "compliance_check_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 3, 3, 0, 6, 6, 0), ("scheduled", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_ref_status_mix_control",
        "status records refs_declared",
        (("in_progress", 3, 0), ("scheduled", 4, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 3, 3, 0, 0, 0, 0), ("scheduled", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "audit_finding",
        "audit_finding_choice_mix_control",
        "severity status records share_bp",
        (("low", "in_progress", 3, 4285), ("low", "open", 4, 5714)),
    ),
    (
        "audit_finding",
        "audit_finding_numeric_span_control",
        "status records",
        (("in_progress", 3), ("open", 4)),
    ),
    (
        "audit_finding",
        "audit_finding_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 3, 3, 0, 1, 1, 0), ("open", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "audit_finding",
        "audit_finding_ref_status_mix_control",
        "status compliance_check_status records targets",
        (("in_progress", "scheduled", 3, 3), ("open", "scheduled", 4, 4)),
    ),
    (
        "audit_finding",
        "audit_finding_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 3, 3, 0, 0, 0, 0), ("open", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "data_request",
        "data_request_choice_mix_control",
        "kind status records share_bp",
        (("access", "in_progress", 3, 4285), ("access", "received", 4, 5714)),
    ),
    (
        "data_request",
        "data_request_numeric_span_control",
        "status records",
        (("in_progress", 3), ("received", 4)),
    ),
    (
        "data_request",
        "data_request_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "data_request",
        "data_request_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 3, 3, 0, 15, 15, 0), ("received", 4, 4, 0, 15, 15, 0)),
    ),
    (
        "data_request",
        "data_request_ref_status_mix_control",
        "status records refs_declared",
        (("in_progress", 3, 0), ("received", 4, 0)),
    ),
    (
        "data_request",
        "data_request_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 3, 3, 0, 0, 0, 0), ("received", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
