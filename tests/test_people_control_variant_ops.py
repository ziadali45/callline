"""Control variant literal scenario tables for the people group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "agent",
        "agent_choice_mix_control",
        "employment status records share_bp",
        (("full_time", "applicant", 3, 6000), ("full_time", "training", 2, 4000)),
    ),
    ("agent", "agent_numeric_span_control", "status records", (("applicant", 3), ("training", 2))),
    (
        "agent",
        "agent_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("applicant", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("training", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "agent",
        "agent_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("applicant", 3, 3, 0, 6, 6, 0), ("training", 2, 2, 0, 6, 6, 0)),
    ),
    (
        "agent",
        "agent_ref_status_mix_control",
        "status site_status records targets",
        (("applicant", None, 3, 0), ("training", None, 2, 0)),
    ),
    (
        "agent",
        "agent_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("applicant", 3, 3, 0, 0, 0, 0), ("training", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "team",
        "team_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("forming", 3, 0)),
    ),
    (
        "team",
        "team_numeric_span_control",
        ("status records total_max_size span_max_size zero_max_size missing_max_size"),
        (("active", 2, 20, 0, 0, 0), ("forming", 3, 30, 0, 0, 0)),
    ),
    (
        "team",
        "team_date_window_control",
        "status records dated_fields",
        (("active", 2, 0), ("forming", 3, 0)),
    ),
    (
        "team",
        "team_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("forming", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "team",
        "team_ref_status_mix_control",
        "status queue_status records targets",
        (("active", None, 2, 0), ("forming", None, 3, 0)),
    ),
    (
        "team",
        "team_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("forming", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "team_member",
        "team_member_choice_mix_control",
        "role status records share_bp",
        (("agent", "active", 3, 6000), ("agent", "left", 2, 4000)),
    ),
    (
        "team_member",
        "team_member_numeric_span_control",
        "status records",
        (("active", 3), ("left", 2)),
    ),
    (
        "team_member",
        "team_member_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("left", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "team_member",
        "team_member_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 1, 1, 0), ("left", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "team_member",
        "team_member_ref_status_mix_control",
        "status team_status records targets",
        (("active", "forming", 3, 3), ("left", "forming", 2, 2)),
    ),
    (
        "team_member",
        "team_member_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("left", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "agent_skill",
        "agent_skill_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("expired", 2, 0)),
    ),
    (
        "agent_skill",
        "agent_skill_numeric_span_control",
        "status records total_level span_level zero_level missing_level",
        (("active", 3, 6, 0, 0, 0), ("expired", 2, 4, 0, 0, 0)),
    ),
    (
        "agent_skill",
        "agent_skill_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 3, None, None, None, None, 3, None, None),
            ("expired", 2, None, None, None, None, 2, None, None),
        ),
    ),
    (
        "agent_skill",
        "agent_skill_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 1, 1, 0), ("expired", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "agent_skill",
        "agent_skill_ref_status_mix_control",
        "status agent_status records targets",
        (("active", "applicant", 3, 3), ("expired", "applicant", 2, 2)),
    ),
    (
        "agent_skill",
        "agent_skill_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("expired", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("draft", 3, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_numeric_span_control",
        (
            "status records total_break_minutes span_break_minutes "
            "zero_break_minutes missing_break_minutes"
        ),
        (("active", 2, 2, 0, 0, 0), ("draft", 3, 3, 0, 0, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_date_window_control",
        "status records dated_fields",
        (("active", 2, 0), ("draft", 3, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_ref_status_mix_control",
        "status records refs_declared",
        (("active", 2, 0), ("draft", 3, 0)),
    ),
    (
        "shift_pattern",
        "shift_pattern_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "roster_entry",
        "roster_entry_choice_mix_control",
        "status records choices_declared",
        (("planned", 3, 0), ("published", 2, 0)),
    ),
    (
        "roster_entry",
        "roster_entry_numeric_span_control",
        "status records",
        (("planned", 3), ("published", 2)),
    ),
    (
        "roster_entry",
        "roster_entry_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("planned", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "roster_entry",
        "roster_entry_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("planned", 3, 3, 0, 1, 1, 0), ("published", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "roster_entry",
        "roster_entry_ref_status_mix_control",
        "status agent_status records targets",
        (("planned", "applicant", 3, 3), ("published", "applicant", 2, 2)),
    ),
    (
        "roster_entry",
        "roster_entry_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("planned", 3, 3, 0, 0, 0, 0), ("published", 2, 2, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
