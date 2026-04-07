"""Assurance exact literal scenario tables for the people group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "agent",
        "agent_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("applicant", 2, 2, 0, "AGT-0001", "AGT-0002", 0, 2),
            ("training", 1, 1, 0, "AGT-0003", "AGT-0003", 1, 0),
        ),
        0,
    ),
    (
        "agent",
        "agent_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_email filled_employee_no "
            "filled_hired_on filled_site filled_languages filled_employment"
        ),
        (("applicant", 2, 2, 2, 2, 2, 0, 2, 2), ("training", 1, 1, 1, 1, 1, 0, 1, 1)),
        0,
    ),
    (
        "agent",
        "agent_ref_integrity_assurance",
        {},
        "status records refs_declared linked_site unlinked_site targets_site",
        (("applicant", 2, 1, 0, 2, 0), ("training", 1, 1, 0, 1, 0)),
        0,
    ),
    (
        "agent",
        "agent_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "applicant",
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
                "training",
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
        "team",
        "team_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "TEA-0003", "TEA-0003", 1, 0),
            ("forming", 2, 2, 0, "TEA-0001", "TEA-0002", 0, 2),
        ),
        0,
    ),
    (
        "team",
        "team_field_coverage_assurance",
        {},
        "status records filled_name filled_queue filled_max_size filled_location",
        (("active", 1, 1, 0, 1, 0), ("forming", 2, 2, 0, 2, 0)),
        0,
    ),
    (
        "team",
        "team_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("active", 1, 1, 0, 1, 0), ("forming", 2, 1, 0, 2, 0)),
        0,
    ),
    (
        "team",
        "team_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("forming", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "team_member",
        "team_member_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "TMB-0001", "TMB-0002", 0, 2),
            ("left", 1, 1, 0, "TMB-0003", "TMB-0003", 1, 0),
        ),
        0,
    ),
    (
        "team_member",
        "team_member_field_coverage_assurance",
        {},
        "status records filled_team filled_agent filled_role filled_joined_on",
        (("active", 2, 2, 2, 2, 2), ("left", 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "team_member",
        "team_member_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_team unlinked_team targets_team "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("active", 2, 2, 2, 0, 2, 2, 0, 2), ("left", 1, 2, 1, 0, 1, 1, 0, 1)),
        0,
    ),
    (
        "team_member",
        "team_member_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("left", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 2, 2, 0, "ASK-0001", "ASK-0002", 0, 2),
            ("expired", 1, 1, 0, "ASK-0003", "ASK-0003", 1, 0),
        ),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_field_coverage_assurance",
        {},
        (
            "status records filled_agent filled_skill filled_level "
            "filled_certified_on filled_expires_on"
        ),
        (("active", 2, 2, 2, 2, 0, 0), ("expired", 1, 1, 1, 1, 0, 0)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_skill unlinked_skill targets_skill"
        ),
        (("active", 2, 2, 2, 0, 2, 2, 0, 2), ("expired", 1, 2, 1, 0, 1, 1, 0, 1)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("expired", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "SHP-0003", "SHP-0003", 1, 0),
            ("draft", 2, 2, 0, "SHP-0001", "SHP-0002", 0, 2),
        ),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_start_time filled_end_time "
            "filled_break_minutes filled_days"
        ),
        (("active", 1, 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("planned", 2, 2, 0, "ROS-0001", "ROS-0002", 0, 2),
            ("published", 1, 1, 0, "ROS-0003", "ROS-0003", 1, 0),
        ),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_field_coverage_assurance",
        {},
        "status records filled_agent filled_pattern filled_work_date filled_queue",
        (("planned", 2, 2, 2, 2, 0), ("published", 1, 1, 1, 1, 0)),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_agent unlinked_agent targets_agent "
            "linked_pattern unlinked_pattern targets_pattern linked_queue "
            "unlinked_queue targets_queue"
        ),
        (
            ("planned", 2, 3, 2, 0, 2, 2, 0, 2, 0, 2, 0),
            ("published", 1, 3, 1, 0, 1, 1, 0, 1, 0, 1, 0),
        ),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("planned", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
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
