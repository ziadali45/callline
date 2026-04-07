"""Assurance exact literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "forecast",
        "forecast_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 2, 2, 0, "FOR-0001", "FOR-0002", 0, 2),
            ("published", 1, 1, 0, "FOR-0003", "FOR-0003", 1, 0),
        ),
        0,
    ),
    (
        "forecast",
        "forecast_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_forecast_date filled_interval_start "
            "filled_expected_contacts filled_expected_aht_seconds"
        ),
        (("draft", 2, 2, 2, 2, 2, 2), ("published", 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "forecast",
        "forecast_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 2, 1, 2, 0, 2), ("published", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "forecast",
        "forecast_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "STF-0003", "STF-0003", 1, 0),
            ("draft", 2, 2, 0, "STF-0001", "STF-0002", 0, 2),
        ),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_plan_date filled_required_agents "
            "filled_planned_agents filled_shrinkage_pct"
        ),
        (("approved", 1, 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 1, 1, 1, 0, 1), ("draft", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "staffing_plan",
        "staffing_plan_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "approved",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("excused", 1, 1, 0, "ADH-0003", "ADH-0003", 1, 0),
            ("recorded", 2, 2, 0, "ADH-0001", "ADH-0002", 0, 2),
        ),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_field_coverage_assurance",
        {},
        "status records filled_agent filled_shift filled_kind filled_minutes filled_occurred_at",
        (("excused", 1, 1, 0, 1, 1, 1), ("recorded", 2, 2, 0, 2, 2, 2)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_shift unlinked_shift targets_shift"
        ),
        (("excused", 1, 2, 1, 0, 1, 0, 1, 0), ("recorded", 2, 2, 2, 0, 2, 0, 2, 0)),
        0,
    ),
    (
        "adherence_event",
        "adherence_event_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("excused", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "recorded",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "aux_code",
        "aux_code_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "AUX-0001", "AUX-0002", 0, 2),
            ("retired", 1, 1, 0, "AUX-0003", "AUX-0003", 1, 0),
        ),
        0,
    ),
    (
        "aux_code",
        "aux_code_field_coverage_assurance",
        {},
        "status records filled_name filled_category filled_paid filled_max_minutes",
        (("active", 2, 2, 2, 2, 2), ("retired", 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "aux_code",
        "aux_code_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 2, 0), ("retired", 1, 0)),
        0,
    ),
    (
        "aux_code",
        "aux_code_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "break_entry",
        "break_entry_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("closed", 1, 1, 0, "BRK-0003", "BRK-0003", 1, 0),
            ("open", 2, 2, 0, "BRK-0001", "BRK-0002", 0, 2),
        ),
        0,
    ),
    (
        "break_entry",
        "break_entry_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_aux_code filled_started_at "
            "filled_ended_at filled_minutes"
        ),
        (("closed", 1, 1, 1, 1, 0, 1), ("open", 2, 2, 2, 2, 0, 2)),
        0,
    ),
    (
        "break_entry",
        "break_entry_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_aux_code unlinked_aux_code targets_aux_code"
        ),
        (("closed", 1, 2, 1, 0, 1, 1, 0, 1), ("open", 2, 2, 2, 0, 2, 2, 0, 2)),
        0,
    ),
    (
        "break_entry",
        "break_entry_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("closed", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("captured", 2, 2, 0, "SNP-0001", "SNP-0002", 0, 2),
            ("reviewed", 1, 1, 0, "SNP-0003", "SNP-0003", 1, 0),
        ),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_field_coverage_assurance",
        {},
        (
            "status records filled_queue filled_captured_at filled_offered "
            "filled_answered filled_abandoned filled_avg_wait_seconds"
        ),
        (("captured", 2, 2, 2, 2, 2, 2, 2), ("reviewed", 1, 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("captured", 2, 1, 2, 0, 2), ("reviewed", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "service_snapshot",
        "service_snapshot_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "captured",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "reviewed",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
]


def seed_assurance_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
