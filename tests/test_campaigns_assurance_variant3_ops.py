"""Assurance variant3 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 4, 4, 0, "CMP-0006", "CMP-0009", 2, 2),
            ("draft", 5, 5, 0, "CMP-0001", "CMP-0005", 1, 4),
        ),
    ),
    (
        "campaign",
        "campaign_field_coverage_assurance",
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_budget filled_target_conversions"
        ),
        (("active", 4, 4, 4, 4, 4, 4, 4), ("draft", 5, 5, 5, 5, 5, 5, 5)),
    ),
    (
        "campaign",
        "campaign_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 4, 1, 4, 0, 4), ("draft", 5, 1, 5, 0, 5)),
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
            ("active", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("loading", 5, 5, 0, "CML-0001", "CML-0005", 1, 4),
            ("ready", 4, 4, 0, "CML-0006", "CML-0009", 2, 2),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_field_coverage_assurance",
        (
            "status records filled_campaign filled_name filled_source "
            "filled_record_count filled_loaded_on"
        ),
        (("loading", 5, 5, 5, 5, 5, 5), ("ready", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_integrity_assurance",
        ("status records refs_declared linked_campaign unlinked_campaign targets_campaign"),
        (("loading", 5, 1, 5, 0, 5), ("ready", 4, 1, 4, 0, 4)),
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
            ("loading", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead",
        "lead_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("new", 5, 5, 0, "LED-0001", "LED-0005", 1, 4),
            ("queued", 4, 4, 0, "LED-0006", "LED-0009", 2, 2),
        ),
    ),
    (
        "lead",
        "lead_field_coverage_assurance",
        (
            "status records filled_list filled_name filled_phone_number "
            "filled_priority filled_attempts filled_last_attempt_at"
        ),
        (("new", 5, 5, 5, 5, 5, 5, 0), ("queued", 4, 4, 4, 4, 4, 4, 0)),
    ),
    (
        "lead",
        "lead_ref_integrity_assurance",
        "status records refs_declared linked_list unlinked_list targets_list",
        (("new", 5, 1, 5, 0, 5), ("queued", 4, 1, 4, 0, 4)),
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
            ("new", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 4, 0, 0, 4, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("recorded", 5, 5, 0, "LAT-0001", "LAT-0005", 1, 4),
            ("verified", 4, 4, 0, "LAT-0006", "LAT-0009", 2, 2),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_field_coverage_assurance",
        ("status records filled_lead filled_agent filled_attempted_at filled_outcome"),
        (("recorded", 5, 5, 5, 5, 5), ("verified", 4, 4, 4, 4, 4)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_integrity_assurance",
        (
            "status records refs_declared linked_lead unlinked_lead "
            "targets_lead linked_agent unlinked_agent targets_agent"
        ),
        (("recorded", 5, 2, 5, 0, 5, 5, 0, 5), ("verified", 4, 2, 4, 0, 4, 4, 0, 4)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "verified",
                4,
                0,
                0,
                4,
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
            ("approved", 4, 4, 0, "SCR-0006", "SCR-0009", 2, 2),
            ("draft", 5, 5, 0, "SCR-0001", "SCR-0005", 1, 4),
        ),
    ),
    (
        "script",
        "script_field_coverage_assurance",
        (
            "status records filled_name filled_queue filled_version "
            "filled_body_summary filled_approved_by"
        ),
        (("approved", 4, 4, 0, 4, 4, 0), ("draft", 5, 5, 0, 5, 5, 0)),
    ),
    (
        "script",
        "script_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 4, 1, 0, 4, 0), ("draft", 5, 1, 0, 5, 0)),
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
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 5, 5, 0, "KBA-0001", "KBA-0005", 1, 4),
            ("published", 4, 4, 0, "KBA-0006", "KBA-0009", 2, 2),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_field_coverage_assurance",
        (
            "status records filled_title filled_category filled_author "
            "filled_body_summary filled_review_due_on"
        ),
        (("draft", 5, 5, 5, 5, 5, 5), ("published", 4, 4, 4, 4, 4, 4)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_integrity_assurance",
        "status records refs_declared",
        (("draft", 5, 0), ("published", 4, 0)),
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
            ("draft", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                4,
                0,
                0,
                4,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant3_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 3, case)
