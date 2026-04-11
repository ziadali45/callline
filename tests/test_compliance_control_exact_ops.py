"""Control exact literal scenario tables for the compliance group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "compliance_check",
        "compliance_check_choice_mix_control",
        {},
        "status records choices_declared",
        (("in_progress", 1, 0), ("scheduled", 2, 0)),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_numeric_span_control",
        {},
        "status records",
        (("in_progress", 1), ("scheduled", 2)),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("in_progress", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("in_progress", 1, 1, 0, 6, 6, 0), ("scheduled", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("in_progress", 1, 0), ("scheduled", 2, 0)),
        0,
    ),
    (
        "compliance_check",
        "compliance_check_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("in_progress", 1, 1, 0, 0, 0, 0), ("scheduled", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_choice_mix_control",
        {},
        "severity status records share_bp",
        (("low", "in_progress", 1, 3333), ("low", "open", 2, 6666)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_numeric_span_control",
        {},
        "status records",
        (("in_progress", 1), ("open", 2)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("in_progress", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("in_progress", 1, 1, 0, 1, 1, 0), ("open", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_ref_status_mix_control",
        {},
        "status compliance_check_status records targets",
        (("in_progress", "scheduled", 1, 1), ("open", "scheduled", 2, 2)),
        0,
    ),
    (
        "audit_finding",
        "audit_finding_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("in_progress", 1, 1, 0, 0, 0, 0), ("open", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "data_request",
        "data_request_choice_mix_control",
        {},
        "kind status records share_bp",
        (("access", "in_progress", 1, 3333), ("access", "received", 2, 6666)),
        0,
    ),
    (
        "data_request",
        "data_request_numeric_span_control",
        {},
        "status records",
        (("in_progress", 1), ("received", 2)),
        0,
    ),
    (
        "data_request",
        "data_request_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("in_progress", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "data_request",
        "data_request_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("in_progress", 1, 1, 0, 15, 15, 0), ("received", 2, 2, 0, 15, 15, 0)),
        0,
    ),
    (
        "data_request",
        "data_request_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("in_progress", 1, 0), ("received", 2, 0)),
        0,
    ),
    (
        "data_request",
        "data_request_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("in_progress", 1, 1, 0, 0, 0, 0), ("received", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_choice_mix_control",
        {},
        "severity status records share_bp",
        (("low", "contained", 1, 3333), ("low", "reported", 2, 6666)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_numeric_span_control",
        {},
        (
            "status records total_records_affected span_records_affected "
            "zero_records_affected missing_records_affected"
        ),
        (("contained", 1, 1, 0, 0, 0), ("reported", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("contained", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reported", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("contained", 1, 1, 0, 7, 7, 0), ("reported", 2, 2, 0, 7, 7, 0)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("contained", 1, 0), ("reported", 2, 0)),
        0,
    ),
    (
        "breach_incident",
        "breach_incident_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("contained", 1, 1, 0, 0, 0, 0), ("reported", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "consent_record",
        "consent_record_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("withdrawn", 1, 0)),
        0,
    ),
    (
        "consent_record",
        "consent_record_numeric_span_control",
        {},
        "status records",
        (("active", 2), ("withdrawn", 1)),
        0,
    ),
    (
        "consent_record",
        "consent_record_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("withdrawn", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "consent_record",
        "consent_record_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 14, 14, 0), ("withdrawn", 1, 1, 0, 14, 14, 0)),
        0,
    ),
    (
        "consent_record",
        "consent_record_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("withdrawn", 1, 0)),
        0,
    ),
    (
        "consent_record",
        "consent_record_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("withdrawn", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "complaint",
        "complaint_choice_mix_control",
        {},
        "severity status records share_bp",
        (("low", "investigating", 1, 3333), ("low", "received", 2, 6666)),
        0,
    ),
    (
        "complaint",
        "complaint_numeric_span_control",
        {},
        "status records",
        (("investigating", 1), ("received", 2)),
        0,
    ),
    (
        "complaint",
        "complaint_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("investigating", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("received", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "complaint",
        "complaint_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("investigating", 1, 0, 0, 0, 0, 1), ("received", 2, 0, 0, 0, 0, 2)),
        0,
    ),
    (
        "complaint",
        "complaint_ref_status_mix_control",
        {},
        "status client_status records targets",
        (("investigating", None, 1, 0), ("received", None, 2, 0)),
        0,
    ),
    (
        "complaint",
        "complaint_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("investigating", 1, 1, 0, 0, 0, 0), ("received", 2, 2, 0, 0, 0, 0)),
        0,
    ),
]


def seed_control_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_control_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_control_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
