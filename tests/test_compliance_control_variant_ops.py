"""Control variant literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "compliance_check_choice_mix_control",
        "status records choices_declared",
        (("in_progress", 2, 0), ("scheduled", 3, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_numeric_span_control",
        "status records",
        (("in_progress", 2), ("scheduled", 3)),
    ),
    (
        "compliance_check",
        "compliance_check_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "compliance_check",
        "compliance_check_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 2, 2, 0, 6, 6, 0), ("scheduled", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_ref_status_mix_control",
        "status records refs_declared",
        (("in_progress", 2, 0), ("scheduled", 3, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 2, 2, 0, 0, 0, 0), ("scheduled", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "audit_finding",
        "audit_finding_choice_mix_control",
        "severity status records share_bp",
        (("low", "in_progress", 2, 4000), ("low", "open", 3, 6000)),
    ),
    (
        "audit_finding",
        "audit_finding_numeric_span_control",
        "status records",
        (("in_progress", 2), ("open", 3)),
    ),
    (
        "audit_finding",
        "audit_finding_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 2, 2, 0, 1, 1, 0), ("open", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "audit_finding",
        "audit_finding_ref_status_mix_control",
        "status compliance_check_status records targets",
        (("in_progress", "scheduled", 2, 2), ("open", "scheduled", 3, 3)),
    ),
    (
        "audit_finding",
        "audit_finding_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 2, 2, 0, 0, 0, 0), ("open", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "data_request",
        "data_request_choice_mix_control",
        "kind status records share_bp",
        (("access", "in_progress", 2, 4000), ("access", "received", 3, 6000)),
    ),
    (
        "data_request",
        "data_request_numeric_span_control",
        "status records",
        (("in_progress", 2), ("received", 3)),
    ),
    (
        "data_request",
        "data_request_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "data_request",
        "data_request_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 2, 2, 0, 15, 15, 0), ("received", 3, 3, 0, 15, 15, 0)),
    ),
    (
        "data_request",
        "data_request_ref_status_mix_control",
        "status records refs_declared",
        (("in_progress", 2, 0), ("received", 3, 0)),
    ),
    (
        "data_request",
        "data_request_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 2, 2, 0, 0, 0, 0), ("received", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_choice_mix_control",
        "severity status records share_bp",
        (("low", "contained", 2, 4000), ("low", "reported", 3, 6000)),
    ),
    (
        "breach_incident",
        "breach_incident_numeric_span_control",
        (
            "status records total_records_affected span_records_affected "
            "zero_records_affected missing_records_affected"
        ),
        (("contained", 2, 2, 0, 0, 0), ("reported", 3, 3, 0, 0, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("contained", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reported", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "breach_incident",
        "breach_incident_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("contained", 2, 2, 0, 7, 7, 0), ("reported", 3, 3, 0, 7, 7, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_ref_status_mix_control",
        "status records refs_declared",
        (("contained", 2, 0), ("reported", 3, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("contained", 2, 2, 0, 0, 0, 0), ("reported", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "consent_record",
        "consent_record_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("withdrawn", 2, 0)),
    ),
    (
        "consent_record",
        "consent_record_numeric_span_control",
        "status records",
        (("active", 3), ("withdrawn", 2)),
    ),
    (
        "consent_record",
        "consent_record_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("withdrawn", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "consent_record",
        "consent_record_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 14, 14, 0), ("withdrawn", 2, 2, 0, 14, 14, 0)),
    ),
    (
        "consent_record",
        "consent_record_ref_status_mix_control",
        "status records refs_declared",
        (("active", 3, 0), ("withdrawn", 2, 0)),
    ),
    (
        "consent_record",
        "consent_record_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("withdrawn", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "complaint",
        "complaint_choice_mix_control",
        "severity status records share_bp",
        (("low", "investigating", 2, 4000), ("low", "received", 3, 6000)),
    ),
    (
        "complaint",
        "complaint_numeric_span_control",
        "status records",
        (("investigating", 2), ("received", 3)),
    ),
    (
        "complaint",
        "complaint_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("investigating", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "complaint",
        "complaint_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("investigating", 2, 0, 0, 0, 0, 2), ("received", 3, 0, 0, 0, 0, 3)),
    ),
    (
        "complaint",
        "complaint_ref_status_mix_control",
        "status client_status records targets",
        (("investigating", None, 2, 0), ("received", None, 3, 0)),
    ),
    (
        "complaint",
        "complaint_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("investigating", 2, 2, 0, 0, 0, 0), ("received", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
