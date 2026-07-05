"""Assurance variant literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "shift",
        "shift_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 2, 2, 0, "SHF-0004", "SHF-0005", 1, 1),
            ("scheduled", 3, 3, 0, "SHF-0001", "SHF-0003", 0, 3),
        ),
    ),
    (
        "shift",
        "shift_field_coverage_assurance",
        (
            "status records filled_agent filled_queue filled_starts_at "
            "filled_ends_at filled_planned_break_minutes"
        ),
        (("in_progress", 2, 2, 2, 2, 2, 2), ("scheduled", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "shift",
        "shift_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_queue unlinked_queue targets_queue"
        ),
        (("in_progress", 2, 2, 2, 0, 2, 2, 0, 2), ("scheduled", 3, 2, 3, 0, 3, 3, 0, 3)),
    ),
    (
        "shift",
        "shift_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "in_progress",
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
                "scheduled",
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
        "shift_swap",
        "shift_swap_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 2, 2, 0, "SWP-0004", "SWP-0005", 1, 1),
            ("requested", 3, 3, 0, "SWP-0001", "SWP-0003", 0, 3),
        ),
    ),
    (
        "shift_swap",
        "shift_swap_field_coverage_assurance",
        ("status records filled_shift filled_requester filled_cover filled_reason"),
        (("approved", 2, 2, 2, 2, 0), ("requested", 3, 3, 3, 3, 0)),
    ),
    (
        "shift_swap",
        "shift_swap_ref_integrity_assurance",
        (
            "status records refs_declared linked_shift unlinked_shift "
            "targets_shift linked_requester unlinked_requester "
            "targets_requester linked_cover unlinked_cover targets_cover"
        ),
        (
            ("approved", 2, 3, 2, 0, 2, 2, 0, 2, 2, 0, 2),
            ("requested", 3, 3, 3, 0, 3, 3, 0, 3, 3, 0, 3),
        ),
    ),
    (
        "shift_swap",
        "shift_swap_timestamp_integrity_assurance",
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
            (
                "requested",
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
        "absence",
        "absence_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("reported", 3, 3, 0, "ABS-0001", "ABS-0003", 0, 3),
            ("verified", 2, 2, 0, "ABS-0004", "ABS-0005", 1, 1),
        ),
    ),
    (
        "absence",
        "absence_field_coverage_assurance",
        ("status records filled_agent filled_absence_date filled_kind filled_notified_at"),
        (("reported", 3, 3, 3, 3, 0), ("verified", 2, 2, 2, 2, 0)),
    ),
    (
        "absence",
        "absence_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("reported", 3, 1, 3, 0, 3), ("verified", 2, 1, 2, 0, 2)),
    ),
    (
        "absence",
        "absence_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "reported",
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
                "verified",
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
        "leave_request",
        "leave_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 2, 2, 0, "LEV-0004", "LEV-0005", 1, 1),
            ("requested", 3, 3, 0, "LEV-0001", "LEV-0003", 0, 3),
        ),
    ),
    (
        "leave_request",
        "leave_request_field_coverage_assurance",
        ("status records filled_agent filled_kind filled_starts_on filled_ends_on filled_days"),
        (("approved", 2, 2, 2, 2, 2, 2), ("requested", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "leave_request",
        "leave_request_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 2, 1, 2, 0, 2), ("requested", 3, 1, 3, 0, 3)),
    ),
    (
        "leave_request",
        "leave_request_timestamp_integrity_assurance",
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
            (
                "requested",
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
        "overtime_request",
        "overtime_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 2, 2, 0, "OVT-0004", "OVT-0005", 1, 1),
            ("requested", 3, 3, 0, "OVT-0001", "OVT-0003", 0, 3),
        ),
    ),
    (
        "overtime_request",
        "overtime_request_field_coverage_assurance",
        (
            "status records filled_agent filled_work_date filled_hours "
            "filled_rate_multiplier_pct filled_reason"
        ),
        (("approved", 2, 2, 2, 2, 2, 2), ("requested", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "overtime_request",
        "overtime_request_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 2, 1, 2, 0, 2), ("requested", 3, 1, 3, 0, 3)),
    ),
    (
        "overtime_request",
        "overtime_request_timestamp_integrity_assurance",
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
            (
                "requested",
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
        "holiday",
        "holiday_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("declared", 3, 3, 0, "HOL-0001", "HOL-0003", 0, 3),
            ("observed", 2, 2, 0, "HOL-0004", "HOL-0005", 1, 1),
        ),
    ),
    (
        "holiday",
        "holiday_field_coverage_assurance",
        "status records filled_name filled_holiday_date filled_site filled_paid",
        (("declared", 3, 3, 3, 0, 3), ("observed", 2, 2, 2, 0, 2)),
    ),
    (
        "holiday",
        "holiday_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("declared", 3, 1, 0, 3, 0), ("observed", 2, 1, 0, 2, 0)),
    ),
    (
        "holiday",
        "holiday_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "declared",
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
                "observed",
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
