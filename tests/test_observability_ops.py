"""Health and metrics counts derive from live tables in one query."""

from __future__ import annotations

from callline.observability import health, metrics_text
from callline.registry import ENTITIES


def test_health_counts_exact(store, seeder):
    seeder.seed("client")
    seeder.seed("client")
    result = health(store)
    assert result["status"] == "ok"
    assert result["entities"] == len(ENTITIES)
    assert result["counts"]["client"] == 2
    assert result["records"] == sum(result["counts"].values())
    assert set(result["counts"]) == set(ENTITIES)


def test_metrics_counts_exact(store, seeder):
    seeder.seed("queue")
    text = metrics_text(store)
    assert 'callline_records{entity="queue"} 1.0' in text
    assert 'callline_records{entity="client"} 1.0' in text
    assert "callline_audit_events 2.0" in text
