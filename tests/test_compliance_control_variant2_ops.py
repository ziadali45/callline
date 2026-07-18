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
    (
        "breach_incident",
        "breach_incident_choice_mix_control",
        "severity status records share_bp",
        (("low", "contained", 3, 4285), ("low", "reported", 4, 5714)),
    ),
    (
        "breach_incident",
        "breach_incident_numeric_span_control",
        (
            "status records total_records_affected span_records_affected "
            "zero_records_affected missing_records_affected"
        ),
        (("contained", 3, 3, 0, 0, 0), ("reported", 4, 4, 0, 0, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("contained", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reported", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "breach_incident",
        "breach_incident_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("contained", 3, 3, 0, 7, 7, 0), ("reported", 4, 4, 0, 7, 7, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_ref_status_mix_control",
        "status records refs_declared",
        (("contained", 3, 0), ("reported", 4, 0)),
    ),
    (
        "breach_incident",
        "breach_incident_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("contained", 3, 3, 0, 0, 0, 0), ("reported", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "consent_record",
        "consent_record_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("withdrawn", 3, 0)),
    ),
    (
        "consent_record",
        "consent_record_numeric_span_control",
        "status records",
        (("active", 4), ("withdrawn", 3)),
    ),
    (
        "consent_record",
        "consent_record_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("withdrawn", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "consent_record",
        "consent_record_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 14, 14, 0), ("withdrawn", 3, 3, 0, 14, 14, 0)),
    ),
    (
        "consent_record",
        "consent_record_ref_status_mix_control",
        "status records refs_declared",
        (("active", 4, 0), ("withdrawn", 3, 0)),
    ),
    (
        "consent_record",
        "consent_record_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("withdrawn", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "complaint",
        "complaint_choice_mix_control",
        "severity status records share_bp",
        (("low", "investigating", 3, 4285), ("low", "received", 4, 5714)),
    ),
    (
        "complaint",
        "complaint_numeric_span_control",
        "status records",
        (("investigating", 3), ("received", 4)),
    ),
    (
        "complaint",
        "complaint_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("investigating", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "complaint",
        "complaint_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("investigating", 3, 0, 0, 0, 0, 3), ("received", 4, 0, 0, 0, 0, 4)),
    ),
    (
        "complaint",
        "complaint_ref_status_mix_control",
        "status client_status records targets",
        (("investigating", None, 3, 0), ("received", None, 4, 0)),
    ),
    (
        "complaint",
        "complaint_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("investigating", 3, 3, 0, 0, 0, 0), ("received", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
