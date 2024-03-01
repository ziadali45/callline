import pytest

from callline import records
from callline.errors import CalllineError
from callline.reports import REPORTS
from callline.reports_engine import run_report
from harness import ACTOR

PARAM_DEFAULTS = {
    "from_date": "2026-01-01",
    "until": "2026-12-31",
    "as_of": "2026-06-01",
    "on_date": "2026-06-01",
    "below": 50,
}


def default_params(spec):
    return {name: PARAM_DEFAULTS.get(name, 1) for name in spec.params}


@pytest.mark.parametrize("name", sorted(REPORTS))
def test_report_runs_empty(store, name):
    result = run_report(store, name, default_params(REPORTS[name]))
    assert result["report"] == name
    assert isinstance(result["rows"], list)
    assert result["alerts"] >= 0


def test_unknown_report_refused(store):
    with pytest.raises(CalllineError) as caught:
        run_report(store, "no_such_report", {})
    assert caught.value.code == "unknown_report"


def test_missing_param_refused(store):
    with pytest.raises(CalllineError) as caught:
        run_report(store, "budget_window", {"from_date": "2026-01-01"})
    assert caught.value.code == "missing_param"


def test_unknown_param_refused(store):
    with pytest.raises(CalllineError) as caught:
        run_report(store, "calls_by_queue", {"bogus": 1})
    assert caught.value.code == "unknown_param"


def test_calls_by_queue_exact(store, seeder):
    queue = seeder.seed("queue")
    seeder.seed("call", queue=queue["id"])
    seeder.seed("call", queue=queue["id"])
    result = run_report(store, "calls_by_queue", {})
    row = next(r for r in result["rows"] if r["queue"] == queue["name"])
    assert row["calls"] == 2
    assert row["status"] == "queued"


def test_invoices_outstanding_exact(store, seeder):
    invoice = seeder.seed("client_invoice")
    records.transition_record(store, "client_invoice", invoice["code"], "issued", ACTOR)
    result = run_report(store, "invoices_outstanding", {})
    row = next(r for r in result["rows"] if r["status"] == "issued")
    assert row["invoices"] == 1
    assert row["total_cents"] == 12000


def test_agents_without_team_exact(store, seeder):
    agent = seeder.seed("agent")
    seeder.seed("team_member", agent=agent["id"])
    result = run_report(store, "agents_without_team", {})
    assert agent["code"] not in {r["code"] for r in result["rows"]}


def test_service_levels_exact(store, seeder):
    queue = seeder.seed("queue")
    seeder.seed("service_snapshot", queue=queue["id"], offered=100, answered=95, abandoned=5)
    result = run_report(store, "service_levels", {})
    row = next(r for r in result["rows"] if r["queue"] == queue["name"])
    assert row["offered"] == 100
    assert row["answered"] == 95
