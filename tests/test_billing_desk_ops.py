"""Exact-figure scenarios for billing desk depth.

Every report assertion is the whole ordered row list, hand-computed
from the shared billing book below; ratios are integer basis points
and money is integer cents. ``AS_OF`` is the bound clock for ageing
reports, so ages land on exact band edges. Action payloads are exact
dicts and refusals assert their stable code with records unchanged.
"""

from callline import actions_billing_desk, records, reports_billing_ageing, reports_billing_desk
from callline.actions_engine import ACTIONS
from callline.reports_engine import REPORTS
from harness import (
    ACTOR,
    act,
    move_record,
    named_agent,
    refused,
    report_result,
    status_of,
    walk_record,
)

REGISTERED = (actions_billing_desk, reports_billing_ageing, reports_billing_desk)
AS_OF = "2026-06-01"

REPORT_NAMES = (
    "billing_credit_utilisation_by_client",
    "billing_contract_seat_coverage",
    "billing_rate_uplift_exposure",
    "billing_overdue_concentration",
    "billing_credit_note_ratio_by_client",
    "billing_invoice_line_mix",
    "billing_contract_expiry_pipeline",
    "billing_client_revenue_concentration",
    "billing_invoice_status_mix_by_client",
    "billing_tax_ratio_by_client",
    "billing_ageing_by_client",
    "billing_ageing_band_shares",
    "billing_days_past_due_by_client",
    "billing_due_within_window_by_client",
    "billing_credit_headroom_bands",
    "billing_contract_fee_per_seat",
    "billing_rate_card_age_by_contract",
    "billing_unapplied_credit_by_client",
    "billing_campaign_budget_vs_billed",
)
VOID = "void_invoice_with_credit_guard"
PARTIAL = "apply_credit_partial"
SUSPEND = "suspend_client_overdue"
RENEW = "renew_contract_window"
SUPERSEDE = "supersede_rate_card"
ACTION_NAMES = (VOID, PARTIAL, SUSPEND, RENEW, SUPERSEDE)


def expect(result, columns, *rows):
    """Whole ordered rows, exact: columns name every key of every row."""
    keys = columns.split()
    assert result["rows"] == [dict(zip(keys, row, strict=True)) for row in rows]


def refuse(store, code, name, **params):
    refused(code, act, store, name, **params)


def client(seeder, store, name, limit, *, active=True):
    made = seeder.seed("client", name=name, credit_limit=limit)
    if active:
        move_record(store, "client", made, "active")
    return made


def contract(seeder, store, owner, name, fee, seats, hours, ends, status="active"):
    made = seeder.seed(
        "contract",
        client=owner["id"],
        name=name,
        monthly_fee=fee,
        seat_commitment=seats,
        service_hours=hours,
        starts_on="2026-01-01",
        ends_on=ends,
    )
    if status in ("active", "expiring"):
        move_record(store, "contract", made, "active")
    if status == "expiring":
        move_record(store, "contract", made, "expiring")
    return made


def invoice(seeder, store, on, total, tax, due, status="issued"):
    made = seeder.seed(
        "client_invoice", contract=on["id"], subtotal=total - tax, tax=tax, total=total, due_on=due
    )
    paths = {
        "issued": ("issued",),
        "overdue": ("issued", "overdue"),
        "paid": ("issued", "paid"),
        "void": ("void",),
        "draft": (),
    }
    walk_record(store, "client_invoice", made, *paths[status])
    return made


def credit(seeder, store, on, amount, status="issued", issued_on="2026-05-01"):
    made = seeder.seed(
        "credit_note", invoice=on["id"], amount=amount, issued_on=issued_on, reason="goodwill"
    )
    paths = {"issued": ("issued",), "applied": ("issued", "applied"), "draft": ()}
    walk_record(store, "credit_note", made, *paths[status])
    return made


def rate_card(seeder, store, on, name, per_minute, per_ticket, uplift, effective, status="active"):
    made = seeder.seed(
        "rate_card",
        contract=on["id"],
        name=name,
        per_minute=per_minute,
        per_ticket=per_ticket,
        after_hours_uplift=uplift,
        effective_from=effective,
    )
    paths = {"active": ("active",), "superseded": ("active", "superseded"), "draft": ()}
    walk_record(store, "rate_card", made, *paths[status])
    return made


def line(seeder, store, on, description, quantity, unit_price, *, void=False):
    made = seeder.seed(
        "invoice_line",
        invoice=on["id"],
        description=description,
        quantity=quantity,
        unit_price=unit_price,
        amount=quantity * unit_price,
    )
    if void:
        move_record(store, "invoice_line", made, "void")
    return made


def delta(seeder, store):
    owner = client(seeder, store, "Delta Energy", 500000)
    return owner, contract(seeder, store, owner, "Delta core", 90000, 10, 100, "2026-12-31")


def billing_book(seeder, store):
    """Two billed clients plus a prospect; figures in tests derive from this."""
    alpha = client(seeder, store, "Alpha Retail", 200000)
    beta = client(seeder, store, "Beta Travel", 100000)
    gamma = client(seeder, store, "Gamma Health", 0, active=False)
    core = contract(seeder, store, alpha, "Alpha core", 120000, 40, 200, "2026-07-15")
    flex = contract(
        seeder, store, alpha, "Alpha flex", 25000, 10, 50, "2026-06-20", status="expiring"
    )
    main = contract(seeder, store, beta, "Beta main", 70000, 20, 100, "2027-03-31")
    contract(seeder, store, beta, "Beta draft", 99900, 99, 99, "2026-06-10", status="draft")
    a1 = invoice(seeder, store, core, 72000, 12000, "2026-06-15")
    a2 = invoice(seeder, store, core, 48000, 8000, "2026-05-02", status="overdue")
    invoice(seeder, store, core, 36000, 6000, "2026-02-21", status="overdue")
    a4 = invoice(seeder, store, core, 60000, 10000, "2026-04-01", status="paid")
    a5 = invoice(seeder, store, flex, 12000, 2000, "2026-06-10", status="draft")
    invoice(seeder, store, flex, 6000, 1000, "2026-05-01", status="void")
    b1 = invoice(seeder, store, main, 90000, 9000, "2026-06-01")
    invoice(seeder, store, main, 24000, 4000, "2026-04-17", status="overdue")
    b3 = invoice(seeder, store, main, 30000, 5000, "2026-03-01", status="paid")
    credit(seeder, store, a4, 6000, status="applied", issued_on="2026-04-05")
    credit(seeder, store, a2, 4800, status="applied", issued_on="2026-05-10")
    credit(seeder, store, b3, 1500, status="applied", issued_on="2026-03-05")
    credit(seeder, store, a1, 7200, issued_on="2026-04-02")
    credit(seeder, store, a1, 3600, issued_on="2026-05-12")
    credit(seeder, store, b1, 4500, issued_on="2026-05-22")
    line(seeder, store, a1, "seat fees", 40, 1000)
    line(seeder, store, a1, "call minutes", 1000, 20)
    line(seeder, store, a4, "seat fees", 30, 1000)
    line(seeder, store, a4, "ticket fees", 20, 1000)
    line(seeder, store, b1, "seat fees", 50, 1000)
    line(seeder, store, b1, "call minutes", 1550, 20)
    line(seeder, store, a5, "seat fees", 10, 1000)
    line(seeder, store, a1, "adjustment", 1, 9999, void=True)
    rate_card(seeder, store, core, "Alpha base", 20, 500, 50, "2026-01-01")
    rate_card(seeder, store, core, "Alpha peak", 30, 900, 60, "2026-03-01")
    rate_card(seeder, store, core, "Alpha old", 10, 100, 10, "2026-02-01", status="superseded")
    rate_card(seeder, store, main, "Beta base", 15, 300, 20, "2026-05-01")
    rate_card(seeder, store, main, "Beta next", 99, 999, 90, "2026-06-01", status="draft")
    for owner, name, budget, target, status in (
        (alpha, "Alpha spring", 108000, 500, "active"),
        (alpha, "Alpha paused", 999999, 999, "paused"),
        (beta, "Beta spring", 72000, 300, "active"),
        (gamma, "Gamma pilot", 5000, 10, "active"),
    ):
        campaign = seeder.seed(
            "campaign", client=owner["id"], name=name, budget=budget, target_conversions=target
        )
        walk_record(store, "campaign", campaign, "active")
        if status == "paused":
            move_record(store, "campaign", campaign, "paused")


def test_billing_desk_registration(store):
    for name in REPORT_NAMES:
        assert REPORTS[name].group == "clients"
        assert "CAST(" not in REPORTS[name].sql.upper()
    for name in ACTION_NAMES:
        assert ACTIONS[name].group == "clients"


def test_billing_reports_empty_quiet(store):
    for name in REPORT_NAMES:
        params = {p: AS_OF if p == "as_of" else 14 for p in REPORTS[name].params}
        result = report_result(store, name, **params)
        assert result["rows"] == [], name
        assert result["alerts"] == 0, name


def test_billing_desk_reports_exact(store, seeder):
    billing_book(seeder, store)
    result = report_result(store, "billing_credit_utilisation_by_client")
    expect(
        result,
        "client status limit_cents "
        "outstanding_invoices outstanding_cents headroom_cents utilisation_bp",
        ("Beta Travel", "active", 100000, 2, 114000, -14000, 11400),
        ("Alpha Retail", "active", 200000, 3, 156000, 44000, 7800),
        ("Gamma Health", "prospect", 0, 0, 0, 0, 0),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_rate_uplift_exposure")
    expect(
        result,
        "contract client active_cards max_uplift_pct "
        "minute_uplift_cents ticket_uplift_cents per_minute_cents per_ticket_cents",
        ("Alpha core", "Alpha Retail", 2, 60, 28, 790, 50, 1400),
        ("Beta main", "Beta Travel", 1, 20, 3, 60, 15, 300),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_overdue_concentration", as_of=AS_OF)
    expect(
        result,
        "client overdue_invoices overdue_cents share_bp oldest_due_on oldest_days",
        ("Alpha Retail", 2, 84000, 7777, "2026-02-21", 100),
        ("Beta Travel", 1, 24000, 2222, "2026-04-17", 45),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_credit_note_ratio_by_client")
    expect(
        result,
        "client billed_cents applied_notes credit_cents credit_ratio_bp",
        ("Alpha Retail", 216000, 2, 10800, 500),
        ("Beta Travel", 144000, 1, 1500, 104),
    )
    assert result["alerts"] == 0
    result = report_result(store, "billing_invoice_line_mix")
    expect(
        result,
        "description lines quantity amount_cents avg_unit_cents share_bp",
        ("seat fees", 3, 120, 120000, 1000, 6282),
        ("call minutes", 2, 2550, 51000, 20, 2670),
        ("ticket fees", 1, 20, 20000, 1000, 1047),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_contract_expiry_pipeline", as_of=AS_OF)
    expect(
        result,
        "band contracts monthly_fee_cents seats fee_share_bp",
        ("0-30", 1, 25000, 10, 1162),
        ("31-90", 1, 120000, 40, 5581),
        ("180+", 1, 70000, 20, 3255),
    )
    assert result["alerts"] == 0
    result = report_result(store, "billing_client_revenue_concentration")
    expect(
        result,
        "client invoices billed_cents share_bp cumulative_bp",
        ("Alpha Retail", 4, 216000, 6000, 6000),
        ("Beta Travel", 3, 144000, 4000, 10000),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_invoice_status_mix_by_client")
    expect(
        result,
        "client invoices draft_cents issued_cents overdue_cents paid_cents void_cents paid_bp",
        ("Alpha Retail", 6, 12000, 72000, 84000, 60000, 6000, 2631),
        ("Beta Travel", 3, 0, 90000, 24000, 30000, 0, 2083),
    )
    assert result["alerts"] == 2
    result = report_result(store, "billing_tax_ratio_by_client")
    expect(
        result,
        "client invoices subtotal_cents tax_cents total_cents tax_bp",
        ("Alpha Retail", 4, 180000, 36000, 216000, 2000),
        ("Beta Travel", 3, 126000, 18000, 144000, 1428),
    )
    assert result["alerts"] == 0


def test_billing_ageing_reports_exact(store, seeder):
    billing_book(seeder, store)
    result = report_result(store, "billing_ageing_by_client", as_of=AS_OF)
    expect(
        result,
        "client invoices total_cents current_cents "
        "aged_1_30_cents aged_31_60_cents aged_61_90_cents aged_90_plus_cents",
        ("Alpha Retail", 3, 156000, 72000, 48000, 0, 0, 36000),
        ("Beta Travel", 2, 114000, 90000, 0, 24000, 0, 0),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_ageing_band_shares", as_of=AS_OF)
    expect(
        result,
        "band invoices clients total_cents share_bp oldest_due_on",
        ("current", 2, 2, 162000, 6000, "2026-06-01"),
        ("1-30", 1, 1, 48000, 1777, "2026-05-02"),
        ("31-60", 1, 1, 24000, 888, "2026-04-17"),
        ("90+", 1, 1, 36000, 1333, "2026-02-21"),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_days_past_due_by_client", as_of=AS_OF)
    expect(
        result,
        "client overdue_invoices overdue_cents max_days avg_days weighted_days",
        ("Alpha Retail", 2, 84000, 100, 65, 60),
        ("Beta Travel", 1, 24000, 45, 45, 45),
    )
    assert result["alerts"] == 1
    result = report_result(
        store, "billing_due_within_window_by_client", as_of=AS_OF, within_days=14
    )
    expect(
        result,
        "client invoices due_cents due_today_cents next_due_on days_to_next_due",
        ("Beta Travel", 1, 90000, 90000, "2026-06-01", 0),
        ("Alpha Retail", 1, 72000, 0, "2026-06-15", 14),
    )
    assert result["alerts"] == 0
    today_only = report_result(
        store, "billing_due_within_window_by_client", as_of=AS_OF, within_days=0
    )
    assert [row["client"] for row in today_only["rows"]] == ["Beta Travel"]
    result = report_result(store, "billing_credit_headroom_bands")
    expect(
        result,
        "band clients limit_cents outstanding_cents headroom_cents",
        ("over_limit", 1, 100000, 114000, -14000),
        ("no_limit", 1, 0, 0, 0),
        ("50_to_80", 1, 200000, 156000, 44000),
    )
    assert result["alerts"] == 0
    result = report_result(store, "billing_contract_fee_per_seat")
    expect(
        result,
        "contract client monthly_fee_cents "
        "seats service_hours fee_per_seat_cents fee_per_hour_cents",
        ("Beta main", "Beta Travel", 70000, 20, 100, 3500, 700),
        ("Alpha core", "Alpha Retail", 120000, 40, 200, 3000, 600),
        ("Alpha flex", "Alpha Retail", 25000, 10, 50, 2500, 500),
    )
    assert result["alerts"] == 0
    result = report_result(store, "billing_rate_card_age_by_contract", as_of=AS_OF)
    expect(
        result,
        "contract client active_cards "
        "superseded_cards draft_cards latest_active_from days_since_latest",
        ("Alpha core", "Alpha Retail", 2, 1, 0, "2026-03-01", 92),
        ("Beta main", "Beta Travel", 1, 0, 1, "2026-05-01", 31),
    )
    assert result["alerts"] == 0
    result = report_result(store, "billing_unapplied_credit_by_client", as_of=AS_OF)
    expect(
        result,
        "client notes amount_cents oldest_issued_on max_wait_days weighted_wait_days",
        ("Alpha Retail", 2, 10800, "2026-04-02", 60, 46),
        ("Beta Travel", 1, 4500, "2026-05-22", 10, 10),
    )
    assert result["alerts"] == 1
    result = report_result(store, "billing_campaign_budget_vs_billed")
    expect(
        result,
        "client active_campaigns campaign_budget_cents "
        "billed_cents budget_to_billed_bp target_conversions",
        ("Alpha Retail", 1, 108000, 216000, 5000, 500),
        ("Beta Travel", 1, 72000, 144000, 5000, 300),
        ("Gamma Health", 1, 5000, 0, 0, 10),
    )
    assert result["alerts"] == 0


def test_contract_seat_coverage(store, seeder):
    delta = client(seeder, store, "Delta Energy", 500000)
    echo = client(seeder, store, "Echo Media", 500000)
    contract(seeder, store, delta, "Delta core", 90000, 3, 100, "2026-12-31")
    contract(seeder, store, echo, "Echo core", 30000, 1, 40, "2026-12-31")
    voice = seeder.seed("queue", client=delta["id"], name="Delta voice", channel="voice")
    move_record(store, "queue", voice, "active")
    chat = seeder.seed("queue", client=delta["id"], name="Delta chat", channel="chat")
    walk_record(store, "queue", chat, "active", "paused")
    first, second, third = (named_agent(seeder, name) for name in ("ana", "ben", "cy"))
    for queue, agent, status in (
        (voice, first, "completed"),
        (voice, second, "completed"),
        (voice, first, "completed"),
        (voice, third, "queued"),
        (chat, third, "completed"),
    ):
        call = seeder.seed("call", queue=queue["id"], agent=agent["id"])
        if status == "completed":
            walk_record(store, "call", call, "ringing", "answered", "completed")
    for agent in (second, third):
        seeder.seed("ticket", queue=voice["id"], agent=agent["id"], subject="billing query")
    result = report_result(store, "billing_contract_seat_coverage")
    expect(
        result,
        "contract client seats queues agents_on_calls agents_on_tickets seat_shortfall coverage_bp",
        ("Delta core", "Delta Energy", 3, 1, 2, 2, 1, 6666),
        ("Echo core", "Echo Media", 1, 0, 0, 0, 1, 0),
    )
    assert result["alerts"] == 2


def test_void_invoice_with_credit_guard(store, seeder):
    _owner, on = delta(seeder, store)
    made = invoice(seeder, store, on, 48000, 8000, "2026-06-15")
    first = credit(seeder, store, made, 4800)
    second = credit(seeder, store, made, 2400)
    draft = credit(seeder, store, made, 1200, status="draft")
    result = act(store, VOID, invoice=made["code"], reason="billed twice")
    assert result == {
        "invoice": made["code"],
        "status": "void",
        "voided_credit_notes": [first["code"], second["code"]],
        "total_cents": 48000,
    }
    assert status_of(store, "client_invoice", made["code"]) == "void"
    assert status_of(store, "credit_note", first["code"]) == "void"
    assert status_of(store, "credit_note", draft["code"]) == "draft"


def test_void_invoice_refusals_unchanged(store, seeder):
    _owner, on = delta(seeder, store)
    paid = invoice(seeder, store, on, 48000, 8000, "2026-06-15", status="paid")
    refuse(store, "invoice_not_voidable", VOID, invoice=paid["code"], reason="too late")
    assert status_of(store, "client_invoice", paid["code"]) == "paid"
    credited = invoice(seeder, store, on, 60000, 10000, "2026-06-20")
    note = credit(seeder, store, credited, 6000, status="applied")
    refuse(store, "invoice_has_applied_credit", VOID, invoice=credited["code"], reason="duplicate")
    assert status_of(store, "client_invoice", credited["code"]) == "issued"
    assert status_of(store, "credit_note", note["code"]) == "applied"


def test_apply_credit_partial_splits_note(store, seeder):
    _owner, on = delta(seeder, store)
    made = invoice(seeder, store, on, 60000, 10000, "2026-06-15")
    note = credit(seeder, store, made, 10000, issued_on="2026-05-20")
    result = act(store, PARTIAL, credit_note=note["code"], amount=4000)
    remainder = records.get_record(store, "credit_note", result["remainder_note"])
    assert result == {
        "credit_note": note["code"],
        "applied_cents": 4000,
        "remainder_cents": 6000,
        "remainder_note": remainder["code"],
        "invoice": made["code"],
    }
    assert status_of(store, "credit_note", note["code"]) == "applied"
    assert records.get_record(store, "credit_note", note["code"])["amount"] == 4000
    assert remainder["status"] == "issued"
    assert remainder["amount"] == 6000
    assert remainder["issued_on"] == "2026-05-20"
    full = act(store, PARTIAL, credit_note=remainder["code"], amount=6000)
    assert full["remainder_cents"] == 0
    assert full["remainder_note"] is None
    assert status_of(store, "credit_note", remainder["code"]) == "applied"


def test_apply_credit_partial_refusals_unchanged(store, seeder):
    _owner, on = delta(seeder, store)
    made = invoice(seeder, store, on, 20000, 0, "2026-06-15")
    note = credit(seeder, store, made, 5000)
    draft = credit(seeder, store, made, 1000, status="draft")
    refuse(store, "credit_partial_amount", PARTIAL, credit_note=note["code"], amount=0)
    refuse(store, "credit_partial_amount", PARTIAL, credit_note=note["code"], amount=5001)
    refuse(store, "credit_note_not_issued", PARTIAL, credit_note=draft["code"], amount=500)
    assert status_of(store, "credit_note", note["code"]) == "issued"
    assert records.get_record(store, "credit_note", note["code"])["amount"] == 5000
    credit(seeder, store, made, 9000, status="applied")
    records.update_record(
        store, "client_invoice", made["code"], {"subtotal": 12000, "tax": 0, "total": 12000}, ACTOR
    )
    refuse(store, "credit_exceeds_due", PARTIAL, credit_note=note["code"], amount=5000)
    assert status_of(store, "credit_note", note["code"]) == "issued"
    assert records.get_record(store, "credit_note", note["code"])["amount"] == 5000


def test_suspend_client_overdue(store, seeder):
    owner, on = delta(seeder, store)
    invoice(seeder, store, on, 36000, 6000, "2026-04-02", status="overdue")
    invoice(seeder, store, on, 72000, 12000, "2026-06-15")
    result = act(store, SUSPEND, client=owner["code"], as_of=AS_OF, threshold_days=30)
    assert result == {
        "client": owner["code"],
        "status": "suspended",
        "overdue_cents": 36000,
        "oldest_days": 60,
    }
    assert status_of(store, "client", owner["code"]) == "suspended"


def test_suspend_client_refusals_unchanged(store, seeder):
    prospect = client(seeder, store, "Echo Media", 500000, active=False)
    refuse(
        store, "client_not_active", SUSPEND, client=prospect["code"], as_of=AS_OF, threshold_days=30
    )
    clean = client(seeder, store, "Foxtrot Foods", 500000)
    refuse(
        store, "client_no_overdue", SUSPEND, client=clean["code"], as_of=AS_OF, threshold_days=30
    )
    assert status_of(store, "client", clean["code"]) == "active"
    recent = client(seeder, store, "Golf Travel", 500000)
    on = contract(seeder, store, recent, "Golf core", 90000, 10, 100, "2026-12-31")
    invoice(seeder, store, on, 36000, 6000, "2026-05-22", status="overdue")
    refuse(
        store,
        "client_overdue_too_recent",
        SUSPEND,
        client=recent["code"],
        as_of=AS_OF,
        threshold_days=30,
    )
    assert status_of(store, "client", recent["code"]) == "active"


def test_renew_contract_window(store, seeder):
    owner = client(seeder, store, "Delta Energy", 500000)
    on = contract(seeder, store, owner, "Delta core", 120000, 40, 200, "2026-07-15")
    result = act(
        store, RENEW, contract=on["code"], as_of=AS_OF, new_ends_on="2027-07-15", monthly_fee=132000
    )
    successor = records.get_record(store, "contract", result["successor"])
    assert result == {
        "contract": on["code"],
        "successor": successor["code"],
        "starts_on": "2026-07-16",
        "ends_on": "2027-07-15",
        "monthly_fee_cents": 132000,
    }
    assert status_of(store, "contract", on["code"]) == "expiring"
    assert successor["status"] == "draft"
    assert successor["name"] == "Delta core renewal"
    assert successor["seat_commitment"] == 40
    assert successor["service_hours"] == 200
    assert successor["monthly_fee"] == 132000


def test_renew_contract_refusals_unchanged(store, seeder):
    owner = client(seeder, store, "Delta Energy", 500000)
    draft = contract(
        seeder, store, owner, "Delta draft", 90000, 10, 100, "2026-07-15", status="draft"
    )
    refuse(
        store,
        "contract_not_renewable",
        RENEW,
        contract=draft["code"],
        as_of=AS_OF,
        new_ends_on="2027-07-15",
        monthly_fee=99000,
    )
    far = contract(seeder, store, owner, "Delta far", 90000, 10, 100, "2026-12-31")
    refuse(
        store,
        "contract_outside_renewal_window",
        RENEW,
        contract=far["code"],
        as_of=AS_OF,
        new_ends_on="2027-12-31",
        monthly_fee=99000,
    )
    soon = contract(seeder, store, owner, "Delta soon", 90000, 10, 100, "2026-07-15")
    refuse(
        store,
        "renewal_not_forward",
        RENEW,
        contract=soon["code"],
        as_of=AS_OF,
        new_ends_on="2026-07-15",
        monthly_fee=99000,
    )
    refuse(
        store,
        "renewal_fee",
        RENEW,
        contract=soon["code"],
        as_of=AS_OF,
        new_ends_on="2027-07-15",
        monthly_fee=0,
    )
    refuse(
        store,
        "renewal_bad_date",
        RENEW,
        contract=soon["code"],
        as_of="not-a-date",
        new_ends_on="2027-07-15",
        monthly_fee=99000,
    )
    assert status_of(store, "contract", soon["code"]) == "active"
    count = store.conn.execute("SELECT COUNT(*) FROM contract").fetchone()[0]
    assert count == 3


def test_supersede_rate_card(store, seeder):
    _owner, on = delta(seeder, store)
    card = rate_card(seeder, store, on, "Delta base", 20, 500, 50, "2026-01-01")
    result = act(
        store,
        SUPERSEDE,
        rate_card=card["code"],
        new_name="Delta peak",
        per_minute=24,
        per_ticket=600,
        after_hours_uplift=55,
        effective_from="2026-07-01",
    )
    replacement = records.get_record(store, "rate_card", result["replacement"])
    assert result == {
        "rate_card": card["code"],
        "replacement": replacement["code"],
        "per_minute_cents": 24,
        "effective_from": "2026-07-01",
    }
    assert status_of(store, "rate_card", card["code"]) == "superseded"
    assert replacement["status"] == "active"
    assert replacement["per_ticket"] == 600
    assert replacement["after_hours_uplift"] == 55


def test_supersede_rate_card_refusals_unchanged(store, seeder):
    _owner, on = delta(seeder, store)
    draft = rate_card(seeder, store, on, "Delta draft", 20, 500, 50, "2026-01-01", status="draft")
    terms = {
        "new_name": "Delta peak",
        "per_minute": 24,
        "per_ticket": 600,
        "after_hours_uplift": 55,
        "effective_from": "2026-07-01",
    }
    refused("rate_card_not_active", act, store, SUPERSEDE, rate_card=draft["code"], **terms)
    card = rate_card(seeder, store, on, "Delta base", 20, 500, 50, "2026-03-01")
    refuse(
        store,
        "rate_card_not_forward",
        SUPERSEDE,
        rate_card=card["code"],
        **{**terms, "effective_from": "2026-03-01"},
    )
    refuse(
        store,
        "rate_card_window",
        SUPERSEDE,
        rate_card=card["code"],
        **{**terms, "effective_from": "2027-02-01"},
    )
    assert status_of(store, "rate_card", card["code"]) == "active"
    count = store.conn.execute("SELECT COUNT(*) FROM rate_card").fetchone()[0]
    assert count == 2
