"""Assurance variant4 literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from harness import run_literal_case

CASES = [
    (
        "campaign",
        "campaign_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("active", 5, 5, 0, "CMP-0007", "CMP-0011", 3, 2),
            ("draft", 6, 6, 0, "CMP-0001", "CMP-0006", 1, 5),
        ),
    ),
    (
        "campaign",
        "campaign_field_coverage_assurance",
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_budget filled_target_conversions"
        ),
        (("active", 5, 5, 5, 5, 5, 5, 5), ("draft", 6, 6, 6, 6, 6, 6, 6)),
    ),
    (
        "campaign",
        "campaign_ref_integrity_assurance",
        ("status records refs_declared linked_client unlinked_client targets_client"),
        (("active", 5, 1, 5, 0, 5), ("draft", 6, 1, 6, 0, 6)),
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
            ("active", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("loading", 6, 6, 0, "CML-0001", "CML-0006", 1, 5),
            ("ready", 5, 5, 0, "CML-0007", "CML-0011", 3, 2),
        ),
    ),
    (
        "campaign_list",
        "campaign_list_field_coverage_assurance",
        (
            "status records filled_campaign filled_name filled_source "
            "filled_record_count filled_loaded_on"
        ),
        (("loading", 6, 6, 6, 6, 6, 6), ("ready", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "campaign_list",
        "campaign_list_ref_integrity_assurance",
        ("status records refs_declared linked_campaign unlinked_campaign targets_campaign"),
        (("loading", 6, 1, 6, 0, 6), ("ready", 5, 1, 5, 0, 5)),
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
            ("loading", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead",
        "lead_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("new", 6, 6, 0, "LED-0001", "LED-0006", 1, 5),
            ("queued", 5, 5, 0, "LED-0007", "LED-0011", 3, 2),
        ),
    ),
    (
        "lead",
        "lead_field_coverage_assurance",
        (
            "status records filled_list filled_name filled_phone_number "
            "filled_priority filled_attempts filled_last_attempt_at"
        ),
        (("new", 6, 6, 6, 6, 6, 6, 0), ("queued", 5, 5, 5, 5, 5, 5, 0)),
    ),
    (
        "lead",
        "lead_ref_integrity_assurance",
        "status records refs_declared linked_list unlinked_list targets_list",
        (("new", 6, 1, 6, 0, 6), ("queued", 5, 1, 5, 0, 5)),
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
            ("new", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 5, 0, 0, 5, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("recorded", 6, 6, 0, "LAT-0001", "LAT-0006", 1, 5),
            ("verified", 5, 5, 0, "LAT-0007", "LAT-0011", 3, 2),
        ),
    ),
    (
        "lead_attempt",
        "lead_attempt_field_coverage_assurance",
        ("status records filled_lead filled_agent filled_attempted_at filled_outcome"),
        (("recorded", 6, 6, 6, 6, 6), ("verified", 5, 5, 5, 5, 5)),
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_integrity_assurance",
        (
            "status records refs_declared linked_lead unlinked_lead "
            "targets_lead linked_agent unlinked_agent targets_agent"
        ),
        (("recorded", 6, 2, 6, 0, 6, 6, 0, 6), ("verified", 5, 2, 5, 0, 5, 5, 0, 5)),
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
                6,
                0,
                0,
                6,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "verified",
                5,
                0,
                0,
                5,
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
            ("approved", 5, 5, 0, "SCR-0007", "SCR-0011", 3, 2),
            ("draft", 6, 6, 0, "SCR-0001", "SCR-0006", 1, 5),
        ),
    ),
    (
        "script",
        "script_field_coverage_assurance",
        (
            "status records filled_name filled_queue filled_version "
            "filled_body_summary filled_approved_by"
        ),
        (("approved", 5, 5, 0, 5, 5, 0), ("draft", 6, 6, 0, 6, 6, 0)),
    ),
    (
        "script",
        "script_ref_integrity_assurance",
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 5, 1, 0, 5, 0), ("draft", 6, 1, 0, 6, 0)),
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
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_code_integrity_assurance",
        ("status records distinct_codes duplicate_codes first_code last_code empty_notes noted"),
        (
            ("draft", 6, 6, 0, "KBA-0001", "KBA-0006", 1, 5),
            ("published", 5, 5, 0, "KBA-0007", "KBA-0011", 3, 2),
        ),
    ),
    (
        "knowledge_article",
        "knowledge_article_field_coverage_assurance",
        (
            "status records filled_title filled_category filled_author "
            "filled_body_summary filled_review_due_on"
        ),
        (("draft", 6, 6, 6, 6, 6, 6), ("published", 5, 5, 5, 5, 5, 5)),
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_integrity_assurance",
        "status records refs_declared",
        (("draft", 6, 0), ("published", 5, 0)),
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
            ("draft", 6, 0, 0, 6, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                5,
                0,
                0,
                5,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_assurance_variant4_literal(store, seeder, monkeypatch, case):
    run_literal_case(store, seeder, monkeypatch, 4, case)
