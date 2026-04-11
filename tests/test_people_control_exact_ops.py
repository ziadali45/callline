"""Control exact literal scenario tables for the people group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "agent",
        "agent_choice_mix_control",
        {},
        "employment status records share_bp",
        (("full_time", "applicant", 2, 6666), ("full_time", "training", 1, 3333)),
        0,
    ),
    (
        "agent",
        "agent_numeric_span_control",
        {},
        "status records",
        (("applicant", 2), ("training", 1)),
        0,
    ),
    (
        "agent",
        "agent_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("applicant", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("training", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "agent",
        "agent_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("applicant", 2, 2, 0, 6, 6, 0), ("training", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "agent",
        "agent_ref_status_mix_control",
        {},
        "status site_status records targets",
        (("applicant", None, 2, 0), ("training", None, 1, 0)),
        0,
    ),
    (
        "agent",
        "agent_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("applicant", 2, 2, 0, 0, 0, 0), ("training", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "team",
        "team_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("forming", 2, 0)),
        0,
    ),
    (
        "team",
        "team_numeric_span_control",
        {},
        "status records total_max_size span_max_size zero_max_size missing_max_size",
        (("active", 1, 10, 0, 0, 0), ("forming", 2, 20, 0, 0, 0)),
        0,
    ),
    (
        "team",
        "team_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("forming", 2, 0)),
        0,
    ),
    (
        "team",
        "team_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("forming", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "team",
        "team_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("active", None, 1, 0), ("forming", None, 2, 0)),
        0,
    ),
    (
        "team",
        "team_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("forming", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "team_member",
        "team_member_choice_mix_control",
        {},
        "role status records share_bp",
        (("agent", "active", 2, 6666), ("agent", "left", 1, 3333)),
        0,
    ),
    (
        "team_member",
        "team_member_numeric_span_control",
        {},
        "status records",
        (("active", 2), ("left", 1)),
        0,
    ),
    (
        "team_member",
        "team_member_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("left", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "team_member",
        "team_member_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 1, 1, 0), ("left", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "team_member",
        "team_member_ref_status_mix_control",
        {},
        "status team_status records targets",
        (("active", "forming", 2, 2), ("left", "forming", 1, 1)),
        0,
    ),
    (
        "team_member",
        "team_member_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("left", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 2, 0), ("expired", 1, 0)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_numeric_span_control",
        {},
        "status records total_level span_level zero_level missing_level",
        (("active", 2, 4, 0, 0, 0), ("expired", 1, 2, 0, 0, 0)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 2, None, None, None, None, 2, None, None),
            ("expired", 1, None, None, None, None, 1, None, None),
        ),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 2, 2, 0, 1, 1, 0), ("expired", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("active", "applicant", 2, 2), ("expired", "applicant", 1, 1)),
        0,
    ),
    (
        "agent_skill",
        "agent_skill_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 2, 2, 0, 0, 0, 0), ("expired", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_numeric_span_control",
        {},
        (
            "status records total_break_minutes span_break_minutes "
            "zero_break_minutes missing_break_minutes"
        ),
        (("active", 1, 1, 0, 0, 0), ("draft", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_date_window_control",
        {},
        "status records dated_fields",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "shift_pattern",
        "shift_pattern_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_choice_mix_control",
        {},
        "status records choices_declared",
        (("planned", 2, 0), ("published", 1, 0)),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_numeric_span_control",
        {},
        "status records",
        (("planned", 2), ("published", 1)),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("planned", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("planned", 2, 2, 0, 1, 1, 0), ("published", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_ref_status_mix_control",
        {},
        "status agent_status records targets",
        (("planned", "applicant", 2, 2), ("published", "applicant", 1, 1)),
        0,
    ),
    (
        "roster_entry",
        "roster_entry_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("planned", 2, 2, 0, 0, 0, 0), ("published", 1, 1, 0, 0, 0, 0)),
        0,
    ),
]


def seed_control_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_control_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_control_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
