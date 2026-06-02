"""Assurance variant literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 2, 2, 0, "CMP-0004", "CMP-0005", 1, 1),
            ("draft", 3, 3, 0, "CMP-0001", "CMP-0003", 0, 3),
        ),
    ),
    (
        "campaign",
        "campaign_field_coverage_assurance",
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_budget filled_target_conversions"
        ),
        (("active", 2, 2, 2, 2, 2, 2, 2), ("draft", 3, 3, 3, 3, 3, 3, 3)),
    ),
    (
        "campaign",
        "campaign_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 2, 1, 2, 0, 2), ("draft", 3, 1, 3, 0, 3)),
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
            ("active", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("loading", 3, 3, 0, "CML-0001", "CML-0003", 0, 3),
            ("ready", 2, 2, 0, "CML-0004", "CML-0005", 1, 1),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_field_coverage_assurance",
        (
            "status records filled_campaign filled_name filled_source "
            "filled_record_count filled_loaded_on"
        ),
        (("loading", 3, 3, 3, 3, 3, 3), ("ready", 2, 2, 2, 2, 2, 2)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_integrity_assurance",
        ("status records refs_declared linked_campaign unlinked_campaign targets_campaign"),
        (("loading", 3, 1, 3, 0, 3), ("ready", 2, 1, 2, 0, 2)),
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
            ("loading", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead",
        "lead_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("new", 3, 3, 0, "LED-0001", "LED-0003", 0, 3),
            ("queued", 2, 2, 0, "LED-0004", "LED-0005", 1, 1),
        ),
    ),
    (
        "lead",
        "lead_field_coverage_assurance",
        (
            "status records filled_list filled_name filled_phone_number "
            "filled_priority filled_attempts filled_last_attempt_at"
        ),
        (("new", 3, 3, 3, 3, 3, 3, 0), ("queued", 2, 2, 2, 2, 2, 2, 0)),
    ),
    (
        "lead",
        "lead_ref_integrity_assurance",
        "status records refs_declared linked_list unlinked_list targets_list",
        (("new", 3, 1, 3, 0, 3), ("queued", 2, 1, 2, 0, 2)),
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
            ("new", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("recorded", 3, 3, 0, "LAT-0001", "LAT-0003", 0, 3),
            ("verified", 2, 2, 0, "LAT-0004", "LAT-0005", 1, 1),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_field_coverage_assurance",
        ("status records filled_lead filled_agent filled_attempted_at filled_outcome"),
        (("recorded", 3, 3, 3, 3, 3), ("verified", 2, 2, 2, 2, 2)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_integrity_assurance",
        (
            "status records refs_declared linked_lead unlinked_lead "
            "targets_lead linked_agent unlinked_agent targets_agent"
        ),
        (("recorded", 3, 2, 3, 0, 3, 3, 0, 3), ("verified", 2, 2, 2, 0, 2, 2, 0, 2)),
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
                3,
                0,
                0,
                3,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "verified",
                2,
                0,
                0,
                2,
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
            ("approved", 2, 2, 0, "SCR-0004", "SCR-0005", 1, 1),
            ("draft", 3, 3, 0, "SCR-0001", "SCR-0003", 0, 3),
        ),
    ),
    (
        "script",
        "script_field_coverage_assurance",
        (
            "status records filled_name filled_queue filled_version "
            "filled_body_summary filled_approved_by"
        ),
        (("approved", 2, 2, 0, 2, 2, 0), ("draft", 3, 3, 0, 3, 3, 0)),
    ),
    (
        "script",
        "script_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 2, 1, 0, 2, 0), ("draft", 3, 1, 0, 3, 0)),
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
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 3, 3, 0, "KBA-0001", "KBA-0003", 0, 3),
            ("published", 2, 2, 0, "KBA-0004", "KBA-0005", 1, 1),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_field_coverage_assurance",
        (
            "status records filled_title filled_category filled_author "
            "filled_body_summary filled_review_due_on"
        ),
        (("draft", 3, 3, 3, 3, 3, 3), ("published", 2, 2, 2, 2, 2, 2)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_integrity_assurance",
        "status records refs_declared",
        (("draft", 3, 0), ("published", 2, 0)),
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
            ("draft", 3, 0, 0, 3, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, True, case)
