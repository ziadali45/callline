"""Exact-figure scenarios for clients, finance, compliance, facilities."""

from callline import records
from callline.actions import run_action
from callline.reports_engine import run_report
from harness import ACTOR, refuse_action, refused, run_json


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def move(store, entity, record, target):
    return records.transition_record(store, entity, record["code"], target, ACTOR)


def row_for(result, key, value):
    return next(row for row in result["rows"] if row[key] == value)


def test_clients_by_status_exact(store, seeder):
    seeder.seed("client", name="Alpha Retail", credit_limit=500000)
    seeder.seed("client", name="Beta Travel", credit_limit=250000)
    gamma = seeder.seed("client", name="Gamma Health", credit_limit=900000)
    move(store, "client", gamma, "active")
    result = run_report(store, "clients_by_status", {})
    prospect = row_for(result, "status", "prospect")
    assert prospect["clients"] == 2
    assert prospect["credit_limit_cents"] == 750000
    active = row_for(result, "status", "active")
    assert active["clients"] == 1
    assert active["credit_limit_cents"] == 900000
    assert result["row_count"] == 2
    assert result["alerts"] == 0


def test_contract_value_exact(store, seeder):
    client = seeder.seed("client", name="Delta Energy")
    first = seeder.seed(
        "contract", client=client["id"], name="Delta core", monthly_fee=120000, seat_commitment=40
    )
    second = seeder.seed(
        "contract", client=client["id"], name="Delta flex", monthly_fee=30000, seat_commitment=10
    )
    seeder.seed(
        "contract", client=client["id"], name="Delta draft", monthly_fee=99900, seat_commitment=99
    )
    move(store, "contract", first, "active")
    move(store, "contract", second, "active")
    move(store, "contract", second, "expiring")
    result = run_report(store, "contract_value", {})
    row = row_for(result, "client", "Delta Energy")
    assert row["contracts"] == 2
    assert row["monthly_fee_cents"] == 150000
    assert row["seats"] == 50


def test_invoice_lifecycle_and_outstanding(store, seeder):
    invoice = seeder.seed(
        "client_invoice", subtotal=40000, tax=8000, total=48000, due_on="2026-02-01"
    )
    seeder.seed("invoice_line", invoice=invoice["id"], quantity=2, unit_price=20000, amount=40000)
    issued = act(store, "issue_invoice", invoice=invoice["code"])
    assert issued["total_cents"] == 48000
    result = run_report(store, "invoices_outstanding", {})
    row = row_for(result, "status", "issued")
    assert row["invoices"] == 1
    assert row["total_cents"] == 48000
    paid = act(store, "pay_invoice", invoice=invoice["code"], amount=48000)
    assert paid["paid_cents"] == 48000
    after = run_report(store, "invoices_outstanding", {})
    assert after["rows"] == []
    assert after["row_count"] == 0


def test_overdue_invoice_alerts(store, seeder):
    invoice = seeder.seed(
        "client_invoice", subtotal=10000, tax=2000, total=12000, due_on="2026-01-20"
    )
    move(store, "client_invoice", invoice, "issued")
    move(store, "client_invoice", invoice, "overdue")
    result = run_report(store, "overdue_invoices", {})
    assert result["row_count"] == 1
    assert result["rows"][0]["code"] == invoice["code"]
    assert result["rows"][0]["total_cents"] == 12000
    assert result["rows"][0]["due_on"] == "2026-01-20"
    assert result["alerts"] == 1


def test_invoice_ageing_bands(store, seeder):
    specs = [
        ("2026-06-15", 11000),
        ("2026-05-20", 22000),
        ("2026-04-25", 33000),
        ("2026-03-20", 44000),
        ("2026-01-10", 55000),
    ]
    for due_on, total in specs:
        invoice = seeder.seed(
            "client_invoice",
            subtotal=total - 1000,
            tax=1000,
            total=total,
            due_on=due_on,
        )
        move(store, "client_invoice", invoice, "issued")
    result = run_report(store, "billing_ageing_band_shares", {"as_of": "2026-06-01"})
    bands = {row["band"]: row for row in result["rows"]}
    assert bands["current"]["total_cents"] == 11000
    assert bands["1-30"]["total_cents"] == 22000
    assert bands["31-60"]["total_cents"] == 33000
    assert bands["61-90"]["total_cents"] == 44000
    assert bands["90+"]["total_cents"] == 55000
    assert sum(row["invoices"] for row in result["rows"]) == 5


def test_credit_note_flow_and_applied_report(store, seeder):
    invoice = seeder.seed("client_invoice", subtotal=50000, tax=10000, total=60000)
    move(store, "client_invoice", invoice, "issued")
    note = seeder.seed("credit_note", invoice=invoice["id"], amount=7500)
    move(store, "credit_note", note, "issued")
    applied = act(store, "apply_credit_note", credit_note=note["code"])
    assert applied["amount"] == 7500
    by_status = run_report(store, "credit_notes_by_status", {})
    row = row_for(by_status, "status", "applied")
    assert row["notes"] == 1
    assert row["amount_cents"] == 7500
    by_client = run_report(store, "billing_credit_note_ratio_by_client", {})
    assert by_client["row_count"] == 1
    assert by_client["rows"][0]["applied_notes"] == 1
    assert by_client["rows"][0]["credit_cents"] == 7500


def test_credit_headroom_exact(store, seeder):
    client = seeder.seed("client", name="Epsilon Bank", credit_limit=200000)
    contract = seeder.seed("contract", client=client["id"], name="Epsilon main")
    invoice = seeder.seed(
        "client_invoice", contract=contract["id"], subtotal=60000, tax=12000, total=72000
    )
    move(store, "client_invoice", invoice, "issued")
    draft = seeder.seed(
        "client_invoice", contract=contract["id"], subtotal=90000, tax=18000, total=108000
    )
    assert draft["status"] == "draft"
    result = run_report(store, "billing_credit_utilisation_by_client", {})
    row = row_for(result, "client", "Epsilon Bank")
    assert row["limit_cents"] == 200000
    assert row["outstanding_cents"] == 72000
    assert row["headroom_cents"] == 128000
    assert result["alerts"] == 0


def test_contracts_expiring_window(store, seeder):
    soon = seeder.seed("contract", name="Ending soon", ends_on="2026-03-31", monthly_fee=45000)
    later = seeder.seed("contract", name="Ending later", ends_on="2026-12-31", monthly_fee=65000)
    move(store, "contract", soon, "active")
    move(store, "contract", later, "active")
    result = run_report(store, "contracts_expiring", {"until": "2026-06-30"})
    assert [row["code"] for row in result["rows"]] == [soon["code"]]
    assert result["rows"][0]["monthly_fee_cents"] == 45000
    assert result["rows"][0]["ends_on"] == "2026-03-31"


def test_rate_card_uplift_order(store, seeder):
    contract = seeder.seed("contract", name="Zeta support")
    low = seeder.seed(
        "rate_card", contract=contract["id"], name="Zeta base", per_minute=18, after_hours_uplift=25
    )
    high = seeder.seed(
        "rate_card", contract=contract["id"], name="Zeta peak", per_minute=24, after_hours_uplift=60
    )
    move(store, "rate_card", low, "active")
    move(store, "rate_card", high, "active")
    result = run_report(store, "rate_card_uplift", {})
    assert [row["after_hours_uplift"] for row in result["rows"]] == [60, 25]
    assert result["rows"][0]["per_minute_cents"] == 24
    assert result["rows"][0]["contract"] == "Zeta support"


def test_activate_client_and_contract_actions(store, seeder):
    client = seeder.seed("client", name="Eta Logistics")
    result = act(store, "activate_client", client=client["code"])
    assert result["client"] == client["code"]
    assert records.get_record(store, "client", client["code"])["status"] == "active"
    contract = seeder.seed("contract", client=client["id"], name="Eta main")
    act(store, "activate_contract", contract=contract["code"])
    assert records.get_record(store, "contract", contract["code"])["status"] == "active"
    refuse_action(
        store,
        "bad_transition",
        "activate_client",
        client=client["code"],
    )


def test_invoice_line_amount_validator(store, seeder):
    invoice = seeder.seed("client_invoice")
    line = seeder.seed(
        "invoice_line", invoice=invoice["id"], quantity=3, unit_price=2500, amount=7500
    )
    assert line["amount"] == 7500
    refused(
        "line_amount",
        seeder.seed,
        "invoice_line",
        invoice=invoice["id"],
        quantity=3,
        unit_price=2500,
        amount=7000,
    )


def test_budgets_by_status_and_window(store, seeder):
    ops = seeder.seed(
        "budget",
        name="Ops 2026",
        owner="ops.lead",
        amount=900000,
        period_start="2026-01-01",
        period_end="2026-12-31",
    )
    training = seeder.seed(
        "budget",
        name="Training H1",
        owner="qa.lead",
        amount=150000,
        period_start="2026-01-01",
        period_end="2026-06-30",
    )
    act(store, "approve_budget", budget=ops["code"])
    act(store, "approve_budget", budget=training["code"])
    by_status = run_report(store, "budgets_by_status", {})
    row = row_for(by_status, "status", "approved")
    assert row["budgets"] == 2
    assert row["amount_cents"] == 1050000
    window = run_report(store, "budget_window", {"on_date": "2026-09-01"})
    assert [item["name"] for item in window["rows"]] == ["Ops 2026"]
    owners = run_report(store, "budget_owner_concentration", {})
    assert row_for(owners, "owner", "ops.lead")["live_cents"] == 900000


def test_expense_decision_rate_exact(store, seeder):
    travel_a = seeder.seed("expense_claim", category="travel", amount=12500)
    travel_b = seeder.seed("expense_claim", category="travel", amount=7500)
    meals = seeder.seed("expense_claim", category="meals", amount=4200)
    seeder.seed("expense_claim", category="travel", amount=99900)
    for claim in (travel_a, travel_b, meals):
        move(store, "expense_claim", claim, "approved")
    result = run_report(store, "expense_decision_rate_by_category", {})
    travel = row_for(result, "category", "travel")
    assert travel["approved"] == 2
    assert travel["approved_cents"] == 20000
    assert row_for(result, "category", "meals")["approved_cents"] == 4200
    pending = run_report(store, "expense_claims_pending", {})
    assert pending["row_count"] == 1
    assert pending["rows"][0]["amount_cents"] == 99900


def test_payroll_totals_and_period(store, seeder):
    january = seeder.seed(
        "payroll_run",
        period_start="2026-01-01",
        period_end="2026-01-31",
        gross_total=2400000,
        headcount=48,
    )
    february = seeder.seed(
        "payroll_run",
        period_start="2026-02-01",
        period_end="2026-02-28",
        gross_total=2550000,
        headcount=51,
    )
    for run in (january, february):
        move(store, "payroll_run", run, "calculated")
        move(store, "payroll_run", run, "approved")
    totals = run_report(store, "payroll_totals", {})
    row = row_for(totals, "status", "approved")
    assert row["runs"] == 2
    assert row["gross_cents"] == 4950000
    assert row["headcount"] == 99
    period = run_report(store, "payroll_by_period", {})
    assert period["rows"][-1]["period_start"] == "2026-02-01"
    assert period["rows"][-1]["gross_cents"] == 2550000


def test_timesheet_hours_and_approve(store, seeder):
    agent = seeder.seed("agent", name="Mina Ops")
    sheet = seeder.seed(
        "timesheet",
        agent=agent["id"],
        period_start="2026-01-05",
        period_end="2026-01-11",
        regular_hours=40,
        overtime_hours=6,
    )
    move(store, "timesheet", sheet, "submitted")
    act(store, "approve_timesheet", timesheet=sheet["code"])
    assert records.get_record(store, "timesheet", sheet["code"])["status"] == "approved"
    result = run_report(store, "timesheet_overtime_share_by_agent", {})
    row = row_for(result, "agent", "Mina Ops")
    assert row["regular_hours"] == 40
    assert row["overtime_hours"] == 6


def test_timesheet_hours_validator(store, seeder):
    refused(
        "timesheet_hours",
        seeder.seed,
        "timesheet",
        period_start="2026-01-05",
        period_end="2026-01-11",
        regular_hours=700,
        overtime_hours=60,
    )


def test_bonuses_and_referral_exposure(store, seeder):
    agent = seeder.seed("agent", name="Omar Quality")
    first = seeder.seed("bonus_award", agent=agent["id"], amount=30000)
    second = seeder.seed("bonus_award", agent=agent["id"], amount=20000)
    for award in (first, second):
        move(store, "bonus_award", award, "approved")
        move(store, "bonus_award", award, "paid")
    bonuses = run_report(store, "bonuses_by_agent", {})
    row = row_for(bonuses, "agent", "Omar Quality")
    assert row["awards"] == 2
    assert row["amount_cents"] == 50000
    hired = seeder.seed("referral", referrer=agent["id"], candidate_name="Lena Park", bonus=40000)
    move(store, "referral", hired, "screening")
    move(store, "referral", hired, "hired")
    seeder.seed("referral", referrer=agent["id"], candidate_name="Tom Reed", bonus=40000)
    funnel = run_report(store, "referral_bonus_exposure", {})
    assert row_for(funnel, "status", "hired")["referrals"] == 1
    assert row_for(funnel, "status", "submitted")["bonus_cents"] == 40000


def test_compliance_finding_lifecycle(store, seeder):
    check = seeder.seed("compliance_check", name="Recording audit", area="telephony")
    finding = seeder.seed(
        "audit_finding",
        compliance_check=check["id"],
        title="Retention gap",
        severity="high",
        found_on="2026-01-10",
        due_on="2026-02-10",
    )
    move(store, "audit_finding", finding, "in_progress")
    resolved = act(store, "resolve_finding", finding=finding["code"], reason="evidence attached")
    assert resolved["finding"] == finding["code"]
    assert records.get_record(store, "audit_finding", finding["code"])["status"] == "resolved"
    refused(
        "date_order",
        seeder.seed,
        "audit_finding",
        compliance_check=check["id"],
        found_on="2026-03-01",
        due_on="2026-02-01",
    )


def test_complaint_investigation_action(store, seeder):
    client = seeder.seed("client", name="Theta Retail")
    complaint = seeder.seed("complaint", client=client["id"], category="billing", severity="high")
    act(store, "investigate_complaint", complaint=complaint["code"])
    assert records.get_record(store, "complaint", complaint["code"])["status"] == "investigating"
    move(store, "complaint", complaint, "upheld")
    move(store, "complaint", complaint, "closed")
    assert records.get_record(store, "complaint", complaint["code"])["status"] == "closed"


def test_data_request_and_consent_states(store, seeder):
    request = seeder.seed(
        "data_request", kind="erasure", received_on="2026-01-05", due_on="2026-02-04"
    )
    move(store, "data_request", request, "in_progress")
    move(store, "data_request", request, "fulfilled")
    assert records.get_record(store, "data_request", request["code"])["status"] == "fulfilled"
    consent = seeder.seed("consent_record", purpose="marketing", granted=True)
    move(store, "consent_record", consent, "withdrawn")
    assert records.get_record(store, "consent_record", consent["code"])["status"] == "withdrawn"
    refused(
        "date_order",
        seeder.seed,
        "data_request",
        received_on="2026-02-01",
        due_on="2026-01-01",
    )


def test_breach_incident_progression(store, seeder):
    breach = seeder.seed(
        "breach_incident", title="Misdirected export", severity="critical", records_affected=1250
    )
    for target in ("contained", "notified", "closed"):
        move(store, "breach_incident", breach, target)
    final = records.get_record(store, "breach_incident", breach["code"])
    assert final["status"] == "closed"
    assert final["records_affected"] == 1250
    assert final["severity"] == "critical"


def test_facilities_unique_rules(store, seeder):
    site = seeder.seed("site", name="North Centre", capacity_seats=120)
    refused("duplicate_value", seeder.seed, "site", name="North Centre")
    desk = seeder.seed("workstation", site=site["id"], label="A-01", floor="1")
    assert desk["label"] == "A-01"
    refused("duplicate_value", seeder.seed, "workstation", site=site["id"], label="A-01")
    headset = seeder.seed("headset_asset", serial="HS-1001", cost=18900)
    refused("duplicate_value", seeder.seed, "headset_asset", serial="HS-1001")
    assert headset["cost"] == 18900


def test_purchase_order_approval(store, seeder):
    vendor = seeder.seed("vendor", name="Acme Telephony", payment_terms_days=45)
    order = seeder.seed(
        "purchase_order",
        vendor=vendor["id"],
        description="Headsets batch",
        amount=378000,
        ordered_on="2026-01-12",
        expected_on="2026-01-26",
    )
    act(store, "approve_purchase_order", order=order["code"])
    assert records.get_record(store, "purchase_order", order["code"])["status"] == "approved"
    refused(
        "date_order",
        seeder.seed,
        "purchase_order",
        vendor=vendor["id"],
        ordered_on="2026-02-01",
        expected_on="2026-01-01",
    )


def test_software_license_seats(store, seeder):
    vendor = seeder.seed("vendor", name="SoftWorks")
    licence = seeder.seed(
        "software_license",
        vendor=vendor["id"],
        product="CRM Suite",
        seats=85,
        annual_cost=1020000,
        expires_on="2026-11-30",
    )
    move(store, "software_license", licence, "expiring")
    final = records.get_record(store, "software_license", licence["code"])
    assert final["status"] == "expiring"
    assert final["seats"] == 85
    assert final["annual_cost"] == 1020000


def test_cli_invoice_report_json(db_path, capsys, store, seeder):
    invoice = seeder.seed("client_invoice", subtotal=20000, tax=4000, total=24000)
    move(store, "client_invoice", invoice, "issued")
    code, payload, err = run_json(db_path, capsys, "report", "invoices_outstanding")
    assert err == ""
    assert code == 0
    assert payload["rows"][0]["total_cents"] == 24000
