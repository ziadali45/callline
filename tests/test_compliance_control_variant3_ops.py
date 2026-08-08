"""Control variant3 literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "compliance_check",
        "compliance_check_choice_mix_control",
        "status records choices_declared",
        (("in_progress", 4, 0), ("scheduled", 5, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_numeric_span_control",
        "status records",
        (("in_progress", 4), ("scheduled", 5)),
    ),
    (
        "compliance_check",
        "compliance_check_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "compliance_check",
        "compliance_check_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 4, 4, 0, 6, 6, 0), ("scheduled", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_ref_status_mix_control",
        "status records refs_declared",
        (("in_progress", 4, 0), ("scheduled", 5, 0)),
    ),
    (
        "compliance_check",
        "compliance_check_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 4, 4, 0, 0, 0, 0), ("scheduled", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "audit_finding",
        "audit_finding_choice_mix_control",
        "severity status records share_bp",
        (("low", "in_progress", 4, 4444), ("low", "open", 5, 5555)),
    ),
    (
        "audit_finding",
        "audit_finding_numeric_span_control",
        "status records",
        (("in_progress", 4), ("open", 5)),
    ),
    (
        "audit_finding",
        "audit_finding_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "audit_finding",
        "audit_finding_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 4, 4, 0, 1, 1, 0), ("open", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "audit_finding",
        "audit_finding_ref_status_mix_control",
        "status compliance_check_status records targets",
        (("in_progress", "scheduled", 4, 4), ("open", "scheduled", 5, 5)),
    ),
    (
        "audit_finding",
        "audit_finding_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 4, 4, 0, 0, 0, 0), ("open", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "data_request",
        "data_request_choice_mix_control",
        "kind status records share_bp",
        (("access", "in_progress", 4, 4444), ("access", "received", 5, 5555)),
    ),
    (
        "data_request",
        "data_request_numeric_span_control",
        "status records",
        (("in_progress", 4), ("received", 5)),
    ),
    (
        "data_request",
        "data_request_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("in_progress", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "data_request",
        "data_request_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("in_progress", 4, 4, 0, 15, 15, 0), ("received", 5, 5, 0, 15, 15, 0)),
    ),
    (
        "data_request",
        "data_request_ref_status_mix_control",
        "status records refs_declared",
        (("in_progress", 4, 0), ("received", 5, 0)),
    ),
    (
        "data_request",
        "data_request_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("in_progress", 4, 4, 0, 0, 0, 0), ("received", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_choice_mix_control",
        "severity status records share_bp",
        (("low", "contained", 4, 4444), ("low", "reported", 5, 5555)),
    ),
    (
        "breach_incident",
        "breach_incident_numeric_span_control",
        (
            "status records total_records_affected span_records_affected "
            "zero_records_affected missing_records_affected"
        ),
        (("contained", 4, 4, 0, 0, 0), ("reported", 5, 5, 0, 0, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("contained", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reported", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "breach_incident",
        "breach_incident_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("contained", 4, 4, 0, 7, 7, 0), ("reported", 5, 5, 0, 7, 7, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_ref_status_mix_control",
        "status records refs_declared",
        (("contained", 4, 0), ("reported", 5, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("contained", 4, 4, 0, 0, 0, 0), ("reported", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "consent_record",
        "consent_record_choice_mix_control",
        "status records choices_declared",
        (("active", 5, 0), ("withdrawn", 4, 0)),
    ),
    (
        "consent_record",
        "consent_record_numeric_span_control",
        "status records",
        (("active", 5), ("withdrawn", 4)),
    ),
    (
        "consent_record",
        "consent_record_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("withdrawn", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "consent_record",
        "consent_record_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 5, 5, 0, 14, 14, 0), ("withdrawn", 4, 4, 0, 14, 14, 0)),
    ),
    (
        "consent_record",
        "consent_record_ref_status_mix_control",
        "status records refs_declared",
        (("active", 5, 0), ("withdrawn", 4, 0)),
    ),
    (
        "consent_record",
        "consent_record_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 5, 5, 0, 0, 0, 0), ("withdrawn", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "complaint",
        "complaint_choice_mix_control",
        "severity status records share_bp",
        (("low", "investigating", 4, 4444), ("low", "received", 5, 5555)),
    ),
    (
        "complaint",
        "complaint_numeric_span_control",
        "status records",
        (("investigating", 4), ("received", 5)),
    ),
    (
        "complaint",
        "complaint_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("investigating", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "complaint",
        "complaint_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("investigating", 4, 0, 0, 0, 0, 4), ("received", 5, 0, 0, 0, 0, 5)),
    ),
    (
        "complaint",
        "complaint_ref_status_mix_control",
        "status client_status records targets",
        (("investigating", None, 4, 0), ("received", None, 5, 0)),
    ),
    (
        "complaint",
        "complaint_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("investigating", 4, 4, 0, 0, 0, 0), ("received", 5, 5, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
