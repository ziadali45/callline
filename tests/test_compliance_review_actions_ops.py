"""Compliance review action tests: exact results and refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_compliance(store, seeder):
    breach = seeder.seed(
        "breach_incident",
        title="Mailbox exposure",
        severity="high",
        discovered_at="2026-01-08T09:00:00+00:00",
        records_affected=500,
        notified=True,
    )
    move_record(store, "breach_incident", breach, "contained")
    move_record(store, "breach_incident", breach, "notified")
    quiet = seeder.seed(
        "breach_incident",
        title="Lost laptop",
        severity="medium",
        discovered_at="2026-01-09T09:00:00+00:00",
        records_affected=20,
        notified=False,
    )
    move_record(store, "breach_incident", quiet, "contained")
    request = seeder.seed(
        "data_request",
        requester_ref="cust-1",
        kind="access",
        received_on="2026-01-01",
        due_on="2026-01-20",
    )
    move_record(store, "data_request", request, "in_progress")
    return breach, quiet, request


def test_close_breach_review_guard(store, seeder):
    breach, quiet, _request = seed_compliance(store, seeder)
    refuse_action(
        store,
        "breach_not_notified",
        "close_breach_review_guard",
        breach_incident=quiet["code"],
        reason="regulator case closed",
    )
    result = act(
        store,
        "close_breach_review_guard",
        breach_incident=breach["code"],
        reason="regulator case closed",
    )
    exact(result, breach_incident=breach["code"], status="closed", records_affected=500)
    assert status_of(store, "breach_incident", breach["code"]) == "closed"


def test_fulfil_data_request_review_guard(store, seeder):
    _breach, _quiet, request = seed_compliance(store, seeder)
    refuse_action(
        store,
        "data_request_overdue",
        "fulfil_data_request_review_guard",
        data_request=request["code"],
        as_of="2026-01-21",
        reason="export delivered securely",
    )
    result = act(
        store,
        "fulfil_data_request_review_guard",
        data_request=request["code"],
        as_of="2026-01-15",
        reason="export delivered securely",
    )
    exact(result, data_request=request["code"], status="fulfilled", due_on="2026-01-20")
