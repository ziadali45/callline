"""Control variant3 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_choice_mix_control",
        "status records choices_declared",
        (("active", 4, 0), ("draft", 5, 0)),
    ),
    (
        "campaign",
        "campaign_numeric_span_control",
        (
            "status records total_budget span_budget zero_budget "
            "missing_budget total_target_conversions "
            "span_target_conversions zero_target_conversions "
            "missing_target_conversions"
        ),
        (("active", 4, 40000, 0, 0, 0, 4, 0, 0, 0), ("draft", 5, 50000, 0, 0, 0, 5, 0, 0, 0)),
    ),
    (
        "campaign",
        "campaign_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 4, 0, 0, 4, 0, 0, "2026-03-01", "2026-03-01"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-03-01", "2026-03-01"),
        ),
    ),
    (
        "campaign",
        "campaign_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 4, 4, 0, 7, 7, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "campaign",
        "campaign_ref_status_mix_control",
        "status client_status records targets",
        (("active", "prospect", 4, 4), ("draft", "prospect", 5, 5)),
    ),
    (
        "campaign",
        "campaign_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_choice_mix_control",
        "status records choices_declared",
        (("loading", 5, 0), ("ready", 4, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_numeric_span_control",
        (
            "status records total_record_count span_record_count "
            "zero_record_count missing_record_count"
        ),
        (("loading", 5, 5, 0, 0, 0), ("ready", 4, 4, 0, 0, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("loading", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("ready", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("loading", 5, 5, 0, 6, 7, 0), ("ready", 4, 4, 0, 7, 7, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_status_mix_control",
        "status campaign_status records targets",
        (("loading", "draft", 5, 5), ("ready", "draft", 4, 4)),
    ),
    (
        "campaign_list",
        "campaign_list_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("loading", 5, 5, 0, 0, 0, 0), ("ready", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "lead",
        "lead_choice_mix_control",
        "status records choices_declared",
        (("new", 5, 0), ("queued", 4, 0)),
    ),
    (
        "lead",
        "lead_numeric_span_control",
        (
            "status records total_priority span_priority zero_priority "
            "missing_priority total_attempts span_attempts zero_attempts "
            "missing_attempts"
        ),
        (("new", 5, 10, 0, 0, 0, 0, 0, 5, 0), ("queued", 4, 8, 0, 0, 0, 0, 0, 4, 0)),
    ),
    (
        "lead",
        "lead_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("new", 5, None, None, None, None, 5, None, None),
            ("queued", 4, None, None, None, None, 4, None, None),
        ),
    ),
    (
        "lead",
        "lead_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("new", 5, 5, 0, 6, 7, 0), ("queued", 4, 4, 0, 7, 7, 0)),
    ),
    (
        "lead",
        "lead_ref_status_mix_control",
        "status list_status records targets",
        (("new", "loading", 5, 5), ("queued", "loading", 4, 4)),
    ),
    (
        "lead",
        "lead_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("new", 5, 5, 0, 0, 0, 0), ("queued", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "lead_attempt",
        "lead_attempt_choice_mix_control",
        "outcome status records share_bp",
        (("no_answer", "recorded", 5, 5555), ("no_answer", "verified", 4, 4444)),
    ),
    (
        "lead_attempt",
        "lead_attempt_numeric_span_control",
        "status records",
        (("recorded", 5), ("verified", 4)),
    ),
    (
        "lead_attempt",
        "lead_attempt_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("recorded", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("recorded", 5, 5, 0, 1, 1, 0), ("verified", 4, 4, 0, 1, 1, 0)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_status_mix_control",
        "status lead_status records targets",
        (("recorded", "new", 5, 5), ("verified", "new", 4, 4)),
    ),
    (
        "lead_attempt",
        "lead_attempt_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("recorded", 5, 5, 0, 0, 0, 0), ("verified", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "script",
        "script_choice_mix_control",
        "status records choices_declared",
        (("approved", 4, 0), ("draft", 5, 0)),
    ),
    (
        "script",
        "script_numeric_span_control",
        "status records total_version span_version zero_version missing_version",
        (("approved", 4, 4, 0, 0, 0), ("draft", 5, 5, 0, 0, 0)),
    ),
    (
        "script",
        "script_date_window_control",
        "status records dated_fields",
        (("approved", 4, 0), ("draft", 5, 0)),
    ),
    (
        "script",
        "script_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 4, 4, 0, 6, 6, 0), ("draft", 5, 5, 0, 6, 6, 0)),
    ),
    (
        "script",
        "script_ref_status_mix_control",
        "status queue_status records targets",
        (("approved", None, 4, 0), ("draft", None, 5, 0)),
    ),
    (
        "script",
        "script_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 4, 4, 0, 0, 0, 0), ("draft", 5, 5, 0, 0, 0, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_choice_mix_control",
        "status records choices_declared",
        (("draft", 5, 0), ("published", 4, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_numeric_span_control",
        "status records",
        (("draft", 5), ("published", 4)),
    ),
    (
        "knowledge_article",
        "knowledge_article_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 5, 0, 5, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 5, 5, 0, 7, 7, 0), ("published", 4, 4, 0, 7, 7, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_status_mix_control",
        "status records refs_declared",
        (("draft", 5, 0), ("published", 4, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 5, 5, 0, 0, 0, 0), ("published", 4, 4, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
