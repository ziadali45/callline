"""Control exact literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "campaign",
        "campaign_choice_mix_control",
        {},
        "status records choices_declared",
        (("active", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "campaign",
        "campaign_numeric_span_control",
        {},
        (
            "status records total_budget span_budget zero_budget missing_budget "
            "total_target_conversions span_target_conversions "
            "zero_target_conversions missing_target_conversions"
        ),
        (("active", 1, 10000, 0, 0, 0, 1, 0, 0, 0), ("draft", 2, 20000, 0, 0, 0, 2, 0, 0, 0)),
        0,
    ),
    (
        "campaign",
        "campaign_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-03-01", "2026-03-01"),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-03-01", "2026-03-01"),
        ),
        0,
    ),
    (
        "campaign",
        "campaign_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("active", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "campaign",
        "campaign_ref_status_mix_control",
        {},
        "status client_status records targets",
        (("active", "prospect", 1, 1), ("draft", "prospect", 2, 2)),
        0,
    ),
    (
        "campaign",
        "campaign_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("active", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_choice_mix_control",
        {},
        "status records choices_declared",
        (("loading", 2, 0), ("ready", 1, 0)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_numeric_span_control",
        {},
        (
            "status records total_record_count span_record_count zero_record_count "
            "missing_record_count"
        ),
        (("loading", 2, 2, 0, 0, 0), ("ready", 1, 1, 0, 0, 0)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("loading", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("ready", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("loading", 2, 2, 0, 6, 6, 0), ("ready", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_ref_status_mix_control",
        {},
        "status campaign_status records targets",
        (("loading", "draft", 2, 2), ("ready", "draft", 1, 1)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("loading", 2, 2, 0, 0, 0, 0), ("ready", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "lead",
        "lead_choice_mix_control",
        {},
        "status records choices_declared",
        (("new", 2, 0), ("queued", 1, 0)),
        0,
    ),
    (
        "lead",
        "lead_numeric_span_control",
        {},
        (
            "status records total_priority span_priority zero_priority "
            "missing_priority total_attempts span_attempts zero_attempts "
            "missing_attempts"
        ),
        (("new", 2, 4, 0, 0, 0, 0, 0, 2, 0), ("queued", 1, 2, 0, 0, 0, 0, 0, 1, 0)),
        0,
    ),
    (
        "lead",
        "lead_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("new", 2, None, None, None, None, 2, None, None),
            ("queued", 1, None, None, None, None, 1, None, None),
        ),
        0,
    ),
    (
        "lead",
        "lead_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("new", 2, 2, 0, 6, 6, 0), ("queued", 1, 1, 0, 6, 6, 0)),
        0,
    ),
    (
        "lead",
        "lead_ref_status_mix_control",
        {},
        "status list_status records targets",
        (("new", "loading", 2, 2), ("queued", "loading", 1, 1)),
        0,
    ),
    (
        "lead",
        "lead_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("new", 2, 2, 0, 0, 0, 0), ("queued", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_choice_mix_control",
        {},
        "outcome status records share_bp",
        (("no_answer", "recorded", 2, 6666), ("no_answer", "verified", 1, 3333)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_numeric_span_control",
        {},
        "status records",
        (("recorded", 2), ("verified", 1)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("recorded", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("recorded", 2, 2, 0, 1, 1, 0), ("verified", 1, 1, 0, 1, 1, 0)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_status_mix_control",
        {},
        "status lead_status records targets",
        (("recorded", "new", 2, 2), ("verified", "new", 1, 1)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("recorded", 2, 2, 0, 0, 0, 0), ("verified", 1, 1, 0, 0, 0, 0)),
        0,
    ),
    (
        "script",
        "script_choice_mix_control",
        {},
        "status records choices_declared",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "script",
        "script_numeric_span_control",
        {},
        "status records total_version span_version zero_version missing_version",
        (("approved", 1, 1, 0, 0, 0), ("draft", 2, 2, 0, 0, 0)),
        0,
    ),
    (
        "script",
        "script_date_window_control",
        {},
        "status records dated_fields",
        (("approved", 1, 0), ("draft", 2, 0)),
        0,
    ),
    (
        "script",
        "script_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("approved", 1, 1, 0, 6, 6, 0), ("draft", 2, 2, 0, 6, 6, 0)),
        0,
    ),
    (
        "script",
        "script_ref_status_mix_control",
        {},
        "status queue_status records targets",
        (("approved", None, 1, 0), ("draft", None, 2, 0)),
        0,
    ),
    (
        "script",
        "script_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("approved", 1, 1, 0, 0, 0, 0), ("draft", 2, 2, 0, 0, 0, 0)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_choice_mix_control",
        {},
        "status records choices_declared",
        (("draft", 2, 0), ("published", 1, 0)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_numeric_span_control",
        {},
        "status records",
        (("draft", 2), ("published", 1)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_date_window_control",
        {"as_of": "2026-01-15"},
        "status records before_as_of within_30d within_90d later missing earliest latest",
        (
            ("draft", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 1, 0, 1, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_label_duplicates_control",
        {},
        "status records distinct_labels duplicate_labels shortest_label longest_label blank_labels",
        (("draft", 2, 2, 0, 7, 7, 0), ("published", 1, 1, 0, 7, 7, 0)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_status_mix_control",
        {},
        "status records refs_declared",
        (("draft", 2, 0), ("published", 1, 0)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_dwell_bands_control",
        {},
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (("draft", 2, 2, 0, 0, 0, 0), ("published", 1, 1, 0, 0, 0, 0)),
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
