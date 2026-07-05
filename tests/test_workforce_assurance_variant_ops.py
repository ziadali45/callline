"""Assurance variant literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "forecast",
        "forecast_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 3, 3, 0, "FOR-0001", "FOR-0003", 0, 3),
            ("published", 2, 2, 0, "FOR-0004", "FOR-0005", 1, 1),
        ),
    ),
    (
        "forecast",
        "forecast_field_coverage_assurance",
        (
            "status records filled_queue filled_forecast_date "
            "filled_interval_start filled_expected_contacts "
            "filled_expected_aht_seconds"
        ),
        (("draft", 3, 3, 3, 3, 3, 3), ("published", 2, 2, 2, 2, 2, 2)),
    ),
    (
        "forecast",
        "forecast_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 3, 1, 3, 0, 3), ("published", 2, 1, 2, 0, 2)),
    ),
    (
        "forecast",
        "forecast_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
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
    ),
    (
        "staffing_plan",
        "staffing_plan_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 2, 2, 0, "STF-0004", "STF-0005", 1, 1),
            ("draft", 3, 3, 0, "STF-0001", "STF-0003", 0, 3),
        ),
    ),
    (
        "staffing_plan",
        "staffing_plan_field_coverage_assurance",
        (
            "status records filled_queue filled_plan_date "
            "filled_required_agents filled_planned_agents "
            "filled_shrinkage_pct"
        ),
        (("approved", 2, 2, 2, 2, 2, 2), ("draft", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "staffing_plan",
        "staffing_plan_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 2, 1, 2, 0, 2), ("draft", 3, 1, 3, 0, 3)),
    ),
    (
        "staffing_plan",
        "staffing_plan_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "approved",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("excused", 2, 2, 0, "ADH-0004", "ADH-0005", 1, 1),
            ("recorded", 3, 3, 0, "ADH-0001", "ADH-0003", 0, 3),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_field_coverage_assurance",
        ("status records filled_agent filled_shift filled_kind filled_minutes filled_occurred_at"),
        (("excused", 2, 2, 0, 2, 2, 2), ("recorded", 3, 3, 0, 3, 3, 3)),
    ),
    (
        "adherence_event",
        "adherence_event_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_shift unlinked_shift targets_shift"
        ),
        (("excused", 2, 2, 2, 0, 2, 0, 2, 0), ("recorded", 3, 2, 3, 0, 3, 0, 3, 0)),
    ),
    (
        "adherence_event",
        "adherence_event_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("excused", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "recorded",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "aux_code",
        "aux_code_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "AUX-0001", "AUX-0003", 0, 3),
            ("retired", 2, 2, 0, "AUX-0004", "AUX-0005", 1, 1),
        ),
    ),
    (
        "aux_code",
        "aux_code_field_coverage_assurance",
        ("status records filled_name filled_category filled_paid filled_max_minutes"),
        (("active", 3, 3, 3, 3, 3), ("retired", 2, 2, 2, 2, 2)),
    ),
    (
        "aux_code",
        "aux_code_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 3, 0), ("retired", 2, 0)),
    ),
    (
        "aux_code",
        "aux_code_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "break_entry",
        "break_entry_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("closed", 2, 2, 0, "BRK-0004", "BRK-0005", 1, 1),
            ("open", 3, 3, 0, "BRK-0001", "BRK-0003", 0, 3),
        ),
    ),
    (
        "break_entry",
        "break_entry_field_coverage_assurance",
        (
            "status records filled_agent filled_aux_code filled_started_at "
            "filled_ended_at filled_minutes"
        ),
        (("closed", 2, 2, 2, 2, 0, 2), ("open", 3, 3, 3, 3, 0, 3)),
    ),
    (
        "break_entry",
        "break_entry_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_aux_code unlinked_aux_code "
            "targets_aux_code"
        ),
        (("closed", 2, 2, 2, 0, 2, 2, 0, 2), ("open", 3, 2, 3, 0, 3, 3, 0, 3)),
    ),
    (
        "break_entry",
        "break_entry_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("closed", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("captured", 3, 3, 0, "SNP-0001", "SNP-0003", 0, 3),
            ("reviewed", 2, 2, 0, "SNP-0004", "SNP-0005", 1, 1),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_field_coverage_assurance",
        (
            "status records filled_queue filled_captured_at filled_offered "
            "filled_answered filled_abandoned filled_avg_wait_seconds"
        ),
        (("captured", 3, 3, 3, 3, 3, 3, 3), ("reviewed", 2, 2, 2, 2, 2, 2, 2)),
    ),
    (
        "service_snapshot",
        "service_snapshot_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("captured", 3, 1, 3, 0, 3), ("reviewed", 2, 1, 2, 0, 2)),
    ),
    (
        "service_snapshot",
        "service_snapshot_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "captured",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "reviewed",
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
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
