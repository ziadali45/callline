"""Assurance exact literal scenario tables for the campaigns group."""

from __future__ import annotations

import pytest

from callline.registry import ENTITIES
from harness import PINNED, expect_rows, move_record, pin_clock, report_result

CASES = [
    (
        "campaign",
        "campaign_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("active", 1, 1, 0, "CMP-0003", "CMP-0003", 1, 0),
            ("draft", 2, 2, 0, "CMP-0001", "CMP-0002", 0, 2),
        ),
        0,
    ),
    (
        "campaign",
        "campaign_field_coverage_assurance",
        {},
        (
            "status records filled_client filled_name filled_starts_on "
            "filled_ends_on filled_budget filled_target_conversions"
        ),
        (("active", 1, 1, 1, 1, 1, 1, 1), ("draft", 2, 2, 2, 2, 2, 2, 2)),
        0,
    ),
    (
        "campaign",
        "campaign_ref_integrity_assurance",
        {},
        "status records refs_declared linked_client unlinked_client targets_client",
        (("active", 1, 1, 1, 0, 1), ("draft", 2, 1, 2, 0, 2)),
        0,
    ),
    (
        "campaign",
        "campaign_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("active", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("loading", 2, 2, 0, "CML-0001", "CML-0002", 0, 2),
            ("ready", 1, 1, 0, "CML-0003", "CML-0003", 1, 0),
        ),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_field_coverage_assurance",
        {},
        (
            "status records filled_campaign filled_name filled_source "
            "filled_record_count filled_loaded_on"
        ),
        (("loading", 2, 2, 2, 2, 2, 2), ("ready", 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_ref_integrity_assurance",
        {},
        "status records refs_declared linked_campaign unlinked_campaign targets_campaign",
        (("loading", 2, 1, 2, 0, 2), ("ready", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "campaign_list",
        "campaign_list_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("loading", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("ready", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "lead",
        "lead_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("new", 2, 2, 0, "LED-0001", "LED-0002", 0, 2),
            ("queued", 1, 1, 0, "LED-0003", "LED-0003", 1, 0),
        ),
        0,
    ),
    (
        "lead",
        "lead_field_coverage_assurance",
        {},
        (
            "status records filled_list filled_name filled_phone_number "
            "filled_priority filled_attempts filled_last_attempt_at"
        ),
        (("new", 2, 2, 2, 2, 2, 2, 0), ("queued", 1, 1, 1, 1, 1, 1, 0)),
        0,
    ),
    (
        "lead",
        "lead_ref_integrity_assurance",
        {},
        "status records refs_declared linked_list unlinked_list targets_list",
        (("new", 2, 1, 2, 0, 2), ("queued", 1, 1, 1, 0, 1)),
        0,
    ),
    (
        "lead",
        "lead_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("new", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            ("queued", 1, 0, 0, 1, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("recorded", 2, 2, 0, "LAT-0001", "LAT-0002", 0, 2),
            ("verified", 1, 1, 0, "LAT-0003", "LAT-0003", 1, 0),
        ),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_field_coverage_assurance",
        {},
        "status records filled_lead filled_agent filled_attempted_at filled_outcome",
        (("recorded", 2, 2, 2, 2, 2), ("verified", 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_ref_integrity_assurance",
        {},
        (
            "status records refs_declared linked_lead unlinked_lead targets_lead "
            "linked_agent unlinked_agent targets_agent"
        ),
        (("recorded", 2, 2, 2, 0, 2, 2, 0, 2), ("verified", 1, 2, 1, 0, 1, 1, 0, 1)),
        0,
    ),
    (
        "lead_attempt",
        "lead_attempt_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "recorded",
                2,
                0,
                0,
                2,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            (
                "verified",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
    (
        "script",
        "script_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("approved", 1, 1, 0, "SCR-0003", "SCR-0003", 1, 0),
            ("draft", 2, 2, 0, "SCR-0001", "SCR-0002", 0, 2),
        ),
        0,
    ),
    (
        "script",
        "script_field_coverage_assurance",
        {},
        (
            "status records filled_name filled_queue filled_version "
            "filled_body_summary filled_approved_by"
        ),
        (("approved", 1, 1, 0, 1, 1, 0), ("draft", 2, 2, 0, 2, 2, 0)),
        0,
    ),
    (
        "script",
        "script_ref_integrity_assurance",
        {},
        "status records refs_declared linked_queue unlinked_queue targets_queue",
        (("approved", 1, 1, 0, 1, 0), ("draft", 2, 1, 0, 2, 0)),
        0,
    ),
    (
        "script",
        "script_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            (
                "approved",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
        ),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_code_integrity_assurance",
        {},
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (
            ("draft", 2, 2, 0, "KBA-0001", "KBA-0002", 0, 2),
            ("published", 1, 1, 0, "KBA-0003", "KBA-0003", 1, 0),
        ),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_field_coverage_assurance",
        {},
        (
            "status records filled_title filled_category filled_author "
            "filled_body_summary filled_review_due_on"
        ),
        (("draft", 2, 2, 2, 2, 2, 2), ("published", 1, 1, 1, 1, 1, 1)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_ref_integrity_assurance",
        {},
        "status records refs_declared",
        (("draft", 2, 0), ("published", 1, 0)),
        0,
    ),
    (
        "knowledge_article",
        "knowledge_article_timestamp_integrity_assurance",
        {"as_of": "2026-01-15"},
        (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max first_created "
            "last_updated"
        ),
        (
            ("draft", 2, 0, 0, 2, 0, 0, "2026-01-15T10:00:00+00:00", "2026-01-15T10:00:00+00:00"),
            (
                "published",
                1,
                0,
                0,
                1,
                0,
                0,
                "2026-01-15T10:00:00+00:00",
                "2026-01-15T10:00:00+00:00",
            ),
        ),
        0,
    ),
]


def seed_assurance_exact(store, seeder, entity):
    notes = ("alpha note", "beta", "")
    records = [seeder.seed(entity, notes=note) for note in notes]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        move_record(store, entity, records[2], targets[0])
        pass
    return records


@pytest.mark.parametrize("entity,name,params,columns,rows,alerts", CASES)
def test_assurance_exact_literal(
    store, seeder, monkeypatch, entity, name, params, columns, rows, alerts
):
    pin_clock(monkeypatch, PINNED)
    seed_assurance_exact(store, seeder, entity)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts
