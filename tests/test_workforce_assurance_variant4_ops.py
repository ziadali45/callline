"""Assurance variant4 literal scenario tables for the workforce group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "forecast",
        "forecast_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "FOR-0001", "FOR-0006", 1, 5),
            ("published", 5, 5, 0, "FOR-0007", "FOR-0011", 3, 2),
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
        (("draft", 6, 6, 6, 6, 6, 6), ("published", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "forecast",
        "forecast_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("draft", 6, 1, 6, 0, 6), ("published", 5, 1, 5, 0, 5)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                5,
                0,
                0,
                5,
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
            ("approved", 5, 5, 0, "STF-0007", "STF-0011", 3, 2),
            ("draft", 6, 6, 0, "STF-0001", "STF-0006", 1, 5),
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
        (("approved", 5, 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "staffing_plan",
        "staffing_plan_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 5, 1, 5, 0, 5), ("draft", 6, 1, 6, 0, 6)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("excused", 5, 5, 0, "ADH-0007", "ADH-0011", 3, 2),
            ("recorded", 6, 6, 0, "ADH-0001", "ADH-0006", 1, 5),
        ),
    ),
    (
        "adherence_event",
        "adherence_event_field_coverage_assurance",
        ("status records filled_agent filled_shift filled_kind filled_minutes filled_occurred_at"),
        (("excused", 5, 5, 0, 5, 5, 5), ("recorded", 6, 6, 0, 6, 6, 6)),
    ),
    (
        "adherence_event",
        "adherence_event_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_shift unlinked_shift targets_shift"
        ),
        (("excused", 5, 2, 5, 0, 5, 0, 5, 0), ("recorded", 6, 2, 6, 0, 6, 0, 6, 0)),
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
            ("excused", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "recorded",
                6,
                0,
                0,
                6,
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
            ("active", 6, 6, 0, "AUX-0001", "AUX-0006", 1, 5),
            ("retired", 5, 5, 0, "AUX-0007", "AUX-0011", 3, 2),
        ),
    ),
    (
        "aux_code",
        "aux_code_field_coverage_assurance",
        ("status records filled_name filled_category filled_paid filled_max_minutes"),
        (("active", 6, 6, 6, 6, 6), ("retired", 5, 5, 5, 5, 5)),
    ),
    (
        "aux_code",
        "aux_code_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 6, 0), ("retired", 5, 0)),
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
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("retired", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "break_entry",
        "break_entry_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("closed", 5, 5, 0, "BRK-0007", "BRK-0011", 3, 2),
            ("open", 6, 6, 0, "BRK-0001", "BRK-0006", 1, 5),
        ),
    ),
    (
        "break_entry",
        "break_entry_field_coverage_assurance",
        (
            "status records filled_agent filled_aux_code filled_started_at "
            "filled_ended_at filled_minutes"
        ),
        (("closed", 5, 5, 5, 5, 0, 5), ("open", 6, 6, 6, 6, 0, 6)),
    ),
    (
        "break_entry",
        "break_entry_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_aux_code unlinked_aux_code "
            "targets_aux_code"
        ),
        (("closed", 5, 2, 5, 0, 5, 5, 0, 5), ("open", 6, 2, 6, 0, 6, 6, 0, 6)),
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
            ("closed", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("open", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("captured", 6, 6, 0, "SNP-0001", "SNP-0006", 1, 5),
            ("reviewed", 5, 5, 0, "SNP-0007", "SNP-0011", 3, 2),
        ),
    ),
    (
        "service_snapshot",
        "service_snapshot_field_coverage_assurance",
        (
            "status records filled_queue filled_captured_at filled_offered "
            "filled_answered filled_abandoned filled_avg_wait_seconds"
        ),
        (("captured", 6, 6, 6, 6, 6, 6, 6), ("reviewed", 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "service_snapshot",
        "service_snapshot_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("captured", 6, 1, 6, 0, 6), ("reviewed", 5, 1, 5, 0, 5)),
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
                6,
                0,
                0,
                6,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "reviewed",
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
