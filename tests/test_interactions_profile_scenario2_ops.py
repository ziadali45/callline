"""Second profile scenario exact tests for the interactions group."""

from __future__ import annotations

import pytest

from harness import pin_clock, report_result

PINNED = "2026-01-15T10:00:00+00:00"

SCENARIO = [
    (
        "call",
        "queued",
        "queue",
        [],
        "started_at",
        "wait_seconds",
        [("queue", 1), ("agent", 0), ("disposition", 0)],
    ),
    (
        "interaction",
        "open",
        "queue",
        ["resolved"],
        "started_at",
        "first_response_seconds",
        [("queue", 1), ("agent", 0)],
    ),
    ("callback", "scheduled", "queue", [], "due_at", "attempts", [("queue", 1), ("agent", 0)]),
    ("ticket", "open", "queue", [], "opened_at", None, [("queue", 1), ("agent", 0)]),
    ("escalation", "raised", "ticket", [], "raised_at", "level", [("ticket", 1), ("raised_by", 1)]),
    (
        "survey_response",
        "received",
        "call",
        [],
        "received_at",
        "score",
        [("call", 0), ("agent", 1)],
    ),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_interactions_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    pin_clock(monkeypatch, PINNED)
    records = [seeder.seed(entity) for _ in range(3)]
    assert all(record["status"] == initial for record in records)
    text = report_result(store, f"{entity}_text_span_profile2")
    assert sum(row["records"] for row in text["rows"]) == 3
    labels = {str(record[label]) for record in records if record[label]}
    assert sum(row["distinct_labels"] for row in text["rows"]) == len(labels)
    lengths = [len(str(record[label])) if record[label] else 0 for record in records]
    assert min(row["shortest_label"] for row in text["rows"]) == min(lengths)
    assert max(row["longest_label"] for row in text["rows"]) == max(lengths)
    mix = report_result(store, f"{entity}_flag_mix_profile2")
    for flag in flags:
        on = sum(1 for record in records if record[flag])
        assert sum(row[f"{flag}_on"] for row in mix["rows"]) == on
        assert sum(row[f"{flag}_off"] for row in mix["rows"]) == 3 - on
    if dated is not None:
        span = report_result(store, f"{entity}_date_span_profile2", as_of="2026-01-15")
        assert sum(row["records"] for row in span["rows"]) == 3
        days = {str(record[dated])[:10] for record in records if record[dated]}
        assert sum(row["distinct_days"] for row in span["rows"]) == len(days)
        before = sum(
            1 for record in records if record[dated] and str(record[dated])[:10] < "2026-01-15"
        )
        assert sum(row["before_as_of"] for row in span["rows"]) == before
        assert sum(row["from_as_of"] for row in span["rows"]) == 3 - before - sum(
            1 for record in records if not record[dated]
        )
    if numeric is not None:
        bands = report_result(store, f"{entity}_numeric_bands_profile2")
        values = [record[numeric] or 0 for record in records]
        assert sum(row[f"total_{numeric}"] for row in bands["rows"]) == sum(values)
        assert max(row[f"max_{numeric}"] for row in bands["rows"]) == max(values)
        band_total = sum(
            row["zero_band"] + row["small_band"] + row["medium_band"] + row["large_band"]
            for row in bands["rows"]
        )
        assert band_total == 3
    if refs:
        coverage = report_result(store, f"{entity}_ref_coverage_profile")
        for field, linked in refs:
            assert sum(row[f"linked_{field}"] for row in coverage["rows"]) == 3 * linked
            targets = sum(row[f"targets_{field}"] for row in coverage["rows"])
            assert targets == (3 if linked else 0)
    age = report_result(store, f"{entity}_status_age_profile2", as_of="2026-04-15")
    assert sum(row["records"] for row in age["rows"]) == 3
    assert all(row["oldest_age_days"] == 89 for row in age["rows"])
    assert all(row["avg_age_days_x10"] == 890 for row in age["rows"])
