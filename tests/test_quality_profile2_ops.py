"""Second profile depth tests for the quality group."""

from __future__ import annotations

import pytest

from harness import (
    group_entities,
    pin_clock,
    profile2_reports,
    refused,
    report_result,
    run_json,
)

ENTITIES = group_entities("quality")
PINNED = "2026-01-15T10:00:00+00:00"


def test_quality_profile2_reports_registered(store):
    names = profile2_reports("quality")
    assert len(names) == len(ENTITIES) * 6 - 3
    for entity in ENTITIES:
        assert f"{entity}_lifecycle_profile2" in names
        assert f"{entity}_text_span_profile2" in names
        assert f"{entity}_flag_mix_profile2" in names
        assert f"{entity}_status_age_profile2" in names


def test_quality_profile2_reports_empty_quiet(store):
    for name in profile2_reports("quality"):
        params = {"as_of": "2026-01-15"} if ("date_span" in name or "status_age" in name) else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


LIFECYCLE = [
    ("qa_criterion", "draft"),
    ("qa_evaluation", "draft"),
    ("coaching_session", "scheduled"),
    ("training_course", "draft"),
    ("training_enrollment", "enrolled"),
    ("performance_review", "draft"),
]


@pytest.mark.parametrize("entity,status", LIFECYCLE)
def test_quality_lifecycle_exact(store, seeder, monkeypatch, entity, status):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity, notes="lifecycle check")
    result = report_result(store, f"{entity}_lifecycle_profile2")
    assert result["rows"] == [
        {
            "status": status,
            "records": 1,
            "share_bp": 10000,
            "dwell_hours_total": 0,
            "dwell_hours_max": 0,
            "note_chars": 15,
            "codes": 1,
        }
    ]
    assert record["code"].endswith("-0001")


TEXT_FLAG = [
    ("qa_criterion", "draft", "name", ["critical"]),
    ("qa_evaluation", "draft", "agent", []),
    ("coaching_session", "scheduled", "agent", []),
    ("training_course", "draft", "name", []),
    ("training_enrollment", "enrolled", "course", []),
    ("performance_review", "draft", "agent", []),
]


@pytest.mark.parametrize("entity,status,label,flags", TEXT_FLAG)
def test_quality_text_span_and_flag_mix_exact(
    store, seeder, monkeypatch, entity, status, label, flags
):
    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity)
    text = report_result(store, f"{entity}_text_span_profile2")
    length = len(str(record[label])) if record[label] else 0
    assert text["rows"] == [
        {
            "status": status,
            "records": 1,
            "distinct_labels": 1 if length else 0,
            "shortest_label": length,
            "longest_label": length,
            "avg_label_x10": length * 10,
            "short_labels": 1 if 0 < length <= 8 else 0,
            "long_labels": 1 if length > 24 else 0,
        }
    ]
    mix = report_result(store, f"{entity}_flag_mix_profile2")
    expected = {"status": status, "records": 1}
    for flag in flags:
        expected[f"{flag}_on"] = 1 if record[flag] else 0
        expected[f"{flag}_off"] = 0 if record[flag] else 1
    assert mix["rows"] == [expected]
