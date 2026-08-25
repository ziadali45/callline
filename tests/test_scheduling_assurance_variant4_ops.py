"""Assurance variant4 literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "shift",
        "shift_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("in_progress", 5, 5, 0, "SHF-0007", "SHF-0011", 3, 2),
            ("scheduled", 6, 6, 0, "SHF-0001", "SHF-0006", 1, 5),
        ),
    ),
    (
        "shift",
        "shift_field_coverage_assurance",
        (
            "status records filled_agent filled_queue filled_starts_at "
            "filled_ends_at filled_planned_break_minutes"
        ),
        (("in_progress", 5, 5, 5, 5, 5, 5), ("scheduled", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "shift",
        "shift_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_queue unlinked_queue targets_queue"
        ),
        (("in_progress", 5, 2, 5, 0, 5, 5, 0, 5), ("scheduled", 6, 2, 6, 0, 6, 6, 0, 6)),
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
                "scheduled",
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
        "shift_swap",
        "shift_swap_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 5, 5, 0, "SWP-0007", "SWP-0011", 3, 2),
            ("requested", 6, 6, 0, "SWP-0001", "SWP-0006", 1, 5),
        ),
    ),
    (
        "shift_swap",
        "shift_swap_field_coverage_assurance",
        ("status records filled_shift filled_requester filled_cover filled_reason"),
        (("approved", 5, 5, 5, 5, 0), ("requested", 6, 6, 6, 6, 0)),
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
            ("approved", 5, 3, 5, 0, 5, 5, 0, 5, 5, 0, 5),
            ("requested", 6, 3, 6, 0, 6, 6, 0, 6, 6, 0, 6),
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
                "requested",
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
        "absence",
        "absence_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("reported", 6, 6, 0, "ABS-0001", "ABS-0006", 1, 5),
            ("verified", 5, 5, 0, "ABS-0007", "ABS-0011", 3, 2),
        ),
    ),
    (
        "absence",
        "absence_field_coverage_assurance",
        ("status records filled_agent filled_absence_date filled_kind filled_notified_at"),
        (("reported", 6, 6, 6, 6, 0), ("verified", 5, 5, 5, 5, 0)),
    ),
    (
        "absence",
        "absence_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("reported", 6, 1, 6, 0, 6), ("verified", 5, 1, 5, 0, 5)),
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
                "verified",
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
        "leave_request",
        "leave_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 5, 5, 0, "LEV-0007", "LEV-0011", 3, 2),
            ("requested", 6, 6, 0, "LEV-0001", "LEV-0006", 1, 5),
        ),
    ),
    (
        "leave_request",
        "leave_request_field_coverage_assurance",
        ("status records filled_agent filled_kind filled_starts_on filled_ends_on filled_days"),
        (("approved", 5, 5, 5, 5, 5, 5), ("requested", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "leave_request",
        "leave_request_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 5, 1, 5, 0, 5), ("requested", 6, 1, 6, 0, 6)),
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
                "requested",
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
        "overtime_request",
        "overtime_request_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 5, 5, 0, "OVT-0007", "OVT-0011", 3, 2),
            ("requested", 6, 6, 0, "OVT-0001", "OVT-0006", 1, 5),
        ),
    ),
    (
        "overtime_request",
        "overtime_request_field_coverage_assurance",
        (
            "status records filled_agent filled_work_date filled_hours "
            "filled_rate_multiplier_pct filled_reason"
        ),
        (("approved", 5, 5, 5, 5, 5, 5), ("requested", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "overtime_request",
        "overtime_request_ref_integrity_assurance",
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 5, 1, 5, 0, 5), ("requested", 6, 1, 6, 0, 6)),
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
                "requested",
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
        "holiday",
        "holiday_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("declared", 6, 6, 0, "HOL-0001", "HOL-0006", 1, 5),
            ("observed", 5, 5, 0, "HOL-0007", "HOL-0011", 3, 2),
        ),
    ),
    (
        "holiday",
        "holiday_field_coverage_assurance",
        "status records filled_name filled_holiday_date filled_site filled_paid",
        (("declared", 6, 6, 6, 0, 6), ("observed", 5, 5, 5, 0, 5)),
    ),
    (
        "holiday",
        "holiday_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("declared", 6, 1, 0, 6, 0), ("observed", 5, 1, 0, 5, 0)),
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
                "observed",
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
