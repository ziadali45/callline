"""Assurance variant2 literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "forecast",
        "forecast_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "FOR-0001", "FOR-0004", 1, 3),
            ("published", 3, 3, 0, "FOR-0005", "FOR-0007", 1, 2),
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
        (("draft", 4, 4, 4, 4, 4, 4), ("published", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "forecast",
        "forecast_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 4, 1, 4, 0, 4), ("published", 3, 1, 3, 0, 3)),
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
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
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
        "staffing_plan",
        "staffing_plan_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 3, 3, 0, "STF-0005", "STF-0007", 1, 2),
            ("draft", 4, 4, 0, "STF-0001", "STF-0004", 1, 3),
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
        (("approved", 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "staffing_plan",
        "staffing_plan_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 3, 1, 3, 0, 3), ("draft", 4, 1, 4, 0, 4)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("excused", 3, 3, 0, "ADH-0005", "ADH-0007", 1, 2),
            ("recorded", 4, 4, 0, "ADH-0001", "ADH-0004", 1, 3),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_field_coverage_assurance",
        ("status records filled_agent filled_shift filled_kind filled_minutes filled_occurred_at"),
        (("excused", 3, 3, 0, 3, 3, 3), ("recorded", 4, 4, 0, 4, 4, 4)),
    ),
    (
        "adherence_event",
        "adherence_event_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_shift unlinked_shift targets_shift"
        ),
        (("excused", 3, 2, 3, 0, 3, 0, 3, 0), ("recorded", 4, 2, 4, 0, 4, 0, 4, 0)),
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
            ("excused", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "recorded",
                4,
                0,
                0,
                4,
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
            ("active", 4, 4, 0, "AUX-0001", "AUX-0004", 1, 3),
            ("retired", 3, 3, 0, "AUX-0005", "AUX-0007", 1, 2),
        ),
    ),
    (
        "aux_code",
        "aux_code_field_coverage_assurance",
        ("status records filled_name filled_category filled_paid filled_max_minutes"),
        (("active", 4, 4, 4, 4, 4), ("retired", 3, 3, 3, 3, 3)),
    ),
    (
        "aux_code",
        "aux_code_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("retired", 3, 0)),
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
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "break_entry",
        "break_entry_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("closed", 3, 3, 0, "BRK-0005", "BRK-0007", 1, 2),
            ("open", 4, 4, 0, "BRK-0001", "BRK-0004", 1, 3),
        ),
    ),
    (
        "break_entry",
        "break_entry_field_coverage_assurance",
        (
            "status records filled_agent filled_aux_code filled_started_at "
            "filled_ended_at filled_minutes"
        ),
        (("closed", 3, 3, 3, 3, 0, 3), ("open", 4, 4, 4, 4, 0, 4)),
    ),
    (
        "break_entry",
        "break_entry_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_aux_code unlinked_aux_code "
            "targets_aux_code"
        ),
        (("closed", 3, 2, 3, 0, 3, 3, 0, 3), ("open", 4, 2, 4, 0, 4, 4, 0, 4)),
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
            ("closed", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("captured", 4, 4, 0, "SNP-0001", "SNP-0004", 1, 3),
            ("reviewed", 3, 3, 0, "SNP-0005", "SNP-0007", 1, 2),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_field_coverage_assurance",
        (
            "status records filled_queue filled_captured_at filled_offered "
            "filled_answered filled_abandoned filled_avg_wait_seconds"
        ),
        (("captured", 4, 4, 4, 4, 4, 4, 4), ("reviewed", 3, 3, 3, 3, 3, 3, 3)),
    ),
    (
        "service_snapshot",
        "service_snapshot_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("captured", 4, 1, 4, 0, 4), ("reviewed", 3, 1, 3, 0, 3)),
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
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "reviewed",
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
