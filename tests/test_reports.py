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
    "until_date": "2026-12-31",
}


def default_params(spec):
    return {name: PARAM_DEFAULTS.get(name, 1) for name in spec.params}


# Banded reports return their fixed band rows even with no data;
# every other report returns no rows and no alerts on an empty store.
BANDED_EMPTY = {
    "finding_ageing_bands": [
        {"band": "0-14", "findings": 0, "high_or_critical": 0, "overdue": 0, "share_bp": 0},
        {"band": "15-30", "findings": 0, "high_or_critical": 0, "overdue": 0, "share_bp": 0},
        {"band": "31-90", "findings": 0, "high_or_critical": 0, "overdue": 0, "share_bp": 0},
        {"band": "91+", "findings": 0, "high_or_critical": 0, "overdue": 0, "share_bp": 0},
    ],
    "qa_score_bands": [
        {"band": "below_60", "band_start": 0, "evaluations": 0, "share_per_mille": 0},
        {"band": "60_to_79", "band_start": 60, "evaluations": 0, "share_per_mille": 0},
        {"band": "80_to_89", "band_start": 80, "evaluations": 0, "share_per_mille": 0},
        {"band": "90_to_100", "band_start": 90, "evaluations": 0, "share_per_mille": 0},
    ],
}


def _banded(bands, columns):
    return [
        dict(zip(columns.split(), (band, *([0] * (len(columns.split()) - 1))), strict=True))
        for band in bands
    ]


BANDED_EMPTY.update(
    {
        "expense_ageing_bands": _banded(
            ("0-7", "8-30", "31-60", "61+"),
            "band claims amount_cents largest_cents share_bp avg_age_days_x10",
        ),
        "headset_age_bands": _banded(
            ("0-364", "365-729", "730-1094", "1095+"),
            "band headsets issued repair retired cost_cents share_bp",
        ),
        "purchase_order_ageing_bands": _banded(
            ("0-7", "8-30", "31-60", "61+"),
            "band orders amount_cents overdue_expected draft approved received share_bp",
        ),
        "agent_skill_breadth_bands": _banded(
            ("0", "1", "2", "3+"), "band agents expert_agents share_bp"
        ),
        "agent_tenure_bands": _banded(
            ("0-89", "90-364", "365-729", "730+"),
            "band agents active training on_leave share_bp avg_days_x10",
        ),
        "handle_time_bands": _banded(
            ("0-119", "120-299", "300-599", "600-1199", "1200+"),
            "band calls share_bp talk_seconds wrapup_seconds avg_handle_x100",
        ),
        "language_coverage_by_language": _banded(
            ("ar", "de", "en", "es", "fr"),
            "language speakers share_bp teams_covered expert_speakers "
            "on_leave_speakers uncovered_teams",
        ),
        "roster_load_by_weekday": _banded(
            ("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"),
            "weekday entries agents patterns planned published worked "
            "absent cancelled absent_bp share_bp",
        ),
        "staffing_plan_horizon_bands": _banded(
            ("past", "0-7", "8-30", "31+"),
            "band plans approved draft required_agents planned_agents "
            "effective_agents share_bp stale_approved",
        ),
        "team_membership_tenure_bands": _banded(
            ("0-89", "90-364", "365-729", "730+"), "band members teams agents leads share_bp"
        ),
        "contract_elapsed_bands": _banded(
            ("not_started", "0-25", "26-50", "51-75", "76-100", "past_end"),
            "band contracts seats service_hours share_bp",
        ),
        "contract_end_horizon_counts": _banded(
            ("past_end", "0-30", "31-90", "91-180", "181+"),
            "band contracts clients seats service_hours share_bp urgent_contracts",
        ),
        "contract_term_bands": _banded(
            ("0-90", "91-180", "181-365", "366+"),
            "band contracts live_contracts seats service_hours share_bp",
        ),
        "rate_card_freshness_bands": _banded(
            ("0-90", "91-180", "181-365", "366+"),
            "band cards contracts clients max_uplift_pct share_bp",
        ),
        "absence_unverified_ageing_bands": _banded(
            ("0-7", "8-14", "15-30", "31+"),
            "band reported agents unauthorised share_bp overdue_unverified",
        ),
        "leave_start_lead_bands": _banded(
            ("past", "0-7", "8-30", "31+"),
            "band requests days agents approved pending share_bp",
        ),
        "open_swap_lead_time_bands": _banded(
            ("past", "0-1", "2-7", "8+"),
            "band open_swaps requesters covers queues share_bp past_due",
        ),
        "overtime_rate_band_mix": _banded(
            ("0", "1-25", "26-50", "51+"),
            "band requests hours approved_worked_hours pending_hours premium_points share_bp",
        ),
    }
)


@pytest.mark.parametrize("name", sorted(REPORTS))
def test_report_runs_empty(store, name):
    result = run_report(store, name, default_params(REPORTS[name]))
    assert result["report"] == name
    assert result["alerts"] == 0
    assert result["rows"] == BANDED_EMPTY.get(name, [])
    assert result["row_count"] == len(result["rows"])


def test_unknown_report_refused(store):
    with pytest.raises(CalllineError) as caught:
        run_report(store, "no_such_report", {})
    assert caught.value.code == "unknown_report"


def test_missing_param_refused(store):
    with pytest.raises(CalllineError) as caught:
        run_report(store, "budget_window", {})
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


def test_numeric_report_param_coerced_from_string(store, seeder):
    refused = run_report(
        store, "billing_due_within_window_by_client", {"as_of": "2026-06-01", "within_days": "14"}
    )
    assert refused["rows"] == []
    with pytest.raises(CalllineError) as caught:
        run_report(
            store,
            "billing_due_within_window_by_client",
            {"as_of": "2026-06-01", "within_days": "soon"},
        )
    assert caught.value.code == "bad_param"


def test_report_bad_date_and_numeric_params_refused(store):
    for name, params, code in [
        ("contracts_expiring", {"until": "garbage"}, "bad_date"),
        (
            "billing_due_within_window_by_client",
            {"as_of": "2026-06-01", "within_days": -5},
            "bad_param",
        ),
        (
            "billing_due_within_window_by_client",
            {"as_of": "2026-06-01", "within_days": 10**20},
            "bad_param",
        ),
    ]:
        with pytest.raises(CalllineError) as caught:
            run_report(store, name, params)
        assert caught.value.code == code
