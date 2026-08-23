"""Assurance variant4 literal scenario tables for the people group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "agent",
        "agent_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("applicant", 6, 6, 0, "AGT-0001", "AGT-0006", 1, 5),
            ("training", 5, 5, 0, "AGT-0007", "AGT-0011", 3, 2),
        ),
    ),
    (
        "agent",
        "agent_field_coverage_assurance",
        (
            "status records filled_name filled_email filled_employee_no "
            "filled_hired_on filled_site filled_languages filled_employment"
        ),
        (("applicant", 6, 6, 6, 6, 6, 0, 6, 6), ("training", 5, 5, 5, 5, 5, 0, 5, 5)),
    ),
    (
        "agent",
        "agent_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("applicant", 6, 1, 0, 6, 0), ("training", 5, 1, 0, 5, 0)),
    ),
    (
        "agent",
        "agent_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "applicant",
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
                "training",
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
        "team",
        "team_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "TEA-0007", "TEA-0011", 3, 2),
            ("forming", 6, 6, 0, "TEA-0001", "TEA-0006", 1, 5),
        ),
    ),
    (
        "team",
        "team_field_coverage_assurance",
        ("status records filled_name filled_queue filled_max_size filled_location"),
        (("active", 5, 5, 0, 5, 0), ("forming", 6, 6, 0, 6, 0)),
    ),
    (
        "team",
        "team_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("active", 5, 1, 0, 5, 0), ("forming", 6, 1, 0, 6, 0)),
    ),
    (
        "team",
        "team_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("forming", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "team_member",
        "team_member_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 6, 6, 0, "TMB-0001", "TMB-0006", 1, 5),
            ("left", 5, 5, 0, "TMB-0007", "TMB-0011", 3, 2),
        ),
    ),
    (
        "team_member",
        "team_member_field_coverage_assurance",
        "status records filled_team filled_agent filled_role filled_joined_on",
        (("active", 6, 6, 6, 6, 6), ("left", 5, 5, 5, 5, 5)),
    ),
    (
        "team_member",
        "team_member_ref_integrity_assurance",
        (
            "status records refs_declared linked_team unlinked_team "
            "targets_team linked_agent unlinked_agent targets_agent"
        ),
        (("active", 6, 2, 6, 0, 6, 6, 0, 6), ("left", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "team_member",
        "team_member_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("left", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "agent_skill",
        "agent_skill_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 6, 6, 0, "ASK-0001", "ASK-0006", 1, 5),
            ("expired", 5, 5, 0, "ASK-0007", "ASK-0011", 3, 2),
        ),
    ),
    (
        "agent_skill",
        "agent_skill_field_coverage_assurance",
        (
            "status records filled_agent filled_skill filled_level "
            "filled_certified_on filled_expires_on"
        ),
        (("active", 6, 6, 6, 6, 0, 0), ("expired", 5, 5, 5, 5, 0, 0)),
    ),
    (
        "agent_skill",
        "agent_skill_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_skill unlinked_skill targets_skill"
        ),
        (("active", 6, 2, 6, 0, 6, 6, 0, 6), ("expired", 5, 2, 5, 0, 5, 5, 0, 5)),
    ),
    (
        "agent_skill",
        "agent_skill_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("expired", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "shift_pattern",
        "shift_pattern_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "SHP-0007", "SHP-0011", 3, 2),
            ("draft", 6, 6, 0, "SHP-0001", "SHP-0006", 1, 5),
        ),
    ),
    (
        "shift_pattern",
        "shift_pattern_field_coverage_assurance",
        (
            "status records filled_name filled_start_time filled_end_time "
            "filled_break_minutes filled_days"
        ),
        (("active", 5, 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6, 6)),
    ),
    (
        "shift_pattern",
        "shift_pattern_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 5, 0), ("draft", 6, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "roster_entry",
        "roster_entry_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("planned", 6, 6, 0, "ROS-0001", "ROS-0006", 1, 5),
            ("published", 5, 5, 0, "ROS-0007", "ROS-0011", 3, 2),
        ),
    ),
    (
        "roster_entry",
        "roster_entry_field_coverage_assurance",
        ("status records filled_agent filled_pattern filled_work_date filled_queue"),
        (("planned", 6, 6, 6, 6, 0), ("published", 5, 5, 5, 5, 0)),
    ),
    (
        "roster_entry",
        "roster_entry_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_pattern unlinked_pattern targets_pattern "
            "linked_queue unlinked_queue targets_queue"
        ),
        (
            ("planned", 6, 3, 6, 0, 6, 6, 0, 6, 0, 6, 0),
            ("published", 5, 3, 5, 0, 5, 5, 0, 5, 0, 5, 0),
        ),
    ),
    (
        "roster_entry",
        "roster_entry_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("planned", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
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
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
