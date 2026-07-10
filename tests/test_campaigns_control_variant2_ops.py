"""Control variant2 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_choice_mix_control",
        "status records choices_declared",
        (("active", 3, 0), ("draft", 4, 0)),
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
        (("active", 3, 30000, 0, 0, 0, 3, 0, 0, 0), ("draft", 4, 40000, 0, 0, 0, 4, 0, 0, 0)),
    ),
    (
        "campaign",
        "campaign_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-03-01", "2026-03-01"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-03-01", "2026-03-01"),
        ),
    ),
    (
        "campaign",
        "campaign_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 3, 3, 0, 6, 7, 0), ("draft", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "campaign",
        "campaign_ref_status_mix_control",
        "status client_status records targets",
        (("active", "prospect", 3, 3), ("draft", "prospect", 4, 4)),
    ),
    (
        "campaign",
        "campaign_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 3, 3, 0, 0, 0, 0), ("draft", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_choice_mix_control",
        "status records choices_declared",
        (("loading", 4, 0), ("ready", 3, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_numeric_span_control",
        (
            "status records total_record_count span_record_count "
            "zero_record_count missing_record_count"
        ),
        (("loading", 4, 4, 0, 0, 0), ("ready", 3, 3, 0, 0, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("loading", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("ready", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("loading", 4, 4, 0, 6, 7, 0), ("ready", 3, 3, 0, 7, 7, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_status_mix_control",
        "status campaign_status records targets",
        (("loading", "draft", 4, 4), ("ready", "draft", 3, 3)),
    ),
    (
        "campaign_list",
        "campaign_list_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("loading", 4, 4, 0, 0, 0, 0), ("ready", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "lead",
        "lead_choice_mix_control",
        "status records choices_declared",
        (("new", 4, 0), ("queued", 3, 0)),
    ),
    (
        "lead",
        "lead_numeric_span_control",
        (
            "status records total_priority span_priority zero_priority "
            "missing_priority total_attempts span_attempts zero_attempts "
            "missing_attempts"
        ),
        (("new", 4, 8, 0, 0, 0, 0, 0, 4, 0), ("queued", 3, 6, 0, 0, 0, 0, 0, 3, 0)),
    ),
    (
        "lead",
        "lead_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("new", 4, None, None, None, None, 4, None, None),
            ("queued", 3, None, None, None, None, 3, None, None),
        ),
    ),
    (
        "lead",
        "lead_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("new", 4, 4, 0, 6, 7, 0), ("queued", 3, 3, 0, 7, 7, 0)),
    ),
    (
        "lead",
        "lead_ref_status_mix_control",
        "status list_status records targets",
        (("new", "loading", 4, 4), ("queued", "loading", 3, 3)),
    ),
    (
        "lead",
        "lead_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("new", 4, 4, 0, 0, 0, 0), ("queued", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "lead_attempt",
        "lead_attempt_choice_mix_control",
        "outcome status records share_bp",
        (("no_answer", "recorded", 4, 5714), ("no_answer", "verified", 3, 4285)),
    ),
    (
        "lead_attempt",
        "lead_attempt_numeric_span_control",
        "status records",
        (("recorded", 4), ("verified", 3)),
    ),
    (
        "lead_attempt",
        "lead_attempt_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("recorded", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("recorded", 4, 4, 0, 1, 1, 0), ("verified", 3, 3, 0, 1, 1, 0)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_status_mix_control",
        "status lead_status records targets",
        (("recorded", "new", 4, 4), ("verified", "new", 3, 3)),
    ),
    (
        "lead_attempt",
        "lead_attempt_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("recorded", 4, 4, 0, 0, 0, 0), ("verified", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "script",
        "script_choice_mix_control",
        "status records choices_declared",
        (("approved", 3, 0), ("draft", 4, 0)),
    ),
    (
        "script",
        "script_numeric_span_control",
        "status records total_version span_version zero_version missing_version",
        (("approved", 3, 3, 0, 0, 0), ("draft", 4, 4, 0, 0, 0)),
    ),
    (
        "script",
        "script_date_window_control",
        "status records dated_fields",
        (("approved", 3, 0), ("draft", 4, 0)),
    ),
    (
        "script",
        "script_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 3, 3, 0, 6, 6, 0), ("draft", 4, 4, 0, 6, 6, 0)),
    ),
    (
        "script",
        "script_ref_status_mix_control",
        "status queue_status records targets",
        (("approved", None, 3, 0), ("draft", None, 4, 0)),
    ),
    (
        "script",
        "script_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 3, 3, 0, 0, 0, 0), ("draft", 4, 4, 0, 0, 0, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_choice_mix_control",
        "status records choices_declared",
        (("draft", 4, 0), ("published", 3, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_numeric_span_control",
        "status records",
        (("draft", 4), ("published", 3)),
    ),
    (
        "knowledge_article",
        "knowledge_article_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 4, 0, 4, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 4, 4, 0, 7, 7, 0), ("published", 3, 3, 0, 7, 7, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_status_mix_control",
        "status records refs_declared",
        (("draft", 4, 0), ("published", 3, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 4, 4, 0, 0, 0, 0), ("published", 3, 3, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
