"""Control variant3 literal scenario tables for the interactions group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "call",
        "call_choice_mix_control",
        "status records choices_declared",
        (("queued", 5, 0), ("ringing", 4, 0)),
    ),
    (
        "call",
        "call_numeric_span_control",
        (
            "status records total_wait_seconds span_wait_seconds "
            "zero_wait_seconds missing_wait_seconds total_talk_seconds "
            "span_talk_seconds zero_talk_seconds missing_talk_seconds "
            "total_wrapup_seconds span_wrapup_seconds zero_wrapup_seconds "
            "missing_wrapup_seconds"
        ),
        (
            ("queued", 5, 100, 0, 0, 0, 900, 0, 0, 0, 150, 0, 0, 0),
            ("ringing", 4, 80, 0, 0, 0, 720, 0, 0, 0, 120, 0, 0, 0),
        ),
    ),
    (
        "call",
        "call_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("queued", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("ringing", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "call",
        "call_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("queued", 5, 5, 0, 1, 1, 0), ("ringing", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "call",
        "call_ref_status_mix_control",
        "status queue_status records targets",
        (("queued", "planned", 5, 5), ("ringing", "planned", 4, 4)),
    ),
    (
        "call",
        "call_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("queued", 5, 5, 0, 0, 0, 0), ("ringing", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "interaction",
        "interaction_choice_mix_control",
        "channel status records share_bp",
        (("chat", "open", 5, 5555), ("chat", "pending", 4, 4444)),
    ),
    (
        "interaction",
        "interaction_numeric_span_control",
        (
            "status records total_first_response_seconds "
            "span_first_response_seconds zero_first_response_seconds "
            "missing_first_response_seconds"
        ),
        (("open", 5, 0, 0, 0, 5), ("pending", 4, 0, 0, 0, 4)),
    ),
    (
        "interaction",
        "interaction_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("open", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("pending", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "interaction",
        "interaction_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("open", 5, 5, 0, 1, 1, 0), ("pending", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "interaction",
        "interaction_ref_status_mix_control",
        "status queue_status records targets",
        (("open", "planned", 5, 5), ("pending", "planned", 4, 4)),
    ),
    (
        "interaction",
        "interaction_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("open", 5, 5, 0, 0, 0, 0), ("pending", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "callback",
        "callback_choice_mix_control",
        "status records choices_declared",
        (("due", 4, 0), ("scheduled", 5, 0)),
    ),
    (
        "callback",
        "callback_numeric_span_control",
        ("status records total_attempts span_attempts zero_attempts missing_attempts"),
        (("due", 4, 0, 0, 4, 0), ("scheduled", 5, 0, 0, 5, 0)),
    ),
    (
        "callback",
        "callback_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("due", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("scheduled", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "callback",
        "callback_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("due", 4, 4, 0, 1, 1, 0), ("scheduled", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "callback",
        "callback_ref_status_mix_control",
        "status queue_status records targets",
        (("due", "planned", 4, 4), ("scheduled", "planned", 5, 5)),
    ),
    (
        "callback",
        "callback_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("due", 4, 4, 0, 0, 0, 0), ("scheduled", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "ticket",
        "ticket_choice_mix_control",
        "priority status records share_bp",
        (("low", "assigned", 4, 4444), ("low", "open", 5, 5555)),
    ),
    ("ticket", "ticket_numeric_span_control", "status records", (("assigned", 4), ("open", 5))),
    (
        "ticket",
        "ticket_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("assigned", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("open", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "ticket",
        "ticket_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("assigned", 4, 4, 0, 1, 1, 0), ("open", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "ticket",
        "ticket_ref_status_mix_control",
        "status queue_status records targets",
        (("assigned", "planned", 4, 4), ("open", "planned", 5, 5)),
    ),
    (
        "ticket",
        "ticket_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("assigned", 4, 4, 0, 0, 0, 0), ("open", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "escalation",
        "escalation_choice_mix_control",
        "status records choices_declared",
        (("acknowledged", 4, 0), ("raised", 5, 0)),
    ),
    (
        "escalation",
        "escalation_numeric_span_control",
        "status records total_level span_level zero_level missing_level",
        (("acknowledged", 4, 8, 0, 0, 0), ("raised", 5, 10, 0, 0, 0)),
    ),
    (
        "escalation",
        "escalation_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("acknowledged", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("raised", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "escalation",
        "escalation_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("acknowledged", 4, 4, 0, 1, 1, 0), ("raised", 5, 5, 0, 1, 1, 0)),
    ),
    (
        "escalation",
        "escalation_ref_status_mix_control",
        "status ticket_status records targets",
        (("acknowledged", "open", 4, 4), ("raised", "open", 5, 5)),
    ),
    (
        "escalation",
        "escalation_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("acknowledged", 4, 4, 0, 0, 0, 0), ("raised", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "survey_response",
        "survey_response_choice_mix_control",
        "status records choices_declared",
        (("received", 5, 0), ("reviewed", 4, 0)),
    ),
    (
        "survey_response",
        "survey_response_numeric_span_control",
        "status records total_score span_score zero_score missing_score",
        (("received", 5, 10, 0, 0, 0), ("reviewed", 4, 8, 0, 0, 0)),
    ),
    (
        "survey_response",
        "survey_response_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("received", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("reviewed", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "survey_response",
        "survey_response_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("received", 5, 0, 0, 0, 0, 5), ("reviewed", 4, 0, 0, 0, 0, 4)),
    ),
    (
        "survey_response",
        "survey_response_ref_status_mix_control",
        "status call_status records targets",
        (("received", None, 5, 0), ("reviewed", None, 4, 0)),
    ),
    (
        "survey_response",
        "survey_response_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("received", 5, 5, 0, 0, 0, 0), ("reviewed", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
