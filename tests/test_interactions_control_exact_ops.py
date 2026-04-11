"""Control exact literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "call",
        "call_choice_mix_control",
        {},
        "status records choices_declared",
        (("queued", 2, 0), ("ringing", 1, 0)),
        0,
    ),
    (
        "call",
        "call_numeric_span_control",
        {},
        (
            "status records total_wait_seconds span_wait_seconds zero_wait_seconds "
            "missing_wait_seconds total_talk_seconds span_talk_seconds "
            "zero_talk_seconds missing_talk_seconds total_wrapup_seconds "
            "span_wrapup_seconds zero_wrapup_seconds missing_wrapup_seconds"
        ),
        (
            ("queued", 2, 40, 0, 0, 0, 360, 0, 0, 0, 60, 0, 0, 0),
            ("ringing", 1, 20, 0, 0, 0, 180, 0, 0, 0, 30, 0, 0, 0),
        ),
        0,
    ),
    (
        "call",
        "call_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("queued", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("ringing", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "call",
        "call_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("queued", 2, 2, 0, 1, 1, 0), ("ringing", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "call",
        "call_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("queued", "planned", 2, 2), ("ringing", "planned", 1, 1)),
        0,
    ),
    (
        "call",
        "call_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("queued", 2, 2, 0, 0, 0, 0), ("ringing", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "interaction",
        "interaction_choice_mix_control",
        {},
        "channel status records share_bp",
        (("chat", "open", 2, 6666), ("chat", "pending", 1, 3333)),
        0,
    ),
    (
        "interaction",
        "interaction_numeric_span_control",
        {},
        (
            "status records total_first_response_seconds "
            "span_first_response_seconds zero_first_response_seconds "
            "missing_first_response_seconds"
        ),
        (("open", 2, 0, 0, 0, 2), ("pending", 1, 0, 0, 0, 1)),
        0,
    ),
    (
        "interaction",
        "interaction_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("open", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("pending", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "interaction",
        "interaction_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("open", 2, 2, 0, 1, 1, 0), ("pending", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "interaction",
        "interaction_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("open", "planned", 2, 2), ("pending", "planned", 1, 1)),
        0,
    ),
    (
        "interaction",
        "interaction_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("open", 2, 2, 0, 0, 0, 0), ("pending", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "callback",
        "callback_choice_mix_control",
        {},
        "status records choices_declared",
        (("due", 1, 0), ("scheduled", 2, 0)),
        0,
    ),
    (
        "callback",
        "callback_numeric_span_control",
        {},
        "status records total_attempts span_attempts zero_attempts missing_attempts",
        (("due", 1, 0, 0, 1, 0), ("scheduled", 2, 0, 0, 2, 0)),
        0,
    ),
    (
        "callback",
        "callback_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("due", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "callback",
        "callback_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("due", 1, 1, 0, 1, 1, 0), ("scheduled", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "callback",
        "callback_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("due", "planned", 1, 1), ("scheduled", "planned", 2, 2)),
        0,
    ),
    (
        "callback",
        "callback_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("due", 1, 1, 0, 0, 0, 0), ("scheduled", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "ticket",
        "ticket_choice_mix_control",
        {},
        "priority status records share_bp",
        (("low", "assigned", 1, 3333), ("low", "open", 2, 6666)),
        0,
    ),
    (
        "ticket",
        "ticket_numeric_span_control",
        {},
        "status records",
        (("assigned", 1), ("open", 2)),
        0,
    ),
    (
        "ticket",
        "ticket_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("assigned", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "ticket",
        "ticket_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("assigned", 1, 1, 0, 1, 1, 0), ("open", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "ticket",
        "ticket_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("assigned", "planned", 1, 1), ("open", "planned", 2, 2)),
        0,
    ),
    (
        "ticket",
        "ticket_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("assigned", 1, 1, 0, 0, 0, 0), ("open", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "escalation",
        "escalation_choice_mix_control",
        {},
        "status records choices_declared",
        (("acknowledged", 1, 0), ("raised", 2, 0)),
        0,
    ),
    (
        "escalation",
        "escalation_numeric_span_control",
        {},
        "status records total_level span_level zero_level missing_level",
        (("acknowledged", 1, 2, 0, 0, 0), ("raised", 2, 4, 0, 0, 0)),
        0,
    ),
    (
        "escalation",
        "escalation_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("acknowledged", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("raised", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "escalation",
        "escalation_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("acknowledged", 1, 1, 0, 1, 1, 0), ("raised", 2, 2, 0, 1, 1, 0)),
        0,
    ),
    (
        "escalation",
        "escalation_ref_status_mix_control",
        {},
        "status ticket_status records targets",
        (("acknowledged", "open", 1, 1), ("raised", "open", 2, 2)),
        0,
    ),
    (
        "escalation",
        "escalation_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("acknowledged", 1, 1, 0, 0, 0, 0), ("raised", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "survey_response",
        "survey_response_choice_mix_control",
        {},
        "status records choices_declared",
        (("received", 2, 0), ("reviewed", 1, 0)),
        0,
    ),
    (
        "survey_response",
        "survey_response_numeric_span_control",
        {},
        "status records total_score span_score zero_score missing_score",
        (("received", 2, 4, 0, 0, 0), ("reviewed", 1, 2, 0, 0, 0)),
        0,
    ),
    (
        "survey_response",
        "survey_response_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("received", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reviewed", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "survey_response",
        "survey_response_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("received", 2, 0, 0, 0, 0, 2), ("reviewed", 1, 0, 0, 0, 0, 1)),
        0,
    ),
    (
        "survey_response",
        "survey_response_ref_status_mix_control",
        {},
        "status call_status records targets",
        (("received", None, 2, 0), ("reviewed", None, 1, 0)),
        0,
    ),
    (
        "survey_response",
        "survey_response_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("received", 2, 2, 0, 0, 0, 0), ("reviewed", 1, 1, 0, 0, 0, 0)),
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
