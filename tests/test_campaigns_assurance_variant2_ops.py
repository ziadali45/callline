"""Assurance variant2 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 3, 3, 0, "CMP-0005", "CMP-0007", 1, 2),
            ("draft", 4, 4, 0, "CMP-0001", "CMP-0004", 1, 3),
        ),
    ),
    (
        "campaign",
        "campaign_field_coverage_assurance",
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_budget filled_target_conversions"
        ),
        (("active", 3, 3, 3, 3, 3, 3, 3), ("draft", 4, 4, 4, 4, 4, 4, 4)),
    ),
    (
        "campaign",
        "campaign_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 3, 1, 3, 0, 3), ("draft", 4, 1, 4, 0, 4)),
    ),
    (
        "campaign",
        "campaign_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("active", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("loading", 4, 4, 0, "CML-0001", "CML-0004", 1, 3),
            ("ready", 3, 3, 0, "CML-0005", "CML-0007", 1, 2),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_field_coverage_assurance",
        (
            "status records filled_campaign filled_name filled_source "
            "filled_record_count filled_loaded_on"
        ),
        (("loading", 4, 4, 4, 4, 4, 4), ("ready", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_integrity_assurance",
        ("status records refs_declared linked_campaign unlinked_campaign targets_campaign"),
        (("loading", 4, 1, 4, 0, 4), ("ready", 3, 1, 3, 0, 3)),
    ),
    (
        "campaign_list",
        "campaign_list_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("loading", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead",
        "lead_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("new", 4, 4, 0, "LED-0001", "LED-0004", 1, 3),
            ("queued", 3, 3, 0, "LED-0005", "LED-0007", 1, 2),
        ),
    ),
    (
        "lead",
        "lead_field_coverage_assurance",
        (
            "status records filled_list filled_name filled_phone_number "
            "filled_priority filled_attempts filled_last_attempt_at"
        ),
        (("new", 4, 4, 4, 4, 4, 4, 0), ("queued", 3, 3, 3, 3, 3, 3, 0)),
    ),
    (
        "lead",
        "lead_ref_integrity_assurance",
        "status records refs_declared linked_list unlinked_list targets_list",
        (("new", 4, 1, 4, 0, 4), ("queued", 3, 1, 3, 0, 3)),
    ),
    (
        "lead",
        "lead_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("new", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("recorded", 4, 4, 0, "LAT-0001", "LAT-0004", 1, 3),
            ("verified", 3, 3, 0, "LAT-0005", "LAT-0007", 1, 2),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_field_coverage_assurance",
        ("status records filled_lead filled_agent filled_attempted_at filled_outcome"),
        (("recorded", 4, 4, 4, 4, 4), ("verified", 3, 3, 3, 3, 3)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_integrity_assurance",
        (
            "status records refs_declared linked_lead unlinked_lead "
            "targets_lead linked_agent unlinked_agent targets_agent"
        ),
        (("recorded", 4, 2, 4, 0, 4, 4, 0, 4), ("verified", 3, 2, 3, 0, 3, 3, 0, 3)),
    ),
    (
        "lead_attempt",
        "lead_attempt_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "recorded",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "verified",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
    (
        "script",
        "script_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("approved", 3, 3, 0, "SCR-0005", "SCR-0007", 1, 2),
            ("draft", 4, 4, 0, "SCR-0001", "SCR-0004", 1, 3),
        ),
    ),
    (
        "script",
        "script_field_coverage_assurance",
        (
            "status records filled_name filled_queue filled_version "
            "filled_body_summary filled_approved_by"
        ),
        (("approved", 3, 3, 0, 3, 3, 0), ("draft", 4, 4, 0, 4, 4, 0)),
    ),
    (
        "script",
        "script_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 3, 1, 0, 3, 0), ("draft", 4, 1, 0, 4, 0)),
    ),
    (
        "script",
        "script_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            (
                "approved",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 4, 4, 0, "KBA-0001", "KBA-0004", 1, 3),
            ("published", 3, 3, 0, "KBA-0005", "KBA-0007", 1, 2),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_field_coverage_assurance",
        (
            "status records filled_title filled_category filled_author "
            "filled_body_summary filled_review_due_on"
        ),
        (("draft", 4, 4, 4, 4, 4, 4), ("published", 3, 3, 3, 3, 3, 3)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_integrity_assurance",
        "status records refs_declared",
        (("draft", 4, 0), ("published", 3, 0)),
    ),
    (
        "knowledge_article",
        "knowledge_article_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        ),
        (
            ("draft", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant2_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 2, case)
