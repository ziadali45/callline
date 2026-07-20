"""Assurance variant3 literal scenario tables for the people group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "agent",
        "agent_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("applicant", 5, 5, 0, "AGT-0001", "AGT-0005", 1, 4),
            ("training", 4, 4, 0, "AGT-0006", "AGT-0009", 2, 2),
        ),
    ),
    (
        "agent",
        "agent_field_coverage_assurance",
        (
            "status records filled_name filled_email filled_employee_no "
            "filled_hired_on filled_site filled_languages filled_employment"
        ),
        (("applicant", 5, 5, 5, 5, 5, 0, 5, 5), ("training", 4, 4, 4, 4, 4, 0, 4, 4)),
    ),
    (
        "agent",
        "agent_ref_integrity_assurance",
        "status records refs_declared linked_site unlinked_site targets_site",
        (("applicant", 5, 1, 0, 5, 0), ("training", 4, 1, 0, 4, 0)),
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
                "training",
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
        "team",
        "team_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "TEA-0006", "TEA-0009", 2, 2),
            ("forming", 5, 5, 0, "TEA-0001", "TEA-0005", 1, 4),
        ),
    ),
    (
        "team",
        "team_field_coverage_assurance",
        ("status records filled_name filled_queue filled_max_size filled_location"),
        (("active", 4, 4, 0, 4, 0), ("forming", 5, 5, 0, 5, 0)),
    ),
    (
        "team",
        "team_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("active", 4, 1, 0, 4, 0), ("forming", 5, 1, 0, 5, 0)),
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
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("forming", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "team_member",
        "team_member_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "TMB-0001", "TMB-0005", 1, 4),
            ("left", 4, 4, 0, "TMB-0006", "TMB-0009", 2, 2),
        ),
    ),
    (
        "team_member",
        "team_member_field_coverage_assurance",
        "status records filled_team filled_agent filled_role filled_joined_on",
        (("active", 5, 5, 5, 5, 5), ("left", 4, 4, 4, 4, 4)),
    ),
    (
        "team_member",
        "team_member_ref_integrity_assurance",
        (
            "status records refs_declared linked_team unlinked_team "
            "targets_team linked_agent unlinked_agent targets_agent"
        ),
        (("active", 5, 2, 5, 0, 5, 5, 0, 5), ("left", 4, 2, 4, 0, 4, 4, 0, 4)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("left", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "agent_skill",
        "agent_skill_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "ASK-0001", "ASK-0005", 1, 4),
            ("expired", 4, 4, 0, "ASK-0006", "ASK-0009", 2, 2),
        ),
    ),
    (
        "agent_skill",
        "agent_skill_field_coverage_assurance",
        (
            "status records filled_agent filled_skill filled_level "
            "filled_certified_on filled_expires_on"
        ),
        (("active", 5, 5, 5, 5, 0, 0), ("expired", 4, 4, 4, 4, 0, 0)),
    ),
    (
        "agent_skill",
        "agent_skill_ref_integrity_assurance",
        (
            "status records refs_declared linked_agent unlinked_agent "
            "targets_agent linked_skill unlinked_skill targets_skill"
        ),
        (("active", 5, 2, 5, 0, 5, 5, 0, 5), ("expired", 4, 2, 4, 0, 4, 4, 0, 4)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("expired", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "shift_pattern",
        "shift_pattern_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "SHP-0006", "SHP-0009", 2, 2),
            ("draft", 5, 5, 0, "SHP-0001", "SHP-0005", 1, 4),
        ),
    ),
    (
        "shift_pattern",
        "shift_pattern_field_coverage_assurance",
        (
            "status records filled_name filled_start_time filled_end_time "
            "filled_break_minutes filled_days"
        ),
        (("active", 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "shift_pattern",
        "shift_pattern_ref_integrity_assurance",
        "status records refs_declared",
        (("active", 4, 0), ("draft", 5, 0)),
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
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "roster_entry",
        "roster_entry_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("planned", 5, 5, 0, "ROS-0001", "ROS-0005", 1, 4),
            ("published", 4, 4, 0, "ROS-0006", "ROS-0009", 2, 2),
        ),
    ),
    (
        "roster_entry",
        "roster_entry_field_coverage_assurance",
        ("status records filled_agent filled_pattern filled_work_date filled_queue"),
        (("planned", 5, 5, 5, 5, 0), ("published", 4, 4, 4, 4, 0)),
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
            ("planned", 5, 3, 5, 0, 5, 5, 0, 5, 0, 5, 0),
            ("published", 4, 3, 4, 0, 4, 4, 0, 4, 0, 4, 0),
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
            ("planned", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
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
