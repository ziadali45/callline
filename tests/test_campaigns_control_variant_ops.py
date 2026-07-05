"""Control variant literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_choice_mix_control",
        "status records choices_declared",
        (("active", 2, 0), ("draft", 3, 0)),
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
        (("active", 2, 20000, 0, 0, 0, 2, 0, 0, 0), ("draft", 3, 30000, 0, 0, 0, 3, 0, 0, 0)),
    ),
    (
        "campaign",
        "campaign_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("active", 2, 0, 0, 2, 0, 0, "2026-03-01", "2026-03-01"),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-03-01", "2026-03-01"),
        ),
    ),
    (
        "campaign",
        "campaign_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("active", 2, 2, 0, 6, 6, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "campaign",
        "campaign_ref_status_mix_control",
        "status client_status records targets",
        (("active", "prospect", 2, 2), ("draft", "prospect", 3, 3)),
    ),
    (
        "campaign",
        "campaign_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("active", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_choice_mix_control",
        "status records choices_declared",
        (("loading", 3, 0), ("ready", 2, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_numeric_span_control",
        (
            "status records total_record_count span_record_count "
            "zero_record_count missing_record_count"
        ),
        (("loading", 3, 3, 0, 0, 0), ("ready", 2, 2, 0, 0, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("loading", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("ready", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("loading", 3, 3, 0, 6, 6, 0), ("ready", 2, 2, 0, 7, 7, 0)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_status_mix_control",
        "status campaign_status records targets",
        (("loading", "draft", 3, 3), ("ready", "draft", 2, 2)),
    ),
    (
        "campaign_list",
        "campaign_list_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("loading", 3, 3, 0, 0, 0, 0), ("ready", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "lead",
        "lead_choice_mix_control",
        "status records choices_declared",
        (("new", 3, 0), ("queued", 2, 0)),
    ),
    (
        "lead",
        "lead_numeric_span_control",
        (
            "status records total_priority span_priority zero_priority "
            "missing_priority total_attempts span_attempts zero_attempts "
            "missing_attempts"
        ),
        (("new", 3, 6, 0, 0, 0, 0, 0, 3, 0), ("queued", 2, 4, 0, 0, 0, 0, 0, 2, 0)),
    ),
    (
        "lead",
        "lead_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("new", 3, None, None, None, None, 3, None, None),
            ("queued", 2, None, None, None, None, 2, None, None),
        ),
    ),
    (
        "lead",
        "lead_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("new", 3, 3, 0, 6, 6, 0), ("queued", 2, 2, 0, 7, 7, 0)),
    ),
    (
        "lead",
        "lead_ref_status_mix_control",
        "status list_status records targets",
        (("new", "loading", 3, 3), ("queued", "loading", 2, 2)),
    ),
    (
        "lead",
        "lead_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("new", 3, 3, 0, 0, 0, 0), ("queued", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "lead_attempt",
        "lead_attempt_choice_mix_control",
        "outcome status records share_bp",
        (("no_answer", "recorded", 3, 6000), ("no_answer", "verified", 2, 4000)),
    ),
    (
        "lead_attempt",
        "lead_attempt_numeric_span_control",
        "status records",
        (("recorded", 3), ("verified", 2)),
    ),
    (
        "lead_attempt",
        "lead_attempt_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("recorded", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("verified", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("recorded", 3, 3, 0, 1, 1, 0), ("verified", 2, 2, 0, 1, 1, 0)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_status_mix_control",
        "status lead_status records targets",
        (("recorded", "new", 3, 3), ("verified", "new", 2, 2)),
    ),
    (
        "lead_attempt",
        "lead_attempt_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("recorded", 3, 3, 0, 0, 0, 0), ("verified", 2, 2, 0, 0, 0, 0)),
    ),
    (
        "script",
        "script_choice_mix_control",
        "status records choices_declared",
        (("approved", 2, 0), ("draft", 3, 0)),
    ),
    (
        "script",
        "script_numeric_span_control",
        "status records total_version span_version zero_version missing_version",
        (("approved", 2, 2, 0, 0, 0), ("draft", 3, 3, 0, 0, 0)),
    ),
    (
        "script",
        "script_date_window_control",
        "status records dated_fields",
        (("approved", 2, 0), ("draft", 3, 0)),
    ),
    (
        "script",
        "script_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("approved", 2, 2, 0, 6, 6, 0), ("draft", 3, 3, 0, 6, 6, 0)),
    ),
    (
        "script",
        "script_ref_status_mix_control",
        "status queue_status records targets",
        (("approved", None, 2, 0), ("draft", None, 3, 0)),
    ),
    (
        "script",
        "script_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("approved", 2, 2, 0, 0, 0, 0), ("draft", 3, 3, 0, 0, 0, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_choice_mix_control",
        "status records choices_declared",
        (("draft", 3, 0), ("published", 2, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_numeric_span_control",
        "status records",
        (("draft", 3), ("published", 2)),
    ),
    (
        "knowledge_article",
        "knowledge_article_date_window_control",
        {"as_of": "2026-01-15"},
        ("status records before_as_of within_30d within_90d later missing earliest latest"),
        (
            ("draft", 3, 0, 3, 0, 0, 0, "2026-01-15", "2026-01-15"),
            ("published", 2, 0, 2, 0, 0, 0, "2026-01-15", "2026-01-15"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_label_duplicates_control",
        (
            "status records distinct_labels duplicate_labels shortest_label "
            "longest_label blank_labels"
        ),
        (("draft", 3, 3, 0, 7, 7, 0), ("published", 2, 2, 0, 7, 7, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_status_mix_control",
        "status records refs_declared",
        (("draft", 3, 0), ("published", 2, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_dwell_bands_control",
        ("status records same_hour within_day within_week over_week dwell_hours_max"),
        (("draft", 3, 3, 0, 0, 0, 0), ("published", 2, 2, 0, 0, 0, 0)),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_control_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
