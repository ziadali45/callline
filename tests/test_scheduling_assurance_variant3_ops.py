"""Assurance variant3 literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "shift",
        "shift_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 4, 4, 0, "SHF-0006", "SHF-0009", 2, 2),
            ("scheduled", 5, 5, 0, "SHF-0001", "SHF-0005", 1, 4),
        ),
    ),
    (
        "shift",
        "shift_field_coverage_assurance",
        (
            "status records filled_agent filled_queue filled_starts_at "
            "filled_ends_at filled_planned_break_minutes"
        ),
        (("in_progress", 4, 4, 4, 4, 4, 4), ("scheduled", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "shift",
        "shift_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_queue unlinked_queue targets_queue"
        ),
        (("in_progress", 4, 2, 4, 0, 4, 4, 0, 4), ("scheduled", 5, 2, 5, 0, 5, 5, 0, 5)),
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
                "scheduled",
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
        "shift_swap",
        "shift_swap_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 4, 4, 0, "SWP-0006", "SWP-0009", 2, 2),
            ("requested", 5, 5, 0, "SWP-0001", "SWP-0005", 1, 4),
        ),
    ),
    (
        "shift_swap",
        "shift_swap_field_coverage_assurance",
        ("status records filled_shift filled_requester filled_cover filled_reason"),
        (("approved", 4, 4, 4, 4, 0), ("requested", 5, 5, 5, 5, 0)),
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
            ("approved", 4, 3, 4, 0, 4, 4, 0, 4, 4, 0, 4),
            ("requested", 5, 3, 5, 0, 5, 5, 0, 5, 5, 0, 5),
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
                "requested",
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
        "absence",
        "absence_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("reported", 5, 5, 0, "ABS-0001", "ABS-0005", 1, 4),
            ("verified", 4, 4, 0, "ABS-0006", "ABS-0009", 2, 2),
        ),
    ),
    (
        "absence",
        "absence_field_coverage_assurance",
        ("status records filled_agent filled_absence_date filled_kind filled_notified_at"),
        (("reported", 5, 5, 5, 5, 0), ("verified", 4, 4, 4, 4, 0)),
    ),
    (
        "absence",
        "absence_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("reported", 5, 1, 5, 0, 5), ("verified", 4, 1, 4, 0, 4)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "verified",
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
        "leave_request",
        "leave_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 4, 4, 0, "LEV-0006", "LEV-0009", 2, 2),
            ("requested", 5, 5, 0, "LEV-0001", "LEV-0005", 1, 4),
        ),
    ),
    (
        "leave_request",
        "leave_request_field_coverage_assurance",
        ("status records filled_agent filled_kind filled_starts_on filled_ends_on filled_days"),
        (("approved", 4, 4, 4, 4, 4, 4), ("requested", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "leave_request",
        "leave_request_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 4, 1, 4, 0, 4), ("requested", 5, 1, 5, 0, 5)),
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
                "requested",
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
        "overtime_request",
        "overtime_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 4, 4, 0, "OVT-0006", "OVT-0009", 2, 2),
            ("requested", 5, 5, 0, "OVT-0001", "OVT-0005", 1, 4),
        ),
    ),
    (
        "overtime_request",
        "overtime_request_field_coverage_assurance",
        (
            "status records filled_agent filled_work_date filled_hours "
            "filled_rate_multiplier_pct filled_reason"
        ),
        (("approved", 4, 4, 4, 4, 4, 4), ("requested", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "overtime_request",
        "overtime_request_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 4, 1, 4, 0, 4), ("requested", 5, 1, 5, 0, 5)),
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
                "requested",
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
        "holiday",
        "holiday_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("declared", 5, 5, 0, "HOL-0001", "HOL-0005", 1, 4),
            ("observed", 4, 4, 0, "HOL-0006", "HOL-0009", 2, 2),
        ),
    ),
    (
        "holiday",
        "holiday_field_coverage_assurance",
        "status records filled_name filled_holiday_date filled_site filled_paid",
        (("declared", 5, 5, 5, 0, 5), ("observed", 4, 4, 4, 0, 4)),
    ),
    (
        "holiday",
        "holiday_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("declared", 5, 1, 0, 5, 0), ("observed", 4, 1, 0, 4, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "observed",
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
