"""Assurance exact literal scenario tables for the scheduling group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "shift",
        "shift_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("in_progress", 1, 1, 0, "SHF-0003", "SHF-0003", 1, 0),
            ("scheduled", 2, 2, 0, "SHF-0001", "SHF-0002", 0, 2),
        ),
        0,
    ),
    (
        "shift",
        "shift_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_queue filled_starts_at "
            "filled_ends_at filled_planned_break_minutes"
        ),
        (("in_progress", 1, 1, 1, 1, 1, 1), ("scheduled", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "shift",
        "shift_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_queue unlinked_queue targets_queue"
        ),
        (("in_progress", 1, 2, 1, 0, 1, 1, 0, 1), ("scheduled", 2, 2, 2, 0, 2, 2, 0, 2)),
        0,
    ),
    (
        "shift",
        "shift_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "in_progress",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "scheduled",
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
        "shift_swap",
        "shift_swap_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "SWP-0003", "SWP-0003", 1, 0),
            ("requested", 2, 2, 0, "SWP-0001", "SWP-0002", 0, 2),
        ),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_field_coverage_assurance",
        {},
        "status records filled_shift filled_requester filled_cover filled_reason",
        (("approved", 1, 1, 1, 1, 0), ("requested", 2, 2, 2, 2, 0)),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_shift unlinked_shift targets_shift "
            "linked_requester unlinked_requester targets_requester linked_cover "
            "unlinked_cover targets_cover"
        ),
        (
            ("approved", 1, 3, 1, 0, 1, 1, 0, 1, 1, 0, 1),
            ("requested", 2, 3, 2, 0, 2, 2, 0, 2, 2, 0, 2),
        ),
        0,
    ),
    (
        "shift_swap",
        "shift_swap_timestamp_integrity_assurance",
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
            (
                "requested",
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
        "absence",
        "absence_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("reported", 2, 2, 0, "ABS-0001", "ABS-0002", 0, 2),
            ("verified", 1, 1, 0, "ABS-0003", "ABS-0003", 1, 0),
        ),
        0,
    ),
    (
        "absence",
        "absence_field_coverage_assurance",
        {},
        "status records filled_agent filled_absence_date filled_kind filled_notified_at",
        (("reported", 2, 2, 2, 2, 0), ("verified", 1, 1, 1, 1, 0)),
        0,
    ),
    (
        "absence",
        "absence_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("reported", 2, 1, 2, 0, 2), ("verified", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "absence",
        "absence_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "reported",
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
                "verified",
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
        "leave_request",
        "leave_request_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "LEV-0003", "LEV-0003", 1, 0),
            ("requested", 2, 2, 0, "LEV-0001", "LEV-0002", 0, 2),
        ),
        0,
    ),
    (
        "leave_request",
        "leave_request_field_coverage_assurance",
        {},
        "status records filled_agent filled_kind filled_starts_on filled_ends_on filled_days",
        (("approved", 1, 1, 1, 1, 1, 1), ("requested", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "leave_request",
        "leave_request_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 1, 1, 1, 0, 1), ("requested", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "leave_request",
        "leave_request_timestamp_integrity_assurance",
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
            (
                "requested",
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
        "overtime_request",
        "overtime_request_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "OVT-0003", "OVT-0003", 1, 0),
            ("requested", 2, 2, 0, "OVT-0001", "OVT-0002", 0, 2),
        ),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_work_date filled_hours "
            "filled_rate_multiplier_pct filled_reason"
        ),
        (("approved", 1, 1, 1, 1, 1, 1), ("requested", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_ref_integrity_assurance",
        {},
        "status records refs_declared linked_agent unlinked_agent targets_agent",
        (("approved", 1, 1, 1, 0, 1), ("requested", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "overtime_request",
        "overtime_request_timestamp_integrity_assurance",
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
            (
                "requested",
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
        "holiday",
        "holiday_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("declared", 2, 2, 0, "HOL-0001", "HOL-0002", 0, 2),
            ("observed", 1, 1, 0, "HOL-0003", "HOL-0003", 1, 0),
        ),
        0,
    ),
    (
        "holiday",
        "holiday_field_coverage_assurance",
        {},
        "status records filled_name filled_holiday_date filled_site filled_paid",
        (("declared", 2, 2, 2, 0, 2), ("observed", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "holiday",
        "holiday_ref_integrity_assurance",
        {},
        "status records refs_declared linked_site unlinked_site targets_site",
        (("declared", 2, 1, 0, 2, 0), ("observed", 1, 1, 0, 1, 0)),
        0,
    ),
    (
        "holiday",
        "holiday_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "declared",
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
                "observed",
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
