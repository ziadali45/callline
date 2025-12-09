"""Clients review action tests: exact results and stable refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_clients(store, seeder):
    alpha = seeder.seed("client", name="Alpha", credit_limit=10000)
    beta = seeder.seed("client", name="Beta", credit_limit=100000)
    for client in (alpha, beta):
        move_record(store, "client", client, "active")
    settled = seeder.seed("contract", client=beta["id"], monthly_fee=5000, seat_commitment=2)
    open_contract = seeder.seed("contract", client=beta["id"], monthly_fee=6000, seat_commitment=2)
    exposed = seeder.seed("contract", client=alpha["id"], monthly_fee=15000, seat_commitment=3)
    for contract in (settled, open_contract, exposed):
        move_record(store, "contract", contract, "active")
    invoice = seeder.seed(
        "client_invoice",
        contract=open_contract["id"],
        subtotal=1000,
        tax=0,
        total=1000,
        due_on="2026-02-01",
    )
    move_record(store, "client_invoice", invoice, "issued")
    return alpha, beta, settled, open_contract


def test_close_contract_review_guard_exact(store, seeder):
    _alpha, _beta, settled, _open = seed_clients(store, seeder)
    result = act(
        store,
        "close_contract_review_guard",
        contract=settled["code"],
        reason="term complete and settled",
    )
    exact(result, contract=settled["code"], status="ended", open_invoices=0)
    assert status_of(store, "contract", settled["code"]) == "ended"


def test_close_contract_review_guard_refusals(store, seeder):
    _alpha, _beta, settled, open_contract = seed_clients(store, seeder)
    refuse_action(
        store,
        "contract_invoices_open",
        "close_contract_review_guard",
        contract=open_contract["code"],
        reason="term complete and settled",
    )
    refuse_action(
        store,
        "contract_close_reason_short",
        "close_contract_review_guard",
        contract=settled["code"],
        reason="done",
    )
    act(
        store,
        "close_contract_review_guard",
        contract=settled["code"],
        reason="term complete and settled",
    )
    refuse_action(
        store,
        "contract_not_live",
        "close_contract_review_guard",
        contract=settled["code"],
        reason="term complete and settled",
    )


def test_suspend_client_credit_review_guard_exact(store, seeder):
    alpha, _beta, _settled, _open = seed_clients(store, seeder)
    result = act(
        store,
        "suspend_client_credit_review_guard",
        client=alpha["code"],
        reason="fees exceed agreed credit",
    )
    exact(
        result,
        client=alpha["code"],
        status="suspended",
        live_fees=15000,
        credit_limit=10000,
    )
    assert status_of(store, "client", alpha["code"]) == "suspended"


def test_suspend_client_credit_review_guard_refusals(store, seeder):
    alpha, beta, _settled, _open = seed_clients(store, seeder)
    refuse_action(
        store,
        "client_within_credit",
        "suspend_client_credit_review_guard",
        client=beta["code"],
        reason="fees exceed agreed credit",
    )
    refuse_action(
        store,
        "client_suspend_reason_short",
        "suspend_client_credit_review_guard",
        client=alpha["code"],
        reason="risk",
    )
